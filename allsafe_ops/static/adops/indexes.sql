CREATE INDEX tx_campaign_time ON transactions(campaign_id,created_at);
CREATE INDEX request_time ON api_requests(requested_at);
CREATE INDEX run_history ON job_runs(job_id,started_at);
CREATE INDEX impression_ad ON impressions(advertisement_id);
CREATE INDEX log_level_time ON application_logs(level,logged_at);
