<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# مرجع فرمان‌ها، واژه‌نامه و چک‌لیست‌ها

**پیش‌نیاز:** مطالعهٔ فصل‌های قبلی برای context

**کاربرد:** مراجعهٔ سریع در کار روزمره و Production.

---

**قبلی:** [آزمایشگاه](20-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست](00-README.md)

## ۱. فرمان‌های پرکاربرد

### Container

```bash
docker run [OPTIONS] IMAGE [COMMAND]
docker ps [-a]
docker stop|start|restart CONTAINER
docker rm [-f] CONTAINER
docker logs [-f] CONTAINER
docker exec -it CONTAINER sh
docker inspect CONTAINER
docker cp CONTAINER:path host-path
```

### Image

```bash
docker build -t NAME:TAG .
docker pull|push IMAGE
docker images
docker rmi IMAGE
docker tag SRC DEST
docker history IMAGE
docker save|load
```

### System

```bash
docker system df
docker system prune [-a]
docker volume ls|create|rm|inspect
docker network ls|create|rm|inspect
docker info
docker version
```

### Compose

```bash
docker compose up -d
docker compose down [-v]
docker compose ps
docker compose logs -f SERVICE
docker compose exec SERVICE sh
docker compose build
```

## ۲. Run Options مهم

| Option | معنی |
|--------|------|
| `-d` | detached |
| `-p H:C` | port publish |
| `-e K=V` | environment |
| `-v SRC:TGT` | volume/bind |
| `--name` | نام |
| `--rm` | حذف پس از exit |
| `--network` | شبکه |
| `--restart` | سیاست restart |
| `--memory`, `--cpus` | limit |
| `--user` | UID:GID |
| `--read-only` | FS فقط‌خواندنی |

## ۳. Dockerfile Directive

| Directive | خلاصه |
|-----------|--------|
| FROM | base |
| WORKDIR | cd |
| COPY/ADD | فایل |
| RUN | build step |
| CMD/ENTRYPOINT | اجرا |
| ENV/ARG | متغیر |
| EXPOSE | مستند port |
| USER | non-root |
| HEALTHCHECK | سلامت |
| VOLUME | mount point |

## ۴. واژه‌نامه

| اصطلاح | توضیح |
|--------|--------|
| **Image** | قالب فقط‌خواندنی لایه‌ای |
| **Container** | نمونهٔ اجرای Image |
| **Layer** | لایهٔ FS در Image |
| **Registry** | مخزن Image |
| **Tag** | برچسب انسانی Image |
| **Digest** | Hash یکتای Image |
| **Volume** | Storage مدیریت Docker |
| **Bind Mount** | اتصال مسیر Host |
| **Bridge Network** | شبکهٔ پیش‌فرض NAT |
| **Overlay** | شبکهٔ multi-host Swarm |
| **BuildKit** | موتور Build مدرن |
| **OCI** | استاندارد Container |
| **runc** | Runtime OCI |
| **containerd** | مدیریت Container/Image |
| **Daemon** | dockerd |
| **Compose** | orchestration تک‌Host YAML |
| **Swarm** | cluster built-in Docker |
| **Namespace** | جداسازی Kernel |
| **Cgroup** | محدودیت منابع |
| **OverlayFS** | storage driver |
| **Copy-on-Write** | کپی هنگام نوشتن |
| **Multi-stage** | چند FROM در Dockerfile |
| **Distroless** | Image بدون shell |
| **SBOM** | فهرست ا components |
| **Rootless** | Docker بدون root |

## ۵. درخت تصمیم عیب‌یابی

```text
مشکل؟
├─ Build
│   ├─ context/.dockerignore
│   ├─ RUN fail → --progress=plain
│   └─ cache → --no-cache
├─ Start
│   ├─ pull/auth
│   ├─ port/volume/name
│   └─ immediate exit → logs + exit code
├─ Runtime
│   ├─ network/DNS
│   ├─ permission/UID
│   └─ OOM → inspect + limits
└─ Deploy
    ├─ wrong tag/digest
    ├─ secret missing
    └─ health fail
```

## ۶. چک‌لیست Dockerfile Production

- [ ] Base minimal و به‌روز
- [ ] Non-root USER
- [ ] Multi-stage در صورت نیاز
- [ ] .dockerignore کامل
- [ ] COPY قبل از RUN بهینه برای cache
- [ ] Exec form CMD/ENTRYPOINT
- [ ] HEALTHCHECK
- [ ] بدون secret در layer
- [ ] EXPOSE مستند

## ۷. چک‌لیست Deploy

- [ ] Tag immutable (sha/digest)
- [ ] Scan pass
- [ ] Resource limits
- [ ] restart + health
- [ ] Volume backup
- [ ] Log rotation
- [ ] Secret از store
- [ ] Rollback plan

## ۸. چک‌لیست امنیت

- [ ] No --privileged
- [ ] cap-drop ALL
- [ ] read-only rootfs (در صورت امکان)
- [ ] no docker.sock mount
- [ ] internal network for DB
- [ ] registry auth
- [ ] regular base update

## ۹. لینک‌های مفید

- [مستند رسمی Docker](https://docs.docker.com/)
- [OCI Specifications](https://opencontainers.org/)
- [فهرست مجموعه Docker](00-README.md)
- [Microservices — Containers](../../architecture/microservices/14-containers-orchestration-and-deployment.md)

## ۱۰. نگاشت فصل به موضوع

| موضوع | فصل |
|-------|-----|
| نصب | ۳ |
| CLI روزمره | ۵ |
| Dockerfile | ۶، ۱۵ |
| Volume | ۷ |
| Network | ۸ |
| Compose | ۹ |
| Registry | ۱۰ |
| Config/Health | ۱۱ |
| Limits | ۱۲ |
| Debug | ۱۳ |
| Security | ۱۴ |
| CI/CD | ۱۶ |
| Production | ۱۷ |
| Internals | ۱۸ |
| Orchestration | ۱۹ |
| Labs | ۲۰ |

---

**قبلی:** [آزمایشگاه](20-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست](00-README.md)
