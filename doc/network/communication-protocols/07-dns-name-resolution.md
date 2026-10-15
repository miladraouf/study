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

# ۷. DNS و تبدیل نام به IP

**هدف یادگیری:** مسیر از نام دامنه تا آدرس IP را دنبال کنید و بفهمید چرا «سایت بالا نیست» گاهی فقط DNS است.

**پیش‌نیاز:** [فصل ۶ — TCP در برابر UDP](06-tcp-vs-udp-when-to-use.md)، آشنایی با IP از [فصل ۳](03-ip-ports-sockets.md)

**خروجی پایان فصل:** بتوانید Lookup، Cache و Recordهای رایج را توضیح دهید.

**قبلی:** [TCP در برابر UDP](06-tcp-vs-udp-when-to-use.md) | **بعدی:** [HTTP](08-http-request-response.md)

---

## ۷.۱ چرا DNS؟

انسان `api.shop.example` را به یاد می‌سپارد؛ پروتکل‌های پایین‌تر به IP نیاز دارند. DNS (Domain Name System) دفترچهٔ تلفن توزیع‌شدهٔ اینترنت است.

بدون DNS باید IP خام بنویسید؛ با تغییر سرور، همهٔ Clientها می‌شکنند.

## ۷.۲ جریان سادهٔ یک Lookup

```text
برنامه / مرورگر
  → Stub Resolver سیستم‌عامل
  → Recursive Resolver (مثلاً DNS شرکت یا 8.8.8.8)
  → Root / TLD / Authoritative Name Server
  → پاسخ: IP(+ها) + TTL
  → Cache در Resolver و گاهی در Client
```

شما معمولاً فقط «نام را می‌دهید و IP می‌گیرید»؛ بقیه پشت صحنه است.

## ۷.۳ Recordهای پرکاربرد

| نوع | معنی تقریبی |
|-----|-------------|
| A | نام → IPv4 |
| AAAA | نام → IPv6 |
| CNAME | نام مستعار → نام دیگر |
| MX | میل‌سرور دامنه |
| TXT | متن آزاد (مثلاً تأیید مالکیت، SPF) |
| NS | Name Serverهای Authoritative دامنه |
| SRV | سرویس + Port (در بعضی اکوسیستم‌ها) |

برای اتصال وب، معمولاً A/AAAA (یا CNAME به آن‌ها) کافی است.

## ۷.۴ UDP و TCP در DNS

- Queryهای معمولی اغلب روی **UDP/53** می‌روند.
- اگر پاسخ بزرگ باشد و Truncate شود، Client می‌تواند با **TCP/53** دوباره بپرسد.
- DNS over HTTPS / TLS (DoH/DoT) لایهٔ امن و مسیر متفاوتی اضافه می‌کنند.

## ۷.۵ TTL و Cache؛ دوست و دشمن

TTL می‌گوید پاسخ چقدر قابل‌Cache است. پیامدها:

- TTL بالا → Lookup کمتر، ولی تغییر IP دیرتر دیده می‌شود.
- TTL پایین → Failover سریع‌تر، ولی بار Resolver بیشتر.

وقتی سرور را جابه‌جا می‌کنید و بعضی کاربران هنوز IP قدیم را می‌بینند، اغلب Cache DNS است نه «باگ اپ».

## ۷.۶ نشانه‌های مشکل DNS

| نشانه | احتمال |
|-------|--------|
| مرورگر: DNS_PROBE_FINISHED_NXDOMAIN | نام وجود ندارد / غلط |
| گاهی وصل می‌شود گاهی نه | Cache ناهماهنگ، Record چندگانه، مشکل Resolver |
| `ping` به IP OK ولی به نام نه | مشکل Name Resolution |
| فقط یک ISP مشکل دارد | Resolver یا مسیر همان شبکه |

ابزارهای رایج: `nslookup`, `dig`, `Resolve-DnsName` در PowerShell.

## ۷.۷ DNS در معماری سرویس

در Cloud و میکروسرویس:

- Service Discovery گاهی روی DNS داخلی است (`my-api.namespace.svc.cluster.local`)؛
- Load Balancer یک نام دارد و پشت آن IPها عوض می‌شوند؛
- Health و DNS باید هماهنگ باشند وگرنه ترافیک به Instance مرده می‌رود.

## ۷.۸ جمع‌بندی

- DNS نام را به IP تبدیل می‌کند؛ اولین قدم خیلی از اتصال‌هاست.
- Cache/TTL رفتار «تغییر آهسته» می‌سازد.
- عیب‌یابی را با تفکیک «نام» از «IP» شروع کنید.

**تمرین عملی:** یک دامنه را با ابزار OS Resolve کنید؛ TTL و نوع Record را ببینید. سپس همان IP را مستقیم در ابزار شبکه تست کنید.

**قبلی:** [TCP در برابر UDP](06-tcp-vs-udp-when-to-use.md) | **بعدی:** [HTTP](08-http-request-response.md)
