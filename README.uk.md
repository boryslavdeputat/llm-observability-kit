# LLM Observability Kit

**Мови:** [English](README.md) · [Українська](README.uk.md)

Практичний матеріал від Борислава Депутата, Cloud / SRE / Platform / AI.

Невеликий нейтральний до вендорів набір спостережуваності для LLM
сервісів: каталог метрик Prometheus, готовий до імпорту дашборд Grafana,
правила алертів для збоїв, які справді болять (помилки, затримки, сплески
вартості, сплески блокувань guardrails), приклади даних у форматі
експозиції та валідатор, який тримає дашборди, алерти і каталог у згоді.

## Що всередині

| Файл | Що це |
| --- | --- |
| `docs/metrics.md` | Каталог метрик: назви, типи, лейбли і значення. Єдине джерело правди. |
| `dashboards/llm-service-grafana.json` | Дашборд Grafana з 6 панелей: частота запитів, частка помилок, затримки p50 і p95, використання токенів, оціночна вартість за годину, блокування guardrails. |
| `alerts/prometheus-rules.yaml` | Чотири правила алертів: висока частка помилок, спалювання SLO по затримці, сплеск вартості, сплеск блокувань guardrails. |
| `examples/sample_metrics.txt` | Приклади рядків експозиції Prometheus, що відповідають каталогу, для двох моделей. |
| `src/validate.py` | Валідатор: JSON дашборда парситься, YAML правил парситься, і кожна метрика, використана в дашбордах, алертах і прикладах, існує в каталозі. |

## Каталог метрик (стисло)

| Метрика | Тип | Лейбли | Значення |
| --- | --- | --- | --- |
| `llm_requests_total` | counter | model, status | Усі запити. Статус: success, error, blocked. |
| `llm_request_duration_seconds` | histogram | model, le | Затримка від прийняття запиту до останнього токена. |
| `llm_tokens_total` | counter | model, direction | Оброблені токени, напрям input або output. |
| `llm_estimated_cost_usd_total` | counter | model | Оціночні витрати в USD з кількості токенів і цін. |
| `llm_errors_total` | counter | model, error_type | Збої за типом: timeout, provider_5xx, rate_limited, invalid_request, other. |
| `llm_guardrail_blocks_total` | counter | model, rule | Блокування guardrails за правилом: blocklist, pii, length, injection. |

Повні визначення і нотатки щодо інструментації лежать у
[docs/metrics.md](docs/metrics.md), англійською.

## Швидкий старт

```bash
python3 src/validate.py
```

Імпортуйте `dashboards/llm-service-grafana.json` у Grafana з джерелом
даних Prometheus на ім'я `prometheus`, а `alerts/prometheus-rules.yaml`
завантажте у Prometheus або Alertmanager так, як будь-який інший файл
правил.

## Вивід валідації

Реальний вивід із цього репозиторію:

```text
Catalog metrics found: 6
Dashboard JSON: OK (6 panels, title: LLM Service Overview)
Alert rules YAML: OK (PyYAML parse, 4 rules: LLMHighErrorRate, LLMLatencySLOBurn, LLMCostSpike, LLMGuardrailBlockSpike)
Sample metrics: 8 series names checked against the catalog

All checks passed: dashboard parses, rules parse, every metric used exists in the catalog.
```

Валідатор використовує PyYAML, коли він встановлений, і падає назад на
мінімальну структурну перевірку з чіткою приміткою, коли його немає.
Панелі гістограм запитують серії `_bucket`; валідатор зводить їх до
базової гістограмної метрики в каталозі.

## Нотатки про дизайн

- Вартість тут є сигналом тренду, а не платіжним документом. Ціни
  змінюються, тому набір алертить про перетин бюджетного порогу за
  годину, а не вдає з себе рахунок.
- Заблоковані запити рахуються окремо від помилок, щоб сплеск guardrails
  (можлива атака або невдалий реліз клієнта) не ховався всередині частки
  помилок.
- Бакети затримки йдуть від 0.25 до 32 секунд, достатньо широко і для
  чату, і для пакетних навантажень.

## Продемонстровані навички

Prometheus і Grafana, PromQL, алертинг на основі SLO, спостережуваність
LLMOps, моніторинг вартості AI навантажень, інструменти валідації на
Python.

## Відмова від відповідальності

Освітній і практичний матеріал. Приклади даних вигадані, цифри вартості
є оцінками. Перевіряйте пороги під ваші SLO і бюджети перед
використанням у production.

## Контакти

- Portfolio: https://boryslavdeputat.com/
- ClawDBot: https://clawdbot.llc/
- Email: info@boryslavdeputat.com

## Ліцензія

MIT. Дивіться [LICENSE](LICENSE).
