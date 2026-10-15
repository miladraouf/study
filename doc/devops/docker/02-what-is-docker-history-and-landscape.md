<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# Docker چیست؟ تاریخچه، Container در برابر VM و چشم‌انداز OCI

این فصل جایگاه **Docker** در اکوسیستم Container و استانداردهای **OCI (Open Container Initiative)** را روشن می‌کند.

**پیش‌نیاز:** [فصل ۱](01-prerequisites-linux-and-container-foundations.md)

**خروجی پایان فصل:** انتخاب آگاهانه بین Container، VM و ابزارهای جایگزین.

---

**قبلی:** [پیش‌نیازها](01-prerequisites-linux-and-container-foundations.md) | **بعدی:** [نصب](03-installation-and-platforms.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [تاریخچه کوتاه](#۲-تاریخچه-کوتاه)
3. [Container در برابر Virtual Machine](#۳-container-در-برابر-virtual-machine)
4. [اجزای Docker](#۴-اجزای-docker)
5. [OCI، containerd و runc](#۵-oci-containerd-و-runc)
6. [Docker Desktop در برابر Engine روی Linux](#۶-docker-desktop-در-برابر-engine-روی-linux)
7. [جایگزین‌ها و هم‌زیستی](#۷-جایگزینها-و-همزیستی)
8. [محدودیت‌های Docker](#۸-محدودیتهای-docker)
9. [دام‌های رایج](#۹-دامهای-رایج)
10. [جمع‌بندی](#۱۰-جمعبندی)

## ۱. اهداف یادگیری

- تفاوت Container و VM را با Diagram (نمودار) ذهنی توضیح دهید؛
- نقش Docker Engine، containerd و runc را بشناسید؛
- بدانید Docker محصول است و OCI استاندارد؛
- Use Case مناسب Docker را از موارد نامناسب تفکیک کنید.

## ۲. تاریخچه کوتاه

- **۲۰۰۰ها:** FreeBSD Jails، Solaris Zones — ایزوله‌سازی زودهنگام.
- **۲۰۰۸:** LXC (Linux Containers) — Container روی Linux Kernel.
- **۲۰۱۳:** Docker Inc. ابزار Developer-friendly برای Build/Run/Share Container popular کرد.
- **۲۰۱۵ به بعد:** OCI استاندارد Image و Runtime را تعریف کرد؛ Kubernetes Container را واحد استقرار Production کرد.

Docker نقش «استاندارد عملی» در Developer Experience (تجربهٔ توسعه‌دهنده) داشت؛ امروز بسیاری از Pipelineها همچنان `docker build` و Registry را به‌کار می‌برند حتی اگر Runtime جای دیگری باشد.

## ۳. Container در برابر Virtual Machine

```text
VM:
  App → Guest OS → Hypervisor → Host OS → Hardware
  (Kernel مجزا، سربار بیشتر، Boot کندتر)

Container:
  App → Container Runtime → Host Kernel → Hardware
  (Kernel مشترک، سبک‌تر، Start سریع‌تر)
```

| معیار | Container | VM |
|-------|-----------|-----|
| ایزولاسیون Kernel | خیر (مشترک) | بله |
| زمان Start | ثانیه یا کمتر | دقیقه |
| چگالی | بالا | پایین‌تر |
| سازگاری OS | Image Linux/Windows محدود | OS کامل |
| امنیت مرزی | وابسته به Hardening | مرز قوی‌تر |

Container برای **Packaging (بسته‌بندی)** و **Consistency (یکنواختی)** عالی است؛ VM هنوز برای Workload (بار کاری) با نیاز Kernel/OS کاملاً متفاوت یا Multi-tenant (چندمستاجری) سخت‌گیرانه مناسب است.

## ۴. اجزای Docker

| جزء | نقش |
|-----|-----|
| **Docker CLI (کلاینت)** | فرمان `docker` |
| **Docker Engine / Daemon** | API و مدیریت Container، Image، Network |
| **containerd** | مدیریت Container و Image (لایهٔ پایین‌تر) |
| **runc** | اجرای OCI Container |
| **BuildKit** | موتور Build مدرن (Cache، Parallel) |
| **Registry** | ذخیره و توزیع Image |

جریان ساده:

```text
docker run → Docker Daemon → containerd → runc → Container Process
```

## ۵. OCI، containerd و runc

**OCI** دو Spec (مشخصات) اصلی دارد:

- **Image Spec:** ساختار Image (لایه‌ها، manifest).
- **Runtime Spec:** نحوهٔ اجرای Container.

**runc** پیاده‌سازی مرجع Runtime است. **containerd** Container lifecycle را مدیریت می‌کند. Docker Engine لایهٔ UX و قابلیت‌های Developer (Compose، Build) را اضافه می‌کند.

Image سازگار با OCI را می‌توان با ابزار دیگر (Podman، containerd، CRI-O) هم اجرا کرد — وابستگی به Vendor (فروشنده) کمتر می‌شود.

## ۶. Docker Desktop در برابر Engine روی Linux

| محیط | توضیح |
|------|--------|
| **Linux + docker-ce** | Engine مستقیم روی Kernel |
| **Docker Desktop (Win/Mac)** | VM/WSL2 + Engine + UI |
| **Rootless Docker** | Daemon بدون Root (امنیت بهتر) |

روی Windows، Docker Desktop معمولاً به WSL2 متکی است؛ Performance Bind Mount و File Watch گاهی نیاز به تنظیم دارد.

## ۷. جایگزین‌ها و هم‌زیستی

| ابزار | تمرکز |
|-------|--------|
| **Podman** | Daemonless، Rootless-first |
| **LXC/LXD** | Container شبیه «ماشین سبک» |
| **Kubernetes** | Orchestration مقیاس بزرگ |
| **Nix / Guix** | Reproducible بدون Container |

Docker برای **توسعهٔ محلی** و **Build Artifact (مصنوع Build)** بسیار رایج است؛ Orchestration Production اغلب Kubernetes است (فصل ۱۹).

## ۸. محدودیت‌های Docker

- ایزولاسیون Kernel-level کامل VM نیست.
- Windows Container و Linux Container روی Host متفاوت؛ Mix آسان نیست.
- Stateful Service (سرویس حالت‌دار) نیاز به Volume و Backup دارد.
- Swarm قابلیت‌های Kubernetes را ندارد (برای Cluster بزرگ).
- «یک Dockerfile برای همه» بدون Multi-arch (چند معماری) روی ARM/AMD گیر می‌کند.

## ۹. دام‌های رایج

| باور غلط | واقعیت |
|----------|--------|
| Container = امن به‌صورت پیش‌فرض | نیاز به Hardening دارد |
| Docker فقط برای Dev | Production با الگوی درست ممکن است |
| VM منسوخ شده | هنوز Use Case دارد |
| latest همیشه جدیدترین stable است | Tag مبهم است |

## ۱۰. جمع‌بندی

Docker ابزار عملی برای Image و Container روی Linux Kernel است؛ OCI استاندارد باز را پشت آن دارد. Container جایگزین VM نیست؛ Trade-off متفاوت دارد. فصل بعد نصب روی سکوهای مختلف را پوشش می‌دهد.

---

**قبلی:** [پیش‌نیازها](01-prerequisites-linux-and-container-foundations.md) | **بعدی:** [نصب](03-installation-and-platforms.md)
