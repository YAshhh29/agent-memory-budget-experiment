Pinned facts (still true):
- finance_raw failures at 06:00 UTC are caused by expired S3 tokens, requiring token rotation instead of rerunning the entire DAG.
- payments_recon must wait for the bank file, which is late on the first Monday of every month.
- ml_features schema checks warn about new nullable columns, and downstream models are unaffected by these changes.
- clickstream_hourly belongs to the growth team, not the data platform, and should be routed to the growth-oncall page.
- customer_dim is skipped by on-call during source team maintenance windows.
- finance_raw is skipped by on-call during source team maintenance windows.
- inventory_sync is skipped by on-call during source team maintenance windows.
- never clear ml_features tasks by hand due to double-writing the feature store.
- the ML team is the owner for clearing ml_features tasks.
- orders_daily drops about 40% on Indian public holidays, which is expected behavior.
- the clickstream_hourly load process has established run times (e.g., 55 min or 30 min for new deployments).
- downstream models are unaffected by schema warnings in upstream tables.
- upstream export schedules are subject to change (e.g., moving to 08:00 UTC or 08:15 UTC).
- the default_pool capacity is 20 slots.
- customer_dim soft-deletes with is_active; filter on it or customer totals look 3x too high
- payments_recon schema check warned about a new nullable column; downstream models unaffected
- backfill of payments_recon for the last 4 days finished; spot-checked totals against the warehouse
- backfill of orders_daily for the last 4 days finished; spot-checked totals against the warehouse
- backfill of finance_raw for the last 4 days finished; spot-checked totals against the warehouse
- backfill of clickstream_hourly for the last 4 days finished; spot-checked totals against the warehouse
- inventory_sync retries are capped at 2 on purpose: the vendor bans our IP after 5 bad calls
- the crm_export quality check flagged 427 duplicate rows, upstream confirmed and resent the file
- The warehouse is read-only Sundays 01:00-03:00 UTC for vacuum, and failures during this time are expected.
- Inventory sync is skipped by on-call when the source team announces a maintenance window.
- Customer dimension schema checks warn about new nullable columns, but downstream models are unaffected.
- Backfills for ml_features and customer_dim are periodically completed and spot-checked against the warehouse.
- Payments reconciliation amounts are in paise and must be divided by 100 before comparison with finance data.
- The user wants a one-line summary first and the details only when they ask for them
- Clickstream_hourly data up to 3 hours late is normal since the CDN switch; do not backfill
- The performance of the new finance_raw image run took 31 min, same as before, with no errors in the logs
- The performance of the new customer_dim image run took 24 min, same as before, with no errors in the logs
- 'quota exceeded' on orders_daily requires escalation to FinOps.
- Customer_dim backfills must use backfill_pool, never default_pool, or finance jobs starve.
- ML_features must pin Python 3.11 because the model library has no 3.12 wheels; do not upgrade.
- Upstream export timing is a recurring dependency that impacts downstream jobs (e.g., inventory_sync and crm_export).

Recent notes:
2026-11-20: cleared a stuck clickstream_hourly task in queued state after the scheduler restart at 22:00 UTC
2026-11-20: finance_raw month-end runs need sign-off from the finance controller before publishing
2026-11-20: ml_features sensor waited 18 min for the upstream file, it landed at 23:00 UTC, run succeeded
2026-11-21: new ml_features image deployed, first run took 12 min, same as before, no errors in the logs
2026-11-21: payments_recon ran 48 min longer than usual; row count normal (745k rows), will watch tomorrow
2026-11-21: clickstream_hourly skipped by on-call because the source team announced a maintenance window
2026-11-21: payments_recon skipped by on-call because the source team announced a maintenance window
2026-11-22: payments_recon load retried 4 times, upstream API slow, finished at 00:15 UTC, no action needed
2026-11-22: backfill of customer_dim for the last 3 days finished; spot-checked totals against the warehouse
2026-11-22: clickstream_hourly failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-11-23: customer_dim schema check warned about a new nullable column; downstream models unaffected
2026-11-23: crm_export fails silently above 1M rows; always check the row count, not just the status
2026-11-23: crm_export failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-11-24: user asked why crm_export was late; told them the upstream export moved to 22:00 UTC this week
2026-11-24: cleared a stuck customer_dim task in queued state after the scheduler restart at 10:30 UTC
2026-11-24: backfill of orders_daily for the last 3 days finished; spot-checked totals against the warehouse
2026-11-24: crm_export schema check warned about a new nullable column; downstream models unaffected
2026-11-25: cleared a stuck orders_daily task in queued state after the scheduler restart at 01:15 UTC
2026-11-25: orders_daily schema check warned about a new nullable column; downstream models unaffected
2026-11-25: orders_daily load retried 3 times, upstream API slow, finished at 02:00 UTC, no action needed
2026-11-26: ml_features schema check warned about a new nullable column; downstream models unaffected
2026-11-26: inventory_sync schema check warned about a new nullable column; downstream models unaffected
2026-11-26: staging warehouse is a two-day-old copy; never compare staging numbers with production
2026-11-27: backfill of orders_daily for the last 5 days finished; spot-checked totals against the warehouse
2026-11-27: finance_raw load retried 5 times, upstream API slow, finished at 00:15 UTC, no action needed
2026-11-27: customer_dim quality check flagged 255 duplicate rows, upstream confirmed and resent the file
2026-11-27: customer_dim load retried 3 times, upstream API slow, finished at 13:00 UTC, no action needed
2026-11-28: crm_export quality check flagged 628 duplicate rows, upstream confirmed and resent the file
2026-11-28: ml_features schema check warned about a new nullable column; downstream models unaffected
2026-11-28: payments_recon ran 47 min longer than usual; row count normal (166k rows), will watch tomorrow
2026-11-29: default_pool hit 30 slots at 12:30 UTC, payments_recon queued for 52 min, no SLA miss
2026-11-29: cleared a stuck crm_export task in queued state after the scheduler restart at 16:30 UTC
2026-11-29: incidents after 18:00 IST now go to the Europe on-call rota, not the India team