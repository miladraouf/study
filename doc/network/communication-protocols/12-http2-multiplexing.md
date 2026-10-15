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

# ۱۲. HTTP/2 و Multiplexing

**هدف یادگیری:** بفهمید HTTP/2 چگونه چند Request موازی را روی یک Connection می‌برد و چرا برای gRPC مهم است.

**پیش‌نیاز:** [فصل ۸ — HTTP](08-http-request-response.md)، [فصل ۱۱ — داخل TCP](11-tcp-internals-flow-congestion.md)

**خروجی پایان فصل:** Multiplexing، Stream و تفاوت با HTTP/1.1 را توضیح دهید.

**قبلی:** [داخل TCP](11-tcp-internals-flow-congestion.md) | **بعدی:** [WebSocket](13-websocket-realtime.md)

---

## ۱۲.۱ درد HTTP/1.1

در مدل رایج HTTP/1.1:

- برای موازی‌سازی، مرورگر چند TCP Connection به یک Host باز می‌کند؛
- Headerهای متنی تکراری Overhead دارند؛
- صف‌شدن Requestها روی یک Connection ناکارآمد است.

نتیجه: Handshakeهای بیشتر، Slow Startهای بیشتر، مصرف منابع بیشتر.

## ۱۲.۲ ایدهٔ HTTP/2

HTTP/2 روی همان مدل معنایی Request/Response می‌ماند، ولی حمل را عوض می‌کند:

- **Binary Framing:** پیام‌ها فریم باینری می‌شوند نه متن خط‌به‌خط.
- **Multiplexing:** چند Stream مستقل روی یک TCP Connection.
- **Header Compression (HPACK):** تکرار Header کم می‌شود.
- **Server Push** (کم‌استفاده‌تر امروز): سرور می‌تواند منابع را پیش‌گیرانه بفرستد.

```text
یک TCP(+TLS)
  ├─ Stream 1: GET /style.css
  ├─ Stream 3: GET /app.js
  └─ Stream 5: POST /api/cart
```

شناسه‌های Stream فرد/زوج قرارداد دارند؛ فعلاً فقط بدانید چند گفتگو هم‌زمان روی یک لوله است.

## ۱۲.۳ چرا برای API و gRPC مهم است؟

gRPC معمولاً روی HTTP/2 سوار است چون:

- می‌تواند چند RPC موازی روی یک Connection داشته باشد؛
- Streaming دوطرفه روی Stream طبیعی‌تر است؛
- Overhead اتصال کمتر از «یک TCP per Request» است.

بدون درک HTTP/2، gRPC مثل جادو به نظر می‌رسد؛ با آن، فقط یک مصرف‌کنندهٔ خوب از قابلیت‌های حمل است.

## ۱۲.۴ محدودیت باقی‌مانده: HOL در TCP

Multiplexing لایهٔ HTTP را از Head-of-Line Blocking سطح HTTP/1 آزاد می‌کند، ولی اگر یک Packet TCP گم شود، همهٔ Streamهای همان Connection ممکن است معطل شوند. HTTP/3/QUIC این را در لایهٔ حمل بهتر حل می‌کند.

## ۱۲.۵ نکات عملیاتی

- Proxyها و Load Balancerها باید HTTP/2 را درست پشتیبانی کنند (به‌خصوص gRPC: اغلب نیاز به تنظیمات صریح).
- یک Connection خراب = تأثیر روی چند Request همزمان.
- مشاهدهٔ Debug سخت‌تر از متن خام HTTP/1 است؛ ابزار تخصصی یا لاگ سطح Proxy لازم است.
- بین Client و LB ممکن است HTTP/2 باشد و بین LB و App هنوز HTTP/1.1 — معماری را صریح کنید.

## ۱۲.۶ جمع‌بندی

- HTTP/2 = همان معنای HTTP، حمل کاراتر با Streamهای موازی.
- تعداد Connection لازم را کم می‌کند و برای gRPC زیرساخت است.
- هنوز روی TCP از Loss آسیب می‌بیند؛ نسل بعد QUIC است.

**تمرین فکری:** اگر Client شما محدود به ۶ اتصال HTTP/1.1 باشد و ۱۰۰ Asset کوچک بخواهد، HTTP/2 چه چیزی را کم می‌کند: تعداد کل بایت‌های مفید، یا زمان انتظار صف و Handshake؟

**قبلی:** [داخل TCP](11-tcp-internals-flow-congestion.md) | **بعدی:** [WebSocket](13-websocket-realtime.md)
