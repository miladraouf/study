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

# ۶. ساختار پروژه و Conventionهای روزمره

**هدف یادگیری:** ساختار پکیج را به مرز `@ComponentScan` وصل کنید و بدانید هر کلاس در چرخهٔ Startup کجا کشف می‌شود.

**پیش‌نیاز:** فصل ۱ تا ۵. قرارداد HTTP در [java-backend](../java-backend/00-README.md) (فصل ۱۰) برای لایهٔ web مفروض است.

**خروجی پایان فصل:** یک درخت پکیج رسم می‌کنید که در آن کلاس اصلی، مرز اسکن، محل تنظیمات و محل فایل‌های `application` بدون ابهام باشند.

---

## ۶.۱ ریشهٔ اسکن، ریشهٔ معماری است

`@SpringBootApplication` روی کلاس `com.shop.ShopApplication` یعنی اسکن پیش‌فرض از `com.shop` به پایین است. کلاسی در `com.other.billing` دیده نمی‌شود، حتی اگر `@RestController` داشته باشد. علامت آن ۴۰۴ یا نبود Bean هنگام تزریق است، نه خطای کامپایل.

```text
src/main/java/com/shop/
  ShopApplication.java          ← مرز اسکن
  web/OrderController.java
  service/OrderService.java
  persistence/OrderRepository.java
  config/ShopConfiguration.java
src/main/resources/
  application.yaml
  application-prod.yaml
src/test/java/com/shop/...
```

لایه‌ها قرارداد تیمی‌اند، نه الزام Boot. الزام Boot این است که Stereotype زیر ریشهٔ اسکن باشد یا صریحاً `@Import` شود.

---

## ۶.۲ هر نوع کلاس کی وارد Context می‌شود

| قرارداد | کشف | نقش در اجرا |
|---------|-----|-------------|
| `@RestController` | Component Scan | Handler برای MVC |
| `@Service` | Component Scan | تراکنش و منطق دامنه؛ پروکسی در فصل ۱۹ |
| `@Repository` | Component Scan | ترجمهٔ استثنا به DataAccessException؛ جزئیات داده در [java-persistence](../java-persistence/00-README.md) |
| `@Configuration` | Component Scan | منبع `@Bean` |
| `@Bean` داخل Configuration | هنگام پردازش کلاس پیکربندی | تعریف صریح، بدون نیاز به Stereotype روی خود کلاس محصول |
| کلاس معمولی `new` | هرگز خودکار | خارج از چرخهٔ Boot |

`@Configuration` خودش باید دیده شود. اگر کلاس پیکربندی خارج از ریشه باشد، `@Bean`هایش وجود ندارند مگر `@Import` یا `scanBasePackages`.

```java
@SpringBootApplication(scanBasePackages = "com.shop")
public class ShopApplication { }
```

گسترش بی‌جهت `scanBasePackages` به کل `com` هزینهٔ Startup و خطر برداشتن Bean تصادفی از کتابخانه را بالا می‌برد.

---

## ۶.۳ منابع و تست

`src/main/resources` روی Classpath اصلی است. `src/test/resources/application.yaml` فقط در تست روی Environment می‌نشیند و می‌تواند کلیدهای اصلی را بپوشاند. این رفتار مطلوب است به شرطی که تیم بداند تست «همان فایل تولید» را اجرا نمی‌کند.

کد تولید را در `src/test` کپی نکنید تا پورت را عوض کنید. Profile `test` یا `@TestPropertySource` همان کار را روی چرخهٔ واقعی Property انجام می‌دهد (فصل ۱۷).

کلاس `public static void main` دوم در یک ماژول گیج‌کننده است. یک نقطهٔ ورود، یک مرز اسکن.

---

## ۶.۴ ماژول چندگانه

در پروژهٔ چندماژوله، `@SpringBootApplication` معمولاً در ماژول `app` است و دامنه در ماژول‌های دیگر. اسکن فقط وقتی کلاس‌های ماژول دیگر را می‌بیند که:

1. وابستگی Maven/Gradle برقرار باشد (کلاس روی Classpath).
2. پکیج آن‌ها زیر ریشهٔ اسکن باشد یا `@Import` شده باشند.

اشتباه رایج: ماژول `domain` با پکیج `com.shop.domain` و اپ با `com.shop.app`. اسکن از `com.shop.app` دامنه را نمی‌بیند. یا ریشه را `com.shop` بگذارید، یا پیکربندی دامنه را `@Import` کنید.

Auto-Configuration کتابخانه‌ای را با Component Scan اپلیکیشن پیدا نکنید. آن مسیر مال `AutoConfiguration.imports` است (فصل ۲۰).

---

## ۶.۵ Conventionهایی که Boot فرض می‌کند

- نام فایل `application.yaml` نه `config.yaml`، مگر مکان را عوض کنید.
- پکیج کلاس اصلی، مرز دامنهٔ کامپوننت است.
- `@SpringBootApplication` را روی یک کلاس نگه دارید. تکرار آن در تست با `@SpringBootTest` باید همان کلاس یا زیرکلاس مشخص باشد.
- DTO را `@Component` نکنید. DTO هر Request با `new` یا Jackson ساخته می‌شود و نباید Singleton شود.
- Entity را `@Component` نکنید. چرخهٔ Entity مال Persistence Context است، نه مال BeanFactory.

---

## ۶.۶ دام روزمره

1. **کنترلر در پکیج بالاتر از کلاس main.** کامپایل موفق، اسکن خالی، ۴۰۴.
2. **`@Component` روی کلاس پیکربندی کتابخانه داخل JAR شخص ثالث بدون اینکه پکیج اسکن شود.** آن Bean هرگز ساخته نمی‌شود. برای کتابخانه Starter بسازید.
3. **منطق در Controller که مستقیم Repository را صدا می‌زند.** Boot مانع نیست؛ تست لایه و تراکنش سخت می‌شود. Service مرز `@Transactional` است ([java-persistence](../java-persistence/00-README.md)).
4. **فایل YAML در `src/main/java`.** روی Classpath منابع نمی‌نشیند مگر build غیرمعمول.

---

## ۶.۷ چک‌لیست

- [ ] ریشهٔ `@ComponentScan` را با پکیج کلاس اصلی یکی می‌دانم.
- [ ] DTO و Entity را Bean نمی‌کنم.
- [ ] در چندماژوله، Classpath و پکیج را هر دو چک می‌کنم.
- [ ] `src/test/resources` را سایهٔ پیکربندی تست می‌دانم نه راز.

---

## ۶.۸ جمع‌بندی

ساختار خوب یعنی مرز اسکن واضح و لایهٔ مشخص. فصل بعد روی همان Beanهای کشف‌شده، سبک تزریق وابستگی و لحظهٔ Populate را باز می‌کند.

---

[← قبلی](05-profiles-and-environment-separation.md) | [فهرست](00-README.md) | [بعدی →](07-dependency-injection-styles.md)
