<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Dockerfile و ساخت Image

این فصل **Dockerfile** را از دستورات پایه تا Best Practice (بهترین روش) آموزش می‌دهد.

**پیش‌نیاز:** [فصل ۵](05-first-container-and-daily-cli.md)

**خروجی پایان فصل:** Dockerfile برای اپ Node/Python و Build موفق.

---

**قبلی:** [اولین Container](05-first-container-and-daily-cli.md) | **بعدی:** [Volume](07-volumes-bind-mounts-and-persistence.md)

## ۱. ساختار Dockerfile

```dockerfile
# syntax=docker/dockerfile:1
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY . .
EXPOSE 3000
USER node
CMD ["node", "server.js"]
```

## ۲. دستورات اصلی

| دستور | نقش |
|-------|-----|
| `FROM` | Base Image (ایمیج پایه) — اجباری |
| `WORKDIR` | مسیر کاری |
| `COPY` / `ADD` | کپی فایل (ADD برای tar/auto-extract — ترجیح COPY) |
| `RUN` | اجرا در Build (لایه جدید) |
| `ENV` | متغیر محیطی |
| `EXPOSE` | مستندسازی Port (Publish نمی‌کند) |
| `USER` | User اجرا |
| `CMD` | فرمان پیش‌فرض (قابل override) |
| `ENTRYPOINT` | نقطهٔ ورود ثابت |
| `ARG` | متغیر Build-time |

### ENTRYPOINT vs CMD

```dockerfile
ENTRYPOINT ["python", "app.py"]
CMD ["--port", "8080"]
```

`docker run img --port 9000` → `python app.py --port 9000`

## ۳. Build

```bash
docker build -t myapp:1.0 .
docker build -t myapp:1.0 -f docker/Dockerfile .
docker build --no-cache -t myapp:1.0 .
```

BuildKit (پیش‌فرض جدید):

```bash
DOCKER_BUILDKIT=1 docker build -t myapp:1.0 .
```

## ۴. .dockerignore

```
node_modules
.git
.env
*.md
Dockerfile*
```

کاهش Context (زمینهٔ Build) = Build سریع‌تر و امن‌تر.

## ۵. Cache و ترتیب لایه

- لایه‌ها از بالا Cache می‌شوند تا اولین تغییر.
- وابستگی‌ها را **قبل از** کد Source کپی کنید:

```dockerfile
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
```

## ۶. مثال Python (Flask)

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV FLASK_APP=app.py
EXPOSE 5000
CMD ["flask", "run", "--host=0.0.0.0"]
```

`0.0.0.0` برای دسترسی از خارج Container لازم است (نه فقط localhost).

## ۷. Shell Form vs Exec Form

```dockerfile
CMD node server.js          # Shell: /bin/sh -c
CMD ["node", "server.js"]   # Exec: Signal به process مستقیم
```

برای PID 1 و Signal handling، **Exec Form** ترجیح دارد.

## ۸. خطاهای رایج

| مشکل | علت |
|------|-----|
| `npm ci` fail | package-lock نبود |
| Permission در Runtime | USER قبل از COPY مالکیت |
| پورت در دسترس نیست | bind به 127.0.0.1 |
| Image بزرگ | Base سنگین، cache بی‌ربط |

## ۹. تمرین

1. Dockerfile برای اپ ساده HTTP بنویسید.
2. `.dockerignore` اضافه کنید و تفاوت زمان Build را بسنجید.
3. با `docker history` لایه‌ها را ببینید.

## ۱۰. جمع‌بندی

Dockerfile قرارداد Image است؛ ترتیب COPY/RUN برای Cache حیاتی است. Multi-stage در فصل ۱۵؛ Volume در فصل ۷.

---

**قبلی:** [اولین Container](05-first-container-and-daily-cli.md) | **بعدی:** [Volume](07-volumes-bind-mounts-and-persistence.md)
