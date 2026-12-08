# LLM Observability Kit

**Languages:** [English](README.md) · [Українська](README.uk.md)

Practical reference by Boryslav Deputat, Cloud / SRE / Platform / AI.

A small, vendor neutral observability pack for LLM services: a Prometheus
metric catalog, a ready to import Grafana dashboard, alert rules for the
failures that actually hurt (errors, latency, cost spikes, guardrail
surges), sample exposition data, and a validator that keeps dashboards,
alerts and the catalog in sync.

## What is inside

| File | What it is |
| --- | --- |
| `docs/metrics.md` | The metric catalog: names, types, labels and meaning. The single source of truth. |
| `dashboards/llm-service-grafana.json` | Grafana dashboard with 6 panels: request rate, error rate, latency p50 and p95, token usage, estimated cost per hour, guardrail blocks. |
| `alerts/prometheus-rules.yaml` | Four alert rules: high error rate, latency SLO burn, cost spike, guardrail block spike. |
| `examples/sample_metrics.txt` | Example Prometheus exposition lines matching the catalog, for two models. |
| `src/validate.py` | Validator: dashboard JSON parses, rules YAML parses, and every metric used in dashboards, alerts and samples exists in the catalog. |

## Metric catalog (summary)

| Metric | Type | Labels | Meaning |
| --- | --- | --- | --- |
| `llm_requests_total` | counter | model, status | Total requests. Status: success, error, blocked. |
| `llm_request_duration_seconds` | histogram | model, le | End to end latency, request accepted to last token. |
| `llm_tokens_total` | counter | model, direction | Tokens processed, direction input or output. |
| `llm_estimated_cost_usd_total` | counter | model | Estimated spend in USD from token counts and prices. |
| `llm_errors_total` | counter | model, error_type | Failures by type: timeout, provider_5xx, rate_limited, invalid_request, other. |
| `llm_guardrail_blocks_total` | counter | model, rule | Guardrail blocks by rule: blocklist, pii, length, injection. |

Full definitions and instrumentation notes are in
[docs/metrics.md](docs/metrics.md).

## Quick start

```bash
python3 src/validate.py
```

Import `dashboards/llm-service-grafana.json` into Grafana with a
Prometheus data source named `prometheus`, and load
`alerts/prometheus-rules.yaml` into Prometheus or Alertmanager the way
you load any other rule file.

## Validation output

Real output from this repo:

```text
Catalog metrics found: 6
Dashboard JSON: OK (6 panels, title: LLM Service Overview)
Alert rules YAML: OK (PyYAML parse, 4 rules: LLMHighErrorRate, LLMLatencySLOBurn, LLMCostSpike, LLMGuardrailBlockSpike)
Sample metrics: 8 series names checked against the catalog

All checks passed: dashboard parses, rules parse, every metric used exists in the catalog.
```

The validator uses PyYAML when it is installed and falls back to a minimal
structural check with a clear note when it is not. Histogram panels query
the `_bucket` series; the validator maps those back to the base histogram
metric in the catalog.

## Design notes

- Cost is a trend signal, not a billing record. Prices change, so the kit
  alerts on hourly cost crossing a budget threshold instead of pretending
  to be an invoice.
- Blocked requests are counted separately from errors, so a guardrail
  surge (possible attack or a bad client release) does not hide inside the
  error rate.
- Latency buckets run from 0.25 to 32 seconds, wide enough for both chat
  and batch workloads.

## Skills demonstrated

Prometheus and Grafana, PromQL, SLO based alerting, LLMOps observability,
cost monitoring for AI workloads, Python validation tooling.

## Disclaimer

Educational and practical reference material. Sample data is fictional and
cost figures are estimates. Review thresholds against your own SLOs and
budgets before production use.

## Contacts

- Portfolio: https://boryslavdeputat.com/
- ClawDBot: https://clawdbot.llc/
- Email: info@boryslavdeputat.com

## License

MIT. See [LICENSE](LICENSE).
