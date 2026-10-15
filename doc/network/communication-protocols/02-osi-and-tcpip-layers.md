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

# ۲. لایه‌ها: OSI و TCP/IP

**هدف یادگیری:** مشکلات شبکه را با نقشهٔ لایه‌ای جدا کنید و جای TCP، UDP، HTTP و gRPC را بدانید.

**پیش‌نیاز:** [فصل ۱ — مدل ذهنی](01-mental-model-clients-servers-packets.md)

**خروجی پایان فصل:** بتوانید بگویید هر پروتکل معروف در کدام لایه می‌نشیند و چرا لایه‌بندی مفید است.

**قبلی:** [مدل ذهنی](01-mental-model-clients-servers-packets.md) | **بعدی:** [IP، Port و Socket](03-ip-ports-sockets.md)

---

## ۲.۱ چرا لایه؟

اگر همهٔ قواعد حمل، مسیریابی، رمزنگاری و معنی پیام در یک تودهٔ درهم باشند:

- عوض کردن Wi-Fi به Ethernet کل برنامه را می‌شکند؛
- عیب‌یابی غیرممکن می‌شود؛
- استانداردسازی بین فروشنده‌ها دشوار می‌شود.

لایه‌بندی یعنی هر لایه فقط با همسایه‌اش قرارداد دارد و جزئیات پایین‌تر را پنهان می‌کند. Encapsulation (پوشش‌دهی): هر لایه Header خودش را به دادهٔ لایهٔ بالاتر اضافه می‌کند.

```text
[HTTP data]
  → + TCP header  = Segment
  → + IP header   = Packet
  → + Ethernet    = Frame
```

## ۲.۲ مدل OSI (هفت لایه) به‌عنوان نقشهٔ ذهنی

| # | لایه | سؤال اصلی | مثال |
|---|------|-----------|------|
| 7 | Application | معنی برای برنامه چیست؟ | HTTP، DNS، gRPC (از دید API) |
| 6 | Presentation | فرمت/رمزنگاری نمایش؟ | TLS اغلب اینجا/مرزی بحث می‌شود |
| 5 | Session | نشست چگونه مدیریت می‌شود؟ | مفاهیم Session (در عمل با لایه‌های دیگر قاطی) |
| 4 | Transport | تحویل end-to-end بین Processها؟ | TCP، UDP |
| 3 | Network | مسیریابی بین شبکه‌ها؟ | IP |
| 2 | Data Link | فریم روی یک لینک محلی؟ | Ethernet، Wi-Fi |
| 1 | Physical | سیگنال روی سیم/امواج؟ | کابل، رادیو |

OSI بیشتر **زبان مشترک برای حرف زدن** است تا پیاده‌سازی دقیق دنیای واقعی.

## ۲.۳ مدل TCP/IP (کاربردی‌تر)

در عمل اغلب چهار لایه می‌گویند:

| لایه TCP/IP | تقریبی OSI | مثال |
|-------------|------------|------|
| Application | 5–7 | HTTP، DNS، SMTP، gRPC |
| Transport | 4 | TCP، UDP، (QUIC گاهی اینجا بحث می‌شود) |
| Internet | 3 | IP، ICMP |
| Link | 1–2 | Ethernet، Wi-Fi |

برای کار روزمرهٔ نرم‌افزار، همین مدل کافی است.

## ۲.۴ جای پروتکل‌های این دوره

| پروتکل | لایهٔ غالب | نکته |
|--------|------------|------|
| IP | Internet / Network | آدرس‌دهی و مسیریابی Hostها |
| ICMP | Internet | عیب‌یابی (مثل پایهٔ `ping`) |
| UDP | Transport | دیتاگرام بدون اتصال |
| TCP | Transport | جریان با اتصال و Reliability |
| DNS | Application | نام → IP (معمولاً روی UDP/TCP) |
| HTTP | Application | معمولاً روی TCP؛ با HTTP/3 روی QUIC |
| TLS | بین Transport و Application | کانال امن |
| WebSocket | Application | روی HTTP Upgrade، سپس فریم دوطرفه |
| gRPC | Application | معمولاً روی HTTP/2 روی TCP (+TLS) |
| QUIC | Transport-ish روی UDP | پایهٔ HTTP/3 |

نکتهٔ مهم: **gRPC جایگزین TCP نیست.** gRPC یک پروتکل Application است که روی پشتهٔ پایین‌تر سوار می‌شود.

## ۲.۵ عیب‌یابی لایه‌ای؛ عادت طلایی

قبل از عوض کردن کد برنامه، بپرسید مشکل در کدام لایه است:

| نشانه | لایهٔ محتمل | اقدام اولیه |
|-------|-------------|-------------|
| لینک نیست / Wi-Fi قطع | Physical / Link | کابل، Adapter، AP |
| `ping` به IP شکست | Network یا پایین‌تر | مسیر، Firewall ICMP |
| به Port وصل نمی‌شود | Transport / Firewall | `telnet`/`Test-NetConnection`، Security Group |
| Certificate خطا | TLS | زنجیرهٔ Certificate، ساعت سیستم |
| 404 / JSON بد | Application | مسیر API، قرارداد پیام |

این عادت از فصل ۱۰ به بعد ابزار عملی می‌گیرد.

## ۲.۶ دام رایج: «همه چیز Layer 7 است»

در گفت‌وگوی روزمره گاهی می‌گویند «Load Balancer لایه ۷» یعنی بر اساس HTTP تصمیم می‌گیرد، نه فقط IP/Port. این اصطلاح مفید است، اما یادتان باشد HTTP خودش روی TCP/IP سوار است. لایه‌ها حذف نمی‌شوند؛ فقط نقطهٔ تصمیم بالاتر می‌رود.

## ۲.۷ جمع‌بندی

- لایه‌بندی پیچیدگی را جدا و قابل‌تعویض می‌کند.
- OSI نقشهٔ ذهنی است؛ TCP/IP مدل عملیاتی رایج.
- TCP/UDP حمل‌اند؛ HTTP/gRPC معنی برنامه‌اند.
- عیب را از پایین به بالا (یا هدفمند لایه‌ای) جدا کنید.

**تمرین فکری:** برای «اپ موبایل به API با gRPC-TLS»، از بالا به پایین زنجیرهٔ لایه‌ها را بنویسید.

**قبلی:** [مدل ذهنی](01-mental-model-clients-servers-packets.md) | **بعدی:** [IP، Port و Socket](03-ip-ports-sockets.md)
