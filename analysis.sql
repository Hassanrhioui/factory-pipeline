-- Part 5: analysis queries on the star schema.
-- Each query starts with a "-- Qn: title" line. analyze.py runs them one by one.

-- Q1: Average, minimum and maximum temperature per machine
SELECT m.machine_name,
       COUNT(*)                     AS readings,
       ROUND(AVG(f.temperature), 1) AS avg_temp,
       MIN(f.temperature)           AS min_temp,
       MAX(f.temperature)           AS max_temp
FROM fact_measurement f
JOIN dim_machine m ON f.machine_id = m.machine_id
GROUP BY m.machine_name
ORDER BY m.machine_name;

-- Q2: Number of readings per machine per day
SELECT d.date, m.machine_name, COUNT(*) AS readings
FROM fact_measurement f
JOIN dim_machine m ON f.machine_id = m.machine_id
JOIN dim_date d    ON f.date_id = d.date_id
GROUP BY d.date, m.machine_name
ORDER BY d.date, m.machine_name;

-- Q3: Machines running hotter than the overall average (HAVING with a subquery)
SELECT m.machine_name, ROUND(AVG(f.temperature), 2) AS avg_temp
FROM fact_measurement f
JOIN dim_machine m ON f.machine_id = m.machine_id
GROUP BY m.machine_name
HAVING AVG(f.temperature) > (SELECT AVG(temperature) FROM fact_measurement)
ORDER BY avg_temp DESC;

-- Q4: The 3 hottest readings of each machine (window function RANK)
WITH ranked AS (
    SELECT m.machine_name, f.measured_at, f.temperature,
           RANK() OVER (PARTITION BY m.machine_name
                        ORDER BY f.temperature DESC) AS rnk
    FROM fact_measurement f
    JOIN dim_machine m ON f.machine_id = m.machine_id
)
SELECT machine_name, measured_at, temperature, rnk
FROM ranked
WHERE rnk <= 3
ORDER BY machine_name, rnk;

-- Q5: The 5 biggest jumps compared with the previous reading of the same machine (LAG)
WITH changes AS (
    SELECT m.machine_name, f.measured_at, f.temperature,
           f.temperature - LAG(f.temperature) OVER (PARTITION BY m.machine_name
                                                    ORDER BY f.measured_at) AS change
    FROM fact_measurement f
    JOIN dim_machine m ON f.machine_id = m.machine_id
)
SELECT machine_name, measured_at, temperature, ROUND(change, 1) AS change
FROM changes
WHERE change IS NOT NULL
ORDER BY ABS(change) DESC
LIMIT 5;