-- All times use UTC. The dashboard clock reads 2026-05-20 12:00.
INSERT INTO advertisers SELECT i, 'Brand '||i, CASE WHEN i%4<>0 THEN 'client'||i||'@example.test' END, timestamp '2026-05-01'+i*interval '1 day' FROM generate_series(1,18) i;
INSERT INTO users SELECT i,CASE WHEN i<>20 THEN 1+i%16 END,'Operator '||i,timestamp '2026-05-20'-i*interval '6 hours' FROM generate_series(1,20) i;
INSERT INTO campaigns SELECT i,1+(i-1)%16,'Launch '||i, CASE WHEN i%7=0 THEN 'pending' WHEN i%4=0 THEN 'paused' ELSE 'active' END, 100, CASE WHEN i%7=0 THEN 0 ELSE i*4.15 END, CASE WHEN i%7<>0 THEN timestamp '2026-05-20 09:00' END FROM generate_series(1,32) i;
INSERT INTO advertisements SELECT i,1+(i-1)%30,'Banner '||i FROM generate_series(1,60) i;
INSERT INTO impressions SELECT i,1+i%60,timestamp '2026-05-20 06:00'+i*interval '1 second' FROM generate_series(1,10000) i;
INSERT INTO clicks SELECT i,i*4,viewed_at+interval '2 seconds' FROM generate_series(1,2000) i JOIN impressions ON id=i*4;
INSERT INTO conversions SELECT id/5,id,CASE WHEN id%25<>0 THEN 12.25 END,clicked_at+interval '3 seconds' FROM clicks WHERE id%5=0;
INSERT INTO transactions SELECT i,1+(i-1)%32,'TX-'||CASE WHEN i%24=0 THEN i-1 ELSE i END, (i%13+1)*1.05, CASE WHEN i%6=0 THEN 'failed' ELSE 'success' END,timestamp '2026-05-18'+i*interval '15 minutes' FROM generate_series(1,224) i;
INSERT INTO invoices SELECT id,id,id*30.50,date '2026-05-19' FROM advertisers;
INSERT INTO application_logs SELECT i,CASE WHEN i%2=0 THEN 'dashboard' ELSE 'worker' END,CASE WHEN i%3=0 THEN 'INFO' ELSE 'ERROR' END,CASE WHEN i%3=0 THEN 'health OK' WHEN i%2=0 THEN 'HTTP 500 report unavailable' ELSE 'SQLException 42501 permission denied for table reports' END,timestamp '2026-05-20 09:00'+i*interval '2 minutes' FROM generate_series(1,80) i;
INSERT INTO api_requests SELECT i,CASE WHEN i%3=0 THEN 'dashboard' WHEN i%3=1 THEN 'billing' ELSE 'search' END,CASE WHEN i%6=0 OR i%43=0 THEN 500 ELSE 200 END,CASE WHEN i%6=0 THEN 5200 ELSE 80+i%50 END,timestamp '2026-05-20 09:00'+i*interval '25 seconds' FROM generate_series(1,420) i;
INSERT INTO database_metrics SELECT i,timestamp '2026-05-20 09:00'+i*interval '1 minute',CASE WHEN i>150 THEN 96 ELSE 36 END,100,CASE WHEN i>150 THEN 92 ELSE 43 END,CASE WHEN i>150 THEN 80 ELSE 1 END,CASE WHEN i>150 THEN 8 ELSE 0 END FROM generate_series(1,180) i;
INSERT INTO scheduled_jobs VALUES(1,'campaign report',15),(2,'billing export',60),(3,'ingestion',30);
INSERT INTO job_runs SELECT i,1,CASE WHEN i<=4 THEN 'completed' ELSE 'failed' END, timestamp '2026-05-20 07:59'+i*interval '15 minutes',timestamp '2026-05-20 08:00'+i*interval '15 minutes',CASE WHEN i>4 THEN '42501 permission denied for table reports' END FROM generate_series(1,15) i;
INSERT INTO job_runs VALUES(16,2,'running','2026-05-20 11:15',NULL,NULL),(17,3,'completed','2026-05-20 11:40',NULL,'missing end event');
INSERT INTO support_tickets VALUES(1,1,'INC-CS-001','open','2026-05-20 12:00');
INSERT INTO deployments VALUES(1,'worker','3.2','2026-05-20 09:05'),(2,'dashboard','7.1','2026-05-20 11:30');
INSERT INTO reports SELECT id,id,'2026-05-20',spent_today-CASE WHEN id=6 THEN 5 ELSE 0 END FROM campaigns WHERE reported_at IS NOT NULL AND id<>3;
