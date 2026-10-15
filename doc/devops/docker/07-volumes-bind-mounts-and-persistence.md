<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Volume، Bind Mount و Persistence (ماندگاری داده)

**Volume** و **Bind Mount** دو راه اتصال Storage (ذخیره‌سازی) به Container هستند.

**پیش‌نیاز:** [فصل ۶](06-dockerfile-building-images.md)

**خروجی پایان فصل:** انتخاب درست Volume/Bind Mount برای Dev و Production.

---

**قبلی:** [Dockerfile](06-dockerfile-building-images.md) | **بعدی:** [Networking](08-networking-port-mapping-and-dns.md)

## ۱. چرا Persistence؟

Writable Layer Container با `docker rm` از بین می‌رود. دیتابیس، Upload و Config باید بیرون Container نگه داشته شوند.

## ۲. انواع Mount

| نوع | مدیریت | کاربرد |
|-----|--------|--------|
| **Volume** | Docker | Production، دادهٔ سرویس |
| **Bind Mount** | User مسیر Host | Dev، Config |
| **tmpfs** | RAM | Secret موقت، Cache |

## ۳. Volume

```bash
docker volume create pgdata
docker run -d --name db \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16-alpine
```

```bash
docker volume ls
docker volume inspect pgdata
```

## ۴. Bind Mount

```bash
docker run -d --name web \
  -v /home/user/project:/app \
  -p 3000:3000 \
  myapp:dev
```

Windows/WSL: مسیر WSL را ترجیح دهید.

## ۵. Named Volume در برابر Anonymous

- **Named:** `pgdata:/path` — قابل Backup و Share.
- **Anonymous:** Hash تصادفی — با `--rm` ممکن است orphan شود.

## ۶. Backup ساده Volume

```bash
docker run --rm \
  -v pgdata:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/pgdata-backup.tar.gz -C /data .
```

## ۷. Permission و UID

PostgreSQL و بسیاری سرویس‌ها UID خاص می‌خواهند. Bind Mount با Owner ناسازگار → Permission denied.

راه‌حل‌ها:

- Volume به‌جای Bind در Production؛
- `chown` در Entrypoint (با احتیاط)؛
- `--user` هماهنگ با Host.

## ۸. Compose (پیش‌نمای)

```yaml
services:
  db:
    image: postgres:16-alpine
    volumes:
      - pgdata:/var/lib/postgresql/data
volumes:
  pgdata:
```

جزئیات در فصل ۹.

## ۹. خطاهای رایج

- داده در Writable Layer فرض شده؛
- Bind Mount کل پروژه روی `/app` در Production؛
- Backup تست‌نشده؛
- Volume orphan پس از `docker compose down` بدون `-v`.

## ۱۰. جمع‌بندی

Volume برای دادهٔ ماندگار؛ Bind Mount برای Dev. فصل ۸ Networking سرویس‌ها را به هم وصل می‌کند.

---

**قبلی:** [Dockerfile](06-dockerfile-building-images.md) | **بعدی:** [Networking](08-networking-port-mapping-and-dns.md)
