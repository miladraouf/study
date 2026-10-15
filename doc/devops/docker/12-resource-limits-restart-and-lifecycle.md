<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# محدودیت منابع، Restart Policy و Lifecycle

**پیش‌نیاز:** [فصل ۱۱](11-environment-config-secrets-and-health.md)

**خروجی:** Container پایدار با CPU/Memory Limit و Restart مناسب.

---

**قبلی:** [Environment و Health](11-environment-config-secrets-and-health.md) | **بعدی:** [عیب‌یابی](13-debugging-troubleshooting-and-logs.md)

## ۱. Resource Limit

```bash
docker run -d --name api \
  --memory=512m \
  --memory-swap=512m \
  --cpus=1.5 \
  myapp:1.0
```

Compose:

```yaml
deploy:
  resources:
    limits:
      cpus: "1.0"
      memory: 512M
    reservations:
      memory: 256M
```

> `deploy` در Compose standalone بعضی کلیدها را نادیده می‌گیرد — در Swarm کامل‌تر است.

## ۲. OOM Kill

اگر Memory از Limit بگذرد، Kernel Container را Kill می‌کند (`OOMKilled`). `docker inspect` و `dmesg` را ببینید.

## ۳. Restart Policy

```bash
docker run -d --restart unless-stopped myapp
```

| Policy | رفتار |
|--------|--------|
| no | پیش‌فرض |
| on-failure | فقط Exit غیرصفر |
| always | همیشه |
| unless-stopped | تا وقتی manually stop نشود |

Compose:

```yaml
restart: unless-stopped
```

## ۴. Graceful Shutdown

```bash
docker stop -t 30 mycontainer   # 30s برای SIGTERM
```

PID 1 باید Signal را handle کند (Exec form CMD).

## ۵. Update بدون Downtime (ساده)

```bash
docker compose up -d --no-deps --build web
```

برای Zero-downtime واقعی: Load Balancer + چند Replica + Health (Swarm/K8s).

## ۶. Lifecycle Events

```bash
docker events --filter container=mycontainer
```

## ۷. جمع‌بندی

Limit از Host محافظت می‌کند؛ Restart با Health Check معنا دارد. فصل ۱۳ Debug سیستماتیک.

---

**قبلی:** [Environment و Health](11-environment-config-secrets-and-health.md) | **بعدی:** [عیب‌یابی](13-debugging-troubleshooting-and-logs.md)
