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

# ۲۲. دام‌های Production و عیب‌یابی Bootstrap

**هدف یادگیری:** شکست `SpringApplication.run` را از شکست بعد از Ready جدا کنید، گزارش شرط و زنجیرهٔ وابستگی را از پایین بخوانید، و دام‌هایی را نام ببرید که لپ‌تاپ نشانشان نمی‌دهد.

**پیش‌نیاز:** فصل ۳، ۴، ۵، ۱۶ و ۲۱. مسیر main تا Ready در [java-backend](../java-backend/00-README.md) (فصل ۱۲). درخت وابستگی در [build-and-maven](../build-and-maven/00-README.md).

**خروجی پایان فصل:** با `--debug` می‌گویید Auto-Config کلاینت فروشگاه چرا رد شد، ریشهٔ نبود `ShopClient` را از پیام تو در تو درمی‌آورید، و سه دام محیط واقعی را پیش از استقرار چک می‌کنید.

---

## ۲۲.۱ بالا آمدن فرآیند با آمادگی پذیرفتن سفارش یکی نیست

شکست هنگام refresh کد خروج غیر صفر است و عبارت `APPLICATION FAILED TO START` را دارد. اول شرط، Bean، پورت، و Config Data را ببینید. شکست بعد از Ready یعنی `health` پایین، خطا زیر بار، یا نشت. اول Pool و AOP و Exposure و ظرفیت را ببینید.

خط `Started ShopApplication in N seconds` زمان تا Ready است. اتصال تنبل Pool ممکن است هنوز ساخته نشده باشد. Readiness را به Indicator همان Pool ببندید، وگرنه ۴۲ به فرآیندی می‌رسد که هنوز استخر ندارد و موجودی را نصفه صدا می‌زند.

`UnsatisfiedDependencyException` لایه‌لایه است. بیرونی‌ترین جمله نام Beanی است که ساخته نشد. علت چند `Caused by` پایین‌تر است. اگر کنترلر به‌خاطر سرویس و سرویس به‌خاطر نبود `ShopClient` بمیرد، کنترلر سالم است.

کلاینت یا شرط Auto-Config را رد کرده، یا کلاسش زیر اسکن نیست. فصل ۶ و ۲۰ همان دو مسیر را جدا کردند. از آخرین علت بخوانید، نه از نام کنترلر.

چرخه در Boot ۳ پیش‌فرض رد می‌شود. `orderService` به `invoiceService` و برعکس. درمان پایدار شکستن وابستگی با واسط باریک یا رویداد است. `spring.main.allow-circular-references=true` شکست را به بعد موکول می‌کند.

`@Lazy` ساخت را به اولین فراخوانی می‌برد و همان خطا را به ساعت شلوغی منتقل می‌کند. نام Bean تکراری هم refresh را متوقف می‌کند. `allow-bean-definition-overriding` پیش‌فرض بسته است. دو `@Bean` همنام را با نام متمایز یا `@ConditionalOnMissingBean` حل کنید.

## ۲۲.۲ گزارش شرط می‌گوید JAR نیست یا کلید نیست

`--debug` یا `debug: true` گزارش `ConditionEvaluationReport` را می‌نویسد. اگر خروجی شلوغ است، فقط Logger مربوط به `org.springframework.boot.autoconfigure` را DEBUG کنید. رد شدن `@ConditionalOnClass` یعنی JAR روی Classpath نیست. رد شدن `@ConditionalOnProperty` یعنی کلید، مقدار، یا Profile با فرض شما یکی نیست.

جور شدن ناخواسته یعنی عقب‌نشینی MissingBean رخ نداده و نمونهٔ دوم هم ساخته شده. Endpoint به نام `conditions` همان گزارش را بعد از Ready می‌دهد. Exposure دائمی ندهید. `spring.autoconfigure.exclude` حذف جراحی یک کلاس است. اول ببینید کدام شرط مثبت شده.

بعضی استثناها را `FailureAnalyzer` به Description و Action ترجمه می‌کند. پورت اشغال، کلید نامعتبر، DataSource بدون نشانی. اگر Action با محیط شما جور نبود، به `Caused by` برگردید و PropertySource مؤثر را از گزارش Environment بردارید. `Could not resolve placeholder 'SHOP_CLIENT_BASE_URL'` یعنی کلید در هیچ لایه نیست و پیش‌فرض هم ندارد.

نشانی تولید را داخل کد نگذارید. تست اغلب کلید را در `application-test.yml` دارد و خوشه Profile پیش‌فرض است و متغیر را تزریق نکرده. این شکست refresh است، نه باگ `place`. درمان در استقرار، گذاشتن متغیر در Secret است. نبود فایل در `spring.config.import` خطای `ConfigDataLocationNotFoundException` می‌دهد تا فرآیند با پیش‌فرض خاموش بالا نیاید. فایل خالی یعنی «هست و کلیدی ندارد» و با فایل غایب یکی نیست.

## ۲۲.۳ سبزِ لپ‌تاپ در خوشه می‌شکند

`spring.main.lazy-initialization=true` Ready را زودتر می‌رساند و سازندهٔ خراب را به اولین درخواست موکول می‌کند. `spring.jpa.open-in-view` پیش‌فرض روشن، نشست پایگاه را تا پایان پاسخ باز نگه می‌دارد و Pool خالی می‌شود. دو binding برای SLF4J هشدار شروع و گاهی لاگ گم‌شده می‌دهد.

DevTools فقط در توسعه `RestartClassLoader` می‌سازد و کلاس‌های در حال تغییر پروژه را با آن بار می‌کند. وابستگی‌های ثابت پیش والد می‌مانند. هر ری‌استارت داغ شیء تازه‌ای از همین بارکننده می‌سازد. اگر نخ یا منبعی شیء قبلی را هنوز گرفته باشد، نقشه‌های نسل قبل در Metaspace (فضای فرادادهٔ کلاس) می‌مانند. داخل Artifact تولید این لایه نیست. علامتش الگوی دوم [چرخهٔ حافظه](../java-backend/04-object-lifecycle-and-memory.md) است.

BOM باید یک پیاده‌سازی را نگه دارد. `NoSuchMethodError` بعد از Ready تعارض نسخه روی Classpath است. درخت وابستگی را با BOM مقایسه کنید. `server.port=0` در تست مفید است و در استقرار Probe آدرس ثابت را گم می‌کند.

Health کلی `DOWN` به‌خاطر Indicator غیرحیاتی نباید Liveness را بکشد. Graceful Shutdown خاموش زیر کوبرنتیس، SIGTERM اتصال جاری ۴۲ را می‌برد. مهلت سکو باید از مهلت سرور بزرگ‌تر باشد. `include: "*"` روی پورت API، `env` و `heapdump` را در شبکهٔ کاربر می‌گذارد.

`BufferingApplicationStartup` گام‌های شروع را در Endpoint به نام `startup` نشان می‌دهد و به Actuator نیاز دارد. گام طولانی را به نام Bean نسبت دهید. ساخت کلاینت شبکه داخل `@Bean` شروع را به شبکه گره می‌زند. بافر را بعد از حادثه بردارید.

## ۲۲.۴ جمع‌بندی

بیشتر «Boot بالا نمی‌آید» یا شرط است، یا تزریق، یا Config Data. بیشتر «بالا می‌آید و در محیط واقعی می‌شکند» پیش‌فرضی است که روی لپ‌تاپ بی‌صدا مانده. استثنا را از آخرین علت بخوانید، Ready را با Readiness یکی نکنید، و Lazy و DevTools (`RestartClassLoader`) و Exposure ستاره را از Artifact نهایی بیرون بگذارید.

فصل بعد همین تشخیص‌ها را به آزمایش روی کیبورد و یک پروژهٔ پایانی تبدیل می‌کند. آن فصل تمرین است و همین قواعد را تکرار نمی‌کند.

---

[← قبلی](21-observability-micrometer-and-ops-endpoints.md) | [فهرست](00-README.md) | [بعدی →](23-hands-on-labs-and-expert-projects.md)
