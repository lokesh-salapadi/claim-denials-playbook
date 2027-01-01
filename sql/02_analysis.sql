-- name: q1_trend
-- Share of in-network claims denied, by year.
SELECT claim_year, COUNT(*) AS insurers, SUM(received) AS received, SUM(denied) AS denied,
       ROUND(100.0 * SUM(denied) / SUM(received), 1) AS pct_denied
FROM insurer GROUP BY claim_year ORDER BY claim_year;

-- name: q2_same_insurers
-- Did denials really fall in 2025, or did the list of insurers change? Compare only insurers in both years.
SELECT COUNT(*) AS insurers,
       ROUND(100.0 * SUM(a.denied) / SUM(a.received), 1) AS pct_2024,
       ROUND(100.0 * SUM(b.denied) / SUM(b.received), 1) AS pct_2025
FROM insurer a
JOIN insurer b ON b.state = a.state AND b.issuer_id = a.issuer_id AND b.claim_year = 2025
WHERE a.claim_year = 2024;

-- name: q3_reasons
-- Why claims were denied in 2025, and which reasons can be checked before billing.
SELECT r.reason, g.checkable, SUM(CAST(r.denials AS REAL)) AS denials,
       ROUND(100.0 * SUM(CAST(r.denials AS REAL)) / SUM(SUM(CAST(r.denials AS REAL))) OVER (), 1) AS pct
FROM reasons_raw r JOIN reason_group g USING (reason)
GROUP BY r.reason ORDER BY denials DESC;

-- name: q4_appeals
-- How often people appeal, and how often they win. Uses insurers that reported both numbers.
SELECT 'Denied claim' AS type, SUM(denied) AS denied, SUM(claim_appeals) AS appealed,
       ROUND(100.0 * SUM(claim_appeals) / SUM(denied), 2) AS pct_appealed,
       ROUND(100.0 * SUM(CASE WHEN claim_appeals_won IS NOT NULL THEN claim_appeals_won END)
                   / SUM(CASE WHEN claim_appeals_won IS NOT NULL THEN claim_appeals END), 1) AS pct_won
FROM insurer WHERE claim_year = 2025
UNION ALL
SELECT 'Denied prior authorization', SUM(pa_denied), SUM(pa_appeals),
       ROUND(100.0 * SUM(pa_appeals) / SUM(pa_denied), 2),
       ROUND(100.0 * SUM(CASE WHEN pa_appeals_won IS NOT NULL THEN pa_appeals_won END)
                   / SUM(CASE WHEN pa_appeals_won IS NOT NULL THEN pa_appeals END), 1)
FROM insurer WHERE claim_year = 2025;

-- name: q5_first_check
-- The playbook: for each insurer, the checkable reason that causes the most denials.
WITH ranked AS (
  SELECT r.state, r.issuer_id, r.reason, CAST(r.denials AS REAL) AS denials, g.check_first,
         100.0 * CAST(r.denials AS REAL) / SUM(CAST(r.denials AS REAL)) OVER (PARTITION BY r.state, r.issuer_id) AS pct_of_reasons,
         ROW_NUMBER() OVER (PARTITION BY r.state, r.issuer_id ORDER BY g.checkable DESC, CAST(r.denials AS REAL) DESC) AS place,
         g.checkable
  FROM reasons_raw r JOIN reason_group g USING (reason)
)
SELECT i.state, i.issuer, CAST(i.received AS INT) AS received, CAST(i.denied AS INT) AS denied,
       ROUND(100.0 * i.denied / i.received, 1) AS pct_denied,
       k.reason AS top_checkable_reason, ROUND(k.pct_of_reasons, 1) AS pct_of_reasons, k.check_first
FROM insurer i
JOIN ranked k ON k.state = i.state AND k.issuer_id = i.issuer_id AND k.place = 1 AND k.checkable = 1
WHERE i.claim_year = 2025
ORDER BY i.state, i.issuer;

-- name: q6_states
-- Denial rate by state in 2025.
SELECT state, COUNT(*) AS insurers, SUM(received) AS received,
       ROUND(100.0 * SUM(denied) / SUM(received), 1) AS pct_denied
FROM insurer WHERE claim_year = 2025 GROUP BY state ORDER BY pct_denied DESC;
