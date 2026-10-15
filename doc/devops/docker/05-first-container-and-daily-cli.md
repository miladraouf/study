<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# اولین Container و Workflow روزانهٔ CLI

این فصل فرمان‌های پرکاربرد **Docker CLI** را با مثال عملی آموزش می‌دهد.

**پیش‌نیاز:** [فصل ۴](04-core-concepts-images-containers-layers.md)

**خروجی پایان فصل:** اجرا، توقف، Log، Exec و پاک‌سازی Container.

---

**قبلی:** [مفاهیم هسته](04-core-concepts-images-containers-layers.md) | **بعدی:** [Dockerfile](06-dockerfile-building-images.md)

## ۱. اجرای اولین Container

```bash
docker run hello-world
```

```bash
# nginx در پس‌زمینه با Port Mapping
docker run -d --name my-nginx -p 8080:80 nginx:1.25-alpine
curl http://localhost:8080
```

| Flag | معنی |
|------|------|
| `-d` | Detached (پس‌زمینه) |
| `--name` | نام Container |
| `-p HOST:CONTAINER` | Port Mapping |

## ۲. مشاهده و نظارت

```bash
docker ps              # در حال اجرا
docker ps -a           # همه
docker logs my-nginx
docker logs -f --tail 50 my-nginx   # follow
docker stats my-nginx
```

## ۳. تعامل با Container

```bash
# Shell تعاملی
docker exec -it my-nginx sh

# فرمان یک‌بار
docker exec my-nginx nginx -t
```

`-it` = Interactive + TTY.

## ۴. توقف و حذف

```bash
docker stop my-nginx      # SIGTERM سپس SIGKILL
docker start my-nginx
docker restart my-nginx
docker rm my-nginx
docker rm -f my-nginx     # force اگر running
```

## ۵. Pull و Run

```bash
docker pull redis:7-alpine
docker run -d --name cache redis:7-alpine
docker exec cache redis-cli ping
```

## ۶. Workflow روزانهٔ Developer

```text
1. pull/build Image
2. run با Port و Env مناسب
3. logs / exec برای debug
4. stop + rm (یا Compose down)
5. prune دوره‌ای
```

```bash
docker system df
docker container prune
docker image prune
```

## ۷. Run موقت (--rm)

```bash
docker run --rm -it alpine sh
```

Container با خروج Shell حذف می‌شود — برای آزمایش سریع.

## ۸. خطاهای رایج

| خطا | اقدام |
|-----|-------|
| port is already allocated | Port دیگر یا Container قبلی |
| name already in use | `--name` دیگر یا `docker rm` |
| pull access denied | Login یا نام Image |
| container exits (0/non-0) | `docker logs` |

## ۹. تمرین

1. nginx روی Port 9090 اجرا کنید.
2. با `exec` فایل `/etc/nginx/nginx.conf` را ببینید.
3. Container را stop، start و سپس rm کنید.

## ۱۰. جمع‌بندی

`run`, `ps`, `logs`, `exec`, `stop/rm` هستهٔ روزمره است. فصل ۶ ساخت Image اختصاصی با Dockerfile را پوشش می‌دهد.

---

**قبلی:** [مفاهیم هسته](04-core-concepts-images-containers-layers.md) | **بعدی:** [Dockerfile](06-dockerfile-building-images.md)
