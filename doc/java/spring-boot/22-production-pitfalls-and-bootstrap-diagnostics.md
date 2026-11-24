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

**خروجی پایان فصل:** با `--debug` می‌گویید یک Auto-Config چرا رد شد، ریشهٔ `UnsatisfiedDependencyException` را از پیام تو در تو درمی‌آورید، و قبل از استقرار سه دام محیط واقعی را چک می‌کنید.

---

## ۲۲.۱ دو زمان شکست

| زمان | نشانه | اول اینجا را ببینید |
|------|--------|----------------------|
| هنگام refresh | کد خروج غیر صفر؛ عبارت `APPLICATION FAILED TO START` | شرط، Bean، پورت، Config Data |
| بعد از Ready | `health` پایین، خطا زیر بار، نشت | Pool، AOP، Exposure، ظرفیت |

بالا آمدن Process یعنی refresh تمام شده (فصل ۳ و ۱۸). خط `Started ShopApplication in N seconds` زمان تا Ready است. اتصال تنبل Pool ممکن است هنوز ساخته نشده باشد؛ Readiness را به Indicator همان Pool ببندید.

---

## ۲۲.۲ زنجیره را از پایین بخوانید

`UnsatisfiedDependencyException` لایه‌لایه است. بیرونی‌ترین جمله نام Beanی است که ساخته نشد. علت چند `Caused by` پایین‌تر است.

```text
Error creating bean 'orderController'
  Caused by: Error creating bean 'orderService'
    Caused by: No qualifying bean of type 'ShopClient'
```

Controller در این نمونه سالم است. `ShopClient` یا شرط Auto-Config را رد کرده، یا کلاسش زیر اسکن `@SpringBootApplication` نیست (فصل ۶ و ۲۰).

چرخه در Boot ۳ به‌طور پیش‌فرض رد می‌شود:

```text
The dependencies of some of the beans form a cycle
  orderService → invoiceService → orderService
```

درمان پایدار شکستن وابستگی با یک واسط باریک یا رویداد است. `spring.main.allow-circular-references=true` شکست را به بعد موکول می‌کند. `@Lazy` ساخت را به اولین فراخوانی می‌برد و همان خطا را به ساعت شلوغی منتقل می‌کند.

نام Bean تکراری هم refresh را متوقف می‌کند. `spring.main.allow-bean-definition-overriding` پیش‌فرض بسته است. دو `@Bean` همنام را با نام متمایز یا `@ConditionalOnMissingBean` حل کنید (فصل ۱۶).

---

## ۲۲.۳ گزارش شرط

`--debug` یا `debug: true` گزارش `ConditionEvaluationReport` را در لاگ می‌نویسد. اگر خروجی شلوغ است، فقط همین Logger را DEBUG کنید:

```yaml
logging:
  level:
    org.springframework.boot.autoconfigure: DEBUG
```

رد شدن `@ConditionalOnClass` یعنی JAR روی Classpath نیست (فصل ۲). رد شدن `@ConditionalOnProperty` یعنی کلید، مقدار، یا Profile با فرض شما یکی نیست (فصل ۴ و ۵). جور شدن ناخواسته یعنی عقب‌نشینی `@ConditionalOnMissingBean` رخ نداده و نمونهٔ دوم هم ساخته شده (فصل ۲۰).

Endpoint به نام `conditions` همان گزارش را بعد از Ready می‌دهد. Exposure دائمی ندهید (فصل ۲۱). `spring.autoconfigure.exclude` حذف جراحی یک کلاس است. اول ببینید کدام شرط مثبت شده.

---

## ۲۲.۴ FailureAnalyzer و Config Data

بعضی استثناها را `FailureAnalyzer` به بند Description و Action ترجمه می‌کند: پورت اشغال، کلید پیکربندی نامعتبر، DataSource بدون نشانی. اگر Action با محیط شما جور نبود، به `Caused by` برگردید و PropertySource مؤثر را از گزارش Environment بردارید (فصل ۴).

`Could not resolve placeholder 'SHOP_CLIENT_BASE_URL'` یعنی کلید در هیچ لایه نیست و پیش‌فرض هم ندارد. نشانی یا رمز تولید را به‌عنوان پیش‌فرض داخل کد نگذارید.

نبود فایل در `spring.config.import` خطای `ConfigDataLocationNotFoundException` می‌دهد و Process را متوقف می‌کند تا با پیش‌فرض خاموش بالا نیاید. فایل خالی یعنی «هست و کلیدی ندارد»؛ با فایل غایب یکی نیست.

---

## ۲۲.۵ دام‌هایی که refresh را سبز می‌کنند

- **`spring.main.lazy-initialization=true`:** Ready زودتر می‌رسد و سازندهٔ خراب در اولین Request دیده می‌شود. شکست را به ترافیک واقعی موکول می‌کند.
- **`spring.jpa.open-in-view` پیش‌فرض روشن:** نشست پایگاه تا پایان پاسخ باز می‌ماند و Pool خالی می‌شود ([java-persistence](../java-persistence/00-README.md)).
- **DevTools داخل Artifact تولید:** بازنشانی ClassLoader و کش اضافه. Scope آن فقط توسعه است.
- **دو binding برای SLF4J:** هشدار شروع و گاهی لاگ گم‌شده. BOM باید یک پیاده‌سازی را نگه دارد (فصل ۲ و ۱۱).
- **`NoSuchMethodError` بعد از Ready:** تعارض نسخه روی Classpath است. `mvn dependency:tree` را با BOM مقایسه کنید.
- **`server.port=0`:** در تست پورت تصادفی مفید است. در استقرار، Probe آدرس ثابت را گم می‌کند.
- **Health کلی `DOWN` به‌خاطر Indicator غیرحیاتی:** Liveness را با آن یکی نکنید (فصل ۱۱).
- **Graceful Shutdown خاموش زیر Kubernetes:** SIGTERM اتصال جاری را می‌برد. مهلت پلتفرم باید از مهلت سرور بزرگ‌تر باشد (فصل ۱۸).
- **`include: "*"` روی پورت API:** `env` و `heapdump` در شبکهٔ کاربر (فصل ۲۱).

---

## ۲۲.۶ خط زمان شروع کند

```java
SpringApplication app = new SpringApplication(ShopApplication.class);
app.setApplicationStartup(new BufferingApplicationStartup(2048));
app.run(args);
```

Endpoint به نام `startup` همان گام‌ها را نشان می‌دهد و به Actuator نیاز دارد. گام طولانی را به نام Bean نسبت دهید. ساخت کلاینت شبکه داخل `@Bean` شروع را به شبکه گره می‌زند (فصل ۲۰). بافر را بعد از حادثه بردارید.

---

## ۲۲.۷ آزمایش فکری

سرویس در CI سبز است و در خوشه قبل از Ready می‌میرد. آخرین علت: `Could not resolve placeholder 'SHOP_CLIENT_BASE_URL'`.

تست، کلید را در `application-test.yml` دارد. محیط واقعی Profile پیش‌فرض است و متغیر را تزریق نکرده (فصل ۵). این شکست refresh است. درمان در استقرار، گذاشتن متغیر در Secret است ([app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md)).

---

## ۲۲.۸ چک‌لیست

- [ ] استثنا را از آخرین `Caused by` می‌خوانم.
- [ ] رد شدن شرط را با Classpath و Property جدا توضیح می‌دهم.
- [ ] Lazy و DevTools و `include: "*"` در Artifact نهایی نیستند.
- [ ] `NoSuchMethodError` بعد از Ready را تعارض نسخه می‌دانم.
- [ ] Ready را با Readiness یکی نمی‌گیرم.

---

## ۲۲.۹ جمع‌بندی

بیشتر «Boot بالا نمی‌آید» یا شرط است، یا تزریق، یا Config Data. بیشتر «بالا می‌آید و در محیط واقعی می‌شکند» پیش‌فرضی است که روی لپ‌تاپ بی‌صدا مانده. فصل بعد همین تشخیص‌ها را به آزمایش روی کیبورد و یک پروژهٔ پایانی تبدیل می‌کند.

---

[← قبلی](21-observability-micrometer-and-ops-endpoints.md) | [فهرست](00-README.md) | [بعدی →](23-hands-on-labs-and-expert-projects.md)
