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

# ۱۶. `@Conditional` و مکانیزم Auto-Configuration

**هدف یادگیری:** Auto-Configuration را به‌صورت مجموعه‌ای از `@Configuration` مشروط بخوانید و پیش‌بینی کنید یک Bean چرا ساخته شد یا با `@ConditionalOnMissingBean` کنار رفت.

**پیش‌نیاز:** فصل ۲، ۳ و ۸. اثر این مکانیزم روی DataSource در [java-persistence](../java-persistence/00-README.md) (فصل ۷) دیده می‌شود.

**خروجی پایان فصل:** یک کلاس Auto-Config نمونه را خط‌به‌خط به شرط‌ها ترجمه می‌کنید و گزارش شرط Startup را برای یک Bean مشخص تفسیر می‌کنید.

---

## ۱۶.۱ کی شرط ارزیابی می‌شود

شرط‌ها هنگام پردازش پیکربندی در refresh ارزیابی می‌شوند، نه در هر Request. نتیجه این است که BeanDefinition یا ثبت می‌شود یا هرگز وجود ندارد. ارزان‌ترین شکست، شکست شرط است: نمونه‌ای ساخته نمی‌شود و `@PostConstruct`ای در کار نیست.

```java
@AutoConfiguration
@ConditionalOnClass(DataSource.class)
@ConditionalOnProperty(prefix = "shop.ds", name = "enabled", havingValue = "true")
public class ShopDataSourceAutoConfiguration {

    @Bean
    @ConditionalOnMissingBean
    DataSource dataSource(ShopDataProperties props) {
        return DataSourceBuilder.create().url(props.url()).build();
    }
}
```

| Annotation | سؤال |
|------------|------|
| `@ConditionalOnClass` | آیا کلاس روی Classpath قابل Load است؟ |
| `@ConditionalOnMissingClass` | آیا عمداً غایب است؟ |
| `@ConditionalOnBean` | آیا Bean دیگری همین حالا ثبت شده؟ |
| `@ConditionalOnMissingBean` | آیا کاربر خودش این نوع را تعریف نکرده؟ |
| `@ConditionalOnProperty` | آیا Environment این مقدار را دارد؟ |
| `@ConditionalOnWebApplication` | آیا Context وب است؟ |

`@Conditional` روی `@Bean` فقط همان متد را فیلتر می‌کند. روی کلاس، اگر شکست بخورد هیچ متد `@Bean` آن کلاس پردازش نمی‌شود.

---

## ۱۶.۲ فهرست Auto-Configuration

در Boot ۳ کلاس‌ها از فایل زیر کشف می‌شوند، نه از اسکن پکیج اپلیکیشن:

```text
META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports
```

هر خط یک نام کلاس. `@EnableAutoConfiguration` این نام‌ها را Import می‌کند و شرط‌ها را اجرا می‌کند. به همین دلیل JAR روی Classpath «ممکن است» رفتار را عوض کند (فصل ۲) بدون اینکه پکیج آن زیر `com.shop` باشد.

ترتیب نسبت به `@Component` شما با `@AutoConfigureBefore` و `@AutoConfigureAfter` و `@AutoConfiguration(after = ...)` کنترل می‌شود. این ترتیب برای `@ConditionalOnBean` حیاتی است: اگر شرط را قبل از ثبت Bean کاربر ارزیابی کنید، فکر می‌کنید Bean غایب است و یکی دیگر می‌سازید. سپس دو Bean هم‌نوع دارید.

کاربر با تعریف خودش باید برنده باشد. الگوی Boot این است: Auto-Config را بعد از پیکربندی کاربر بچینید و با `@ConditionalOnMissingBean` عقب بنشینید.

---

## ۱۶.۳ کنار گذاشتن صریح

```yaml
spring:
  autoconfigure:
    exclude:
      - org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration
```

یا `@SpringBootApplication(exclude = DataSourceAutoConfiguration.class)`.

Exclude یعنی آن کلاس Import مؤثر نمی‌شود. JAR هنوز هست. اگر کلاس را از Classpath حذف کنید، شرط `@ConditionalOnClass` خودش شکست می‌خورد و Exclude لازم نیست. وقتی Exclude لازم است که کلاس هست ولی نمی‌خواهید آن پیکربندی خاص اجرا شود.

`--debug` گزارش مثبت و منفی شرط‌ها را در لاگ Startup چاپ می‌کند. برای یک شکست «چرا DataSource ساخته نشد» اول آن گزارش را بخوانید، بعد YAML را.

---

## ۱۶.۴ خواندن یک Auto-Config واقعی

الگوی ذهنی `DataSourceAutoConfiguration` (ساده‌شده):

1. کلاس‌های JDBC روی Classpath باشند.
2. نوع Context اجازه بدهد.
3. اگر کاربر DataSource نداده، از Propertyهای `spring.datasource` یکی بساز.
4. اگر URL نباشد، در حالت غیر embedded شکست قابل‌فهم بده نه یک اتصال پوچ.

پس «Starter JPA را اضافه کردم و برنامه بالا نیامد» اغلب شرط Property است نه خراب بودن Hibernate. چرخهٔ اتصال بعد از ساخته شدن Bean شروع می‌شود و مال این فصل نیست؛ مال [java-persistence](../java-persistence/00-README.md) است.

شرط `@ConditionalOnBean` را با احتیاط در کد خودتان استفاده کنید. وابستگی به ترتیب ثبت، تست را شکننده می‌کند. برای اپلیکیشن معمولی، `@Autowired` اجباری در سازنده صادق‌تر است: اگر Bean نباشد، همان Startup با خطای نبود وابستگی می‌میرد.

---

## ۱۶.۵ آزمایش فکری

شما `@Bean DataSource` تعریف کرده‌اید ولی هنوز دو DataSource می‌بینید. محتمل‌ها:

1. شرط MissingBean نوع دیگری را چک می‌کند (مثلاً `DataSource` در برابر پیاده‌سازی خاص) و Bean شما نوع مورد انتظار را ندارد.
2. Auto-Config شما قبل از `@Bean` کاربر ارزیابی شده.
3. تست یک Context دوم با Auto-Config کامل بالا کرده.

در هر سه، گزارش شرط و نام Beanها در `/actuator/beans` (فقط محیط امن) از حدس سریع‌تر است.

---

## ۱۶.۶ چک‌لیست

- [ ] شرط را تصمیم زمان Startup می‌دانم نه زمان Request.
- [ ] کشف Auto-Config را از Component Scan جدا می‌کنم.
- [ ] `@ConditionalOnMissingBean` را ابزار عقب‌نشینی در برابر تعریف کاربر می‌دانم.
- [ ] Exclude را با حذف JAR اشتباه نمی‌گیرم.
- [ ] برای عیب‌یابی اول گزارش `--debug` را می‌خوانم.

---

## ۱۶.۷ جمع‌بندی

Auto-Configuration کد جادویی نیست؛ پیکربندی مشروط است که از یک فایل imports وارد می‌شود. فصل بعد همین Context را در تست، کامل یا برش‌خورده، بالا می‌آورد.

---

[← قبلی](15-scopes-singleton-request-session-proxy.md) | [فهرست](00-README.md) | [بعدی →](17-testing-springboottest-mockmvc-slices.md)
