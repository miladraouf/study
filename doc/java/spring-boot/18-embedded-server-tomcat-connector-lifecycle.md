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

**خروجی پایان فصل:** می‌توانید بگویید پورت کی Bind می‌شود، درخواست بعدی در Shutdown چه می‌شود، و کدام تنظیم مال Tomcat است نه مال Controller.

---

## ۱۸.۱ سرور یک Bean چرخهٔ Context است

در برنامهٔ Servlet، `ServletWebServerApplicationContext` هنگام refresh یک `ServletWebServerFactory` می‌خواهد. Auto-Config با دیدن Tomcat روی Classpath یک `TomcatServletWebServerFactory` می‌سازد، `WebServer` را Start می‌کند، و همان‌جا `DispatcherServlet` را ثبت می‌کند.

```text
refresh
  → ساخت Factory
  → getWebServer(...)
  → Connector.listen (bind پورت)
  → Threadهای Acceptor و Worker
  → Context در حالت Active
  → بعداً ApplicationReadyEvent
```

تا قبل از Bind موفق، Ready دروغ است. اگر پورت اشغال باشد، استثنا از همین نقطه بالا می‌آید و FailureAnalyzer پیام «Port already in use» می‌دهد. Controller شما هنوز درگیر نشده.

`server.port=0` یعنی سیستم‌عامل پورت آزاد انتخاب کند. عدد واقعی فقط بعد از Start در `local.server.port` است (فصل ۴).

---

## ۱۸.۲ Connector روی یک درخواست

```text
قبول سوکت (Acceptor)
  → Poller
  → Worker Thread از استخر Tomcat
  → Engine / Host / Context
  → Filter Chain
  → DispatcherServlet
  → برگشت و نوشتن بایت روی همان اتصال
```

نخ Worker تا پایان کار مسدودکنندهٔ شما (از جمله JDBC) اشغال می‌ماند. اندازهٔ `server.tomcat.threads.max` سقف همزمانی درخواست‌های در حال پردازش است، نه سقف «کاربران آنلاین». اگر استخر پر شود، درخواست در صف قبول می‌ماند یا اتصال رد می‌شود؛ این ۵۰۰ داخل Controller نیست. اول متریک نخ مشغول را ببینید.

Boot پیش‌فرض‌های عاقلانه دارد. عوض کردن آن‌ها بدون عدد ظرفیت، حدس است. برای I/O کند بیرونی، بزرگ کردن بی‌حساب استخر فقط صف پشت پایگاه را طولانی‌تر می‌کند.

---

## ۱۸.۳ سفارشی‌سازی بدون بازنویسی Factory

```java
@Component
public class TomcatTweaks implements WebServerFactoryCustomizer<TomcatServletWebServerFactory> {
    @Override
    public void customize(TomcatServletWebServerFactory factory) {
        factory.addConnectorCustomizers(connector ->
                connector.setProperty("relaxedQueryChars", "|"));
    }
}
```

Customizer قبل از Start صدا زده می‌شود. بعد از Bind، عوض کردن پورت ممکن نیست مگر Context را از نو بسازید. برای Header و محدودیت اندازه:

```yaml
server:
  max-http-request-header-size: 16KB
  tomcat:
    max-swallow-size: 2MB
    connection-timeout: 5s
```

این‌ها در لایهٔ Connector اعمال می‌شوند، قبل از JSON. درخواست با هدر بیش از حد بزرگ هرگز به `@Valid` نمی‌رسد.

جایگزینی Tomcat با Jetty یعنی Exclude کردن `spring-boot-starter-tomcat` و آوردن Starter دیگر (فصل ۲). API شما نباید به کلاس‌های `org.apache.catalina` در Service وابسته باشد وگرنه این جایگزینی ممکن نیست.

---

## ۱۸.۴ خاموشی آرام

```yaml
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 30s
```

با SIGTERM:

1. Connector پذیرش اتصال تازه را متوقف می‌کند.
2. درخواست‌های داخل Worker اجازهٔ تمام شدن دارند تا مهلت فاز.
3. سپس Context بسته می‌شود و `@PreDestroy`ها اجرا می‌شوند.
4. اگر مهلت تمام شود، توقف سخت‌تر ادامه پیدا می‌کند.

در Kubernetes باید `terminationGracePeriodSeconds` از این مهلت بزرگ‌تر باشد و Readiness قبل از SIGTERM از چرخش خارج شده باشد تا بار جدید نیاید. Probeها در [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md).

`kill -9` هیچ‌کدام از این مراحل را اجرا نمی‌کند. اتصال‌های پایگاه ممکن است تا TCP Keepalive باز بمانند.

---

## ۱۸.۵ چند Connector و پورت مدیریت

Actuator می‌تواند پورت دوم داشته باشد (فصل ۱۱). آن پورت Factory/Connector جداگانه‌ای در همان Process است. خاموشی باید هر دو را پوشش دهد. تصور «پورت مدیریت جدا پس از مرگ API هنوز زنده است» را آزمایش کنید؛ هر دو به یک Context وابسته‌اند و با بستن Context هر دو می‌میرند، هرچند لحظهٔ بستن سوکت ممکن است یکی نباشد.

---

## ۱۸.۶ چک‌لیست

- [ ] Bind پورت را داخل refresh و قبل از Ready می‌دانم.
- [ ] نخ Tomcat را تا پایان کار مسدودکننده اشغال‌شده می‌دانم.
- [ ] Customizer را قبل از Start مؤثر می‌دانم.
- [ ] Graceful Shutdown را با مهلت پلتفرم هماهنگ می‌کنم.
- [ ] کلاس Catalina را وارد لایهٔ دامنه نمی‌کنم.

---

## ۱۸.۷ جمع‌بندی

Embedded Server بخشی از چرخهٔ Context است: با refresh گوش می‌دهد و با بستن Context ساکت می‌شود. فصل بعد پروکسی AOP را توضیح می‌دهد که روی Beanهای همین Context، دور متد می‌پیچد.

---

[← قبلی](17-testing-springboottest-mockmvc-slices.md) | [فهرست](00-README.md) | [بعدی →](19-spring-aop-proxy-and-advice.md)
