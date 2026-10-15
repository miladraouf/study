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

# ۱۳. WebSocket و ارتباط Realtime

**هدف یادگیری:** بفهمید WebSocket چه مشکلی از HTTP کلاسیک را حل می‌کند و کجا انتخاب درست (یا غلط) است.

**پیش‌نیاز:** [فصل ۸ — HTTP](08-http-request-response.md)، [فصل ۱۲ — HTTP/2](12-http2-multiplexing.md)

**خروجی پایان فصل:** تفاوت Request/Response، Long Polling و WebSocket را برای سناریوی Push توضیح دهید.

**قبلی:** [HTTP/2](12-http2-multiplexing.md) | **بعدی:** [REST در برابر RPC](14-rpc-vs-rest.md)

---

## ۱۳.۱ محدودیت مدل درخواست-پاسخ

با HTTP خالص، Server معمولاً وقتی حرف می‌زند که Client پرسیده باشد. برای چت، قیمت لحظه‌ای، یا اعلان:

- Polling مکرر → تأخیر و بار بیهوده؛
- Long Polling → بهتر، ولی هنوز پیچیده و پرمصرف؛
- نیاز به کانال دوطرفهٔ پایدار حس می‌شود.

## ۱۳.۲ WebSocket چیست؟

WebSocket پروتکل Application است که با یک Handshake مبتنی بر HTTP شروع می‌شود (`Upgrade`) و بعد به یک کانال دوطرفهٔ تمام‌وقت روی همان TCP (معمولاً با TLS به صورت `wss://`) تبدیل می‌شود.

```text
Client: HTTP Upgrade: websocket
Server: 101 Switching Protocols
  → از این به بعد فریم‌های WebSocket دوطرفه
```

بعد از Upgrade، دیگر مدل «یک Request = یک Response» حاکم نیست؛ هر دو طرف می‌توانند فریم بفرستند.

## ۱۳.۳ ویژگی‌های کلیدی

| ویژگی | توضیح |
|-------|--------|
| Full-duplex | هر دو سمت همزمان می‌فرستند |
| سبک بعد از Handshake | فریم‌ها نسبت به HTTP کامل کوچک‌ترند |
| Stateful connection | سرور باید اتصال‌ها را نگه دارد |
| عبور از وب رایج | معمولاً از زیرساخت HTTP/Proxyهای آشنا رد می‌شود |

## ۱۳.۴ چه زمانی خوب است؟

- UI زنده: چت، ویرایش هم‌زمان، داشبورد لحظه‌ای؛
- بازی‌های غیرحساس به فریم‌به‌فریم UDP (یا لایهٔ بالای شما)؛
- اعلان‌هایی که تأخیر کم می‌خواهند و تعداد اتصال قابل‌مدیریت است.

## ۱۳.۵ چه زمانی گزینهٔ بدتری است؟

- APIهای CRUD معمولی → HTTP/REST یا gRPC ساده‌تر است؛
- اگر فقط Server→Client لازم دارید و اکوسیستم شما SSE (Server-Sent Events) را خوب پشتیبانی می‌کند؛
- اگر مقیاس میلیون‌ها اتصال را بدون زیرساخت مناسب (Sticky، Fan-out، Backplane) هدف گرفته‌اید — هزینهٔ حافظه و مدیریت State بالاست؛
- اگر از Load Balancerهایی عبور می‌کنید که Upgrade/Idle را بد پشتیبانی می‌کنند.

## ۱۳.۶ مقایسهٔ سریع گزینه‌های Realtime

| رویکرد | مدل | نکته |
|--------|-----|------|
| Short Polling | Client مکرر می‌پرسد | ساده، ناکارآمد |
| Long Polling | Request باز می‌ماند | سازگار، متوسط |
| SSE | یک‌طرفه Server→Client روی HTTP | خوب برای اعلان |
| WebSocket | دوطرفه پایدار | انعطاف بالا |
| gRPC Streaming | Stream روی HTTP/2 | عالی سرویس‌به‌سرویس؛ در مرورگر محدودتر |
| MQTT | Pub/Sub سبک | IoT و Fan-out موضوعی |

## ۱۳.۷ نکات عملی

- همیشه روی `wss://` در محیط واقعی؛
- Heartbeat/Ping بگذارید تا Idle Timeout میانی اتصال را نکشد؛
- Reconnect با Backoff؛ پیام‌ها را Idempotent طراحی کنید؛
- احراز هویت را در Handshake یا اولین پیام صریح کنید؛
- افقی کردن نیاز به Sticky Session یا لایهٔ Pub/Sub مشترک دارد.

## ۱۳.۸ جمع‌بندی

- WebSocket کانال دوطرفهٔ طولانی‌عمر بعد از Upgrade از HTTP است.
- برای Realtime تعاملی عالی است؛ برای CRUD جایگزین HTTP نیست.
- هزینهٔ عملیاتی اتصال پایدار را در معماری ببینید.

**تمرین فکری:** برای «اعلان وضعیت سفارش به اپ موبایل»، بین Polling، SSE و WebSocket چه معیارهایی تصمیم را عوض می‌کند؟

**قبلی:** [HTTP/2](12-http2-multiplexing.md) | **بعدی:** [REST در برابر RPC](14-rpc-vs-rest.md)
