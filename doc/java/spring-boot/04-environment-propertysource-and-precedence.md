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

# ۴. Environment، PropertySource و ترتیب اولویت

**هدف یادگیری:** Environment (محیط پیکربندی) را به‌صورت فهرست مرتب PropertySource ببینید و پیش‌بینی کنید برای یک کلید کدام منبع مقدار نهایی را می‌دهد.

**پیش‌نیاز:** فصل ۳. تزریق مقدار در Bean (فصل ۷) و Profile (فصل ۵) ادامهٔ همین مدل‌اند. پیکربندی داخل کانتینر: [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md).

**خروجی پایان فصل:** برای کلیدی مثل `server.port` ترتیب منابع را می‌نویسید و تفاوت `@Value` با `@ConfigurationProperties` را روی چرخهٔ Binding توضیح می‌دهید.

---

## ۴.۱ Environment یک نقشهٔ تخت نیست

`Environment` فهرست PropertySourceهاست. جست‌وجوی کلید از منبع با اولویت بالاتر شروع می‌شود و با اولین مقدار غیرخالی برمی‌گردد. منبع پایین‌تر فقط وقتی دیده می‌شود که بالاترها آن کلید را نداشته باشند.

ترتیب رایج در Boot ۳ (بالا برنده است):

```text
۱. پارامترهای خط فرمان (--server.port=9090)
۲. SPRING_APPLICATION_JSON
۳. متغیرهای محیط سیستم‌عامل (SERVER_PORT)
۴. java system properties (-Dserver.port=)
۵. Profile-specific فایل‌ها (application-prod.yaml)
۶. application.yaml / application.properties
۷. @PropertySource روی @Configuration (اغلب دیرتر و شکننده‌تر)
۸. پیش‌فرض‌های خود Spring Boot
```

جزئیات دقیق با نسخه جابه‌جا می‌شود. منبع حقیقت در اجرای شما خروجی `/actuator/env` (اگر محافظت شده باشد) یا لاگ `--debug` است، نه حفظ کردن شمارهٔ ردیف از حافظه.

---

## ۴.۲ Relaxed Binding

Boot برای `@ConfigurationProperties` شکل‌های مختلف یک کلید را می‌پذیرد:

| شکل | نمونه |
|-----|--------|
| properties | `server.port` |
| متغیر محیط | `SERVER_PORT` |
| kebab در YAML | `server.port` همان ساختار تو در تو |

متغیر محیط نمی‌تواند نقطه داشته باشد؛ Boot `SERVER_PORT` را به `server.port` نگاشت می‌کند. این نگاشت برای `@ConfigurationProperties` قابل اتکاست. برای `@Value("${server.port}")` هم Environment همان کلید را حل می‌کند، ولی Binding ساخت‌یافته (لیست، مدت زمان، enum) در `@ConfigurationProperties` جدی‌تر است.

```java
@ConfigurationProperties(prefix = "shop")
public record ShopProperties(Duration timeout, String currency) {}
```

```yaml
shop:
  timeout: 2s
  currency: IRR
```

رکورد در Boot ۳ با یک سازنده Bind می‌شود. اگر Prefix غلط باشد، Bean با مقدار پیش‌فرض جاوا بالا می‌آید یا در صورت `@Validated` Startup می‌شکند؛ نه اینکه «بعداً» درست شود.

---

## ۴.۳ کی مقدار خوانده می‌شود

| API | لحظهٔ خواندن | اگر کلید نباشد |
|-----|----------------|----------------|
| `@Value` | هنگام ساخت Bean | استثنای IllegalArgument مگر پیش‌فرض `${k:def}` |
| `Environment.getProperty` | لحظهٔ فراخوانی | `null` یا پیش‌فرض متد |
| `@ConfigurationProperties` | هنگام ساخت Bean پیکربندی | فیلدها null/پیش‌فرض، یا شکست Validation |

مقدار Environment بعد از refresh به‌صورت عادی عوض نمی‌شود. `@RefreshScope` و Spring Cloud Bus خارج از هستهٔ این مجموعه‌اند. اگر در Kubernetes مقدار ConfigMap را عوض کنید، Process باید دوباره بالا بیاید مگر زیرساخت Refresh داشته باشید.

`@Value` روی فیلد یک Snapshot زمان ساخت است. اگر Bean، Singleton باشد، تا Destroy همان مقدار را دارد.

---

## ۴.۴ فایل‌ها کجا جست‌وجو می‌شوند

Boot به‌ترتیب مکان‌هایی مثل این‌ها را نگاه می‌کند (خلاصه):

1. `file:./config/` کنار دایرکتوری کاری
2. `file:./`
3. `classpath:/config/`
4. `classpath:/`

فایل بیرونی بر فایل داخل JAR غلبه می‌کند چون PropertySource آن بالاتر می‌نشیند. این قرارداد، تنظیم Production بدون Rebuild است. `spring.config.additional-location` منبع اضافه می‌گذارد؛ `spring.config.location` مکان‌های پیش‌فرض را جایگزین می‌کند. دومی اگر فقط یک فایل بدهید، `application.yaml` داخل JAR دیگر خوانده نمی‌شود.

چند سند YAML با `---` از هم جدا می‌شوند. سند می‌تواند `spring.config.activate.on-profile` داشته باشد (فصل ۵).

---

## ۴.۵ آزمایش: چرا پورت عوض نشد

برنامه `server.port=8080` در YAML دارد، متغیر `SERVER_PORT=9090` ست است، و آرگومان `--server.port=7070` هم پاس شده. کدام پورت گوش می‌دهد؟

طبق اولویت این فصل، آرگومان خط فرمان برنده است: ۷۰۷۰. متغیر محیط فقط وقتی اثر دارد که آرگومان نباشد. برای تأیید، لاگ Tomcat خط `Tomcat started on port` را ببینید یا `local.server.port` را بعد از Ready بخوانید. `local.server.port` را خود سرور بعد از Bind می‌نویسد؛ برای پورت `0` (انتخاب تصادفی) تنها منبع قابل اتکا همین کلید است.

---

## ۴.۶ دام‌ها

- **رمز داخل Git.** `application.yaml` داخل JAR قابل استخراج است. رمز را از محیط یا Secret بگیرید.
- **`@PropertySource` با YAML.** پشتیبانی پیش‌فرض `@PropertySource` برای `.properties` است؛ YAML را به Environment استاندارد Boot بسپارید.
- **کلید اشتباه بدون شکست.** `@Value` با پیش‌فرض `${shop.currency:USD}` خطا را قورت می‌دهد. در Production برای تنظیم اجباری پیش‌فرض نگذارید یا با Validation شکست Startup را اجباری کنید.
- **تفاوت `server.port` و پورت واقعی.** اگر Bind شکست بخورد، Context اصلاً Ready نمی‌شود.

---

## ۴.۷ چک‌لیست

- [ ] می‌دانم جست‌وجو از PropertySource بالاتر شروع می‌شود.
- [ ] خط فرمان، متغیر محیط و فایل را به‌ترتیب غلبه مرتب می‌کنم.
- [ ] `@Value` را Snapshot زمان ساخت می‌دانم.
- [ ] `spring.config.location` را جایگزین مکان‌های پیش‌فرض می‌دانم نه الحاق.

---

## ۴.۸ جمع‌بندی

مقدار نهایی یک کلید، اولین مقدار در فهرست اولویت است. فصل بعد همین مکانیزم را با Profile به چند محیط جدا می‌کند بدون اینکه اولویت را دور بزند.

---

[← قبلی](03-springapplication-run-to-applicationcontext.md) | [فهرست](00-README.md) | [بعدی →](05-profiles-and-environment-separation.md)
