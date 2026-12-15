# Allsafe AdOps · PostgreSQL practice

Use a new disposable VM or container. Keep all data synthetic. The clock reads 20 May 2026 at noon UTC.
Use PostgreSQL 16 or later. Do not use an existing application database.

## Ubuntu Server or Debian

On an isolated VM, run the following installation commands. For Proxmox, use a new Ubuntu Server VM with a private adapter.
On Windows 11 install Ubuntu with WSL2. In PowerShell run `wsl --install -d Ubuntu`. Open Ubuntu and use the same steps.

```sh
sudo apt update
sudo apt install postgresql postgresql-client
sudo service postgresql start
sudo -u postgres psql
```

## Docker alternative

From the extracted directory, choose a temporary local administrator password. Keep it outside version control.

```sh
read -rs POSTGRES_PASSWORD
export POSTGRES_PASSWORD
docker run -d --name adops-training -p 127.0.0.1:55432:5432 -e POSTGRES_PASSWORD -v "$PWD:/lab:ro" postgres:17
unset POSTGRES_PASSWORD
docker exec -it adops-training psql -U postgres
```

Wait for the service to start. Use the following commands in the administrator session for either installation.

```sql
CREATE ROLE adops_student LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
\password adops_student
CREATE DATABASE allsafe_adops_training;
\connect allsafe_adops_training
REVOKE ALL ON DATABASE allsafe_adops_training FROM PUBLIC;
GRANT CONNECT ON DATABASE allsafe_adops_training TO adops_student;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA adops AUTHORIZATION adops_student;
ALTER ROLE adops_student IN DATABASE allsafe_adops_training SET search_path=adops;
\q
```

## Load and practice

Run from the extracted folder. For Docker without a host client, enter the container first.
Use `docker exec -it -w /lab adops-training bash`. For a host client with Docker add `-p 55432`.

```sh
psql -h 127.0.0.1 -U adops_student -d allsafe_adops_training -v ON_ERROR_STOP=1
```

Check the connection first. Load the files once. CSV files contain the same data. Do not import both formats.

```sql
SELECT current_database(), current_user, current_schema();
\i schema.sql
\i seed.sql
\i indexes.sql
SELECT count(*) FROM impressions;
\i sample_queries.sql
```

Expect 10000 impressions. Read exercises.sql and attempt each query before reading solutions.sql.
For DBeaver select New Connection → PostgreSQL. Use 127.0.0.1, port 5432 or Docker port 55432.
Enter allsafe_adops_training and adops_student. Test the connection. Select the adops schema.
Keep the connection local. Use psql for files with backslash commands.

## Reset and remove

Reset replaces the data in all 17 practice tables. Save any wanted queries first.
Use `\i reset.sql` as adops_student in the training database. Check the impression count again.
The guard checks the database, account and schema owner. Reset assumes the original table definitions.

To remove the Docker lab, exit the container. Verify its name. Run `docker rm -fv adops-training`.
For the VM, disconnect all practice clients. Verify the training database name in an administrator session connected to postgres.
Remove only the dedicated lab with `DROP DATABASE allsafe_adops_training;` followed by `DROP ROLE adops_student;`.
