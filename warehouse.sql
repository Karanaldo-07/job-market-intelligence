-- One row per posting, one row per posting-skill pair.
CREATE OR REPLACE TABLE dim_role AS
SELECT row_number() OVER (ORDER BY role_name) AS role_id, role_name
FROM (SELECT DISTINCT role_name FROM clean);

CREATE OR REPLACE TABLE dim_city AS
SELECT row_number() OVER (ORDER BY hub) AS city_id, hub
FROM (SELECT DISTINCT hub FROM clean);

CREATE OR REPLACE TABLE fact_job AS
SELECT posting_id, posted, city_id, role_id, experience, pay
FROM clean JOIN dim_city USING (hub) JOIN dim_role USING (role_name);

CREATE OR REPLACE TABLE bridge_skill AS
SELECT DISTINCT posting_id, unnest(tags) AS skill FROM clean;

CREATE OR REPLACE VIEW market AS
SELECT posting_id, strftime(posted,'%Y-%m') AS period, hub, role_name, experience, pay
FROM fact_job JOIN dim_city USING (city_id) JOIN dim_role USING (role_id);

CREATE OR REPLACE VIEW skill_rank AS
WITH mentions AS (
 SELECT role_name, skill, count(*) AS mentions
 FROM market JOIN bridge_skill USING (posting_id)
 GROUP BY 1,2
)
SELECT *, dense_rank() OVER (PARTITION BY role_name ORDER BY mentions DESC) AS skill_rank
FROM mentions;

CREATE OR REPLACE VIEW monthly AS
WITH volumes AS (
 SELECT period, hub, count(*) AS jobs, count(pay) AS disclosed,
        median(pay) AS median_usd FROM market GROUP BY 1,2
)
SELECT *, jobs - lag(jobs) OVER (PARTITION BY hub ORDER BY period) AS change_from_previous_observed_month
FROM volumes;
