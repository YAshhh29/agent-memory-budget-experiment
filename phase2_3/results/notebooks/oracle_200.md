Pinned facts (still true):
- 2026-10-01: finance_raw failures at 06:00 UTC are the expired S3 token; rotate it, never rerun the whole Dag
- 2026-10-04: payments_recon must wait for the bank file, which is late on the first Monday of every month
- 2026-10-07: clickstream_hourly belongs to the growth team, not data platform; page #growth-oncall
- 2026-10-10: never clear ml_features tasks by hand, it double-writes the feature store; ask the ML team
- 2026-10-13: orders_daily drops about 40% on Indian public holidays; that is expected, not an incident
- 2026-10-16: customer_dim soft-deletes with is_active; filter on it or customer totals look 3x too high
- 2026-10-19: the crm_export API key is shared with marketing; rotating it breaks their dashboards
- 2026-10-22: inventory_sync retries are capped at 2 on purpose: the vendor bans our IP after 5 bad calls
- 2026-10-26: the warehouse is read-only Sundays 01:00-03:00 UTC for vacuum; failures then are expected
- 2026-10-29: payments_recon amounts are in paise, not rupees; divide by 100 before comparing with finance
- 2026-11-01: the user wants a one-line summary first and the details only when they ask for them
- 2026-11-04: clickstream_hourly data up to 3 hours late is normal since the CDN switch; do not backfill
- 2026-11-07: 'quota exceeded' on orders_daily means the BigQuery reservation ran out; escalate to FinOps
- 2026-11-10: customer_dim backfills must use backfill_pool, never default_pool, or finance jobs starve
- 2026-11-14: ml_features pins Python 3.11 because the model library has no 3.12 wheels; do not upgrade
- 2026-11-17: inventory_sync vendor files switched to IST timestamps, not UTC; convert before comparing
- 2026-11-20: finance_raw month-end runs need sign-off from the finance controller before publishing
- 2026-11-23: crm_export fails silently above 1M rows; always check the row count, not just the status
- 2026-11-26: staging warehouse is a two-day-old copy; never compare staging numbers with production
- 2026-11-29: incidents after 18:00 IST now go to the Europe on-call rota, not the India team

Recent notes:
2026-11-16: cleared a stuck orders_daily task in queued state after the scheduler restart at 02:15 UTC
2026-11-17: inventory_sync vendor files switched to IST timestamps, not UTC; convert before comparing
2026-11-17: default_pool hit 30 slots at 21:30 UTC, payments_recon queued for 17 min, no SLA miss
2026-11-17: cleared a stuck ml_features task in queued state after the scheduler restart at 22:15 UTC
2026-11-18: inventory_sync load retried 2 times, upstream API slow, finished at 15:45 UTC, no action needed
2026-11-18: ml_features load retried 5 times, upstream API slow, finished at 03:00 UTC, no action needed
2026-11-18: clickstream_hourly ran 53 min longer than usual; row count normal (169k rows), will watch tomorrow
2026-11-18: finance_raw failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-11-19: clickstream_hourly sensor waited 19 min for the upstream file, it landed at 08:30 UTC, run succeeded
2026-11-19: ml_features schema check warned about a new nullable column; downstream models unaffected
2026-11-19: new inventory_sync image deployed, first run took 37 min, same as before, no errors in the logs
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