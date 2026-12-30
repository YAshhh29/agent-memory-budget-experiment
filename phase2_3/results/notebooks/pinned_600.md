Pinned facts (still true):
- finance_raw failures at 06:00 UTC are caused by expired S3 tokens, requiring token rotation instead of rerunning the entire DAG.
- The inventory_sync process includes an auto-retry mechanism for connection resets.
- Schema checks on ml_features and customer_dim warn about new nullable columns but do not affect downstream models.
- When a source team announces maintenance, the customer_dim process is skipped by on-call personnel.
- The clickstream_hourly process is skipped by on-call personnel when the source team announces a maintenance window.
- payments_recon must wait for the bank file, which is late on the first Monday of every month
- inventory_sync schema check warned about a new nullable column; downstream models unaffected
- payments_recon schema checks warn about new nullable columns, and downstream models are unaffected.
- backfill processes for customer_dim, payments_recon, and orders_daily are successfully completed and totals are spot-checked against the warehouse.
- The clickstream_hourly data is owned by the growth team, not the data platform.
- inventory_sync quality checks flag duplicate rows, and upstream sources are responsible for confirming and resending files.
- The default_pool behavior and queuing times are monitored against SLAs (e.g., inventory_sync and crm_export queuing).
- The clickstream_hourly deployment baseline run time is 29 minutes.
- The ml_features deployment baseline run time is 23 minutes.
- Schema checks on customer_dim and orders_daily warn about new nullable columns, and downstream models are unaffected.
- ml_features schema checks warn about new nullable columns.
- Manual clearing of ml_features tasks is prohibited to prevent double-writes; consult the ML team.
- Specific tasks (inventory_sync, crm_export, finance_raw, orders_daily) are subject to skipping based on source team maintenance announcements.
- Backfill of orders_daily is completed for the last 5 days and totals are spot-checked against the warehouse.
- The process for handling duplicate rows in finance_raw involves upstream confirmation and resending the file.
- The process for handling duplicate rows in crm_export involves upstream confirmation and resending the file.
- The system handles external maintenance windows by skipping tasks (e.g., payments_recon, crm_export).
- Deployment of new images (finance_raw, customer_dim) establishes a performance baseline for first runs.
- The ml_features sensor run is monitored for expected row counts (e.g., 544k or 617k rows) and performance deviations.
- The system utilizes a default pool with defined slot limits and SLA monitoring for queued tasks.
- Upstream export schedules are subject to change, and this information is communicated to stakeholders.
- orders_daily drops about 40% on Indian public holidays; that is expected, not an incident
- ml_features schema check warned about a new nullable column; downstream models unaffected
- customer_dim soft-deletes with is_active; filter on it or customer totals look 3x too high
- customer_dim schema check warned about a new nullable column; downstream models unaffected
- crm_export schema check warned about a new nullable column; downstream models unaffected
- orders_daily schema check warned about a new nullable column; downstream models unaffected

Recent notes:
2026-11-26: staging warehouse is a two-day-old copy; never compare staging numbers with production
2026-11-26: customer_dim quality check flagged 376 duplicate rows, upstream confirmed and resent the file
2026-11-26: backfill of finance_raw for the last 3 days finished; spot-checked totals against the warehouse
2026-11-27: user asked why customer_dim was late; told them the upstream export moved to 14:15 UTC this week
2026-11-27: inventory_sync failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-11-27: payments_recon load retried 4 times, upstream API slow, finished at 17:00 UTC, no action needed
2026-11-27: cleared a stuck customer_dim task in queued state after the scheduler restart at 10:15 UTC
2026-11-27: orders_daily load retried 5 times, upstream API slow, finished at 18:00 UTC, no action needed
2026-11-27: crm_export sensor waited 41 min for the upstream file, it landed at 02:30 UTC, run succeeded
2026-11-27: customer_dim schema check warned about a new nullable column; downstream models unaffected
2026-11-27: finance_raw ran 47 min longer than usual; row count normal (327k rows), will watch tomorrow
2026-11-27: orders_daily sensor waited 30 min for the upstream file, it landed at 20:15 UTC, run succeeded
2026-11-27: ml_features ran 36 min longer than usual; row count normal (454k rows), will watch tomorrow
2026-11-28: backfill of customer_dim for the last 5 days finished; spot-checked totals against the warehouse
2026-11-28: cleared a stuck finance_raw task in queued state after the scheduler restart at 11:30 UTC
2026-11-28: payments_recon failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-11-28: crm_export skipped by on-call because the source team announced a maintenance window
2026-11-28: new payments_recon image deployed, first run took 10 min, same as before, no errors in the logs
2026-11-28: cleared a stuck payments_recon task in queued state after the scheduler restart at 10:30 UTC
2026-11-28: cleared a stuck payments_recon task in queued state after the scheduler restart at 20:30 UTC
2026-11-28: user asked why customer_dim was late; told them the upstream export moved to 15:15 UTC this week
2026-11-28: inventory_sync ran 8 min longer than usual; row count normal (399k rows), will watch tomorrow
2026-11-28: backfill of crm_export for the last 5 days finished; spot-checked totals against the warehouse
2026-11-29: finance_raw load retried 3 times, upstream API slow, finished at 12:00 UTC, no action needed
2026-11-29: cleared a stuck finance_raw task in queued state after the scheduler restart at 23:30 UTC
2026-11-29: backfill of customer_dim for the last 5 days finished; spot-checked totals against the warehouse
2026-11-29: user asked why ml_features was late; told them the upstream export moved to 05:00 UTC this week
2026-11-29: payments_recon skipped by on-call because the source team announced a maintenance window
2026-11-29: default_pool hit 40 slots at 01:15 UTC, ml_features queued for 34 min, no SLA miss
2026-11-29: customer_dim schema check warned about a new nullable column; downstream models unaffected
2026-11-29: crm_export sensor waited 11 min for the upstream file, it landed at 07:00 UTC, run succeeded
2026-11-29: customer_dim schema check warned about a new nullable column; downstream models unaffected
2026-11-29: incidents after 18:00 IST now go to the Europe on-call rota, not the India team