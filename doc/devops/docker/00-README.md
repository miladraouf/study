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

# راهنمای جامع Docker؛ از صفر تا سطح Expert

این مجموعه، **Docker** را از پیش‌نیازهای Linux و مدل Container (کانتینر) تا ساخت Image (ایمیج) بهینه، امنیت Supply Chain (زنجیرهٔ تأمین)، استقرار Production (محیط عملیاتی) و جزئیات داخلی Runtime (زمان اجرا) آموزش می‌دهد. هر فصل یک سند مستقل است؛ بااین‌حال، ترتیب پیشنهادی فصل‌ها یک مسیر یادگیری پیوسته می‌سازد.

> Docker فقط «بسته‌بندی برنامه» نیست. Docker یک پلتفرم برای ساخت، توزیع و اجرای برنامه‌ها در محیط‌های ایزوله و قابل تکرار است؛ Image قرارداد است، Container نمونهٔ در حال اجرا، و Registry (رجیستری) مخزن توزیع.

## ۱. Docker در یک نگاه

در یک جریان معمولی:

1. برنامه و وابستگی‌هایش را در **Dockerfile** توصیف می‌کنید.
2. با `docker build` یک **Image** لایه‌لایه ساخته می‌شود.
3. Image در **Registry** (مثلاً Docker Hub) Push (بارگذاری) یا Pull (دریافت) می‌شود.
4. با `docker run` از Image یک **Container** ایجاد و اجرا می‌شود.
5. Container در Namespace (فضای نام) و Cgroup (گروه کنترل) ایزوله اجرا می‌شود؛ شبکه، فایل‌سیستم و Process (فرایند) از Host (میزبان) جدا می‌ماند.

سه پرسش اصلی در کار با Docker:

- **چه چیزی** داخل Image است و چگونه Reproducible (قابل تکرار) ساخته می‌شود؟
- **چگونه** Container به شبکه، Volume (حجم ذخیره‌سازی) و Secret (راز) دسترسی پیدا می‌کند؟
- **کجا** و با چه سطحی از Isolation (جداسازی) و Security (امنیت) اجرا می‌شود؟

## ۲. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها و مبانی Linux برای Container](01-prerequisites-linux-and-container-foundations.md)
2. [Docker چیست؟ تاریخچه، Container در برابر VM و چشم‌انداز OCI](02-what-is-docker-history-and-landscape.md)
3. [نصب Docker روی Linux، macOS و Windows](03-installation-and-platforms.md)
4. [مفاهیم هسته: Image، Container، Layer و Registry](04-core-concepts-images-containers-layers.md)

خروجی این سطح: درک تفاوت Image و Container، نقش Docker Engine، Daemon (دیمون) و Client، و مدل لایه‌ای Image.

### سطح دوم: Daily Use (کاربری روزمره)

5. [اولین Container و Workflow روزانهٔ CLI](05-first-container-and-daily-cli.md)
6. [Dockerfile و ساخت Image](06-dockerfile-building-images.md)
7. [Volume، Bind Mount و Persistence (ماندگاری داده)](07-volumes-bind-mounts-and-persistence.md)
8. [Networking، Port Mapping و DNS داخلی](08-networking-port-mapping-and-dns.md)
9. [Docker Compose و برنامه‌های چندکانتینری](09-docker-compose-multi-container-apps.md)

خروجی این سطح: اجرای سرویس، ساخت Image، اتصال دیتابیس، Compose فایل و Debug (عیب‌یابی) اولیه.

### سطح سوم: Intermediate (میانی)

10. [مدیریت Image، Tag، Registry و Cache](10-image-management-registries-and-tags.md)
11. [Environment Variable، Config و Health Check](11-environment-config-secrets-and-health.md)
12. [محدودیت منابع، Restart Policy و Lifecycle](12-resource-limits-restart-and-lifecycle.md)
13. [Log، Inspect و عیب‌یابی سیستماتیک](13-debugging-troubleshooting-and-logs.md)

خروجی این سطح: مدیریت چرخهٔ عمر Container، پایش سلامت، و تشخیص خطاهای رایج Build/Run.

### سطح چهارم: Advanced (پیشرفته)

14. [امنیت، Hardening و Supply Chain](14-security-hardening-and-supply-chain.md)
15. [Multi-stage Build و بهینه‌سازی Image](15-multi-stage-builds-and-image-optimization.md)
16. [CI/CD و Automation با Docker](16-ci-cd-and-automation.md)
17. [الگوهای Production و عملیات](17-production-patterns-and-operations.md)

خروجی این سطح: Image کوچک و امن، Pipeline (خط لوله) Build/Push، و استقرار قابل اتکا.

### سطح پنجم: Expert (تخصصی)

18. [جزئیات داخلی: Namespace، Cgroup، OverlayFS و runc](18-internals-namespaces-cgroups-and-storage.md)
19. [Docker Swarm، Orchestration و پل به Kubernetes](19-swarm-orchestration-and-kubernetes-bridge.md)
20. [آزمایشگاه‌های عملی و پروژه‌های Expert](20-hands-on-labs-and-expert-projects.md)
21. [مرجع فرمان‌ها، واژه‌نامه و چک‌لیست‌ها](21-reference-glossary-and-checklists.md)

فصل ۲۰ مسیر اجرای آموخته‌ها در محیط ایزوله است. فصل ۲۱ برای مراجعهٔ سریع طراحی شده.

## ۳. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۲۱ را به‌ترتیب بخوانید. پس از هر دو یا سه فصل، آزمایش متناظر فصل ۲۰ را اجرا کنید. فرمان‌ها را صرفاً Copy/Paste (کپی و اجرا) نکنید؛ پیش از اجرا بتوانید اثر، Volume، Port و Network را توضیح دهید.

### مسیر Developer (توسعه‌دهنده)

`01 → 04 → 05 → 06 → 07 → 08 → 09 → 11 → 13 → 15 → 16 → 20 → 21`

پیش از استقرار Production، فصل‌های ۱۲، ۱۴ و ۱۷ را اضافه کنید.

### مسیر DevOps / SRE

`01 → 03 → 05 → 09 → 10 → 11 → 12 → 13 → 14 → 16 → 17 → 18 → 19 → 20 → 21`

### مسیر Security Engineer (مهندس امنیت)

`01 → 02 → 04 → 06 → 10 → 14 → 15 → 17 → 18 → 20 → 21`

برای ارزیابی واقعی، Threat Model (مدل تهدید) Container را پیش از Hardening بنویسید.

### مسیر عیب‌یابی سریع

ابتدا فصل ۱۳ و Decision Tree (درخت تصمیم) فصل ۲۱ را ببینید؛ سپس بر اساس نشانه:

- خطای Build یا Dockerfile: فصل‌های ۶، ۱۰ و ۱۵؛
- Container فوراً Exit (خروج) می‌کند: فصل‌های ۵، ۱۱ و ۱۳؛
- مشکل شبکه یا Port: فصل ۸؛
- داده از بین می‌رود: فصل ۷؛
- کندی یا OOM (تمام شدن حافظه): فصل ۱۲؛
- آسیب‌پذیری Image: فصل ۱۴.

## ۴. پیش‌نیازهای بیرونی

این مجموعه فرض می‌کند با مفاهیم پایهٔ زیر آشنایی دارید یا در فصل ۱ آن‌ها را می‌آموزید:

- Terminal (ترمینال) و فرمان‌های پایهٔ Linux؛
- Process، File System (فایل‌سیستم) و Permission (مجوز)؛
- IP، Port و HTTP در سطح کاربردی؛
- Git و مفاهیم CI/CD در سطح آشنایی.

برای **Kubernetes (کوبِرنتیز)** و معماری Microservice (میکروسرویس) به‌عمق، مجموعهٔ [microservices](../../architecture/microservices/00-README.md) را ببینید؛ فصل ۱۹ این مجموعه پل کوتاهی به Orchestration (ارکستراسیون) می‌سازد.

## ۵. اصولی که در تمام فصل‌ها ثابت‌اند

- Image را Immutable (تغییرناپذیر) در نظر بگیرید؛ تغییر داخل Container Running (در حال اجرا) را Reproducible نمی‌کند.
- Secret را در Dockerfile یا Image Commit (ثبت) نکنید.
- `latest` Tag برای Production کافی نیست؛ Tag مشخص و Digest (اثر انگشت) استفاده کنید.
- Root داخل Container همچنان Root روی Host است مگر Rootless Mode یا User Namespace فعال باشد.
- Volume برای دادهٔ ماندگار؛ Bind Mount برای توسعه با احتیاط.
- Health Check جایگزین Monitoring (پایش) کامل نیست، اما Restart Policy بی‌Health خطرناک است.
- Cache لایهٔ Build را بشناسید؛ ترتیب دستورات Dockerfile مهم است.
- Log پیش‌فرض JSON-file است؛ در Production Rotation (چرخش) و Centralization (متمرکزسازی) لازم است.

## ۶. معیار رسیدن به سطح Expert

پس از پایان این مجموعه، فرد باید بتواند:

- تفاوت Container، VM و Process معمولی را با Namespace/Cgroup توضیح دهد؛
- Dockerfile بهینه با Multi-stage Build بنویسد؛
- شبکهٔ Bridge، Custom Network و Service Discovery در Compose طراحی کند；
- Volume و Bind Mount را بر اساس Use Case (مورد کاربرد) انتخاب کند；
- Image را Scan (اسکن) کند و Base Image (ایمیج پایه) امن انتخاب کند；
- Resource Limit و Health Check مناسب تعریف کند；
- CI/CD Pipeline برای Build/Push/Deploy بسازد；
- Log و Inspect را برای RCA (تحلیل علت ریشه‌ای) استفاده کند；
- OverlayFS و Copy-on-Write (کپی بر بستر نوشتن) را در Storage Driver توضیح دهد；
- تصمیم بگیرد Docker Compose، Swarm یا Kubernetes کجا مناسب است；
- Playbook (رویهٔ عملیاتی) برای Incident (رخداد) Container بنویسد.

Expert بودن یعنی ساخت مدل ذهنی، سنجش Trade-off (موازنه) و انتخاب کنترل متناسب با Threat Model و SLA (توافق سطح سرویس).

## ۷. محیط آزمایش پیشنهادی

- Docker Engine یا Docker Desktop روی Linux/macOS/Windows با WSL2؛
- حداقل ۴ گیگابایت RAM آزاد برای آزمایش‌های Compose؛
- یک پروژهٔ نمونه (مثلاً وب + PostgreSQL + Redis)؛
- دسترسی به Registry (Docker Hub یا Registry محلی)؛
- Snapshot VM یا `docker system prune` برای بازسازی سریع.

برای شروع عملی به [فصل ۲۰](20-hands-on-labs-and-expert-projects.md) بروید. Container آزمایشی را با Secret واقعی یا Port حساس به اینترنت عمومی در معرض نگذارید.

## ۸. قرارداد نگارشی مجموعه

- اصطلاح انگلیسی در نخستین کاربرد با توضیح فارسی آمده است.
- بلوک فرمان‌ها چپ‌به‌راست است.
- مثال‌ها ممکن است نیازمند جایگزینی نام Image، Port و مسیر باشند.
- عبارت «در نسخهٔ پشتیبانی‌شده» یعنی مستند رسمی Docker همان نسخه بررسی شود.

## ۹. نقطهٔ شروع

اگر با Terminal، Process و شبکهٔ پایه آشنا نیستید، از [فصل ۱](01-prerequisites-linux-and-container-foundations.md) آغاز کنید.

اگر همین امروز باید اولین Container را اجرا کنید، پس از [فصل ۳](03-installation-and-platforms.md) به [فصل ۵](05-first-container-and-daily-cli.md) بروید؛ اما پیش از Production، فصل‌های ۷، ۸، ۱۲ و ۱۴ را کنار نگذارید.
