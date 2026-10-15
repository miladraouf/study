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

# ۹. Composition: `andThen`، `compose`، `and`، `or`، `negate`

**هدف یادگیری:** رفتارهای کوچک را بدون کلاس جدید به Pipeline خوانا تبدیل کنید و محدودیت‌های Composition را بشناسید.

**پیش‌نیاز:** فصل‌های [۶](06-predicate-and-bipredicate.md)، [۷](07-function-bifunction-operators.md)، [۸](08-consumer-biconsumer-supplier.md).

**خروجی پایان فصل:** می‌توانید یک سیاست چندمرحله‌ای را با ترکیب Predicate/Function/Consumer بنویسید و نقطهٔ شکست Exception در زنجیره را پیش‌بینی کنید.

---

## ۱. چرا Composition؟

به‌جای یک Lambda صدخطی، واحدهای نام‌دار بسازید و ترکیب کنید:

```java
Predicate<Order> rule = isPaid.and(notRefunded).and(withinWindow);
Function<Order, Receipt> pipeline = enrich.andThen(tax).andThen(render);
Consumer<Receipt> sink = persist.andThen(notify);
```

مزیت: تست واحد روی هر قطعه، بازاستفاده، و خواندن مثل جمله.

## ۲. جدول مرجع سریع

| تایپ | متدها | معنی |
|------|--------|------|
| `Predicate` | `and`, `or`, `negate` | منطق بولین با Short-circuit |
| `Function` | `andThen`, `compose` | زنجیرهٔ نگاشت |
| `Consumer` | `andThen` | زنجیرهٔ اثر جانبی |
| `BiFunction` | `andThen` | بعد از `apply` دوآرگومانی، یک Function روی نتیجه |

`Supplier` ترکیب داخلی استاندارد در خود Interface ندارد؛ معمولاً با `() -> f.apply(s.get())` یا متد کمکی خودتان ترکیب می‌شود.

## ۳. الگوی عملی: از ورودی تا اثر

```java
Predicate<RawEvent> valid = EventRules::valid;
Function<RawEvent, DomainEvent> toDomain = mapper::toDomain;
Consumer<DomainEvent> publish = bus::publish;

void handle(RawEvent raw) {
    if (!valid.test(raw)) return;
    publish.accept(toDomain.apply(raw));
}
```

فشرده‌تر (گاهی زیاده‌روی):

```java
Consumer<RawEvent> handle = raw -> {
    if (valid.test(raw)) publish.accept(toDomain.apply(raw));
};
```

Composition وقتی می‌درخشد که قطعات در چند مسیر دوباره استفاده شوند؛ برای یک مسیر خطی یک‌بارمصرف، متد خصوصی شفاف‌تر است.

## ۴. Exception در زنجیره

```java
Consumer<T> a = …;
Consumer<T> b = …;
Consumer<T> both = a.andThen(b);
```

اگر `a.accept` پرتاب کند، `b` اجرا نمی‌شود. برای «هر دو را حتماً تلاش کن» باید خودتان `try/finally` بنویسید — Default Method چنین ضمانتی ندارد.

همین منطق برای `Function.andThen`: شکست مرحلهٔ اول = عدم اجرای بعد.

## ۵. ترتیب Predicateهای گران

```java
Predicate<User> can = cheapNullCheck
        .and(cheapLocalFlag)
        .and(expensiveRemoteCall);
```

Short-circuit دوست شماست؛ برعکس نوشتن یعنی هزینهٔ بی‌دلیل.

## ۶. `compose` را کی استفاده کنیم؟

وقتی از قبل «تابع بیرونی» را دارید و می‌خواهید پیش‌پردازش وصل کنید:

```java
Function<String, Integer> parse = Integer::parseInt;
Function<Object, Integer> parseAny = parse.compose(Object::toString);
```

اگر تیم با `compose` گیج می‌شود، بنویسید:

```java
Function<Object, Integer> parseAny = obj -> parse.apply(obj.toString());
```

یا `Object::toString` را `andThen` روی یک Function ورودی جدا کنید.

## ۷. ترکیب با Method Reference نام‌دار

```java
final class MoneyOps {
    static BigDecimal tax(BigDecimal net) { … }
    static BigDecimal round(BigDecimal v) { … }
}

Function<BigDecimal, BigDecimal> priced =
        ((UnaryOperator<BigDecimal>) MoneyOps::tax).andThen(MoneyOps::round);
```

Cast گاهی برای کمک به Inference لازم است؛ جایگزین تمیز: متد `MoneyOps.priced()` که همان Composition را برمی‌گرداند.

## ۸. محدودیت‌ها — چه چیزی Composition نیست

- کنترل جریان پیچیده (`if/else` چندشاخه، حلقه، early return غنی) → متد معمولی.
- مدیریت Transaction / Lock → جنبه‌های جدا؛ داخل Lambda قاطی نکنید مگر هوک صریح API.
- Checked Exception → SAMهای استاندارد نمی‌ترکند؛ فصل ۱۵.

## ۹. جمع‌بندی

- Composition = واحدهای کوچک + Default Methodهای JDK.
- Short-circuit و توقف با Exception را در طراحی لحاظ کنید.
- خوانایی > زنجیرهٔ طولانی بدون نام.

---

**قبلی:** [۸. Consumer و Supplier](08-consumer-biconsumer-supplier.md) · **بعدی:** [۱۰. Primitive Specialization](10-primitive-specializations.md)
