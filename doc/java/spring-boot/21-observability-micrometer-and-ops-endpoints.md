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

# ۲۱. Observability: Micrometer و Endpointهای عملیاتی

**هدف یادگیری:** متریک را از لاگ جدا کنید، با Micrometer (نما) شمارنده و زمان‌سنج کم‌تنوع بسازید، و Endpoint عملیاتی را طوری باز کنید که حادثه دیده شود و راز لو نرود.

**پیش‌نیاز:** فصل ۱۱ و ۱۸. سه سیگنال یک Request در [java-backend](../java-backend/00-README.md) (فصل ۲۸). حجم لاگ در [backend-capacity](../../architecture/backend-capacity/00-README.md).

**خروجی پایان فصل:** برای سفارش‌های پذیرفته‌شده یک Timer با Tag محدود ثبت می‌کنید، `/actuator/prometheus` را از API جدا می‌کنید، و Liveness را از سلامت پایگاه جدا توضیح می‌دهید.

---

## ۲۱.۱ عدد تجمیع جای روایت یک سفارش را نمی‌گیرد

لاگ روایت یک رخداد است. متریک عدد تجمیع‌شده در زمان است. رد، رابطهٔ Spanها بین سرویس‌هاست. Boot ۳ این‌ها را پشت Observation جمع می‌کند.

یک فراخوانی که Timer می‌سازد و اگر Tracer روی Classpath باشد Span هم باز می‌کند. فصل ۱۱ لاگ و MDC و health روزمره را پوشاند. اینجا ابزار اندازه‌گیری است. Micrometer برای متریک همان نقش SLF4J را برای لاگ دارد.

کد شما پیاده‌سازی Prometheus یا OTLP را نمی‌شناسد. `MeterRegistry` را Auto-Config می‌سازد. شما Counter یا Timer یا Gauge ثبت می‌کنید و JAR مقصد روی Classpath Binding را عوض می‌کند. `micrometer-registry-prometheus` نقطهٔ `prometheus` را نامزد می‌کند. Exposure هنوز جداست. نسخه از BOM می‌آید.

شمارندهٔ `shop.orders.placed` را یک‌بار در سازندهٔ کامپوننت ثبت کنید و در پذیرش سفارش `increment` کنید. ساخت متر داخل هر درخواست نام تکراری می‌سازد و حافظه را با سری تازه پر می‌کند. Timer را هم یک‌بار بسازید و `record` کنید. `publishPercentileHistogram` سطل صدکی می‌دهد و تعداد سری را چند برابر می‌کند.

فقط روی مسیر بحرانی روشن کنید. هر پذیرش ۴۲ یک رخداد لاگ است و یک واحد روی همان شمارنده. شناسهٔ ۴۲ خودش سری زمانی نیست.

## ۲۱.۲ برچسب پرکاردینال خودش حادثه است

Tag بخشی از هویت سری است. هر ترکیب تازه یک سری در حافظهٔ Registry و در Prometheus است. `method` و `status` و قالب `uri` مناسب‌اند. شناسهٔ سفارش، ایمیل، متن آزاد خطا، SKU بی‌کران، و شناسهٔ کاربر نامناسب‌اند. متر پیش‌فرض `http.server.requests` قالب Mapping را می‌گذارد نه مقدار مسیر را. Tag به نام `orderId` برای هر سفارش یک سری می‌سازد و فرآیند زیر بار حافظه را تمام می‌کند، پیش از آنکه موجودی تمام شود.

سقف `MeterFilter.maximumAllowableTags` دفاع است، نه طراحی. طراحی این است که Tag پرکاردینال اصلاً ثبت نشود. سری قدیمی سمت Prometheus تا پایان retention می‌ماند. RAM جاوا آن تاریخچه را پاک نمی‌کند.

Observation با `lowCardinalityKeyValue` مثل کانال `web` وارد متریک می‌شود. `highCardinalityKeyValue` برای Span است، مثلاً شناسهٔ درخواست، و نباید به متریک نشت کند. اگر پل Tracing نباشد، همان کد فقط متریک می‌سازد. `@Observed` روی متد عمومی، وقتی AOP باشد، از پروکسی رد می‌شود.

فراخوانی `this` زمان را ثبت نمی‌کند. فصل ۱۹ همان دور زدن را گفت. Bean مربوط به `@Timed` را خودتان تعریف می‌کنید. نرخ نمونه را با `management.tracing.sampling.probability` نگه دارید. اگر پل Tracing حاضر باشد `traceId` وارد الگوی لاگ می‌شود، و MDC دست‌ساز همچنان در `finally` پاک می‌شود.

## ۲۱.۳ پورت ۹۰۹۰ مجوز نیست

`include` را به `health` و `info` و `metrics` و `prometheus` محدود کنید و روی پورت مدیریت بگذارید. `prometheus` برای Scrape دوره‌ای است و هزینهٔ سری‌ها را دارد. `metrics` خواندن یک نام است و وقتی نام‌ها زیاد است کند می‌شود. `heapdump` برای نشت حافظه است و فایل بزرگ و دادهٔ زنده دارد.

`env` منشأ ویژگی و گاهی رمز است. `enabled: false` روی `env` و `heapdump` از `include: "*"` تصادفی هم جلوتر است. پورت ۹۰۹۰ سوکت را از API جدا می‌کند تا شبکهٔ کاربر به آن نرسد. مجوز نیست. هر دو پورت به یک Context وصل‌اند و با بستن Context هر دو می‌میرند.

Liveness یعنی فرآیند قفل نشده. Readiness می‌تواند Pool را ببیند. قطع پایگاه باید Pod را از چرخش بار خارج کند، نه اینکه فرآیند را بی‌دلیل Restart کند. پروب‌ها در [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md) هستند. سفارش ۴۲ اگر به Podی برسد که زنده است ولی آماده نیست، نباید موجودی را نصفه ببیند.

## ۲۱.۴ جمع‌بندی

روند را متریک بگیرید و رخداد تکی را لاگ. Tag را به مجموعهٔ کوچک محدود کنید. خودفراخوانی را اندازه‌گیری‌شده فرض نکنید. `env` و `heapdump` حتی با Exposure گسترده خاموش بمانند و Liveness از سلامت وابستگی جدا باشد.

فصل بعد وقتی همین فرآیند بالا نمی‌آید، یا در محیط واقعی بد رفتار می‌کند، مسیر عیب‌یابی Bootstrap را مشخص می‌کند.

---

[← قبلی](20-custom-starter-and-autoconfiguration.md) | [فهرست](00-README.md) | [بعدی →](22-production-pitfalls-and-bootstrap-diagnostics.md)
