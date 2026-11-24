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

# ۷. Annotation و Reflection: از Compile تا Runtime

**هدف یادگیری:** چرخهٔ حیات Annotation (حاشیه‌نویسی) را از تعریف تا Retention ببینید؛ بفهمید Reflection چطور متادیتا را می‌خواند؛ و اتصال این دو به Spring، JPA و Validation را بدون جادو توضیح دهید.

**پیش‌نیاز:** فصل ۶. آشنایی با `@Override` و Annotationهای Spring روزمره.

**خروجی پایان فصل:** برای `@Service`، `@Transactional` و `@NotNull` می‌گویید هر کدام در چه زمانی و توسط چه کسی خوانده می‌شود.

---

## ۷.۱ Annotation داده است نه رفتار مستقیم

```java
@RestController
@RequestMapping("/orders")
public class OrderController { ... }
```

خودِ Annotation به‌تنهایی کاری نمی‌کند. یک **Processor** در Compile یا یک **Framework در Runtime** باید آن را بخواند و رفتار بسازد.

---

## ۷.۲ Retention: عمر متادیتا

| RetentionPolicy | تا کجا زنده است | مثال ذهنی |
|-----------------|-----------------|-----------|
| `SOURCE` | فقط منبع؛ در Class File نیست | بعضی Annotationهای ابزار |
| `CLASS` | در `.class`؛ به‌صورت پیش‌فرض Runtime نمی‌خواند | کمتر دیده‌شده در روزمره |
| `RUNTIME` | قابل خواندن با Reflection در اجرا | بخش بزرگ Spring / JPA / Validation |

چرخهٔ `@Service` (RUNTIME):

```text
نوشتن روی کلاس → javac داخل Class File
  → ClassLoader کلاس را بار می‌کند
  → Classpath Scanning / تعریف Bean
  → Reflection Annotation را می‌بیند
  → BeanDefinition ثبت می‌شود
```

---

## ۷.۳ Reflection: خواندن ساختار در Runtime

Reflection API اجازه می‌دهد کلاس، متد، فیلد و Annotation را در اجرا کشف کنید:

```java
Service svcAnn = OrderService.class.getAnnotation(Service.class);
Method m = OrderService.class.getMethod("create", CreateOrderRequest.class);
Transactional tx = m.getAnnotation(Transactional.class);
```

هزینه: کندتر از فراخوانی مستقیم، شکننده‌تر در برابر Rename، و در Native Image محدودیت بیشتر. Frameworkها نتیجه را Cache می‌کنند.

---

## ۷.۴ مسیر اجرا در Spring (خلاصه)

1. Boot استارتاپ می‌کند و کامپوننت‌ها را Scan می‌کند.
2. کلاس‌های دارای Stereotype (`@Component` و مشتقات) پیدا می‌شوند.
3. برای متدهای `@Transactional`، Proxy ساخته می‌شود که قبل/بعد Advice اجرا کند.
4. برای `@RequestMapping`، Handler Mapping ثبت می‌شود.
5. در هر Request، Mapping از روی متادیتای از‌پیش‌ثبت‌شده کار می‌کند — نه اینکه هر بار کل کلاس‌ها را از صفر Scan کند.

عمق Bootstrap: [spring-boot](../spring-boot/00-README.md).

---

## ۷.۵ Validation و Annotation

```java
public record CreateOrderRequest(@NotNull String customerId) {}
```

چرخه:

- Annotation روی پارامتر/فیلد با Retention RUNTIME
- `Validator` در زمان Binding (مثلاً با `@Valid`) متادیتا را می‌خواند
- نقض → `ConstraintViolation` → معمولاً ۴۰۰

این رفتار «داخل زبان» نیست؛ کتابخانهٔ Bean Validation + یکپارچگی Spring است.

---

## ۷.۶ Annotation Processing در Compile

مثل Lombok یا MapStruct: در Compile کد تولید می‌کنند. چرخه متفاوت است — خروجی `.class` اضافی قبل از Runtime آماده است. با Reflection Runtime قاطی نکنید.

---

## ۷.۷ امنیت و محدودیت

- `setAccessible` روی فیلد private در ماژول‌های JPMS سخت‌تر شده
- هر Reflection روی دادهٔ حساس باید آگاهانه باشد
- برای عملکرد بحرانی، بعد از Warm-up به مسیر مستقیم تکیه کنید

---

## ۷.۸ جمع‌بندی

Annotation قرارداد متادیتاست؛ Reflection و Processor آن را به رفتار تبدیل می‌کنند. بدون دانستن Retention و زمان خواندن، `@Transactional` همیشه جعبهٔ سیاه می‌ماند.

فصل بعد: Exception روی همین مسیر Request.

---

[← قبلی](06-generics-and-type-erasure-in-practice.md) | [فهرست](00-README.md) | [بعدی →](08-exceptions-on-the-request-path.md)
