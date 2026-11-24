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

# ۵. Profile و جداسازی محیط‌ها

**هدف یادگیری:** Profile (نمایهٔ محیط) را به‌صورت فیلتر روی Bean و روی PropertySource ببینید و مسیر فعال‌سازی را از آرگومان تا `@Profile` دنبال کنید.

**پیش‌نیاز:** فصل ۴. خلاصه در [java-backend](../java-backend/00-README.md) (فصل ۱۶).

**خروجی پایان فصل:** برای یک استقرار می‌گویید کدام فایل Property بار شده، کدام Bean به‌خاطر Profile ساخته نشده، و چرا `default` ناگهان غیب شده است.

---

## ۵.۱ Profile دو کار متفاوت می‌کند

1. **فایل پیکربندی:** اگر `prod` فعال باشد، `application-prod.yaml` علاوه بر `application.yaml` خوانده می‌شود و برای کلیدهای مشترک بر فایل پایه غلبه می‌کند.
2. **ثبت Bean:** `@Profile("prod")` یعنی BeanDefinition فقط وقتی وارد چرخهٔ ساخت می‌شود که آن Profile فعال باشد. Bean غیرفعال اصلاً Instantiate نمی‌شود؛ `@PostConstruct` آن هم صدا زده نمی‌شود.

این دو با هم اشتباه می‌شوند. فایل Profile می‌تواند Property را عوض کند در حالی که همان Beanها زنده بمانند. `@Profile` مجموعهٔ Bean را عوض می‌کند.

```java
@Configuration
@Profile("prod")
public class ProdDataConfig {
    @Bean
    DataSource dataSource(ShopProperties props) {
        return DataSourceBuilder.create().url(props.url()).build();
    }
}
```

اگر `prod` فعال نباشد، این `@Bean` در Context نیست. Auto-Config ممکن است DataSource دیگری بسازد چون `@ConditionalOnMissingBean` هنوز کسی را ندیده. نتیجه: محیط dev «به ظاهر درست» با H2 بالا می‌آید و شما فکر می‌کنید پیکربندی تولید هم همان است.

---

## ۵.۲ فعال‌سازی

هر کدام از این‌ها `spring.profiles.active` را ست می‌کند و اولویت فصل ۴ برقرار است:

```text
java -jar shop.jar --spring.profiles.active=prod
SPRING_PROFILES_ACTIVE=prod
```

در YAML:

```yaml
spring:
  profiles:
    active: dev
```

آرگومان خط فرمان بر مقدار داخل فایل غلبه می‌کند. پس فایل داخل JAR نباید بتواند Profile تولیدِ پاس‌شده از محیط را لغو کند؛ اگر می‌لغو کند، جای دیگری (مثلاً System Property زودتر) دخالت کرده است.

چند Profile با ویرگول: `prod,audit`. هر دو فایل و هر دو `@Profile` در نظر گرفته می‌شوند.

عبارت‌ها: `@Profile("!prod")` یعنی همهٔ محیط‌ها جز تولید. `@Profile({"dev", "test"})` یعنی اجتماع.

---

## ۵.۳ گروه Profile

```yaml
spring:
  profiles:
    group:
      prod:
        - prod
        - metrics
```

فعال کردن `prod` گروه را باز می‌کند و `metrics` را هم فعال می‌کند. گروه فقط نام‌ها را گسترش می‌دهد؛ اولویت Property را عوض نمی‌کند. اگر دو فایل یک کلید را تعریف کنند، ترتیب اعلام Profile در نتیجه اثر دارد. برای کلیدهای حساس در یک فایل متعارف بنویسید تا ترتیب، رفتار پنهان نشود.

---

## ۵.۴ سند YAML و `on-profile`

```yaml
spring:
  config:
    activate:
      on-profile: prod
server:
  port: 8080
---
spring:
  config:
    activate:
      on-profile: dev
server:
  port: 8081
```

سند بدون شرط همیشه بار می‌شود. سند مشروط فقط وقتی Profile جور باشد PropertySource خودش را اضافه می‌کند. این کار جایگزین فایل جداست، نه جایگزین `@Profile` روی Bean.

`spring.profiles.default` وقتی هیچ Profile فعالی نیست اعمال می‌شود. به محض `active`، پیش‌فرض کنار می‌رود. دام کلاسیک تست: `@ActiveProfiles("test")` باعث می‌شود Beanهای `@Profile("default")` دیگر ساخته نشوند.

---

## ۵.۵ Profile در تست و در تولید

| مکان | ابزار | اثر |
|------|--------|-----|
| تست | `@ActiveProfiles("test")` | همان فیلتر Bean و فایل `application-test.yaml` |
| تست slice | ممکن است Profile را نادیده بگیرد اگر Context کش شود | کلید کش TestContext شامل Profile است |
| تولید | متغیر محیط، نه فایل commit‌شده | محیط را از Artifact جدا می‌کند |

منطق کسب‌وکار را با `if (profile.equals("prod"))` داخل Service ننویسید. همان تصمیم باید به‌صورت Bean متفاوت یا Property باشد تا تست بتواند آن را عوض کند بدون بازنویسی شاخه.

---

## ۵.۶ آزمایش فکری

`application.yaml` مقدار `shop.currency=IRR` دارد. `application-prod.yaml` همان کلید را `EUR` کرده. Profile فعال نیست. کدام مقدار در Bean است؟

فایل `prod` خوانده نمی‌شود. مقدار `IRR` است. اگر کسی فکر می‌کند «آخرین فایل الفبایی برنده است»، مدل PropertySource را با مدل Profile قاطی کرده است.

---

## ۵.۷ چک‌لیست

- [ ] فایل Profile و `@Profile` روی Bean را دو مکانیزم جدا می‌دانم.
- [ ] می‌دانم فعال شدن هر Profile، نمایهٔ `default` را کنار می‌گذارد.
- [ ] Profile تولید را از محیط می‌گیرم نه از YAML داخل Git.
- [ ] گروه Profile را گسترش نام می‌دانم نه تغییر اولویت.

---

## ۵.۸ جمع‌بندی

Profile فیلتر محیط است: هم روی فایل پیکربندی، هم روی حضور Bean. با پایان سطح Foundations می‌دانید Boot چه را خودکار می‌کند، Property از کجا می‌آید، و Context کی Ready می‌شود. فصل بعد ساختار روزمرهٔ پروژه را روی همین قواعد می‌چیند.

---

[← قبلی](04-environment-propertysource-and-precedence.md) | [فهرست](00-README.md) | [بعدی →](06-project-structure-and-everyday-conventions.md)
