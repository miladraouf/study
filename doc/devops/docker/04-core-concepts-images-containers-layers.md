<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# مفاهیم هسته: Image، Container، Layer و Registry

این فصل مدل ذهنی اصلی **Docker** را formal می‌کند.

**پیش‌نیاز:** [فصل ۳](03-installation-and-platforms.md)

**خروجی پایان فصل:** تفکیک Image/Container/Registry و درک لایه‌ها.

---

**قبلی:** [نصب](03-installation-and-platforms.md) | **بعدی:** [اولین Container](05-first-container-and-daily-cli.md)

## ۱. Image (ایمیج)

**Image** یک Artifact (مصنوع) فقط‌خواندنی و لایه‌لایه است که شامل:

- File System (برنامه، کتابخانه، Config)؛
- Metadata (متاداده): Entrypoint، CMD، ENV، Exposed Port.

Image با **Digest (اثر انگشت SHA256)** یکتا شناسایی می‌شود؛ **Tag (برچسب)** نام انسانی مثل `nginx:1.25` است.

```bash
docker images
docker image inspect nginx:1.25
```

## ۲. Container (کانتینر)

**Container** نمونهٔ **Running (در حال اجرا)** یا **Stopped (متوقف)** از یک Image است.

| Image | Container |
|-------|-----------|
| Class (کلاس) | Instance (نمونه) |
| Immutable | Writable Layer دارد |
| Shareable | محلی روی Host |

```bash
docker run -d --name web nginx:1.25
docker ps
docker ps -a
```

## ۳. Layer (لایه) و Copy-on-Write

هر دستور Dockerfile (یا commit) یک **Layer** می‌سازد. لایه‌ها **Cache (کش)** می‌شوند — rebuild سریع‌تر.

**Copy-on-Write:** نوشتن روی فایل لایهٔ پایین، کپی در Writable Layer.

```bash
docker history nginx:latest
```

## ۴. Registry (رجیستری)

**Registry** مخزن Image است:

- **Docker Hub** عمومی؛
- **Harbor، ECR، GCR، ACR** خصوصی/ابری.

```bash
docker pull nginx:1.25
docker tag myapp:1.0 registry.example.com/myapp:1.0
docker push registry.example.com/myapp:1.0
```

## ۵. Container ID و Name

- **Container ID:** شناسهٔ کوتاه/بلند (Hash)؛
- **Name:** `--name`؛ در Compose نام سرویس.

## ۶. State (وضعیت) Container

| State | معنی |
|-------|------|
| created | ساخته، اجرا نشده |
| running | در حال اجرا |
| exited | متوقف با Exit Code |
| paused | متوقف موقت |
| restarting | در حلقهٔ Restart |

```bash
docker inspect --format='{{.State.Status}}' web
```

## ۷. Object Model خلاصه

```text
Dockerfile → build → Image → run → Container
                ↓ push/pull ↓
              Registry
```

Network، Volume و Config به Container **Attach (متصل)** می‌شوند، نه لزوماً داخل Image.

## ۸. دام‌های رایج

- **Image ≠ Container:** حذف Container Image را نگه می‌دارد.
- **`docker rm` vs `docker rmi`:** Container vs Image.
- **Tag `latest`:** همیشه «آخرین» نیست؛ مبهم است.

## ۹. تمرین

1. `docker pull alpine` و `docker images` — SIZE را ببینید.
2. دو Container از یک Image بسازید؛ `docker ps` را مقایسه کنید.
3. `docker history` یک Image را بخوانید.

## ۱۰. جمع‌بندی

Image قرارداد؛ Container اجرا؛ Layer و Cache پایهٔ Build؛ Registry توزیع. فصل ۵ اولین Workflow عملی CLI را می‌دهد.

---

**قبلی:** [نصب](03-installation-and-platforms.md) | **بعدی:** [اولین Container](05-first-container-and-daily-cli.md)
