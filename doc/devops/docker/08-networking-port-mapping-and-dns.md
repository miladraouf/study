<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Networking، Port Mapping و DNS داخلی

این فصل **Docker Network** و ارتباط Containerها را پوشش می‌دهد.

**پیش‌نیاز:** [فصل ۷](07-volumes-bind-mounts-and-persistence.md)

**خروجی پایان فصل:** Custom Network، Port Publish و DNS بین Container.

---

**قبلی:** [Volume](07-volumes-bind-mounts-and-persistence.md) | **بعدی:** [Compose](09-docker-compose-multi-container-apps.md)

## ۱. Network Driver (درایور شبکه)

| Driver | کاربرد |
|--------|--------|
| **bridge** | پیش‌فرض؛ Container روی Host |
| **host** | Container از Network Namespace Host |
| **none** | بدون شبکه |
| **overlay** | Swarm چند Host |
| **macvlan** | MAC مجازی روی LAN |

## ۲. Bridge پیش‌فرض

```bash
docker network ls
docker network inspect bridge
```

Container روی `bridge` با IP داخلی؛ Publish Port برای دسترسی خارجی.

```bash
docker run -d --name web -p 8080:80 nginx:alpine
```

## ۳. Custom Network

```bash
docker network create app-net
docker run -d --name api --network app-net myapi:1.0
docker run -d --name db --network app-net postgres:16-alpine
```

DNS داخلی: از `api` می‌توان به Hostname `db` resolve کرد.

```bash
docker exec api ping -c 1 db
```

## ۴. Port Mapping جزئیات

```bash
-p 8080:80          # همه interface
-p 127.0.0.1:8080:80  # فقط localhost
-p 8080:80/tcp
-P                   # publish همه EXPOSE
```

## ۵. host Network

```bash
docker run --network host myapp
```

Container مستقیماً Port Host را می‌بیند — سریع اما ایزولاسیون کمتر؛ فقط Linux رفتار یکسان.

## ۶. ارتباط Container به Host

| محیط | Hostname |
|------|----------|
| Linux | `172.17.0.1` (gateway bridge) یا `host.docker.internal` (جدیدتر) |
| Docker Desktop | `host.docker.internal` |

## ۷. فایروال و iptables

Docker قوانین iptables/nftables برای NAT اضافه می‌کند. فایروال Host ممکن است Port Published را block کند.

## ۸. عیب‌یابی شبکه

```bash
docker exec web wget -qO- http://api:3000/health
docker port web
docker network inspect app-net
```

## ۹. خطاهای رایج

- دو Container روی bridge بدون `--link` (منسوخ) — از Custom Network استفاده کنید؛
- `localhost` داخل Container = خود Container، نه Host؛
- Port Publish اشتباه (8080:8080 وقتی app روی 3000 است).

## ۱۰. جمع‌بندی

Custom Network + DNS نام سرویس، پایهٔ Compose است. فصل ۹ چند Container را با یک فایل مدیریت می‌کند.

---

**قبلی:** [Volume](07-volumes-bind-mounts-and-persistence.md) | **بعدی:** [Compose](09-docker-compose-multi-container-apps.md)
