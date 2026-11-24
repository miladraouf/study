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

# ۲۰. ساخت Starter و Auto-Configuration سفارشی

**هدف یادگیری:** یک قابلیت کتابخانه‌ای را طوری بسته کنید که با آمدن JAR روی Classpath، شرطی و قابل‌بازنویسی توسط برنامهٔ میزبان فعال شود.

**پیش‌نیاز:** فصل ۲ و ۱۶. تست سبک با `ApplicationContextRunner` در فصل ۱۷ معرفی شد. بسته‌بندی Maven در [build-and-maven](../build-and-maven/00-README.md). مدل چرخه در [java-backend](../java-backend/00-README.md) (فصل ۱۲).

**خروجی پایان فصل:** دو ماژول `autoconfigure` و `starter` را طراحی می‌کنید که Bean پیش‌فرض می‌سازند، با `@ConditionalOnMissingBean` کنار می‌روند، و Property را با `@ConfigurationProperties` می‌گیرند.

---

## ۲۰.۱ چرا Component Scan کتابخانه کافی نیست

اگر کلاس کتابخانه `@Component` باشد، فقط وقتی ساخته می‌شود که پکیجش زیر اسکن میزبان باشد (فصل ۶). کتابخانه نباید پکیج مشتری را حدس بزند. مسیر رسمی Boot این است که میزبان `@EnableAutoConfiguration` دارد و شما نام کلاس را در `AutoConfiguration.imports` می‌گذارید.

دو Artifact جدا رسم رایجی است:

| ماژول | محتوا | وابستگی |
|-------|--------|---------|
| `shop-spring-boot-autoconfigure` | کلاس `@AutoConfiguration`، Properties، فایل imports | `optional` به کتابخانهٔ واقعی |
| `shop-spring-boot-starter` | تقریباً فقط POM | وابستگی به autoconfigure و کتابخانه |

Starter خالی از منطق، مشتری را از فهرست بلند وابستگی نجات می‌دهد. autoconfigure را می‌توان بدون Starter هم آورد اگر کسی بخواهد وابستگی را دستی کنترل کند.

---

## ۲۰.۲ کلاس پیکربندی

```java
@AutoConfiguration
@EnableConfigurationProperties(ShopClientProperties.class)
@ConditionalOnClass(ShopClient.class)
public class ShopClientAutoConfiguration {

    @Bean
    @ConditionalOnMissingBean
    ShopClient shopClient(ShopClientProperties props) {
        return new ShopClient(props.baseUrl(), props.timeout());
    }
}
```

```java
@ConfigurationProperties(prefix = "shop.client")
public record ShopClientProperties(URI baseUrl, Duration timeout) {
    public ShopClientProperties {
        if (timeout == null) {
            timeout = Duration.ofSeconds(2);
        }
    }
}
```

فایل منابع:

```text
META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports
```

محتوا یک خط، نام کلاس پیکربندی:

```text
com.shop.boot.ShopClientAutoConfiguration
```

اگر این فایل در JAR نهایی نباشد، شرط‌ها هرگز ارزیابی نمی‌شوند. این شایع‌ترین «Starter من هیچ کاری نمی‌کند» است. در تست، `jar tf` یا نگاه به `target/classes/META-INF/spring` را عادت کنید.

`@ConditionalOnClass(ShopClient.class)` باعث می‌شود اگر کسی ماژول پیاده‌سازی را کنار بگذارد، پیکربندی بی‌صدا کنار برود و وسط refresh خطای `ClassNotFoundException` ندهد.

---

## ۲۰.۳ عقب‌نشینی در برابر کاربر

کاربر میزبان باید بتواند بنویسد:

```java
@Bean
ShopClient shopClient() {
    return new ShopClient(URI.create("http://localhost"), Duration.ofMillis(50));
}
```

`@ConditionalOnMissingBean` روی متد شما باید مانع ساخت نمونهٔ دوم شود. برای این کار Auto-Config شما باید بعد از پیکربندی کاربر دیده شود. `@AutoConfiguration` در Boot ۳ این ترتیب را نسبت به `@Component` کاربر بهتر از `@Configuration` خام مدیریت می‌کند. جایگزینی با `@Configuration` ساده فقط وقتی معنی دارد که دلیل نسخه‌ای داشته باشید.

Property را در `additional-spring-configuration-metadata.json` توصیف کنید تا IDE تکمیل خودکار بدهد. پردازندهٔ `spring-boot-configuration-processor` در Scope پیش‌پردازش این فایل را از روی رکورد می‌سازد. این به چرخهٔ اجرا ربط ندارد؛ به تجربهٔ پیکربندی ربط دارد.

---

## ۲۰.۴ تست با Context کوچک

```java
class ShopClientAutoConfigurationTest {
    private final ApplicationContextRunner runner = new ApplicationContextRunner()
            .withConfiguration(AutoConfigurations.of(ShopClientAutoConfiguration.class));

    @Test
    void backsOffWhenUserProvidesBean() {
        runner.withBean(ShopClient.class, () -> new ShopClient(URI.create("http://x"), Duration.ofMillis(1)))
                .run(ctx -> assertThat(ctx).hasSingleBean(ShopClient.class));
    }
}
```

این تست کل Boot وب را بالا نمی‌آورد. سناریوی دوم: بدون کلاس `ShopClient` روی Classpath (ماژول جدا) شرط منفی است. سناریوی سوم: `shop.client.base-url` از PropertySource تست Bind شده است.

تست را به اسکن پکیج `com.shop` میزبان گره نزنید. اگر گره بزنید، Component Scan را تست می‌کنید نه فایل imports را.

---

## ۲۰.۵ دام‌های انتشار

- نسخهٔ Spring Boot را در کتابخانه سخت قفل نکنید؛ BOM میزبان باید نسخه را مدیریت کند. در کتابخانه وابستگی `optional` باشد و نسخهٔ تکراری ناسازگار نگذارید.
- `@ComponentScan` روی Auto-Config، پکیج کتابخانه را به شکل غیرمنتظره وارد Context میزبان می‌کند.
- کار سنگین شبکه را در `@Bean` هنگام Startup انجام ندهید؛ ساخت شیء کلاینت کافی است. اتصال را تنبل یا در اولین فراخوانی بگیرید وگرنه هر برنامه‌ای که Starter را دارد حتی در تست به شبکهٔ شما وابسته می‌شود.
- راز پیش‌فرض داخل JAR کتابخانه نگذارید.

---

## ۲۰.۶ چک‌لیست

- [ ] کشف را با `AutoConfiguration.imports` انجام می‌دهم نه با امید به اسکن میزبان.
- [ ] `@ConditionalOnClass` و `@ConditionalOnMissingBean` هر دو حاضرند.
- [ ] Property نوع‌دار دارم نه فقط `@Value` پراکنده.
- [ ] عقب‌نشینی را با `ApplicationContextRunner` تست می‌کنم.
- [ ] نسخهٔ Boot را در Starter دوباره قفل ناسازگار نمی‌کنم.

---

## ۲۰.۷ جمع‌بندی

Starter سفارشی همان مکانیزم فصل ۱۶ است که شما نویسنده‌اش هستید: Import مشروط، پیش‌فرض قابل جایگزینی، و تست روی Context کوچک. فصل بعد مشاهدهٔ عملیاتی Processی را می‌گوید که این Beanها داخلش کار می‌کنند.

---

[← قبلی](19-spring-aop-proxy-and-advice.md) | [فهرست](00-README.md) | [بعدی →](21-observability-micrometer-and-ops-endpoints.md)
