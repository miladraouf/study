<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# امنیت، Hardening و Supply Chain

**پیش‌نیاز:** فصل‌های [۶](06-dockerfile-building-images.md)، [۱۰](10-image-management-registries-and-tags.md)

**خروجی:** Image و Runtime سخت‌تر؛ Scan و Threat Model اولیه.

---

**قبلی:** [عیب‌یابی](13-debugging-troubleshooting-and-logs.md) | **بعدی:** [Multi-stage](15-multi-stage-builds-and-image-optimization.md)

## ۱. Threat Model Container

تهدیدها:

- Image مخرب یا آسیب‌پذیر (Supply Chain)；
- Escape از Container به Host；
- Secret در Image/Log；
- Container Compromise → lateral movement；
- Registry بدون Auth.

## ۲. Base Image امن

- **Alpine/slim/distroless** به‌جای full OS；
- Image رسمی یا سازمانی；
- به‌روزرسانی منظم Base；
- Digest pin در Production.

```dockerfile
FROM node:20-alpine@sha256:...
```

## ۳. Non-root User

```dockerfile
RUN addgroup -S app && adduser -S app -G app
USER app
```

```bash
docker run --user 1000:1000 myapp
```

## ۴. Capabilities و Privileged

```bash
# خطرناک — فقط در Dev با دلیل
docker run --privileged ...

# بهتر: drop all و add حداقل
docker run --cap-drop=ALL --cap-add=NET_BIND_SERVICE ...
```

`--privileged` تقریباً Host را در اختیار Container می‌گذارد.

## ۵. Read-only Root FS

```bash
docker run --read-only --tmpfs /tmp myapp
```

## ۶. seccomp، AppArmor، SELinux

Docker profile seccomp پیش‌فرض دارد. سیاست سفارشی برای کاهش Syscall.

## ۷. Image Scanning

```bash
docker scout cves myapp:1.0
# یا Trivy, Grype, Snyk
trivy image myapp:1.0
```

Scan در CI قبل از Push.

## ۸. Secret Management

- Docker Swarm Secret برای Cluster ساده；
- Vault، SSM، K8s Secret برای Production；
- هرگز `.env` در Git.

## ۹. Socket Docker (/var/run/docker.sock)

Mount کردن Docker Socket داخل Container = کنترل Host. در CI با احتیاط و محدودیت.

## ۱۰. Network Hardening

- Publish فقط Port لازم；
- Internal network برای DB；
- TLS بین سرویس‌ها در Production.

## ۱۱. چک‌لیست Hardening

- [ ] Non-root
- [ ] Minimal base
- [ ] No secret in image
- [ ] Scan در CI
- [ ] Resource limit
- [ ] Read-only where possible
- [ ] Registry private + RBAC
- [ ] Log بدون PII/Secret

## ۱۲. جمع‌بندی

Container امن پیش‌فرض نیست. Defense in depth: Image + Runtime + Network + Secret.

---

**قبلی:** [عیب‌یابی](13-debugging-troubleshooting-and-logs.md) | **بعدی:** [Multi-stage](15-multi-stage-builds-and-image-optimization.md)
