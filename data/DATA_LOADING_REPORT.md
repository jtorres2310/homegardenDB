# Data Loading Procedure (Project Report Text)

The project uses a reproducible, AI-assisted synthetic dataset for a home-garden pesticide, herbicide, and fungicide information system. We generated 11 UTF-8 CSV files, one per relational table, each with at least 100 records. Chemical records use recognizable active-ingredient or treatment names, distinguished by illustrative formulation labels. The user accounts, search histories, issue descriptions, remedy variants, and chemical-to-issue associations are simulated rather than observed measurements. Therefore, these records are for demonstrating relational queries and are not product-label, regulatory, toxicological, or medical advice. Actual risks depend on product formulation, dose, exposure, and use conditions.

The CSV files were generated deterministically with fixed IDs and repeatable assignment rules. Parent tables (app_user, chemical, environmental_issue, health_issue, remedy) load before dependent tables (search, remedy_benefit, and four associative tables). Each associative table uses valid foreign keys and unique composite-key pairs. The chemical table contains all three permitted categories, and the many-to-many tables contain multiple matches for individual chemicals to support joins, counts, filtering, and recommendations. The remedy mapping is based on broad gardening use categories, not claims of one-to-one chemical equivalence.

To load the data in PostgreSQL, first run schema.sql, then execute insertion.sql from the folder containing the CSV files using psql. The loader uses psql's client-side \copy command with CSV headers and UTF-8 encoding inside a transaction. The script enables ON_ERROR_STOP and prints per-table row counts for validation. Because the PDF's draft SQL has incomplete foreign-key clauses and omits remedy_id in the remedy_benefit definition, schema.sql corrects those issues. It uses app_user rather than User to avoid identifier ambiguity. The later sketch diagrams in the PDF include alternative column names; this deliverable follows the earlier written SQL translations, with those necessary fixes.

Commands (run from the extracted folder):

    psql -X -v ON_ERROR_STOP=1 -d YOUR_DATABASE -f schema.sql
    psql -X -v ON_ERROR_STOP=1 -d YOUR_DATABASE -f insertion.sql

The loader is intended for a new, empty database schema; running it twice without clearing data causes duplicate primary-key errors.
