# Checkout service runbook

1. Check the `checkout-db` connection pool: `active`, `idle`, and `waiting`.
2. If `waiting` is above 30 and p99 latency is above 2 seconds, the pool is saturated.
3. Before restarting `checkout`, capture a thread dump or pool metrics for the incident record.
4. Restarting `checkout` requires operator approval.
5. After a restart, verify `/health` and confirm the 5xx error rate returns below 1%.
