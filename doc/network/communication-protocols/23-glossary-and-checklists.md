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

# ۲۳. واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرجع فشرده برای مرور سریع و کار روزانه.

**پیش‌نیاز:** هیچ؛ به‌عنوان برگهٔ تقلب بعد از مطالعه یا حین عیب‌یابی.

**خروجی پایان فصل:** بتوانید اصطلاحات اصلی را در یک جمله تعریف کنید و با چک‌لیست‌ها کار کنید.

**قبلی:** [آزمایش‌ها](22-hands-on-labs.md) | **بعدی:** [فهرست مجموعه](00-README.md)

---

## ۲۳.۱ واژه‌نامه فشرده

| اصطلاح | تعریف یک‌خطی |
|--------|----------------|
| Protocol | قرارداد فرمت، معنی و ترتیب پیام‌ها |
| Packet | واحد داده در لایهٔ شبکه |
| Datagram | پیام مستقل UDP |
| Segment | واحد دادهٔ TCP روی سیم |
| Socket | نقطهٔ پایانی ارتباط در OS/برنامه |
| Port | شمارهٔ منطقی مقصد/مبدأ روی Host |
| TCP | حمل جریان‌محور، قابل‌اطمینان، با اتصال |
| UDP | حمل دیتاگرام‌محور، سبک، بدون تضمین تحویل |
| Handshake | مراحل توافق اولیه اتصال (مثل SYN) |
| ACK | تأیید دریافت |
| RTT | زمان رفت‌وبرگشت تقریبی |
| Flow Control | ترمز برای غرق نشدن گیرنده |
| Congestion Control | ترمز برای حفظ سلامت شبکه |
| DNS | تبدیل نام به آدرس |
| HTTP | پروتکل Request/Response وب/API |
| TLS | لایهٔ امن‌سازی کانال |
| HTTPS | HTTP روی TLS |
| HTTP/2 | HTTP با Multiplexing باینری روی TCP |
| HTTP/3 | HTTP روی QUIC/UDP |
| QUIC | حمل مدرن Streamدار و رمزشده روی UDP |
| WebSocket | کانال دوطرفه بعد از Upgrade از HTTP |
| RPC | فراخوانی رویهٔ راه دور |
| REST | سبک API منبع‌محور روی HTTP |
| gRPC | چارچوب RPC روی HTTP/2 با Protobuf |
| Protobuf | IDL و سریال‌سازی باینری قرارداد‌محور |
| MQTT | Pub/Sub سبک؛ رایج در IoT |
| AMQP | پروتکل Messaging سازمانی غنی‌تر |
| Reverse Proxy | نمایندهٔ ورودی جلوی سرویس‌ها |
| Load Balancer | توزیع ترافیک بین Instanceها |
| Connection Pool | نگه‌داشتن اتصال‌های گرم برای استفادهٔ مجدد |
| mTLS | احراز هویت دوطرفه با Certificate |
| Latency | تأخیر یک عملیات |
| Throughput | حجم/تعداد کار در واحد زمان |
| Idempotent | تکرار درخواست اثر منطقی یکسان دارد |
| Head-of-Line Blocking | گیر کردن پشت یک آیتم معطل‌شده |

## ۲۳.۲ چک‌لیست عیب‌یابی لایه‌ای

- [ ] نام Resolve می‌شود؟
- [ ] به IP/مسیر می‌رسم؟
- [ ] Port باز است و Connect می‌شود؟
- [ ] TLS/Certificate سالم است؟
- [ ] Status/کد Application چیست؟
- [ ] Timeout کدام لایه زودتر زد؟
- [ ] آیا فقط از یک شبکه/DNS مشکل است؟

## ۲۳.۳ چک‌لیست طراحی سرویس جدید

- [ ] Clientها کیستند و چه محدودیت پروتکلی دارند؟
- [ ] همزمان یا ناهمزمان؟
- [ ] پشتهٔ لبه و پشتهٔ داخلی جدا تصمیم گرفته شد؟
- [ ] TLS (و در صورت نیاز mTLS) مشخص است؟
- [ ] قرارداد Schema/OpenAPI/Proto مالک دارد؟
- [ ] Timeout، Retry، Idempotency نوشته شده؟
- [ ] LB/Proxy از HTTP نسخه/ gRPC پشتیبانی می‌کند؟
- [ ] متریک‌های Latency و Error Rate تعریف شده؟

## ۲۳.۴ چک‌لیست انتخاب سریع

| اگر ... | آن‌گاه ... |
|---------|------------|
| API عمومی وب/موبایل | HTTPS + REST/JSON |
| سرویس داخلی تایپی + Stream | gRPC |
| UI دوطرفه زنده | WebSocket (`wss`) |
| کار بعداً انجام شود | صف / Pub-Sub |
| IoT سبک | MQTT |
| فقط تازگی فریم مهم است | پشتهٔ Realtime روی UDP (نه خام‌کاری بی‌برنامه) |

## ۲۳.۵ مسیر مرور ۳۰ دقیقه‌ای

1. [مدل ذهنی](01-mental-model-clients-servers-packets.md) + [لایه‌ها](02-osi-and-tcpip-layers.md)
2. [TCP در برابر UDP](06-tcp-vs-udp-when-to-use.md)
3. [HTTP](08-http-request-response.md) + [TLS](09-tls-and-https.md)
4. [gRPC](15-grpc-and-protobuf.md)
5. [چارچوب تصمیم](20-choosing-protocol-decision-framework.md)

## ۲۳.۶ جمع‌بندی مجموعه

پروتکل‌ها لایه‌لایه‌اند: IP راه را پیدا می‌کند، TCP/UDP/QUIC حمل می‌کنند، TLS کانال را امن می‌کند، و HTTP/gRPC/WebSocket/Messaging معنی برنامه را می‌سازند. تسلط یعنی جای هر قطعه را دانستن و برای هر سناریو ترکیب درست را انتخاب کردن — نه حفظ کردن همهٔ RFCها.

**قبلی:** [آزمایش‌ها](22-hands-on-labs.md) | **بعدی:** [فهرست مجموعه](00-README.md)
