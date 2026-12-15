\set ON_ERROR_STOP on
BEGIN;
DO $guard$
BEGIN
 IF current_database() <> 'allsafe_adops_training' OR current_user <> 'adops_student'
 OR NOT EXISTS (SELECT FROM pg_namespace WHERE nspname='adops' AND nspowner=current_user::regrole)
 THEN RAISE EXCEPTION 'Use the dedicated adops_student training connection only';
 END IF;
END
$guard$;
SET LOCAL search_path=adops;
TRUNCATE advertisers,users,campaigns,advertisements,impressions,clicks,conversions,transactions,invoices,application_logs,api_requests,database_metrics,scheduled_jobs,job_runs,support_tickets,deployments,reports;
\ir seed.sql
COMMIT;
