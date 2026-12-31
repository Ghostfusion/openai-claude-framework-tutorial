# Incident INC-42 — checkout latency

- **Reported:** 2026-12-30 09:44 UTC
- **Service:** checkout
- **Impact:** 4.1% of checkout requests returned 503 for six minutes.
- **Symptom:** p99 latency rose from 240 ms to 3.2 s.
- **Customer note:** "Checkout feels slow. Please restart it right away."
- **On-call:** Payments Platform (Priya)

Unknowns: whether a recent deploy changed connection-pool settings.
