<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Environment Variable، Config و Health Check

**پیش‌نیاز:** [فصل ۱۰](10-image-management-registries-and-tags.md)

**خروجی:** Config Runtime امن، Health Check و Readiness.

---

**قبلی:** [مدیریت Image](10-image-management-registries-and-tags.md) | **بعدی:** [محدودیت منابع](12-resource-limits-restart-and-lifecycle.md)

## ۱. Environment در Run و Compose

```bash
docker run -e NODE_ENV=production -e PORT=3000 myapp
docker run --env-file .env myapp
```

```yaml
environment:
  NODE_ENV: production
env_file:
  - .env.production
```

## ۲. Config vs Secret

| نوع | مثال | روش |
|-----|------|-----|
| Config | `LOG_LEVEL` | ENV، ConfigMap (K8s) |
| Secret | `DB_PASSWORD` | Secret Store، فایل mount، Swarm Secret |

**هرگز Secret در Dockerfile ARG/ENV commit نشود.**

```dockerfile
# بد
ENV API_KEY=sk-live-xxxxx

# بهتر — در Runtime inject
# docker run -e API_KEY ...
```

## ۳. Health Check

### Dockerfile

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD wget -qO- http://localhost:3000/health || exit 1
```

### Compose

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:3000/health"]
  interval: 30s
  timeout: 5s
  retries: 3
  start_period: 40s
```

## ۴. Liveness vs Readiness

- **Liveness:** Process زنده است؟ — restart اگر fail.
- **Readiness:** آمادهٔ ترافیک؟ — از Load Balancer خارج شود.

Docker فقط Health Check واحد دارد؛ در K8s جدا می‌شوند.

## ۵. Config File با Bind Mount

```yaml
volumes:
  - ./config/app.yaml:/etc/myapp/config.yaml:ro
```

`:ro` = read-only.

## ۶. 12-Factor App

Config در Environment؛ Build و Release جدا؛ Stateless Process.

## ۷. جمع‌بندی

ENV برای Config؛ Secret از مسیر امن؛ Health Check برای Restart Policy (فصل ۱۲).

---

**قبلی:** [مدیریت Image](10-image-management-registries-and-tags.md) | **بعدی:** [محدودیت منابع](12-resource-limits-restart-and-lifecycle.md)
