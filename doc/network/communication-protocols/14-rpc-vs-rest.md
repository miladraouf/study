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

# ۱۴. REST در برابر RPC

**هدف یادگیری:** تفاوت سبک منبع‌محور (REST روی HTTP) و فراخوانی رویهٔ راه دور (RPC) را برای طراحی API بفهمید.

**پیش‌نیاز:** [فصل ۸ — HTTP](08-http-request-response.md)

**خروجی پایان فصل:** برای یک سرویس جدید بگویید چرا REST یا RPC (مثل gRPC) مناسب‌تر است.

**قبلی:** [WebSocket](13-websocket-realtime.md) | **بعدی:** [gRPC و Protobuf](15-grpc-and-protobuf.md)

---

## ۱۴.۱ دو مدل ذهنی برای API

### REST-ish / Resource-oriented

- دنیا را به **منابع** می‌بینید: `/orders/42`
- عمل‌ها تا حد ممکن با Methodهای HTTP معنی می‌شوند
- بازنمایی رایج: JSON
- Cache و اکوسیستم وب طبیعی‌تر است

### RPC (Remote Procedure Call)

- دنیا را به **تابع/متد** می‌بینید: `CreateOrder(request) → response`
- قرارداد صریح متد و نوع پارامتر
- تمرکز روی عمل، نه لزوماً منبع و Method HTTP

هیچ‌کدام «درست مطلق» نیستند؛ قرارداد و اکوسیستم فرق می‌کند.

## ۱۴.۲ مقایسهٔ عملی

| معیار | REST روی HTTP+JSON | RPC (مثلاً gRPC) |
|-------|--------------------|------------------|
| خوانایی انسانی روی سیم | بالا | پایین‌تر (باینری) |
| قرارداد تایپی قوی | اختیاری (OpenAPI) | معمولاً اول‌کلاس (Protobuf) |
| مرورگر / عمومی وب | عالی | نیاز به Gateway یا gRPC-Web |
| عملکرد و حجم پیام | متوسط | معمولاً بهتر |
| Streaming | محدودتر | قوی (در gRPC) |
| ابزار Debug خام | `curl` ساده | نیاز به ابزار/Reflection |
| مدل ذهنی تیم وب | آشنا | آشنا برای Backendهای RPC |

## ۱۴.۳ دام: REST فقط یعنی JSON روی HTTP

خیلی APIها «REST» نامیده می‌شوند ولی در عمل RPC با URL هستند:

```http
POST /api/createOrder
POST /api/cancelOrder
```

این لزوماً بد نیست؛ فقط برچسب را با واقعیت قاطی نکنید. طراحی منبع‌محور واقعی بیشتر شبیه این است:

```http
POST /orders
POST /orders/42/cancellation
```

## ۱۴.۴ چه زمانی REST را انتخاب کنید؟

- API عمومی برای طیف وسیع Client (وب، موبایل، شریک خارجی)؛
- نیاز به Cache HTTP، CDN، و ابزار استاندارد وب؛
- تیم و مستندسازی حول منابع و Status Code؛
- اولویت با سادگی مصرف برای انسان و `curl`.

## ۱۴.۵ چه زمانی RPC/gRPC را انتخاب کنید؟

- ارتباط سرویس‌به‌سرویس داخل دیتاسنتر/Mesh؛
- قرارداد Schema‌محور و تولید Stub چندزبانه؛
- نیاز به عملکرد، Streaming، یا Deadline غنی؛
- کنترل بیشتر روی Evolution قرارداد با Protobuf.

الگوی رایج سازمانی: **gRPC داخل، REST/JSON بیرون** (با Gateway).

## ۱۴.۶ خطا، نسخه و سازگاری

- در REST: Status Code + Body خطا؛ نسخه‌دهی با URL یا Header.
- در RPC: کد خطای غنی‌تر در لایهٔ پروتکل (مثل gRPC Status) + جزئیات؛ سازگاری Schema مهم است.

در هر دو، سازگاری عقب‌رو را طراحی کنید؛ پروتکل جای ضعف طراحی قرارداد را نمی‌گیرد.

## ۱۴.۷ جمع‌بندی

- REST منابع و واژگان HTTP را محور می‌کند؛ RPC متدها را.
- برای لبهٔ عمومی اغلب REST/JSON؛ برای داخلی اغلب gRPC.
- برچسب بازاریابی مهم نیست؛ مدل ذهنی و محدودیت Client مهم است.

**تمرین فکری:** سرویس «محاسبهٔ امتیاز اعتباری» یک عمل است نه منبع پایدار. کدام سبک طبیعی‌تر است و چطور آن را در REST هم تمیز مدل می‌کنید؟

**قبلی:** [WebSocket](13-websocket-realtime.md) | **بعدی:** [gRPC و Protobuf](15-grpc-and-protobuf.md)
