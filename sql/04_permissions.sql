GRANT USAGE ON SCHEMA public, staging TO data_explorer_loader;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public, staging TO data_explorer_loader;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public, staging TO data_explorer_loader;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO data_explorer_loader;
ALTER DEFAULT PRIVILEGES IN SCHEMA staging GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO data_explorer_loader;
ALTER MATERIALIZED VIEW IF EXISTS mv_daily_zone_summary OWNER TO data_explorer_loader;
ALTER MATERIALIZED VIEW IF EXISTS mv_payment_type_summary OWNER TO data_explorer_loader;

GRANT USAGE ON SCHEMA public TO data_explorer_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO data_explorer_app;
GRANT SELECT ON mv_daily_zone_summary, mv_payment_type_summary TO data_explorer_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO data_explorer_app;
