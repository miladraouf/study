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

# ۱۱. لاگ و Actuator پایه برای روزمره

**هدف یادگیری:** لاگ را روی نخ همان Request ببینید و Actuator را به‌عنوان Endpoint مدیریتی با چرخهٔ جدا از API دامنه پیکربندی کنید.

**پیش‌نیاز:** فصل ۳ و ۱۰. همبستگی لاگ در [java-backend](../java-backend/00-README.md) (فصل ۱۷). محافظت Endpointها با [spring-security](../spring-security/00-README.md).

**خروجی پایان فصل:** سطح لاگ سرویس سفارش را بدون کامپایل عوض می‌کنید، `health` را از API دامنه جدا می‌خوانید، و می‌گویید چرا شناسهٔ مشتری ۴۲ نباید روی نخ درخواست بعدی بماند.

---

## ۱۱.۱ کد فقط SLF4J را می‌بیند و سطح، خط را پیش از ساختن رشته قطع می‌کند

`spring-boot-starter` به‌طور پیش‌فرض `spring-boot-starter-logging` را می‌آورد. API همان SLF4J است و پیاده‌سازی Logback. سرویس سفارش `LoggerFactory.getLogger` را صدا می‌زند و به کلاس Logback وابسته نیست. `log.debug("loading order {}", id)` پارامتر را به رشته جوش نمی‌دهد.

اگر Debug خاموش باشد، آرگومان فرمت نمی‌شود و هزینهٔ رشتهٔ اضافه نمی‌پردازید. استثنا پارامتر آخر است. `log.error("failed {}", id, ex)` پشته را به همان خط می‌چسباند. اگر استثنا را جدا چاپ کنید، شناسهٔ سفارش از پشته جدا می‌افتد.

سطح از کم‌حرف به پرحرف این است. `ERROR`، `WARN`، `INFO`، `DEBUG`، `TRACE`. خط وقتی نوشته می‌شود که هم Logger و هم Appender اجازه بدهند. کلید `logging.level` ویژگی معمولی فصل ۴ است.

`LOGGING_LEVEL_COM_SHOP_SERVICE=DEBUG` همان کار YAML را می‌کند و Rebuild نمی‌خواهد. Logger موجود آستانه را عوض می‌کند. Bean تازه ساخته نمی‌شود. برای دیدن مسیر قیمت‌گذاری ۴۲ سطح پکیج سرویس را بالا می‌برید و `org.springframework.web` را روی INFO می‌گذارید تا هر تطبیق مسیر، دیسک را پر نکند.

حتماً شناسهٔ درخواست، نتیجهٔ تصمیم مهم دامنه، نوع استثنا، و مدت تماس بیرونی را لاگ کنید، آن هم در INFO فقط اگر حجم قابل تحمل است. بدنهٔ کامل در INFO، هر Query موفق، و پشته برای چهارصد اعتبارسنجی عادت نیستند. هشدار کوتاه برای اعتبارسنجی کافی است. لاگ پرحجم خودش ظرفیت دیسک و I/O را می‌خورد.

[backend-capacity](../../architecture/backend-capacity/00-README.md) همان هزینه را دارد. رمز کارت و توکن را داخل Git و داخل لاگ ننویسید. DEBUG روی پکیج امنیت یا کلاینت HTTP اغلب هدر را چاپ می‌کند و Bearer مشتری ۴۲ در فایل می‌ماند.

## ۱۱.۲ MDC روی نخ استخر است و Actuator پنجرهٔ همان فرآیند

MDC نقشهٔ تشخیصی روی Thread است. `orderId` را بگذارید، لاگ کنید، و در `finally` بردارید. اگر `remove` نکنید، استخر تامکت همان نقشه را به درخواست بعدی می‌دهد و شناسهٔ ۴۲ به سفارش غریبه می‌چسبد. این باگ زیر بار دیده می‌شود، نه در یک درخواست دستی. جزئیات نخ درخواست در [java-threads](../java-threads/00-README.md) است. `logging.pattern.level` می‌تواند همان کلید را در خط بیاورد تا حادثه را با یک سفارش تطبیق دهید.

`spring-boot-starter-actuator` نقطه‌هایی زیر `/actuator` ثبت می‌کند. آن‌ها کنترلر دامنه نیستند، ولی از همان پورت و معمولاً همان DispatcherServlet می‌گذرند، مگر مدیریت را جدا کنید. موجود بودن Endpoint یعنی کلاس روی Classpath است و شرط برقرار است. `beans` و `env` و `health` از این جنس‌اند.

Exposure یعنی کدام روی HTTP باز است. پیش‌فرض وب اغلب فقط `health` است. `show-details: when_authorized` جزئیات اجزا را به کلاینت گمنام نمی‌دهد. وجود با در معرض بودن یکی نیست.

`env` ممکن است رمز ویژگی را نشان بدهد. بدون مجوز شبکه یا امنیت بازش نکنید. فصل ۲۱ متریک را عمیق‌تر می‌کند.

`health` وضعیت جمع HealthIndicatorهاست. DataSource ناسالم می‌تواند کل را `DOWN` کند. برای کوبرنتیس `livenessState` و `readinessState` با `probes.enabled` جدا می‌شوند تا وابستگی بیرونی Liveness را بی‌دلیل خراب نکند و Pod در حلقهٔ Restart بیفتد. زنده بودن فرآیند با آمادگی پذیرفتن سفارش ۴۲ یکی نیست. اگر پروب زنده بودن به پایگاه وصل باشد، قطع کوتاه پایگاه فرآیند سالم را می‌کشد.

## ۱۱.۳ پورت جدا هنوز مجوز نیست

`management.server.port` مثلاً ۹۰۹۰ ابزار عملیاتی را از سوکت API جدا می‌کند. فایروال می‌تواند آن را فقط به شبکهٔ داخلی بدهد. اگر مسیر قابل دسترسی است، امنیت همچنان باید روی آن پورت زنجیره داشته باشد. پورت مخفی مجوز نیست.

`include: health,info,metrics` را حداقلی نگه دارید. `info` از `info.*` در Environment پر می‌شود. نسخهٔ Build را آنجا بگذارید تا حادثه با Artifact درست تطبیق شود، نه با حدس اینکه کدام JAR بالا است.

## ۱۱.۴ جمع‌بندی

لاگ روایت نخ همان درخواست است و Actuator پنجرهٔ عملیاتی همان فرآیند. سطح را بدون Rebuild عوض می‌کنید، MDC را در `finally` پاک می‌کنید، و Exposure را از فهرست کلاس‌های موجود جدا می‌فهمید. Liveness نباید با سلامت پایگاه یکی باشد.

از فصل ۱۲ به داخل DispatcherServlet می‌رویم، جایی که Mapping فصل ۹ برای همین سفارش واقعاً اجرا می‌شود.

---

[← قبلی](10-validation-and-controlleradvice.md) | [فهرست](00-README.md) | [بعدی →](12-dispatcherservlet-and-handler-chain.md)
