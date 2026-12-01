-- Run from the directory containing these CSV files with: psql -X -v ON_ERROR_STOP=1 -d YOUR_DATABASE -f insertion.sql
-- Execute schema.sql first. psql meta-commands (\copy) are not valid in generic SQL clients.
\set ON_ERROR_STOP on
BEGIN;
\copy app_user (user_id, name) FROM 'app_user.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy chemical (chemical_id, name, type) FROM 'chemical.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy environmental_issue (environmental_issue_id, name, description) FROM 'environmental_issue.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy health_issue (health_issue_id, name, description) FROM 'health_issue.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy remedy (remedy_id, name, description) FROM 'remedy.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy search (search_id, user_id) FROM 'search.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy remedy_benefit (remedy_benefit_id, remedy_id, description) FROM 'remedy_benefit.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy search_chemical (search_id, chemical_id) FROM 'search_chemical.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy chemical_environmental_issue (chemical_id, environmental_issue_id) FROM 'chemical_environmental_issue.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy chemical_health_issue (chemical_id, health_issue_id) FROM 'chemical_health_issue.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy chemical_remedy (chemical_id, remedy_id) FROM 'chemical_remedy.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
COMMIT;

-- Confirm row counts:
SELECT 'app_user' AS table_name, count(*) AS row_count FROM app_user;
SELECT 'chemical' AS table_name, count(*) AS row_count FROM chemical;
SELECT 'environmental_issue' AS table_name, count(*) AS row_count FROM environmental_issue;
SELECT 'health_issue' AS table_name, count(*) AS row_count FROM health_issue;
SELECT 'remedy' AS table_name, count(*) AS row_count FROM remedy;
SELECT 'search' AS table_name, count(*) AS row_count FROM search;
SELECT 'remedy_benefit' AS table_name, count(*) AS row_count FROM remedy_benefit;
SELECT 'search_chemical' AS table_name, count(*) AS row_count FROM search_chemical;
SELECT 'chemical_environmental_issue' AS table_name, count(*) AS row_count FROM chemical_environmental_issue;
SELECT 'chemical_health_issue' AS table_name, count(*) AS row_count FROM chemical_health_issue;
SELECT 'chemical_remedy' AS table_name, count(*) AS row_count FROM chemical_remedy;
