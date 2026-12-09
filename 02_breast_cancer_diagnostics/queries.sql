CREATE VIEW class_profile AS
SELECT diagnosis, COUNT(*) AS patients,
       AVG(worst_radius) AS mean_worst_radius,
       AVG(worst_concave_points) AS mean_worst_concave_points,
       AVG(worst_texture) AS mean_worst_texture
FROM tumours
GROUP BY diagnosis;

CREATE VIEW radius_quintiles AS
WITH binned AS (
    SELECT diagnosis, worst_radius, NTILE(5) OVER (ORDER BY worst_radius) AS quintile
    FROM tumours
)
SELECT quintile, MIN(worst_radius) AS min_radius, MAX(worst_radius) AS max_radius,
       COUNT(*) AS patients,
       AVG(CASE WHEN diagnosis = 'Malignant' THEN 1.0 ELSE 0.0 END) AS malignant_rate
FROM binned
GROUP BY quintile
ORDER BY quintile;
