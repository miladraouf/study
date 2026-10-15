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

# ۳. IP، Port و Socket

**هدف یادگیری:** آدرس‌دهی Host و Process را بفهمید و Socket را به‌عنوان نقطهٔ پایانی برنامه بشناسید.

**پیش‌نیاز:** [فصل ۲ — لایه‌ها](02-osi-and-tcpip-layers.md)

**خروجی پایان فصل:** بتوانید معنی `192.168.1.10:8080` و یک Connection پنج‌تایی را توضیح دهید.

**قبلی:** [لایه‌ها](02-osi-and-tcpip-layers.md) | **بعدی:** [UDP](04-udp-datagrams.md)

---

## ۳.۱ IP Address؛ آدرس Host روی شبکه

IP (Internet Protocol) مسئول آدرس‌دهی و مسیریابی بین شبکه‌هاست.

- **IPv4:** مثلاً `203.0.113.10` — فضای محدودتر، هنوز بسیار رایج.
- **IPv6:** مثلاً `2001:db8::1` — فضای بسیار بزرگ‌تر.

انواع ذهنی مفید:

| نوع | مثال | کاربرد |
|-----|------|--------|
| Public | آدرس قابل‌مسیریابی در اینترنت | سرور عمومی |
| Private | `10.x`, `192.168.x`, `172.16–31.x` | شبکهٔ داخلی |
| Loopback | `127.0.0.1` / `::1` | همان ماشین |

> داشتن IP یعنی «این Host را در شبکه پیدا کن»؛ هنوز نمی‌گوید کدام برنامه باید جواب بدهد.

## ۳.۲ Port؛ درِ منطقی روی Host

روی یک ماشین ممکن است هم‌زمان وب‌سرور، دیتابیس و Agent مانیتورینگ اجرا شوند. Port عددی ۱۶ بیتی است (۰ تا ۶۵۵۳۵) که ترافیک را به Process درست می‌رساند.

قراردادهای آشنا (Well-known / رایج):

| Port | سرویس رایج |
|------|------------|
| 53 | DNS |
| 80 | HTTP |
| 443 | HTTPS |
| 22 | SSH |
| 3306 | MySQL (رایج) |
| 5432 | PostgreSQL (رایج) |

Ports زیر ۱۰۲۴ معمولاً Privileged هستند (بسته به OS). برنامه‌های عادی اغلب از Ephemeral Ports (موقت) برای سمت Client استفاده می‌کنند.

## ۳.۳ Socket چیست؟

Socket نقطهٔ پایانی ارتباطی در API سیستم‌عامل است. در عمل معمولاً با این ترکیب شناخته می‌شود:

```text
(Protocol, Local IP, Local Port, Remote IP, Remote Port)
```

برای TCP، یک Connection فعال با همین پنج‌تایی (5-tuple) یکتا می‌شود. به همین دلیل یک Server روی Port 443 می‌تواند هم‌زمان هزاران Client را سرو کند: سمت Server ثابت است، سمت Client (IP/Port موقت) فرق می‌کند.

مثال:

```text
Server: 203.0.113.10:443
Client A: 198.51.100.2:53122
Client B: 198.51.100.2:53123   ← همان IP کلاینت، Port متفاوت
```

## ۳.۴ Listen، Accept، Connect

مدل ذهنی TCP Server/Client:

```text
Server: bind(IP, Port) → listen → accept → read/write
Client: connect(ServerIP, ServerPort) → read/write
```

- **bind:** این Socket به این آدرس/Port محلی گره بخورد.
- **listen:** آمادهٔ پذیرش Connectionهای ورودی شو.
- **accept:** یک Connection جدید از صف بردار.
- **connect:** به Server وصل شو.

UDP معمولاً Connection به این شکل ندارد؛ `sendto` / `recvfrom` با آدرس مقصد/مبدأ کار می‌کند (جزئیات در فصل ۴).

## ۳.۵ NAT به زبان ساده

در خانه/شرکت، چند دستگاه Private از یک Public IP بیرون می‌روند. NAT (Network Address Translation) جدول نگاشت نگه می‌دارد تا پاسخ‌ها به دستگاه درست برگردند.

پیامد عملی برای توسعه‌دهنده:

- Client پشت NAT به‌راحتی بیرون می‌رود؛
- Incoming Connection مستقیم به دستگاه داخلی سخت‌تر است (نیاز به Port Forward، Tunnel، یا مکانیزم‌های خاص)؛
- در لاگ Server ممکن است خیلی از کاربران یک Public IP مشترک داشته باشند.

## ۳.۶ Localhost و «روی ماشین من کار می‌کند»

`127.0.0.1` فقط داخل همان Host دیده می‌شود. اگر سرویس فقط روی Loopback Listen کند، از ماشین دیگر قابل‌دسترسی نیست. برای دسترسی شبکه باید روی `0.0.0.0` یا IP اینترفیس مناسب Listen کنید — با آگاهی امنیتی.

## ۳.۷ جمع‌بندی

- IP → کدام Host؛ Port → کدام Process.
- Socket نقطهٔ پایانی برنامه است.
- Connectionهای TCP با 5-tuple از هم جدا می‌شوند.
- NAT و Listen Address رفتار واقعی دسترسی را شکل می‌دهند.

**تمرین فکری:** چرا دو تب مرورگر به یک سایت می‌توانند هم‌زمان باز باشند بدون اینکه پاسخ‌ها قاطی شوند؟

**قبلی:** [لایه‌ها](02-osi-and-tcpip-layers.md) | **بعدی:** [UDP](04-udp-datagrams.md)
