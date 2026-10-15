<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# الگوهای Production و عملیات

**پیش‌نیاز:** فصل‌های [۱۲](12-resource-limits-restart-and-lifecycle.md) تا [۱۶](16-ci-cd-and-automation.md)

**خروجی:** استقرار قابل اتکا، Backup، Monitoring و Incident Response.

---

**قبلی:** [CI/CD](16-ci-cd-and-automation.md) | **بعدی:** [جزئیات داخلی](18-internals-namespaces-cgroups-and-storage.md)

## ۱. Stateless vs Stateful

| Stateless | Stateful |
|-----------|----------|
| Web API، Worker | DB، Queue persistent |
| Scale افقی آسان | Volume + Backup |
| Replace Container | Migration plan |

## ۲. الگوی ۱۲-Factor در Container

- Config در ENV/Secret Store；
- Log به stdout/stderr；
- Process یک‌وظیفه‌ای；
- Disposability (قابل دور انداختن) سریع.

## ۳. Reverse Proxy جلو Container

```text
Internet → TLS (nginx/traefik) → Container:app
```

Traefik/Caddy با Docker Socket یا Label برای Auto-discovery.

```yaml
labels:
  - "traefik.enable=true"
  - "traefik.http.routers.web.rule=Host(`app.example.com`)"
```

## ۴. Backup و Restore

- Volume DB: snapshot + `pg_dump` دوره‌ای；
- Config در Git；
- Image از Registry قابل بازیابی；
- تست Restore ماهانه.

## ۵. Monitoring

- **Metrics:** cAdvisor، Prometheus، Docker stats export；
- **Logs:** Loki، ELK، CloudWatch；
- **Tracing:** OpenTelemetry sidecar (پیشرفته).

Health Check Docker ≠ SLA monitoring.

## ۶. Rolling Update ساده (Compose روی یک Host)

```bash
docker compose pull
docker compose up -d --no-deps web
```

برای Cluster: Swarm/K8s rolling update.

## ۷. Incident Playbook

1. Scope: کدام سرویس/Host؟
2. `docker ps`, `logs`, `inspect`
3. Rollback Image tag قبلی
4. Post-mortem: چرا Scan/Health miss شد؟

## ۸. Capacity Planning

- Memory limit × تعداد Container < Host RAM (با overhead)
- Disk برای Image layer و Log rotation
- CPU: `--cpus` و load test

## ۹. Anti-pattern Production

- Compose بدون limit روی سرور shared；
- DB بدون Volume backup；
- `latest` deploy；
- Secret در compose commit شده.

## ۱۰. جمع‌بندی

Production = Image immutable + Secret + Backup + Monitor + Rollback. فصل ۱۸ Internals.

---

**قبلی:** [CI/CD](16-ci-cd-and-automation.md) | **بعدی:** [جزئیات داخلی](18-internals-namespaces-cgroups-and-storage.md)
