<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# آزمایشگاه‌های عملی و پروژه‌های Expert

**پیش‌نیاز:** فصل‌های [۳](03-installation-and-platforms.md) تا [۱۹](19-swarm-orchestration-and-kubernetes-bridge.md)

**خروجی:** تجربهٔ hands-on از مبتدی تا Expert.

---

**قبلی:** [Swarm و K8s](19-swarm-orchestration-and-kubernetes-bridge.md) | **بعدی:** [مرجع](21-reference-glossary-and-checklists.md)

## Lab 1 — اولین Container (سطح مبتدی)

**هدف:** `run`, `logs`, `exec`, `rm`

```bash
docker run -d --name lab1-nginx -p 8080:80 nginx:alpine
curl -I http://localhost:8080
docker exec lab1-nginx cat /etc/nginx/nginx.conf | head
docker stop lab1-nginx && docker rm lab1-nginx
```

**سنجش:** Port mapping و تفاوت stop/rm را توضیح دهید.

---

## Lab 2 — Dockerfile و Build (مبتدی)

**هدف:** ساخت Image اپ Static

```dockerfile
FROM nginx:alpine
COPY index.html /usr/share/nginx/html/index.html
```

```bash
docker build -t lab2-web .
docker run -d -p 8081:80 lab2-web
```

**سنجش:** `docker history lab2-web` — چند layer؟

---

## Lab 3 — Volume و PostgreSQL (میانی)

**هدف:** Persistence داده

```bash
docker volume create lab3-pg
docker run -d --name lab3-db \
  -e POSTGRES_PASSWORD=labpass \
  -v lab3-pg:/var/lib/postgresql/data \
  postgres:16-alpine
docker exec lab3-db psql -U postgres -c "CREATE DATABASE lab;"
docker stop lab3-db && docker rm lab3-db
docker run -d --name lab3-db2 \
  -e POSTGRES_PASSWORD=labpass \
  -v lab3-pg:/var/lib/postgresql/data \
  postgres:16-alpine
docker exec lab3-db2 psql -U postgres -c "\l"
```

**سنجش:** چرا دیتابیس `lab` بعد از recreate باقی ماند؟

---

## Lab 4 — Custom Network (میانی)

```bash
docker network create lab4-net
docker run -d --name lab4-api --network lab4-net hashicorp/http-echo -text="hello"
docker run --rm --network lab4-net alpine wget -qO- http://lab4-api:5678
```

**سنجش:** DNS داخلی چگونه کار کرد؟

---

## Lab 5 — Compose Stack (میانی)

فایل `compose.lab5.yaml`:

```yaml
services:
  web:
    image: nginx:alpine
    ports: ["8085:80"]
  redis:
    image: redis:7-alpine
```

```bash
docker compose -f compose.lab5.yaml up -d
docker compose -f compose.lab5.yaml ps
docker compose -f compose.lab5.yaml down
```

---

## Lab 6 — Multi-stage Go/Python (پیشرفته)

Image زیر ۲۰MB با distroless/alpine — Dockerfile فصل ۱۵ را پیاده کنید و `docker images` مقایسه کنید.

---

## Lab 7 — Security Scan (پیشرفته)

```bash
docker build -t lab7-app .
trivy image lab7-app
```

یک CVE HIGH را investigate و Base Image را به‌روز کنید.

---

## Lab 8 — CI محلی (پیشرفته)

با `act` یا script ساده:

```bash
docker build -t lab8:test .
docker run --rm lab8:test npm test   # یا معادل
```

---

## Lab 9 — Swarm mini-cluster (Expert)

دو VM یا Docker Desktop با `docker swarm init` و Service با ۳ replica — `docker service ps` و kill یک task را observe کنید.

---

## پروژه Expert — پلتفرم کوچک

**شرح:** stack شامل:

- API (Node/Go/Python)
- PostgreSQL + Volume
- Redis
- Reverse proxy (Traefik/nginx)
- Compose برای Dev؛ CI با build+scan+push
- Backup script برای Volume
- Runbook یک صفحه‌ای Incident

**معیار قبولی:**

- [ ] Non-root container
- [ ] Health check روی DB و API
- [ ] Secret خارج از Git
- [ ] Image tag با git sha
- [ ] Restore backup تست شده
- [ ] مستند Architecture diagram

---

## نکات ایمنی

- Password آزمایشی (`labpass`) را در Production استفاده نکنید.
- Port Published را روی اینترنت عمومی باز نگذارید.
- پس از Lab، `docker compose down -v` و `docker system prune` در محیط Dev.

---

**قبلی:** [Swarm و K8s](19-swarm-orchestration-and-kubernetes-bridge.md) | **بعدی:** [مرجع](21-reference-glossary-and-checklists.md)
