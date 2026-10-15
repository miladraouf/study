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

# ۱۱. داخل TCP: Flow و Congestion

**هدف یادگیری:** کندی و قطع‌های مرموز TCP را از زاویهٔ Window، از دست رفتن Packet و کنترل ازدحام ببینید.

**پیش‌نیاز:** [فصل ۵ — TCP](05-tcp-reliable-streams.md)، [فصل ۱۰ — ابزار](10-everyday-tools-and-mistakes.md)

**خروجی پایان فصل:** تفاوت Flow Control و Congestion Control را بگویید و چند علامت عملی را تفسیر کنید.

**قبلی:** [ابزار و اشتباهات](10-everyday-tools-and-mistakes.md) | **بعدی:** [HTTP/2](12-http2-multiplexing.md)

---

## ۱۱.۱ دو ترمز متفاوت

| مفهوم | مراقب کیست؟ | اگر نادیده گرفته شود |
|-------|-------------|----------------------|
| Flow Control | گیرندهٔ مقابل | Buffer گیرنده Overflow می‌شود |
| Congestion Control | شبکهٔ مشترک | صف Routerها می‌ترکد؛ Loss بیشتر |

هر دو باعث می‌شوند فرستنده «آهسته‌تر» شود، ولی ریشه فرق دارد.

## ۱۱.۲ Receive Window (جریان)

گیرنده اعلام می‌کند چقدر فضای خالی دارد (Window). اگر برنامهٔ گیرنده داده‌ها را از Socket نخواند، Window کوچک می‌شود و فرستنده متوقف می‌شود — حتی اگر شبکه سالم باشد.

علامت ذهنی: CPU گیرنده مشغول، یا Consumer کند، یا Backpressure در Application.

## ۱۱.۳ Congestion Window و Loss

فرستنده علاوه بر Window گیرنده، یک محدودیت درونی برای پر نکردن اینترنت دارد. وقتی Packet گم می‌شود (یا علامت ECN می‌آید)، معمولاً نرخ ارسال کم می‌شود و بعد دوباره رشد می‌کند.

الگوریتم‌های معروف (نام برای آشنایی): Reno، CUBIC، BBR. جزئیات ریاضی لازم نیست؛ پیام عملی:

- روی لینک Lossی، Throughput فرو می‌ریزد و Latency jitter زیاد می‌شود؛
- Wireless شلوغ می‌تواند شبیه «سرور کند» به نظر برسد.

## ۱۱.۴ RTT، RTO و حس «Hang»

TCP برای Retransmit به RTT اندازه‌گیری‌شده تکیه می‌کند. اگر ACK دیر بیاید، Retransmission Timeout (RTO) می‌زند. برای کاربر:

- یک Loss کوچک روی RTT بالا = مکث قابل‌حس؛
- Timeoutهای اپ باید از این رفتار آگاه باشند وگرنه Retry همزمان طوفان می‌سازد.

## ۱۱.۵ Nagle، Delayed ACK و پیام‌های کوچک

الگوریتم Nagle سعی می‌کند پیام‌های خیلی کوچک را جمع کند تا Overhead کم شود. در تعامل با Delayed ACK گاهی Latency اضافه برای چت‌های کوچک ایجاد می‌کند.

در سیستم‌های Latency-sensitive گاهی `TCP_NODELAY` زده می‌شود — با آگاهی از Trade-off ترافیک بیشتر.

## ۱۱.۶ Keepalive و اتصال‌های بیکار

TCP Keepalive می‌تواند اتصال‌های مرده را دیر تشخیص دهد؛ خیلی سیستم‌ها Keepalive سطح Application یا Proxy Idle Timeout دارند. علامت رایج:

> هر از گاهی اولین Request بعد از Idle می‌میرد، دومی زنده است.

اغلب Idle Timeout میانی (LB/NAT/Firewall) کوتاه‌تر از انتظار شماست.

## ۱۱.۷ TIME_WAIT و تعداد اتصال

بعد از بستن، سمتی در `TIME_WAIT` می‌ماند. در Clientهایی که اتصال کوتاه زیاد باز/بسته می‌کنند، ممکن است Ephemeral Ports ته بکشد. راه‌حل‌های سالم‌تر:

- Connection Pool / Keep-Alive؛
- HTTP/2 Multiplexing؛
- بازطراحی الگوی اتصال کوتاه پرتعداد.

## ۱۱.۸ Head-of-Line Blocking در TCP

اگر یک Segment گم شود، بایت‌های بعدی حتی اگر رسیده باشند تا بازیابی آن به برنامه تحویل داده نمی‌شوند. روی یک Connection شلوغ (مثلاً HTTP/2 با صد Stream)، یک Loss می‌تواند همه را معطل کند. یکی از انگیزه‌های QUIC همین است.

## ۱۱.۹ جمع‌بندی

- Flow = ترمز گیرنده؛ Congestion = ترمز شبکه.
- Loss و RTT بالا رفتار TCP را «کند و پرمکث» می‌کنند.
- Idle Timeout، TIME_WAIT و Nagle منابع عیب‌های غیرشهودی‌اند.
- برای مقیاس اتصال، کمتر Connect/Close کنید.

**تمرین فکری:** API شما هر Request یک TCP جدید باز می‌کند. با ۱۰ برابر شدن RPS کدام منابع زودتر تمام می‌شوند: CPU منطق کسب‌وکار یا Ports/Handshake؟

**قبلی:** [ابزار و اشتباهات](10-everyday-tools-and-mistakes.md) | **بعدی:** [HTTP/2](12-http2-multiplexing.md)
