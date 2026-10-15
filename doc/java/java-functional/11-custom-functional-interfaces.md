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

# ۱۱. ساخت Functional Interface سفارشی و راهنمای طراحی

**هدف یادگیری:** بدانید کی تایپ استاندارد کافی است و کی باید SAM دامنهٔ خودتان را بسازید؛ قرارداد نام‌گذاری و مستندسازی را رعایت کنید.

**پیش‌نیاز:** [فصل ۲](02-functional-interface-sam-and-annotation.md) و نقشهٔ پکیج [۵](05-java-util-function-package-map.md).

**خروجی پایان فصل:** می‌توانید برای یک هوک دامنه Interface بنویسید، `@FunctionalInterface` بگذارید، و Default Method کمکی مفید اضافه کنید بدون شکستن SAM.

---

## ۱. قانون اول: اول استاندارد، بعد سفارشی

اگر نقش دقیقاً `T → boolean` یا `T → R` است و نام کسب‌وکار ارزش اضافه‌ای ندارد، از `Predicate` / `Function` استفاده کنید.

سفارشی وقتی ارزش دارد که:

1. **نام دامنه** خوانایی API را بالا ببرد (`RefundPolicy`, `RateLimiter`, `SkuNormalizer`)؛
2. **Checked Exception** بخشی از قرارداد باشد؛
3. **Semantics اضافه** دارید (مثلاً همیشه idempotent، یا باید Thread-Safe باشد) که باید در Javadoc تایپ بیاید؛
4. می‌خواهید Default Methodهای دامنه (`RefundPolicy.andThenPolicy`) داشته باشید نه فقط `Predicate.and`.

## ۲. اسکلت پیشنهادی

```java
@FunctionalInterface
public interface RefundPolicy {
    /**
     * @return true اگر سفارش برای Refund واجد شرایط است
     */
    boolean allows(Order order);

    default RefundPolicy and(RefundPolicy other) {
        Objects.requireNonNull(other);
        return order -> this.allows(order) && other.allows(order);
    }

    static RefundPolicy paidOnly() {
        return Order::isPaid;
    }
}
```

نکات:

- `@FunctionalInterface` بگذارید؛
- SAM را با فعل دامنه نام‌گذاری کنید نه لزوماً `test`/`apply` — مگر بخواهید با استاندارد هم‌نام بمانید؛
- در Default Method، `Objects.requireNonNull` مثل JDK.

## ۳. سازگاری با تایپ استاندارد

گاهی هر دو را می‌خواهید:

```java
@FunctionalInterface
public interface RefundPolicy extends Predicate<Order> {
    boolean allows(Order order);

    @Override
    default boolean test(Order order) {
        return allows(order);
    }
}
```

مزیت: به `stream.filter(policy)` می‌چسبد. هزینه: دو نام برای یک مفهوم — در Javadoc روشن کنید کدام Canonical است.

جایگزین بدون extends: متد آداپتر `asPredicate()`.

## ۴. چند آرگومان و Context

اگر بیش از دو پارامتر دارید، به‌جای `TriFunction` خودساخته، یک Type Context بسازید:

```java
public record PricingContext(Customer customer, Cart cart, Instant at) {}

@FunctionalInterface
public interface Pricer {
    Money price(PricingContext ctx);
}
```

خوانایی و تکامل API بهتر از `fn(a,b,c,d)` است.

## ۵. Exception در Signature

```java
@FunctionalInterface
public interface SqlQuery<T> {
    T execute(Connection c) throws SQLException;
}
```

این دقیقاً دلیلی است که `Function` کافی نیست. الگوهای Adapter به `Function` در [فصل ۱۵](15-checked-exceptions-in-lambdas.md).

## ۶. آنچه نباید بکنید

- انفجار `Function2`, `Function3`, … بدون نیاز؛
- Interface بدون معنای دامنه فقط برای دور زدن Generics؛
- گذاشتن State اجباری داخل Functional Interface (فیلد در پیاده‌سازی ناشناس پیچیده) — برای State، کلاس واقعی؛
- شکستن SAM با متد Abstract دوم «برای راحتی».

## ۷. تست‌پذیری

تایپ سفارشی را مثل هر قرارداد تست کنید:

```java
assertTrue(RefundPolicy.paidOnly().allows(paidOrder));
assertFalse(RefundPolicy.paidOnly().and(o -> false).allows(paidOrder));
```

## ۸. جمع‌بندی

- استاندارد برای نقش‌های عمومی؛ سفارشی برای زبان دامنه، Exception، یا قرارداد معنایی.
- یک SAM + Default/Static کمکی؛ نام فعلی.
- در صورت نیاز، پل به `Predicate`/`Function` بزنید نه اینکه چرخ را از صفر تکرار کنید.

---

**قبلی:** [۱۰. Primitive](10-primitive-specializations.md) · **بعدی:** [۱۲. APIهای روزمره](12-everyday-apis-collections-stream-optional-comparator.md)
