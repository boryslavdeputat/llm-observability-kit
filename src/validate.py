#!/usr/bin/env python3
"""Validate the observability kit.

Checks:
1. The Grafana dashboard JSON parses.
2. The Prometheus alert rules YAML parses (full parse with PyYAML when it is
   available, minimal structural check otherwise).
3. Every llm_ metric used in the dashboard PromQL and in the alert rule
   expressions exists in the catalog docs/metrics.md. Histogram panels use
   the _bucket series, which maps back to the base histogram metric.
4. Every metric in examples/sample_metrics.txt exists in the catalog.

Usage:
    python3 src/validate.py
Exits 0 when all checks pass, 1 otherwise.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "docs" / "metrics.md"
DASHBOARD = ROOT / "dashboards" / "llm-service-grafana.json"
RULES = ROOT / "alerts" / "prometheus-rules.yaml"
SAMPLE = ROOT / "examples" / "sample_metrics.txt"

METRIC_RE = re.compile(r"\b(llm_[a-z_]+)\b")


def catalog_metrics():
    text = CATALOG.read_text(encoding="utf-8")
    return set(re.findall(r"`(llm_[a-z_]+)`", text))


def base_metric(name):
    for suffix in ("_bucket", "_sum", "_count"):
        if name.endswith(suffix):
            return name[: -len(suffix)]
    return name


def check_metric(name, catalog, errors, source):
    if base_metric(name) not in catalog:
        errors.append(f"{source}: metric {name} is not in the catalog")


def main():
    errors = []
    catalog = catalog_metrics()
    print(f"Catalog metrics found: {len(catalog)}")

    # 1. Dashboard JSON
    try:
        dashboard = json.loads(DASHBOARD.read_text(encoding="utf-8"))
        panels = dashboard.get("panels", [])
        print(f"Dashboard JSON: OK ({len(panels)} panels, title: {dashboard.get('title')})")
    except Exception as exc:
        print(f"Dashboard JSON: FAILED ({exc})")
        return 1

    used = set()
    for panel in panels:
        for target in panel.get("targets", []):
            used.update(METRIC_RE.findall(target.get("expr", "")))
    for expr in re.findall(r'"query":\s*"([^"]+)"', json.dumps(dashboard)):
        used.update(METRIC_RE.findall(expr))
    for name in sorted(used):
        check_metric(name, catalog, errors, "dashboard")

    # 2. Alert rules YAML
    rules_text = RULES.read_text(encoding="utf-8")
    rule_names = []
    try:
        import yaml  # type: ignore

        parsed = yaml.safe_load(rules_text)
        groups = parsed.get("groups", [])
        for group in groups:
            for rule in group.get("rules", []):
                rule_names.append(rule.get("alert", "?"))
                for name in METRIC_RE.findall(rule.get("expr", "")):
                    check_metric(name, catalog, errors, f"alert {rule.get('alert')}")
        print(f"Alert rules YAML: OK (PyYAML parse, {len(rule_names)} rules: {', '.join(rule_names)})")
    except ImportError:
        # Minimal structural fallback: top level groups key, rule count by
        # alert lines, and metric extraction from the raw text.
        if "groups:" not in rules_text:
            errors.append("alert rules: missing top level groups key")
        rule_names = re.findall(r"-\s+alert:\s*(\S+)", rules_text)
        for name in METRIC_RE.findall(rules_text):
            check_metric(name, catalog, errors, "alert rules")
        print(f"Alert rules YAML: OK (structural check only, PyYAML not installed, {len(rule_names)} rules)")
    except Exception as exc:
        print(f"Alert rules YAML: FAILED ({exc})")
        return 1

    # 3. Sample metrics exposition
    sample_names = set()
    for line in SAMPLE.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            sample_names.add(line.split("{")[0].split(" ")[0])
    for name in sorted(sample_names):
        check_metric(name, catalog, errors, "sample_metrics")
    print(f"Sample metrics: {len(sample_names)} series names checked against the catalog")

    if errors:
        print("\nFAILED checks:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("\nAll checks passed: dashboard parses, rules parse, every metric used exists in the catalog.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
