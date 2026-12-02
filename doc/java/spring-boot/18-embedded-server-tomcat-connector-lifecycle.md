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

# ۱۸. Embedded Server: Tomcat و چرخهٔ Connector

**هدف یادگیری:** ببینید سرور توکار در کدام نقطهٔ refresh Start می‌شود، Connector چطور سوکت را به Thread درخواست می‌دهد، و Graceful Shutdown چه ترتیبی را تا Destroy Beanها طی می‌کند.

**پیش‌نیاز:** فصل ۳ و ۱۲. مسیر سوکت تا Servlet در [java-backend](../java-backend/00-README.md) (فصل ۲ و ۱۱). استخر نخ در [java-threads](../java-threads/00-README.md) و ظرفیت در [backend-capacity](../../architecture/backend-capacity/00-README.md).

**خروجی پایان فصل:** می‌گویید پورت فروشگاه کی Bind می‌شود، `POST /orders` در خاموشی چه می‌شود، و کدام تنظیم مال Tomcat است نه مال کنترلر.

---

## ۱۸.۱ تا Bind موفق نشود Ready دروغ است

در برنامهٔ Servlet، `ServletWebServerApplicationContext` هنگام refresh یک `ServletWebServerFactory` می‌خواهد. Auto-Config با دیدن Tomcat روی Classpath یک `TomcatServletWebServerFactory` می‌سازد، `WebServer` را Start می‌کند، و همان‌جا `DispatcherServlet` را ثبت می‌کند. ترتیب این است. ساخت Factory، `getWebServer`، `Connector.listen` و Bind پورت، نخ‌های Acceptor و Worker، Active شدن Context، و بعدتر `ApplicationReadyEvent`.

اگر پورت اشغال باشد، استثنا از همین نقطه بالا می‌آید و FailureAnalyzer می‌گوید Port already in use. کنترلر هنوز درگیر نشده. مشتری ۴۲ اتصال را رد می‌کند، نه چهارصد اعتبارسنجی.

`server.port=0` یعنی سیستم‌عامل پورت آزاد انتخاب کند. عدد واقعی فقط بعد از Start در `local.server.port` است. فصل ۴ و تست پورت تصادفی فصل ۱۷ همین کلید را می‌خوانند. تا قبل از Bind، health آمادگی نباید سبز باشد.

## ۱۸.۲ نخ کارگر تا پایان JDBC اشغال می‌ماند

پذیرش سوکت با Acceptor است. بعد Poller، بعد نخ Worker از استخر تامکت، بعد Engine و Host و Context، بعد زنجیرهٔ فیلتر، بعد DispatcherServlet، و برگشت بایت روی همان اتصال. نخ Worker تا پایان کار مسدودکنندهٔ شما، از جمله JDBC موجودی، اشغال می‌ماند. `server.tomcat.threads.max` سقف همزمانی درخواست‌های در حال پردازش است، نه سقف کاربران آنلاین.

اگر استخر پر شود، درخواست در صف قبول می‌ماند یا اتصال رد می‌شود. این ۵۰۰ داخل کنترلر نیست. اول متریک نخ مشغول را ببینید. بزرگ کردن بی‌حساب استخر، وقتی I/O بیرونی کند است، فقط صف پشت پایگاه را طولانی‌تر می‌کند. Boot پیش‌فرض عاقلانه دارد. عوض کردنش بدون عدد ظرفیت حدس است.

سفارشی‌سازی از راه `WebServerFactoryCustomizer` است و قبل از Start صدا زده می‌شود. بعد از Bind، عوض کردن پورت ممکن نیست مگر Context از نو ساخته شود. محدودیت اندازهٔ هدر و `connection-timeout` و `max-swallow-size` در لایهٔ Connector اعمال می‌شوند، قبل از JSON. درخواست با هدر بزرگ‌تر از حد هرگز به `@Valid` نمی‌رسد و موجودی دست نمی‌خورد.

جایگزینی تامکت با Jetty یعنی Exclude کردن `spring-boot-starter-tomcat` و آوردن Starter دیگر. فصل ۲ همان Exclude را از حذف Auto-Config جدا کرد. API نباید به کلاس‌های `org.apache.catalina` در سرویس وابسته باشد، وگرنه این جایگزینی ممکن نیست.

## ۱۸.۳ SIGTERM پذیرش را می‌بندد و kill -9 هیچ‌کدام را اجرا نمی‌کند

با `server.shutdown: graceful` و مهلت فاز، SIGTERM این ترتیب را می‌رود. Connector پذیرش اتصال تازه را متوقف می‌کند. درخواست‌های داخل Worker تا مهلت اجازهٔ تمام شدن دارند. سپس Context بسته می‌شود و `@PreDestroy`ها اجرا می‌شوند.

اگر مهلت تمام شود، توقف سخت‌تر ادامه پیدا می‌کند. سفارش ۴۲ که پیش از قطع پذیرش وارد Worker شده باید یا commit شود یا در همان مهلت برگردد. سفارش تازه‌ای که بعد از قطع پذیرش برسد نباید وارد `place` شود.

در کوبرنتیس `terminationGracePeriodSeconds` باید از این مهلت بزرگ‌تر باشد و Readiness پیش از SIGTERM از چرخش خارج شده باشد تا بار جدید نیاید. پروب‌ها در [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md) هستند. `kill -9` هیچ‌کدام از این مراحل را اجرا نمی‌کند. اتصال پایگاه ممکن است تا TCP Keepalive باز بماند و چای در تراکنش نصفه بماند.

Actuator می‌تواند پورت دوم داشته باشد. آن پورت Connector جدا در همان فرآیند است. خاموشی باید هر دو را پوشش دهد. هر دو به یک Context وابسته‌اند و با بستن Context هر دو می‌میرند، هرچند لحظهٔ بستن سوکت ممکن است یکی نباشد. پورت مدیریت بعد از مرگ API زندهٔ مستقل نیست.

## ۱۸.۴ جمع‌بندی

سرور توکار بخشی از چرخهٔ Context است. با refresh گوش می‌دهد و با بستن Context ساکت می‌شود. نخ تامکت تا پایان کار مسدود اشغال است. Customizer قبل از Start اثر دارد. خاموشی آرام را با مهلت سکو هماهنگ کنید و کلاس Catalina را وارد دامنه نکنید.

فصل بعد پروکسی AOP را توضیح می‌دهد که روی Beanهای همین Context، دور متد سفارش می‌پیچد، بعد از آنکه درخواست از Connector به Servlet رسیده باشد.

---

[← قبلی](17-testing-springboottest-mockmvc-slices.md) | [فهرست](00-README.md) | [بعدی →](19-spring-aop-proxy-and-advice.md)
