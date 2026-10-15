<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# پیش‌نیازها و مبانی Linux برای Container

این فصل واژگان و مدل ذهنی لازم برای کار حرفه‌ای با **Docker** و **Container (کانتینر)** را از صفر می‌سازد.

**پیش‌نیاز فصل:** ندارد.

**خروجی پایان فصل:** درک Process، File System، Network و Isolation به‌عنوان پایهٔ Container.

---

**قبلی:** [فهرست مجموعه](00-README.md) | **بعدی:** [Docker چیست؟](02-what-is-docker-history-and-landscape.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Container در یک جمله](#۲-container-در-یک-جمله)
3. [Process و PID Namespace](#۳-process-و-pid-namespace)
4. [User، UID و Permission](#۴-user-uid-و-permission)
5. [File System و Mount](#۵-file-system-و-mount)
6. [Network: IP، Port و Interface](#۶-network-ip-port-و-interface)
7. [Environment Variable و Working Directory](#۷-environment-variable-و-working-directory)
8. [Signal و Exit Code](#۸-signal-و-exit-code)
9. [چرا Linux مهم است؟](#۹-چرا-linux-مهم-است)
10. [مثال‌های عملی](#۱۰-مثالهای-عملی)
11. [خطاهای رایج مبتدی](#۱۱-خطاهای-رایج-مبتدی)
12. [تمرین](#۱۲-تمرین)
13. [جمع‌بندی](#۱۳-جمعبندی)

## ۱. اهداف یادگیری

پس از پایان این فصل می‌توانید:

- تفاوت Process معمولی و Process داخل Container را در سطح مفهومی توضیح دهید؛
- نقش UID/GID، Mount و Namespace را بشناسید؛
- ارتباط Port، Interface و DNS را در سناریوی سرویس وب درک کنید؛
- Signal و Exit Code را برای Debug Container استفاده کنید.

## ۲. Container در یک جمله

**Container** یک Process (یا گروه Process) است که Kernel (هستهٔ سیستم‌عامل) آن را با مکانیزم‌های **Isolation (جداسازی)** از بقیهٔ سیستم جدا کرده است. Container «ماشین مجازی کامل» نیست؛ همان Kernel Host را به‌اشتراک می‌گذارد، اما View (نمای) محدودتری از منابع دارد.

سه ستون فنی Isolation در Linux:

| مکانیزم | نقش |
|---------|-----|
| **Namespace (فضای نام)** | جدا کردن PID، Network، Mount، User، … |
| **Cgroup (گروه کنترل)** | محدود کردن CPU، Memory، I/O |
| **Capabilities (قابلیت‌ها)** | محدود کردن Privilege (امتیاز) Root |

Docker این مکانیزم‌ها را با لایهٔ مدیریتی (Engine، Image، Registry) ترکیب می‌کند.

## ۳. Process و PID Namespace

هر برنامهٔ در حال اجرا یک **Process** با **PID (شناسهٔ فرایند)** دارد. در Container، Processها داخل **PID Namespace** خودشان PID از ۱ شروع می‌کنند؛ Process با PID ۱ معمولاً Entrypoint (نقطهٔ ورود) Container است.

نکات مهم:

- اگر PID ۱ Signal درست دریافت نکند، Container ممکن است «زombie» بماند؛
- Process داخل Container از دید Host یک Process عادی است؛
- `docker top` Processهای داخل Container را از دید Host نشان می‌دهد.

```bash
# داخل Linux Host
ps aux | grep nginx
docker top my-nginx
```

## ۴. User، UID و Permission

Linux Permission بر اساس **UID (شناسهٔ کاربر)** و **GID (شناسهٔ گروه)** است، نه فقط «نام کاربری». داخل Container ممکن است User `app` با UID 1000 باشد؛ روی Host همان UID 1000 مالک فایل Bind Mount می‌شود — این منبع باگ امنیتی و Permission رایج است.

قواعد:

- اجرای Container با `--user 1000:1000` برای کاهش Risk (ریسک) Root؛
- فایل روی Host باید Owner (مالک) سازگار داشته باشد؛
- Root داخل Container = Root روی Host (مگر User Namespace).

## ۵. File System و Mount

**Mount (اتصال)** یعنی یک منبع (دیسک، پوشه، tmpfs) را در مسیر دیگری از درخت File System قابل‌دیدن کنید. Container یک **Root File System** مخصوص دارد (معمولاً از Image) و می‌تواند Volume یا Bind Mount اضافه کند.

| نوع | کاربرد |
|-----|--------|
| **Layer Image** | فقط‌خواندنی؛ لایه‌های Image |
| **Writable Layer** | تغییرات موقت Container (Copy-on-Write) |
| **Volume** | دادهٔ مدیریت‌شدهٔ Docker |
| **Bind Mount** | اتصال مستقیم مسیر Host |

تغییر داخل Writable Layer با حذف Container از بین می‌رود — برای دادهٔ ماندگار Volume لازم است (فصل ۷).

## ۶. Network: IP، Port و Interface

Container معمولاً IP مجازی روی **Bridge Network** دارد. **Port Mapping (نگاشت پورت)** ترافیک `Host:8080` را به `Container:80` هدایت می‌کند.

```text
Browser → Host:8080 → NAT → Container:80 (nginx)
```

مفاهیم:

- **Listening Port (پورت گوش‌دهنده):** داخل Container؛
- **Published Port (پورت منتشرشده):** روی Host؛
- **DNS داخلی Compose/Swarm:** نام سرویس → IP Container.

فایروال Host و Container هر دو ممکن است روی دسترسی اثر بگذارند.

## ۷. Environment Variable و Working Directory

**Environment Variable (متغیر محیطی)** Configuration (پیکربندی) Runtime است: `DATABASE_URL`، `NODE_ENV`. در Container با `-e` یا فایل `.env` در Compose تنظیم می‌شود.

**Working Directory (مسیر کاری)** مسیر پیش‌فرض اجرای فرمان در Container است (`WORKDIR` در Dockerfile).

## ۸. Signal و Exit Code

وقتی Container متوقف می‌شود:

- **Signal:** مثلاً `SIGTERM` (درخواست توقف نرم) سپس `SIGKILL` (اجبار)؛
- **Exit Code:** `0` موفق؛ غیرصفر خطا.

```bash
docker inspect --format='{{.State.ExitCode}}' my-container
```

برای Debug، Log و Exit Code را با هم ببینید (فصل ۱۳).

## ۹. چرا Linux مهم است؟

Docker روی Linux بومی است. Windows و macOS از VM یا WSL2 برای Linux Kernel استفاده می‌کنند. بسیاری از Imageها Linux-based هستند؛ درک `bash`، `apt`/`apk` و Permission Linux ضروری است.

روی Windows:

- **WSL2 (Windows Subsystem for Linux)** محیط Linux واقعی برای Docker Desktop فراهم می‌کند؛
- مسیر فایل `\` vs `/` در Bind Mount حساس است.

## ۱۰. مثال‌های عملی

```bash
# مشاهدهٔ Process و User
id
ps -ef | head

# مشاهدهٔ Mount
mount | head

# مشاهدهٔ Interface و Port
ip addr
ss -tlnp   # یا netstat -tlnp
```

## ۱۱. خطاهای رایج مبتدی

| خطا | علت محتمل |
|-----|-----------|
| Permission denied روی Volume | UID/GID ناسازگار |
| Address already in use | Port روی Host اشغال است |
| No such file or directory | مسیر Bind Mount اشتباه |
| Container exits immediately | CMD/Entrypoint یا Config اشتباه |

## ۱۲. تمرین

1. یک Process با PID و User آن را روی Host شناسایی کنید.
2. تفاوت «پورت 3000 روی Host» و «پورت 3000 داخل Container» را با یک مثال nginx توضیح دهید.
3. چرا تغییر فایل داخل Container بدون Volume بعد از `docker rm` از بین می‌رود؟

## ۱۳. جمع‌بندی

Container بر پایهٔ Process ایزوله‌شده با Namespace و Cgroup است، نه OS مجزا. File System، User و Network هر سه در Debug روزمره نقش دارند. فصل بعد تاریخچه Docker و تفاوت Container با VM را عمیق‌تر می‌کند.

---

**قبلی:** [فهرست مجموعه](00-README.md) | **بعدی:** [Docker چیست؟](02-what-is-docker-history-and-landscape.md)
