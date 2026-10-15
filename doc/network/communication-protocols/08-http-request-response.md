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

# ۸. HTTP: Request و Response

**هدف یادگیری:** یک تبادل HTTP را از Method و URL تا Header و Body بخوانید و جایش را روی TCP بفهمید.

**پیش‌نیاز:** [فصل ۷ — DNS](07-dns-name-resolution.md)، [فصل ۵ — TCP](05-tcp-reliable-streams.md)

**خروجی پایان فصل:** بتوانید یک Request/Response نمونه را تفسیر کنید و Idempotency را در حد کاربردی بشناسید.

**قبلی:** [DNS](07-dns-name-resolution.md) | **بعدی:** [TLS و HTTPS](09-tls-and-https.md)

---

## ۸.۱ HTTP کجای پشته است؟

HTTP (Hypertext Transfer Protocol) پروتکل Application است. نسخهٔ کلاسیک روی TCP سوار می‌شود:

```text
DNS → TCP Connect → (TLS) → HTTP Request → HTTP Response
```

HTTP معنی «درخواست منبع / انجام عمل» را تعریف می‌کند؛ TCP فقط لوله‌ای قابل‌اطمینان است.

## ۸.۲ مدل Request / Response

Client یک Request می‌فرستد؛ Server یک Response برمی‌گرداند. در HTTP/1.1 روی یک Connection می‌توان چند تبادل پشت‌سرهم داشت (Keep-Alive)، ولی مدل ذهنی همان درخواست-پاسخ است.

### اسکلت Request

```http
GET /orders/42 HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer <token>

```

اجزای کلیدی:

| جزء | نقش |
|-----|-----|
| Method | عمل مورد نظر (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`, ...) |
| Path / URL | کدام منبع |
| Headers | فراداده (نوع محتوا، احراز هویت، Cache، ...) |
| Body | بدنهٔ اختیاری (در `GET` معمولاً خالی) |

### اسکلت Response

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 27

{"id":42,"status":"paid"}
```

Status Code خانوادهٔ معنی‌دار می‌سازد: `2xx` موفقیت، `4xx` خطای Client، `5xx` خطای Server.

## ۸.۳ Methodها به زبان عملی

| Method | استفادهٔ رایج | آیا معمولاً Idempotent؟ |
|--------|----------------|-------------------------|
| GET | خواندن | بله |
| PUT | جایگزینی کامل منبع | بله |
| DELETE | حذف | بله (تکرار همان نتیجهٔ منطقی) |
| POST | ایجاد / عمل سفارشی | معمولاً خیر |
| PATCH | به‌روزرسانی جزئی | بستگی دارد |

Idempotent یعنی تکرار درخواست، اثر یکسانی از نظر منطقی دارد. برای Retry امن مهم است ([فصل ۱۹](19-performance-latency-throughput.md) و طراحی API).

## ۸.۴ Headers مهم برای شروع

- `Host`: کدام Virtual Host روی این IP/Port
- `Content-Type` / `Accept`: قرارداد Body
- `Authorization`: هویت/مجوز
- `Cache-Control`, `ETag`: Caching
- `Connection: keep-alive`: نگه داشتن TCP (در HTTP/1.1 پیش‌فرض مرتبط)

## ۸.۵ Stateless بودن HTTP

هر Request از دید پروتکل مستقل است؛ Server مجبور نیست State مکالمه را در خود HTTP نگه دارد. Session با Cookie، Token، یا ذخیرهٔ سمت Server روی کلیدهای همراه Request ساخته می‌شود.

این طراحی مقیاس‌پذیری افقی را ساده‌تر می‌کند، ولی مسئولیت State را به لایهٔ بالاتر می‌دهد.

## ۸.۶ REST روی HTTP (اشاره)

خیلی از APIها سبک REST دارند: منابع با URL، عمل با Method، بازنمایی با JSON. REST یک سبک معماری است نه خود پروتکل. مقایسه با RPC در [فصل ۱۴](14-rpc-vs-rest.md).

## ۸.۷ محدودیت HTTP/1.1 که بعداً مهم می‌شود

- یک Connection اغلب یک Request در پرواز (بدون Pipeline پیچیده) → نیاز به چند Connection موازی؛
- Headerها متنی و تکراری → Overhead؛
- برای Realtime دوطرفهٔ طولانی، مدل درخواست-پاسخ کافی نیست → WebSocket یا Streaming.

HTTP/2 این‌ها را بهتر می‌کند ([فصل ۱۲](12-http2-multiplexing.md)).

## ۸.۸ جمع‌بندی

- HTTP قرارداد Application برای Request/Response است.
- Method، Status، Header و Body زبان مشترک وب/API هستند.
- روی TCP (و با HTTPS روی TLS) سوار می‌شود.
- Stateless بودن مقیاس را آسان و مدیریت Session را صریح می‌کند.

**تمرین عملی:** با مرورگر DevTools یا `curl -v` یک درخواست بزنید و خط Status و سه Header مهم را نام ببرید.

**قبلی:** [DNS](07-dns-name-resolution.md) | **بعدی:** [TLS و HTTPS](09-tls-and-https.md)
