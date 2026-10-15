<style>
 * {
 direction: rtl;
 text-align: right;
 }

 h1, h2, h3, h4, h5, h6,
 p, li, ul, ol, blockquote,
 table, thead, tbody, tr, th, td,
 hr, strong, em, a, span, div {
 direction: rtl;
 text-align: right;
 }

 code, pre, kbd, samp {
 direction: ltr;
 text-align: left;
 unicode-bidi: isolate;
 }

 blockquote {
 border-right: 4px solid #ccc;
 border-left: none;
 padding-right: 1em;
 padding-left: 0;
 }
</style>

# ۱۶. واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرجع فشرده برای مرور سریع مفاهیم و کنترل کیفیت قبل از Production.

**پیش‌نیاز:** ترجیحاً یک‌بار مسیر کامل؛ این فصل برای مراجعه است.

**خروجی پایان فصل:** چک‌لیست Deploy و واژه‌نامهٔ مشترک تیمی.

**قبلی:** [آزمایشگاه‌ها](15-hands-on-labs.md) | **بعدی:** [فهرست مجموعه](00-README.md)

---

## ۱. واژه‌نامه

| اصطلاح | معنی کوتاه |
|--------|------------|
| **Artifact** | خروجی Build مثل JAR |
| **Image** | بسته‌بندی لایه‌لایهٔ فقط‌خواندنی برای اجرا |
| **Layer** | یک لایهٔ فایل‌سیستم داخل Image |
| **Container** | نمونهٔ در حال اجرای Image |
| **Pod** | واحد زمان‌بندی Kubernetes شامل یک یا چند Container |
| **Registry** | مخزن Push/Pull Image |
| **Tag** | نام انسانی روی Image |
| **Digest** | اثر انگشت محتوایی Image |
| **Dockerfile** | دستور پخت لایه‌های Image |
| **Entrypoint/CMD** | فرمان شروع Container |
| **Environment Variable** | متغیر محیطی Process |
| **ConfigMap** | آبجکت K8s برای Config غیرحساس |
| **Secret** | آبجکت K8s برای دادهٔ حساس |
| **env / envFrom** | روش‌های تزریق Env به Container |
| **PropertySource** | یک منبع در Spring Environment |
| **Relaxed Binding** | نگاشت انعطاف‌پذیر نام Property ↔ Env |
| **Placeholder** | `${VAR}` داخل YAML |
| **Profile** | برش Config/Bean در Spring |
| **Bake** | قفل کردن مقدار داخل Image در Build-time |
| **Externalized Configuration** | بیرون آوردن Config از کد سخت‌کد شده |

## ۲. چک‌لیست ساخت Image

- [ ] Artifact لوکال با Env تست شده (`java -jar`)
- [ ] `.dockerignore` مناسب
- [ ] Multi-stage یا معادل (JRE در Runtime)
- [ ] USER غیر root
- [ ] هیچ Secret در Dockerfile / لایه
- [ ] Tag شامل نسخه یا Git SHA
- [ ] Push به Registry قابل دسترس خوشه
- [ ] (Prod) Digest در Manifest

## ۳. چک‌لیست Config روی Kubernetes

- [ ] نام Env با قرارداد Spring جور است (`SPRING_…` یا Placeholder صریح)
- [ ] غیرحساس در ConfigMap؛ حساس در Secret
- [ ] `SPRING_PROFILES_ACTIVE` در صورت نیاز
- [ ] بعد از تغییر ConfigMap/Secret برنامهٔ Restart/rollout مشخص است
- [ ] `kubectl exec … printenv` قبل از عمیق شدن در Spring
- [ ] Actuator env در Prod قفل است
- [ ] URL سرویس‌های داخلی با DNS خوشه درست است

## ۴. جملهٔ جمع‌بندی کل مجموعه

> **پروژه Image می‌شود وقتی Artifact و Runtime را در لایه‌های OCI قفل و به Registry می‌فرستید. مقادیر `application.yml` از Environment کوبرنتیز خوانده می‌شوند چون kubelet آن متغیرها را به Process می‌دهد و Spring با PropertySource و Relaxed Binding آن‌ها را به کلیدهای نقطه‌دار وصل می‌کند.**

## ۵. لینک‌های مرتبط در این ریپو

- [Docker — مفاهیم هسته](../docker/04-core-concepts-images-containers-layers.md)
- [Docker — Dockerfile](../docker/06-dockerfile-building-images.md)
- [Docker — Env و Health](../docker/11-environment-config-secrets-and-health.md)
- [Build و Maven](../../java/build-and-maven/00-README.md)
- [CI/CD — Docker در Pipeline](../ci-cd/11-docker-in-ci-images-and-registries.md)
