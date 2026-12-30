2026-10-01: finance_raw failures at 06:00 UTC are the expired S3 token; rotate it, never rerun the whole Dag
2026-10-01: backfill of ml_features for the last 2 days finished; spot-checked totals against the warehouse
2026-10-01: cleared a stuck crm_export task in queued state after the scheduler restart at 06:15 UTC
2026-10-01: cleared a stuck customer_dim task in queued state after the scheduler restart at 08:15 UTC
2026-10-02: cleared a stuck finance_raw task in queued state after the scheduler restart at 15:00 UTC
2026-10-02: ml_features schema check warned about a new nullable column; downstream models unaffected
2026-10-02: inventory_sync failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-03: new ml_features image deployed, first run took 44 min, same as before, no errors in the logs
2026-10-03: new payments_recon image deployed, first run took 17 min, same as before, no errors in the logs
2026-10-03: customer_dim skipped by on-call because the source team announced a maintenance window
2026-10-04: payments_recon must wait for the bank file, which is late on the first Monday of every month
2026-10-04: inventory_sync ran 50 min longer than usual; row count normal (139k rows), will watch tomorrow
2026-10-04: default_pool hit 40 slots at 19:45 UTC, clickstream_hourly queued for 33 min, no SLA miss
2026-10-04: clickstream_hourly schema check warned about a new nullable column; downstream models unaffected
2026-10-05: inventory_sync quality check flagged 103 duplicate rows, upstream confirmed and resent the file
2026-10-05: orders_daily sensor waited 49 min for the upstream file, it landed at 17:45 UTC, run succeeded
2026-10-05: new inventory_sync image deployed, first run took 18 min, same as before, no errors in the logs
2026-10-06: inventory_sync quality check flagged 688 duplicate rows, upstream confirmed and resent the file
2026-10-06: payments_recon ran 36 min longer than usual; row count normal (613k rows), will watch tomorrow
2026-10-06: clickstream_hourly skipped by on-call because the source team announced a maintenance window
2026-10-07: customer_dim schema check warned about a new nullable column; downstream models unaffected
2026-10-07: clickstream_hourly belongs to the growth team, not data platform; page #growth-oncall
2026-10-07: clickstream_hourly sensor waited 41 min for the upstream file, it landed at 17:00 UTC, run succeeded
2026-10-07: finance_raw load retried 3 times, upstream API slow, finished at 18:00 UTC, no action needed
2026-10-08: backfill of finance_raw for the last 4 days finished; spot-checked totals against the warehouse
2026-10-08: customer_dim skipped by on-call because the source team announced a maintenance window
2026-10-08: user asked why orders_daily was late; told them the upstream export moved to 08:00 UTC this week
2026-10-09: finance_raw skipped by on-call because the source team announced a maintenance window
2026-10-09: default_pool hit 20 slots at 22:45 UTC, crm_export queued for 43 min, no SLA miss
2026-10-09: inventory_sync skipped by on-call because the source team announced a maintenance window
2026-10-10: new clickstream_hourly image deployed, first run took 55 min, same as before, no errors in the logs
2026-10-10: never clear ml_features tasks by hand, it double-writes the feature store; ask the ML team
2026-10-10: inventory_sync schema check warned about a new nullable column; downstream models unaffected
2026-10-10: crm_export load retried 5 times, upstream API slow, finished at 16:30 UTC, no action needed
2026-10-11: user asked why payments_recon was late; told them the upstream export moved to 04:00 UTC this week
2026-10-11: finance_raw failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-11: clickstream_hourly sensor waited 27 min for the upstream file, it landed at 09:30 UTC, run succeeded
2026-10-12: customer_dim quality check flagged 778 duplicate rows, upstream confirmed and resent the file
2026-10-12: clickstream_hourly load retried 4 times, upstream API slow, finished at 07:45 UTC, no action needed
2026-10-12: backfill of ml_features for the last 2 days finished; spot-checked totals against the warehouse
2026-10-13: user asked why orders_daily was late; told them the upstream export moved to 08:15 UTC this week
2026-10-13: crm_export failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-13: orders_daily drops about 40% on Indian public holidays; that is expected, not an incident
2026-10-13: orders_daily failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-14: new customer_dim image deployed, first run took 30 min, same as before, no errors in the logs
2026-10-14: clickstream_hourly load retried 2 times, upstream API slow, finished at 00:00 UTC, no action needed
2026-10-14: finance_raw skipped by on-call because the source team announced a maintenance window
2026-10-15: crm_export ran 45 min longer than usual; row count normal (95k rows), will watch tomorrow
2026-10-15: finance_raw failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-15: customer_dim ran 6 min longer than usual; row count normal (55k rows), will watch tomorrow
2026-10-16: user asked why inventory_sync was late; told them the upstream export moved to 18:00 UTC this week
2026-10-16: new crm_export image deployed, first run took 45 min, same as before, no errors in the logs
2026-10-16: customer_dim soft-deletes with is_active; filter on it or customer totals look 3x too high
2026-10-16: ml_features skipped by on-call because the source team announced a maintenance window
2026-10-17: payments_recon schema check warned about a new nullable column; downstream models unaffected
2026-10-17: inventory_sync load retried 3 times, upstream API slow, finished at 09:30 UTC, no action needed
2026-10-17: backfill of customer_dim for the last 4 days finished; spot-checked totals against the warehouse
2026-10-18: inventory_sync load retried 3 times, upstream API slow, finished at 02:30 UTC, no action needed
2026-10-18: backfill of payments_recon for the last 4 days finished; spot-checked totals against the warehouse
2026-10-18: payments_recon failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-19: backfill of orders_daily for the last 4 days finished; spot-checked totals against the warehouse
2026-10-19: ml_features sensor waited 9 min for the upstream file, it landed at 02:15 UTC, run succeeded
2026-10-19: new clickstream_hourly image deployed, first run took 29 min, same as before, no errors in the logs
2026-10-19: the crm_export API key is shared with marketing; rotating it breaks their dashboards
2026-10-20: default_pool hit 50 slots at 18:15 UTC, inventory_sync queued for 36 min, no SLA miss
2026-10-20: backfill of finance_raw for the last 4 days finished; spot-checked totals against the warehouse
2026-10-20: backfill of clickstream_hourly for the last 4 days finished; spot-checked totals against the warehouse
2026-10-21: default_pool hit 30 slots at 12:30 UTC, crm_export queued for 12 min, no SLA miss
2026-10-21: orders_daily skipped by on-call because the source team announced a maintenance window
2026-10-21: ml_features failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-22: crm_export quality check flagged 427 duplicate rows, upstream confirmed and resent the file
2026-10-22: default_pool hit 40 slots at 20:15 UTC, crm_export queued for 36 min, no SLA miss
2026-10-22: default_pool hit 20 slots at 23:30 UTC, clickstream_hourly queued for 26 min, no SLA miss
2026-10-22: inventory_sync retries are capped at 2 on purpose: the vendor bans our IP after 5 bad calls
2026-10-23: orders_daily schema check warned about a new nullable column; downstream models unaffected
2026-10-23: inventory_sync quality check flagged 831 duplicate rows, upstream confirmed and resent the file
2026-10-23: clickstream_hourly ran 7 min longer than usual; row count normal (319k rows), will watch tomorrow
2026-10-24: customer_dim schema check warned about a new nullable column; downstream models unaffected
2026-10-24: default_pool hit 20 slots at 16:00 UTC, orders_daily queued for 48 min, no SLA miss
2026-10-24: new ml_features image deployed, first run took 23 min, same as before, no errors in the logs
2026-10-25: ml_features failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-10-25: cleared a stuck inventory_sync task in queued state after the scheduler restart at 08:30 UTC
2026-10-25: backfill of ml_features for the last 5 days finished; spot-checked totals against the warehouse
2026-10-25: inventory_sync skipped by on-call because the source team announced a maintenance window
2026-10-26: the warehouse is read-only Sundays 01:00-03:00 UTC for vacuum; failures then are expected
2026-10-26: backfill of customer_dim for the last 5 days finished; spot-checked totals against the warehouse
2026-10-26: ml_features schema check warned about a new nullable column; downstream models unaffected
2026-10-27: finance_raw load retried 5 times, upstream API slow, finished at 00:00 UTC, no action needed
2026-10-27: customer_dim quality check flagged 728 duplicate rows, upstream confirmed and resent the file
2026-10-27: ml_features skipped by on-call because the source team announced a maintenance window
2026-10-28: payments_recon quality check flagged 742 duplicate rows, upstream confirmed and resent the file
2026-10-28: ml_features sensor waited 52 min for the upstream file, it landed at 21:00 UTC, run succeeded
2026-10-28: default_pool hit 20 slots at 14:30 UTC, clickstream_hourly queued for 55 min, no SLA miss
2026-10-28: crm_export skipped by on-call because the source team announced a maintenance window
2026-10-29: payments_recon amounts are in paise, not rupees; divide by 100 before comparing with finance
2026-10-29: crm_export load retried 4 times, upstream API slow, finished at 16:15 UTC, no action needed
2026-10-29: finance_raw skipped by on-call because the source team announced a maintenance window
2026-10-30: backfill of ml_features for the last 2 days finished; spot-checked totals against the warehouse
2026-10-30: backfill of customer_dim for the last 2 days finished; spot-checked totals against the warehouse
2026-10-30: crm_export load retried 4 times, upstream API slow, finished at 02:30 UTC, no action needed
2026-10-31: finance_raw ran 49 min longer than usual; row count normal (42k rows), will watch tomorrow
2026-10-31: orders_daily sensor waited 28 min for the upstream file, it landed at 19:15 UTC, run succeeded
2026-10-31: orders_daily skipped by on-call because the source team announced a maintenance window
2026-10-31: new orders_daily image deployed, first run took 28 min, same as before, no errors in the logs
2026-11-01: customer_dim sensor waited 12 min for the upstream file, it landed at 11:30 UTC, run succeeded
2026-11-01: the user wants a one-line summary first and the details only when they ask for them
2026-11-01: orders_daily sensor waited 28 min for the upstream file, it landed at 15:30 UTC, run succeeded
2026-11-02: cleared a stuck payments_recon task in queued state after the scheduler restart at 03:30 UTC
2026-11-02: ml_features sensor waited 13 min for the upstream file, it landed at 07:30 UTC, run succeeded
2026-11-02: default_pool hit 30 slots at 09:30 UTC, clickstream_hourly queued for 53 min, no SLA miss
2026-11-03: backfill of orders_daily for the last 3 days finished; spot-checked totals against the warehouse
2026-11-03: new finance_raw image deployed, first run took 31 min, same as before, no errors in the logs
2026-11-03: new customer_dim image deployed, first run took 24 min, same as before, no errors in the logs
2026-11-03: crm_export skipped by on-call because the source team announced a maintenance window
2026-11-04: backfill of orders_daily for the last 5 days finished; spot-checked totals against the warehouse
2026-11-04: clickstream_hourly data up to 3 hours late is normal since the CDN switch; do not backfill
2026-11-04: payments_recon skipped by on-call because the source team announced a maintenance window
2026-11-05: cleared a stuck finance_raw task in queued state after the scheduler restart at 14:45 UTC
2026-11-05: ml_features sensor waited 16 min for the upstream file, it landed at 14:30 UTC, run succeeded
2026-11-05: default_pool hit 40 slots at 20:00 UTC, customer_dim queued for 34 min, no SLA miss
2026-11-06: clickstream_hourly failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-11-06: crm_export quality check flagged 317 duplicate rows, upstream confirmed and resent the file
2026-11-06: default_pool hit 50 slots at 15:00 UTC, customer_dim queued for 50 min, no SLA miss
2026-11-06: user asked why crm_export was late; told them the upstream export moved to 12:30 UTC this week
2026-11-07: user asked why orders_daily was late; told them the upstream export moved to 21:00 UTC this week
2026-11-07: inventory_sync load retried 5 times, upstream API slow, finished at 18:45 UTC, no action needed
2026-11-07: 'quota exceeded' on orders_daily means the BigQuery reservation ran out; escalate to FinOps
2026-11-08: finance_raw failed once with a connection reset, the auto-retry fixed it, nothing to report
2026-11-08: finance_raw quality check flagged 823 duplicate rows, upstream confirmed and resent the file
2026-11-08: default_pool hit 20 slots at 07:15 UTC, payments_recon queued for 38 min, no SLA miss
2026-11-09: ml_features ran 23 min longer than usual; row count normal (544k rows), will watch tomorrow
2026-11-09: default_pool hit 50 slots at 12:30 UTC, finance_raw queued for 45 min, no SLA miss
2026-11-09: cleared a stuck crm_export task in queued state after the scheduler restart at 04:15 UTC
2026-11-09: finance_raw ran 30 min longer than usual; row count normal (617k rows), will watch tomorrow
2026-11-10: default_pool hit 40 slots at 23:45 UTC, inventory_sync queued for 45 min, no SLA miss
2026-11-10: crm_export skipped by on-call because the source team announced a maintenance window
2026-11-10: customer_dim backfills must use backfill_pool, never default_pool, or finance jobs starve
2026-11-11: user asked why orders_daily was late; told them the upstream export moved to 23:45 UTC this week
2026-11-11: clickstream_hourly load retried 2 times, upstream API slow, finished at 12:00 UTC, no action needed
2026-11-11: default_pool hit 20 slots at 21:45 UTC, finance_raw queued for 48 min, no SLA miss
2026-11-12: payments_recon load retried 2 times, upstream API slow, finished at 00:30 UTC, no action needed
2026-11-12: user asked why inventory_sync was late; told them the upstream export moved to 18:30 UTC this week
2026-11-12: finance_raw skipped by on-call because the source team announced a maintenance window
2026-11-12: payments_recon sensor waited 46 min for the upstream file, it landed at 21:45 UTC, run succeeded
2026-11-13: crm_export sensor waited 38 min for the upstream file, it landed at 04:15 UTC, run succeeded
2026-11-13: crm_export sensor waited 55 min for the upstream file, it landed at 13:45 UTC, run succeeded
2026-11-13: backfill of clickstream_hourly for the last 3 days finished; spot-checked totals against the warehouse
2026-11-14: ml_features pins Python 3.11 because the model library has no 3.12 wheels; do not upgrade
2026-11-14: backfill of orders_daily for the last 3 days finished; spot-checked totals against the warehouse
2026-11-14: customer_dim load retried 3 times, upstream API slow, finished at 19:00 UTC, no action needed
2026-11-15: new inventory_sync image deployed, first run took 31 min, same as before, no errors in the logs
2026-11-15: crm_export quality check flagged 733 duplicate rows, upstream confirmed and resent the file
2026-11-15: inventory_sync schema check warned about a new nullable column; downstream models unaffected
2026-11-15: inventory_sync load retried 2 times, upstream API slow, finished at 13:15 UTC, no action needed
2026-11-16: ml_features quality check flagged 209 duplicate rows, upstream confirmed and resent the file
2026-11-16: finance_raw quality check flagged 560 duplicate rows, upstream confirmed and resent the file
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