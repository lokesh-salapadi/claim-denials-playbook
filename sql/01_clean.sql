-- One tidy table of insurers, and one table that says which reasons a billing team can check.

-- Insurers with 1,000 claims or fewer are left out, the same cut-off KFF uses.
CREATE TABLE insurer AS
SELECT CAST(claim_year AS INT) AS claim_year, state, issuer_id, issuer,
       CAST(received AS REAL) AS received, CAST(denied AS REAL) AS denied,
       CAST(NULLIF(pa_requests, '') AS REAL)       AS pa_requests,
       CAST(NULLIF(pa_denied, '') AS REAL)         AS pa_denied,
       CAST(NULLIF(claim_appeals, '') AS REAL)     AS claim_appeals,
       CAST(NULLIF(claim_appeals_won, '') AS REAL) AS claim_appeals_won,
       CAST(NULLIF(pa_appeals, '') AS REAL)        AS pa_appeals,
       CAST(NULLIF(pa_appeals_won, '') AS REAL)    AS pa_appeals_won
FROM insurers_raw
WHERE received <> '' AND denied <> '' AND CAST(received AS REAL) > 1000;

CREATE TABLE reason_group (reason TEXT PRIMARY KEY, checkable INT, check_first TEXT);
INSERT INTO reason_group VALUES
 ('No prior authorization or referral', 1, 'Confirm the authorization or referral number is on file before the visit'),
 ('Patient not covered on that date',   1, 'Run an eligibility check the day before and the day of service'),
 ('Administrative error',               1, 'Scrub for duplicates, missing fields, late filing and code mismatches'),
 ('Service not covered by the plan',    0, 'Tell the patient the cost before the service'),
 ('Benefit limit reached',              0, 'Check how many visits are left'),
 ('Not medically necessary',            0, 'Send the clinical notes, then appeal'),
 ('Experimental or cosmetic',           0, 'Review the plan policy before scheduling'),
 ('Other, not explained',               0, 'Ask the insurer for the exact denial code');
