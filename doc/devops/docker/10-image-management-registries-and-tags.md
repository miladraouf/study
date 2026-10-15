<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# مدیریت Image، Tag، Registry و Cache

**پیش‌نیاز:** [فصل ۹](09-docker-compose-multi-container-apps.md)

**خروجی:** Push/Pull امن، Tagging درست، و مدیریت فضای دیسک.

---

**قبلی:** [Compose](09-docker-compose-multi-container-apps.md) | **بعدی:** [Environment و Health](11-environment-config-secrets-and-health.md)

## ۱. Tag و Digest

```bash
docker tag myapp:1.0 registry.example.com/team/myapp:1.0
docker tag myapp:1.0 myapp:1.0.1
docker images --digests
```

Production: `@sha256:...` (Digest) به‌جای Tag متحرک.

## ۲. Docker Hub و Login

```bash
docker login
docker push myuser/myapp:1.0
docker pull myuser/myapp:1.0
```

## ۳. Registry خصوصی

Harbor، GitLab Registry، AWS ECR، Azure ACR، Google GCR — معمولاً Login جدا:

```bash
aws ecr get-login-password | docker login --username AWS --password-stdin ACCOUNT.dkr.ecr.region.amazonaws.com
```

## ۴. Multi-arch Image

```bash
docker buildx create --use
docker buildx build --platform linux/amd64,linux/arm64 -t myapp:1.0 --push .
```

## ۵. Import/Export

```bash
docker save myapp:1.0 -o myapp.tar
docker load -i myapp.tar
```

برای air-gap یا انتقال بدون Registry.

## ۶. Prune و فضای دیسک

```bash
docker system df
docker image prune -a
docker builder prune
```

## ۷. SBOM و Provenance (پیشرفته)

BuildKit می‌تواند SBOM (Software Bill of Materials) تولید کند — برای Supply Chain (فصل ۱۴).

## ۸. خطاهای رایج

- Push بدون Tag کامل (`myapp` vs `registry/myapp`)；
- `latest` در Production；
- Prune `-a` Image در حال استفاده را حذف می‌کند.

## ۹. جمع‌بندی

Tag قرارداد انسانی؛ Digest قرارداد دقیق. Registry مرکز توزیع در CI/CD است.

---

**قبلی:** [Compose](09-docker-compose-multi-container-apps.md) | **بعدی:** [Environment و Health](11-environment-config-secrets-and-health.md)
