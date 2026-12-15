#!/usr/bin/env bash
# Verify the distributable archive with an isolated, temporary PostgreSQL instance.
set -euo pipefail
dir=$(mktemp -d)
pg=$(docker run --rm -d --network none -e POSTGRES_PASSWORD="$(openssl rand -hex 24)" postgres:17)
trap 'docker rm -fv "$pg" >/dev/null; rm -rf "$dir"' EXIT
python3 -m zipfile -e allsafe_ops/static/adops/allsafe-adops.zip "$dir"
docker cp "$dir/." "$pg:/lab"
for attempt in {1..60}; do
    if docker exec "$pg" pg_isready -h 127.0.0.1 -U postgres >/dev/null; then break; fi
    sleep 1
done
psql_lab() { docker exec -i -w /lab "$pg" psql -Xq -v ON_ERROR_STOP=1 "$@"; }
psql_lab -U postgres <<'SQL'
CREATE ROLE adops_student LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE DATABASE allsafe_adops_training;
\connect allsafe_adops_training
REVOKE ALL ON DATABASE allsafe_adops_training FROM PUBLIC;
GRANT CONNECT ON DATABASE allsafe_adops_training TO adops_student;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA adops AUTHORIZATION adops_student;
ALTER ROLE adops_student IN DATABASE allsafe_adops_training SET search_path=adops;
SQL
student() { psql_lab -U adops_student -d allsafe_adops_training "$@"; }
student -f schema.sql -f seed.sql -f indexes.sql -f sample_queries.sql -f solutions.sql > /dev/null
student -c 'DELETE FROM impressions WHERE id=9999'
test "$(student -Atc 'select count(*) from impressions')" = 9999
student -f reset.sql
test "$(student -Atc 'select count(*) from impressions')" = 10000
if psql_lab -U adops_student -d postgres -f reset.sql 2>"$dir/refusal"; then exit 1; fi
grep 'dedicated adops_student' "$dir/refusal"
student -Atc 'select version()'
echo 'Lab import, samples, solutions, guarded reset and wrong-database rejection passed.'

