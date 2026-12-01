-- PostgreSQL 16-compatible schema aligned to the SQL translations in Part 1.
-- app_user replaces reserved/ambiguous User; other table/column names follow the SQL translations.
CREATE TABLE app_user (user_id integer PRIMARY KEY, name varchar(128));
CREATE TABLE search (search_id integer PRIMARY KEY, user_id integer NOT NULL REFERENCES app_user(user_id));
CREATE TABLE chemical (chemical_id integer PRIMARY KEY, name varchar(128) NOT NULL, type varchar(128) NOT NULL CHECK (type IN ('pesticide','herbicide','fungicide')));
CREATE TABLE environmental_issue (environmental_issue_id integer PRIMARY KEY, name varchar(128) NOT NULL, description varchar(128));
CREATE TABLE health_issue (health_issue_id integer PRIMARY KEY, name varchar(128) NOT NULL, description varchar(128));
CREATE TABLE remedy (remedy_id integer PRIMARY KEY, name varchar(128) NOT NULL, description varchar(128));
CREATE TABLE remedy_benefit (remedy_benefit_id integer PRIMARY KEY, remedy_id integer NOT NULL REFERENCES remedy(remedy_id), description varchar(128) NOT NULL);
CREATE TABLE search_chemical (search_id integer NOT NULL REFERENCES search(search_id) ON DELETE CASCADE, chemical_id integer NOT NULL REFERENCES chemical(chemical_id), PRIMARY KEY(search_id,chemical_id));
CREATE TABLE chemical_environmental_issue (chemical_id integer NOT NULL REFERENCES chemical(chemical_id), environmental_issue_id integer NOT NULL REFERENCES environmental_issue(environmental_issue_id), PRIMARY KEY(chemical_id,environmental_issue_id));
CREATE TABLE chemical_health_issue (chemical_id integer NOT NULL REFERENCES chemical(chemical_id), health_issue_id integer NOT NULL REFERENCES health_issue(health_issue_id), PRIMARY KEY(chemical_id,health_issue_id));
CREATE TABLE chemical_remedy (chemical_id integer NOT NULL REFERENCES chemical(chemical_id), remedy_id integer NOT NULL REFERENCES remedy(remedy_id), PRIMARY KEY(chemical_id,remedy_id));
