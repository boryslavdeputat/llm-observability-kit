# LLM service metric catalog

All metrics use the `llm_` prefix. Labels in brackets are the allowed label set
for each metric. Dashboards in `dashboards/` and alerts in `alerts/` may only
use metrics listed here; `src/validate.py` enforces that.

| Metric | Type | Labels | Meaning |
| --- | --- | --- | --- |
| `llm_requests_total` | counter | model, status | Total LLM requests handled. Status is one of success, error, blocked. |
| `llm_request_duration_seconds` | histogram | model, le | End to end request latency in seconds, from request accepted to last token returned. |
| `llm_tokens_total` | counter | model, direction | Tokens processed. Direction is input or output. |
| `llm_estimated_cost_usd_total` | counter | model | Estimated spend in USD, computed from token counts and the per model price table. |
| `llm_errors_total` | counter | model, error_type | Failed requests by error type: timeout, provider_5xx, rate_limited, invalid_request, other. |
| `llm_guardrail_blocks_total` | counter | model, rule | Requests or responses blocked by a guardrail rule: blocklist, pii, length, injection. |

## Notes

- Cost is an estimate. Prices change, so treat the cost metric as a trend and
  budget signal, not as a billing record.
- The latency histogram should ship with buckets at 0.25, 0.5, 1, 2, 4, 8, 16
  and 32 seconds so p50 and p95 stay meaningful for both chat and batch jobs.
- Blocked requests increment both `llm_requests_total{status="blocked"}` and
  `llm_guardrail_blocks_total`, so error rate and block rate can be separated.
