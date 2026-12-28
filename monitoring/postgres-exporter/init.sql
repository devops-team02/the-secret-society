SELECT 'CREATE ROLE ' || quote_ident(:'exporter_user') || ' LOGIN'
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'exporter_user') \gexec
ALTER ROLE :"exporter_user" WITH LOGIN PASSWORD :'exporter_password';
GRANT pg_monitor TO :"exporter_user";
