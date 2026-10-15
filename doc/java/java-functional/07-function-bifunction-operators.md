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

# ۷. Function، BiFunction، UnaryOperator و BinaryOperator

**هدف یادگیری:** خانوادهٔ تبدیل (`T → R`) را کامل بشناسید و Operator را وقتی Type یکسان است درست انتخاب کنید.

**پیش‌نیاز:** [فصل ۶](06-predicate-and-bipredicate.md).

**خروجی پایان فصل:** می‌توانید `map` / `compute` / کاهش دوتایی را با Function یا Operator بیان کنید و `identity` / `andThen` / `compose` را از هم تفکیک دهید.

---

## ۱. Function و BiFunction

```java
@FunctionalInterface
public interface Function<T, R> {
    R apply(T t);
    default <V> Function<T, V> andThen(Function<? super R, ? extends V> after) { … }
    default <V> Function<V, R> compose(Function<? super V, ? extends T> before) { … }
    static <T> Function<T, T> identity() { return t -> t; }
}
```

```java
BiFunction<T, U, R>  →  R apply(T t, U u)
```

مثال:

```java
Function<Order, BigDecimal> amount = Order::amount;
Function<String, Integer> len = String::length;

BiFunction<String, Integer, String> repeat = String::repeat; // Java 11 String.repeat
BiFunction<BigDecimal, BigDecimal, BigDecimal> max = BigDecimal::max;
```

## ۲. UnaryOperator و BinaryOperator

```java
public interface UnaryOperator<T> extends Function<T, T> {
    static <T> UnaryOperator<T> identity() { return t -> t; }
}

public interface BinaryOperator<T> extends BiFunction<T, T, T> {
    static <T> BinaryOperator<T> minBy(Comparator<? super T> c) { … }
    static <T> BinaryOperator<T> maxBy(Comparator<? super T> c) { … }
}
```

کی Operator؟ وقتی می‌خواهید در Signature به خواننده بگویید «نوع عوض نمی‌شود»:

```java
UnaryOperator<String> upper = String::toUpperCase;
BinaryOperator<BigDecimal> sum = BigDecimal::add;

List<String> names = …
names.replaceAll(String::strip); // UnaryOperator<String>
```

`Stream.reduce(BinaryOperator)` و `reduce(identity, BinaryOperator)` دقیقاً روی همین قرارداد سوارند.

## ۳. `compose` در برابر `andThen`

هر دو Pipeline می‌سازند؛ تفاوت در **ترتیب خواندن**:

```java
Function<Integer, Integer> times2 = x -> x * 2;
Function<Integer, Integer> plus3 = x -> x + 3;

Function<Integer, Integer> a = times2.andThen(plus3); // اول ×2 بعد +3
Function<Integer, Integer> b = times2.compose(plus3); // اول +3 بعد ×2

a.apply(10); // (10*2)+3 = 23
b.apply(10); // (10+3)*2 = 26
```

قاعده:

- `f.andThen(g)` ≡ `g(f(x))` — «بعدش g»
- `f.compose(g)` ≡ `f(g(x))` — «قبلش g»

برای خوانایی تیمی، اغلب فقط `andThen` را استاندارد کنید تا جهت ذهنی یکی بماند.

## ۴. `Function.identity`

```java
Function<Order, Order> id = Function.identity();
Map<Id, Order> map = orders.stream()
        .collect(Collectors.toMap(Order::id, Function.identity()));
```

بهتر از `o -> o` است چون Intent را روشن می‌کند و گاهی JVM همان Instance ثابت را به اشتراک می‌گذارد.

## ۵. BiFunction در Map API

```java
map.merge(key, 1, Integer::sum);
map.compute(key, (k, v) -> v == null ? 1 : v + 1);
map.computeIfAbsent(key, k -> new ArrayList<>());
```

اینجا `Integer::sum` یک `BinaryOperator<Integer>` / `BiFunction` است؛ `k -> new ArrayList<>()` یک `Function<? super K, ? extends V>`.

## ۶. استخراج چندمرحله‌ای

```java
Function<Invoice, Customer> customer = Invoice::customer;
Function<Customer, String> email = Customer::email;
Function<Invoice, String> invoiceEmail = customer.andThen(email);
```

یا Method Reference زنجیره نمی‌شود مگر با Composition؛ `Invoice::customer.andThen…` نیاز به پرانتز/متغیر دارد چون `::` اولویت نحوی محدودی دارد:

```java
Function<Invoice, String> invoiceEmail =
        ((Function<Invoice, Customer>) Invoice::customer).andThen(Customer::email);
```

معمولاً متغیر میانی خواناتر است.

## ۷. دام‌ها

- **Null:** `apply` می‌تواند null بگیرد/برگرداند؛ قرارداد API را document کنید.
- **اثر جانبی در Function:** ممکن است اما قرارداد ذهنی Function «تبدیل خالص» است؛ لاگ سنگین را در Consumer بگذارید.
- **BinaryOperator و ترتیب:** `a.subtract(b)` جابه‌جاپذیر نیست؛ در `reduce` موازی فقط عمل Associative و ترجیحاً بدون حالت بیرونی.

## ۸. جمع‌بندی

- Function = نگاشت نوعی به نوع دیگر؛ Operator = هم‌نوع.
- `andThen` / `compose` ترتیب را عوض می‌کنند؛ یکی را در تیم استاندارد کنید.
- `identity` و `minBy`/`maxBy` ابزارهای آمادهٔ کاهش و Collector هستند.

---

**قبلی:** [۶. Predicate](06-predicate-and-bipredicate.md) · **بعدی:** [۸. Consumer و Supplier](08-consumer-biconsumer-supplier.md)
