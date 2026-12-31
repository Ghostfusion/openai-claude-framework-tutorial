# Checkout service runbook

1. Check the `checkout-db` connection pool: `active`, `idle`, and `waiting`.
2. If `waiting` is above 30 and p99 latency is above 2 seconds, treat it as pool saturation.
3. Capture pool metrics and a thread dump before any restart.
4. Restarting `checkout` requires explicit operator approval.
5. After a restart, verify `/health` and confirm the 5xx error rate returns below 1%.
