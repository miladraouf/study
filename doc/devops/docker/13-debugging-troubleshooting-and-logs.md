<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Log، Inspect و عیب‌یابی سیستماتیک

**پیش‌نیاز:** فصل‌های [۵](05-first-container-and-daily-cli.md) تا [۱۲](12-resource-limits-restart-and-lifecycle.md)

**خروجی:** RCA (تحلیل علت ریشه‌ای) برای خطاهای Build/Run/Network.

---

**قبلی:** [محدودیت منابع](12-resource-limits-restart-and-lifecycle.md) | **بعدی:** [امنیت](14-security-hardening-and-supply-chain.md)

## ۱. درخت تصمیم سریع

```text
Container start نمی‌شود؟
  ├─ Image pull fail → auth، نام، شبکه
  ├─ Create fail → port، volume، name conflict
  └─ فوراً exit → logs، exit code، CMD

Container running اما کار نمی‌کند؟
  ├─ Port → docker port، curl، bind address
  ├─ Network → DNS، network inspect
  └─ App error → logs، exec

Build fail؟
  ├─ Dockerfile syntax
  ├─ RUN command fail
  └─ context / .dockerignore
```

## ۲. Log

```bash
docker logs CONTAINER
docker logs -f --since 10m --tail 100 CONTAINER
docker compose logs -f web db
```

### Log Driver

```bash
docker inspect --format='{{.HostConfig.LogConfig.Type}}' CONTAINER
```

پیش‌فرض `json-file`. Production: `syslog`, `fluentd`, `awslogs`, …

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

در `/etc/docker/daemon.json`.

## ۳. Inspect

```bash
docker inspect CONTAINER
docker inspect --format='{{json .State}}' CONTAINER | jq
docker inspect --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' CONTAINER
```

## ۴. Exec و Debug Container

```bash
docker exec -it CONTAINER sh
docker run --rm -it --network container:TARGET nicolaka/netshoot
```

`netshoot` برای tcpdump، dig، curl در همان Network Namespace.

## ۵. Build Debug

```bash
docker build --progress=plain --no-cache -t debug .
```

BuildKit:

```bash
docker buildx build --progress=plain .
```

## ۶. مشکلات رایج

| نشانه | بررسی |
|-------|--------|
| Exit 137 | OOM یا SIGKILL |
| Exit 1 | خطای اپ — logs |
| Connection refused | Port، bind 0.0.0.0 |
| Name resolution | Custom network، hostname |
| Permission denied volume | UID/GID |

## ۷. Performance

```bash
docker stats
docker system events
```

## ۸. جمع‌بندی

همیشه: `logs` + `inspect` + `exec`. فصل ۱۴ امنیت Image و Runtime.

---

**قبلی:** [محدودیت منابع](12-resource-limits-restart-and-lifecycle.md) | **بعدی:** [امنیت](14-security-hardening-and-supply-chain.md)
