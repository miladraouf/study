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

# ۴. UDP: دیتاگرام سبک

**هدف یادگیری:** رفتار UDP را بشناسید و بفهمید چرا «سبک بودن» هم قدرت است هم مسئولیت.

**پیش‌نیاز:** [فصل ۳ — IP، Port و Socket](03-ip-ports-sockets.md)

**خروجی پایان فصل:** بتوانید بگویید UDP چه چیزی را تضمین نمی‌کند و کجا انتخاب طبیعی است.

**قبلی:** [IP، Port و Socket](03-ip-ports-sockets.md) | **بعدی:** [TCP](05-tcp-reliable-streams.md)

---

## ۴.۱ ایدهٔ مرکزی

UDP (User Datagram Protocol) پیام‌های مستقل به نام Datagram می‌فرستد. مدل ذهنی:

> پاکت را در صندوق بینداز و برو. پست ممکن است گم کند، دیر برساند، یا دو پاکت را جابه‌جا تحویل دهد.

UDP عمداً کم‌کار است تا سریع و ساده بماند.

## ۴.۲ چه چیزی داخل UDP هست؟

Header UDP بسیار کوچک است: Port مبدأ، Port مقصد، طول، Checksum (جمع‌آزمایی). خبری از:

- شمارهٔ ترتیب (Sequence Number)؛
- ACK؛
- کنترل ازدحام داخلی مثل TCP؛
- اتصال پایدار end-to-end در خود پروتکل.

پس «سبک» یعنی Overhead کمتر و منطق کمتر در لایهٔ Transport.

## ۴.۳ چه تضمینی ندارد؟

| ویژگی | وضعیت در UDP |
|-------|----------------|
| Delivery (تحویل) | تضمین نیست؛ ممکن است گم شود |
| Ordering (ترتیب) | تضمین نیست |
| Duplication | ممکن است تکراری برسد |
| Congestion Control | در خود UDP نیست |
| Connection State | معمولاً Stateless از دید Transport |

اگر برنامه به این‌ها نیاز دارد، باید خودش بسازد — یا از پروتکل بالاتر/دیگر استفاده کند.

## ۴.۴ اندازه و Fragmentation

Datagram اگر از MTU مسیر بزرگ‌تر باشد، در لایهٔ IP ممکن است Fragment شود. Fragment گم‌شده = کل دیتاگرام از دست می‌رود. در طراحی عملی:

- پیام‌های UDP را نسبتاً کوچک نگه دارید؛
- فرض نکنید «اگر فرستادم، رسیده»؛
- برای دادهٔ بزرگ، Protocol سطح بالاتر با Chunking طراحی کنید.

## ۴.۵ موارد استفادهٔ طبیعی

UDP وقتی می‌درخشد که **تأخیر و سادگی** مهم‌تر از تحویل کامل هر بایت باشد، یا وقتی پروتکل بالاتر Reliability را هوشمندانه مدیریت می‌کند:

| حوزه | چرا UDP؟ |
|------|----------|
| DNS Queryهای کوتاه | درخواست/پاسخ کوچک، سریع |
| VoIP / ویدیو زنده | فریم قدیمی بی‌ارزش است؛ تأخیر بدتر از حذف است |
| Gaming realtime | وضعیت تازه مهم‌تر از Packet قدیمی |
| Telemetry پرحجم | گاهی از دست رفتن نمونه‌ها قابل‌تحمل است |
| QUIC (پایهٔ HTTP/3) | روی UDP سوار می‌شود ولی Reliability را خودش می‌سازد |

## ۴.۶ Broadcast و Multicast (اشاره)

UDP در شبکه‌های محلی راحت‌تر با الگوهای یک‌به‌چند کار می‌کند (بسته به پیکربندی شبکه). TCP ذاتاً یک جریان نقطه‌به‌نقطه است. برای Discovery سرویس‌ها در LAN گاهی UDP دیده می‌شود.

## ۴.۷ امنیت و فیلتر

چون UDP بدون Handshake است، جعل Source و سیل ترافیک برای بعضی سناریوها ساده‌تر است (مثلاً بحث‌های Reflection/Amplification در سطح زیرساخت). پیام عملی برای توسعه‌دهنده:

- ورودی UDP را Validate کنید؛
- Rate Limit بگذارید؛
- هرگز به Payload خام اعتماد نکنید.

جزئیات دفاعی بیشتر در [فصل ۱۸](18-security-threats-and-hardening.md).

## ۴.۸ جمع‌بندی

- UDP = دیتاگرام سبک، بدون اتصال و بدون تضمین تحویل/ترتیب.
- سادگی‌اش هزینه را به برنامه یا پروتکل بالاتر منتقل می‌کند.
- برای Realtime، Query کوتاه، یا پایه‌ای مثل QUIC عالی است.
- برای انتقال فایل قابل‌اطمینانِ خام، معمولاً انتخاب اول نیست.

**تمرین فکری:** اگر در یک بازی آنلاین یک Packet موقعیت بازیکن گم شود، بهتر است Retransmit شود یا با Packet بعدی تازه جایگزین شود؟ چرا؟

**قبلی:** [IP، Port و Socket](03-ip-ports-sockets.md) | **بعدی:** [TCP](05-tcp-reliable-streams.md)
