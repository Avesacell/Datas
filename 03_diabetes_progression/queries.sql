CREATE VIEW bmi_quartiles AS
WITH binned AS (
    SELECT progression, bmi, bp, NTILE(4) OVER (ORDER BY bmi) AS quartile
    FROM patients
)
SELECT quartile, MIN(bmi) AS min_bmi, MAX(bmi) AS max_bmi, COUNT(*) AS patients,
       AVG(bp) AS mean_blood_pressure, AVG(progression) AS mean_progression
FROM binned
GROUP BY quartile
ORDER BY quartile;
