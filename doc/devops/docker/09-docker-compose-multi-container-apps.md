<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Docker Compose و برنامه‌های چندکانتینری

**Docker Compose** چند سرویس را با یک فایل YAML (یا `compose.yaml`) تعریف و اجرا می‌کند.

**پیش‌نیاز:** فصل‌های [۵](05-first-container-and-daily-cli.md)، [۷](07-volumes-bind-mounts-and-persistence.md)، [۸](08-networking-port-mapping-and-dns.md)

**خروجی پایان فصل:** stack وب + DB + Cache با Compose.

---

**قبلی:** [Networking](08-networking-port-mapping-and-dns.md) | **بعدی:** [مدیریت Image](10-image-management-registries-and-tags.md)

## ۱. فایل compose.yaml

```yaml
services:
  web:
    build: .
    ports:
      - "3000:3000"
    environment:
      DATABASE_URL: postgres://app:secret@db:5432/appdb
    depends_on:
      db:
        condition: service_healthy
    networks:
      - backend

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: appdb
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app -d appdb"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - backend

  redis:
    image: redis:7-alpine
    networks:
      - backend

volumes:
  pgdata:

networks:
  backend:
```

## ۲. فرمان‌های Compose

```bash
docker compose up -d
docker compose ps
docker compose logs -f web
docker compose exec web sh
docker compose down
docker compose down -v    # حذف Volume — خطرناک در Production
docker compose build --no-cache
docker compose up -d --scale web=3   # Swarm mode محدود
```

## ۳. build vs image

```yaml
services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
      args:
        VERSION: "1.0"
    image: myorg/api:1.0
```

## ۴. env_file و .env

```yaml
services:
  web:
    env_file:
      - .env
```

فایل `.env` کنار compose برای متغیرها؛ **Secret واقعی را commit نکنید.**

## ۵. depends_on و Health

`depends_on` فقط ترتیب Start را تضمین نمی‌کند — با `condition: service_healthy` بهتر است.

## ۶. Profiles (پروفایل)

```yaml
services:
  debug:
    profiles: ["debug"]
    image: nicolaka/netshoot
```

```bash
docker compose --profile debug up -d
```

## ۷. Override برای Dev

`compose.yaml` + `compose.override.yaml` (خودکار merge) یا:

```bash
docker compose -f compose.yaml -f compose.prod.yaml up -d
```

## ۸. Compose در CI

```bash
docker compose -f compose.yaml -f compose.ci.yaml run --rm test
```

## ۹. محدودیت‌ها

- Compose V2 موتور Swarm قدیمی را جایگزین نکرد؛ Orchestration Cluster = Swarm/K8s.
- Secret management سازمانی محدود (Docker Secret در Swarm).

## ۱۰. جمع‌بندی

Compose استاندارد Dev و استقرار کوچک است. فصل ۱۰ Registry و Tag را formal می‌کند.

---

**قبلی:** [Networking](08-networking-port-mapping-and-dns.md) | **بعدی:** [مدیریت Image](10-image-management-registries-and-tags.md)
