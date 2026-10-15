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

# پروتکل‌های ارتباطی؛ از صفر تا Expert

وقتی دو برنامه با هم حرف می‌زنند — مرورگر با سرور، میکروسرویس با میکروسرویس، بازی با Matchmaking — توافقی دربارهٔ **چگونه** داده رد و بدل شود لازم است. آن توافق را Protocol (پروتکل) می‌نامیم. این مجموعه از مدل ذهنی Packet و لایه‌ها شروع می‌کند و تا TCP، UDP، HTTP، TLS، WebSocket، gRPC و انتخاب آگاهانهٔ پشته در معماری واقعی پیش می‌رود.

سؤال محوری شما احتمالاً این است:

> TCP چیست؟ UDP کجا بهتر است؟ gRPC دقیقاً روی چه چیزی سوار است و چرا بعضی‌ها REST را رها می‌کنند؟

پاسخ کوتاه: لایه‌ها را جدا ببینید. UDP و TCP در لایهٔ Transport (حمل) هستند؛ HTTP و gRPC معمولاً روی TCP (یا گاهی QUIC) سوار می‌شوند. جزئیات، دامنه‌ها و انتخاب درست در فصل‌ها می‌آید.

> Protocol قرارداد مشترک است؛ بدون آن، بایت‌ها فقط نویز روی سیم هستند.

## ۱. موضوع در یک نگاه

| عبارت | معنی روزمره |
|--------|-------------|
| Protocol | قواعد توافق‌شده برای فرمت، ترتیب و معنی پیام‌ها |
| Packet / Datagram | واحد کوچک داده روی شبکه |
| Port | شمارهٔ درِ منطقی روی یک Host برای رسیدن به یک Process |
| Socket | نقطهٔ پایانی ارتباط در برنامه (`IP + Port + Protocol`) |
| TCP | جریان قابل‌اطمینان، مرتب، با اتصال |
| UDP | دیتاگرام سبک؛ بدون تضمین تحویل/ترتیب |
| HTTP | پروتکل Application برای Request/Response روی وب |
| TLS | لایهٔ رمزنگاری و احراز هویت روی کانال |
| gRPC | RPC مدرن روی HTTP/2 با Protobuf |
| Latency / Throughput | تأخیر یک پیام در برابر حجم در واحد زمان |

جریان ذهنی یک ارتباط معمولی وب:

```text
برنامه (HTTP / gRPC / WebSocket)
  → امنیت کانال (TLS)
  → حمل (TCP یا QUIC)
  → شبکه (IP)
  → لینک فیزیکی / Wi-Fi / Ethernet
```

## ۲. دامنه و مرز مجموعه

**داخل دامنه:**

- مدل ذهنی Client/Server، Packet، Connection؛
- مدل لایه‌ای OSI و TCP/IP به‌عنوان نقشهٔ ذهنی؛
- IP، Port، Socket؛
- UDP و TCP (شامل Handshake، Reliability، Flow/Congestion در سطح کاربردی تا پیشرفته)؛
- DNS، HTTP/1.1، HTTP/2، TLS/HTTPS؛
- WebSocket و ارتباط‌های طولانی‌عمر؛
- REST در برابر RPC؛
- gRPC و Protocol Buffers؛
- مرور Messaging Protocols مثل MQTT و AMQP؛
- Proxy، Load Balancer، Connection Pool؛
- امنیت کانال، تهدیدهای رایج و سخت‌سازی در سطح دفاعی؛
- Latency، Throughput و انتخاب پشته؛
- QUIC / HTTP/3 و الگوهای مدرن؛
- آزمایش دست‌به‌کیبورد، واژه‌نامه و چک‌لیست.

**عمداً خارج از دامنه (جز ارجاع کوتاه):**

- جزئیات سخت‌افزاری PHY و طراحی ASIC؛
- پیاده‌سازی کرنل TCP از صفر یا نوشتن Stack شبکه؛
- بهره‌برداری تهاجمی / Exploit و حملهٔ عملیاتی؛
- آموزش کامل Kubernetes یا Service Mesh به‌عنوان دورهٔ مستقل (فقط ارجاع معماری پروتکل)؛
- رمزنگاری ریاضی عمیق (فقط مفاهیم لازم برای TLS).

پیش‌فرض مخاطب: با مفهوم «برنامه روی شبکه حرف می‌زند» آشنا هستید. فرض نمی‌کنیم قبلاً Networking خوانده‌اید.

## ۳. پیش‌نیازها

- آشنایی سطحی با حداقل یک زبان برنامه‌نویسی (برای فهم مثال‌ها)؛
- دانستن اینکه مرورگر آدرس مثل `https://example.com` را باز می‌کند؛
- دسترسی به ترمینال برای فصل‌های آزمایشی (اختیاری اما توصیه‌شده)؛
- اختیاری: تجربهٔ کار با API یا میکروسرویس — اگر ندارید، از مبانی شروع کنید.

## ۴. نقشهٔ فصل‌ها

### Foundations (مبانی)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 01 | [مدل ذهنی: Client، Server، Packet](01-mental-model-clients-servers-packets.md) | می‌گویید ارتباط شبکه‌ای اساساً چه چیزی است |
| 02 | [لایه‌ها: OSI و TCP/IP](02-osi-and-tcpip-layers.md) | هر مشکل را به لایهٔ درست نسبت می‌دهید |
| 03 | [IP، Port و Socket](03-ip-ports-sockets.md) | آدرس‌دهی و نقطهٔ پایانی برنامه را توضیح می‌دهید |
| 04 | [UDP: دیتاگرام سبک](04-udp-datagrams.md) | رفتار UDP و موارد استفادهٔ طبیعی‌اش را می‌شناسید |
| 05 | [TCP: جریان قابل‌اطمینان](05-tcp-reliable-streams.md) | Handshake، ترتیب و Reliability را شهودی فهمیده‌اید |
| 06 | [TCP در برابر UDP؛ کی کدام؟](06-tcp-vs-udp-when-to-use.md) | برای سناریوی واقعی یکی را با دلیل انتخاب می‌کنید |

خروجی سطح: تفاوت لایه‌ها، Socket، TCP و UDP را بدون ترس توضیح می‌دهید.

### Daily Use (استفادهٔ روزمره)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 07 | [DNS و تبدیل نام به IP](07-dns-name-resolution.md) | مسیر از نام دامنه تا آدرس را دنبال می‌کنید |
| 08 | [HTTP: Request و Response](08-http-request-response.md) | یک تبادل HTTP را از Header تا Body می‌خوانید |
| 09 | [TLS و HTTPS](09-tls-and-https.md) | نقش رمزنگاری کانال و Certificate را می‌گویید |
| 10 | [ابزار روزمره و اشتباهات رایج](10-everyday-tools-and-mistakes.md) | با ابزار ساده عیب را لایه به لایه جدا می‌کنید |

خروجی سطح: مسیر معمول وب (`DNS → TCP → TLS → HTTP`) را end-to-end می‌فهمید.

### Intermediate (میانی)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 11 | [داخل TCP: Flow و Congestion](11-tcp-internals-flow-congestion.md) | کندی/قطع را از زاویهٔ کنترل جریان و ازدحام می‌بینید |
| 12 | [HTTP/2 و Multiplexing](12-http2-multiplexing.md) | چرا HTTP/2 برای موازی‌سازی بهتر است را توضیح می‌دهید |
| 13 | [WebSocket و ارتباط Realtime](13-websocket-realtime.md) | برای Push دوطرفهٔ طولانی‌عمر انتخاب درست می‌کنید |
| 14 | [REST در برابر RPC](14-rpc-vs-rest.md) | سبک API را بر اساس نیاز انتخاب می‌کنید |
| 15 | [gRPC و Protocol Buffers](15-grpc-and-protobuf.md) | gRPC را روی HTTP/2 جای می‌دهید و Stub می‌فهمید |
| 16 | [Messaging: MQTT و AMQP در یک نگاه](16-messaging-mqtt-amqp-overview.md) | صف/Pub-Sub را از Request/Response جدا می‌کنید |

خروجی سطح: پشتهٔ Application مدرن (HTTP/2، WebSocket، gRPC، Messaging) را نقشه‌برداری می‌کنید.

### Advanced (پیشرفته)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 17 | [Proxy، Load Balancer و Connection Pool](17-proxy-lb-connection-pooling.md) | مسیر ترافیک و هزینهٔ اتصال را طراحی می‌کنید |
| 18 | [امنیت کانال و سخت‌سازی دفاعی](18-security-threats-and-hardening.md) | تهدیدهای رایج را می‌شناسید و کنترل دفاعی می‌گذارید |
| 19 | [Latency، Throughput و کارایی](19-performance-latency-throughput.md) | گلوگاه را بین شبکه، پروتکل و برنامه تفکیک می‌کنید |
| 20 | [چارچوب تصمیم: کدام پروتکل؟](20-choosing-protocol-decision-framework.md) | برای معماری جدید پشته را آگاهانه برمی‌گزینید |

خروجی سطح: طراحی و عیب‌یابی در سطح سیستم، نه فقط «دانستن اسم پروتکل».

### Expert (خبره)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 21 | [QUIC، HTTP/3 و پشته‌های مدرن](21-quic-http3-and-modern-stacks.md) | آیندهٔ حمل روی UDP/QUIC را در معماری جا می‌دهید |
| 22 | [آزمایش‌های دست‌به‌کیبورد](22-hands-on-labs.md) | سناریوها را خودتان مشاهده و اندازه‌گیری می‌کنید |
| 23 | [واژه‌نامه و چک‌لیست‌ها](23-glossary-and-checklists.md) | مرجع فشرده برای مرور و کار روزانه دارید |

خروجی سطح: می‌توانید یک سرویس را از Transport تا Application طراحی، مقایسه، امن و اندازه‌گیری کنید.

## ۵. ترتیب پیشنهادی مطالعه

1. فصل‌های 01 تا 06 را پشت سر هم بخوانید؛ این‌ها زیربنای همه چیزند.
2. 07 تا 10 را قبل از کار واقعی با API/وب تمام کنید.
3. اگر با میکروسرویس یا Backend کار می‌کنید، 14 و 15 را زودتر عمیق کنید.
4. فصل‌های Advanced را وقتی یک سیستم واقعی دارید بخوانید تا مثال‌های ذهنی‌تان زنده شود.
5. فصل 22 را موازی با یادگیری انجام دهید؛ فقط در انتها نگذارید.

## ۶. خروجی نهایی مجموعه

پس از اتمام مسیر می‌توانید:

- تفاوت TCP و UDP را با سناریو توضیح دهید؛
- مسیر یک Request وب را لایه به لایه شرح دهید؛
- بگویید gRPC روی چه چیزی سوار است و کی REST کافی است؛
- بین WebSocket، gRPC Streaming و صف پیام انتخاب کنید؛
- عیب شبکه را با ابزار ساده و تفکر لایه‌ای جدا کنید؛
- برای یک سرویس جدید، پشتهٔ پروتکل را با دلیل پیشنهاد دهید.

**شروع:** [فصل ۱ — مدل ذهنی](01-mental-model-clients-servers-packets.md)
