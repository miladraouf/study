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

# ۶. Predicate و BiPredicate: فیلتر، ترکیب و نفی

**هدف یادگیری:** `Predicate<T>` و `BiPredicate<T,U>` را در فیلتر، اعتبارسنجی و ترکیب منطقی مسلط به‌کار ببرید.

**پیش‌نیاز:** [فصل ۵](05-java-util-function-package-map.md).

**خروجی پایان فصل:** می‌توانید چند شرط را با `and` / `or` / `negate` ترکیب کنید، Short-circuit را توضیح دهید، و `removeIf` / `filter` را درست بنویسید.

---

## ۱. قرارداد

```java
@FunctionalInterface
public interface Predicate<T> {
    boolean test(T t);

    default Predicate<T> and(Predicate<? super T> other) { … }
    default Predicate<T> or(Predicate<? super T> other) { … }
    default Predicate<T> negate() { … }
    static <T> Predicate<T> isEqual(Object targetRef) { … }
    static <T> Predicate<T> not(Predicate<? super T> target) { … } // Java 11+
}
```

`BiPredicate<T,U>` همان ایده با `boolean test(T t, U u)` و `and` / `or` / `negate`.

## ۲. مثال‌های پایه

```java
Predicate<String> nonBlank = s -> s != null && !s.isBlank();
Predicate<Integer> positive = n -> n != null && n > 0;

List<String> names = new ArrayList<>(List.of("Ada", "", "  ", "Lin"));
names.removeIf(Predicate.not(nonBlank)); // فقط غیرخالی می‌ماند — دقت به تعریف
```

ساده‌تر برای حذف خالی‌ها:

```java
names.removeIf(s -> s == null || s.isBlank());
```

در Stream:

```java
orders.stream()
      .filter(Order::isPaid)
      .filter(o -> o.amount().compareTo(min) >= 0)
      .toList();
```

## ۳. ترکیب با `and` / `or` / `negate`

```java
Predicate<Order> paid = Order::isPaid;
Predicate<Order> heavy = o -> o.amount().compareTo(new BigDecimal("1000")) >= 0;

Predicate<Order> paidAndHeavy = paid.and(heavy);
Predicate<Order> paidOrHeavy = paid.or(heavy);
Predicate<Order> notPaid = paid.negate();
```

**Short-circuit:** مثل `&&` / `||`؛ اگر `paid` در `and` برابر false باشد، `heavy` صدا زده نمی‌شود. برای شرط‌های گران (IO، شبکه) ترتیب مهم است — ارزان و ردکننده را اول بگذارید.

```java
Predicate<User> active = User::isActive;          // ارزان
Predicate<User> allowed = this::checkRemoteAcl;   // گران
Predicate<User> canEnter = active.and(allowed);
```

## ۴. `isEqual` و `not`

```java
Predicate<String> isAdmin = Predicate.isEqual("admin");
Predicate<String> notAdmin = Predicate.not(isAdmin); // Java 11
```

`isEqual(null)` یک Predicate می‌سازد که فقط برای `null` true است — جایگزین خوانا برای `Objects::isNull` در برخی Contextها.

## ۵. BiPredicate

```java
BiPredicate<String, String> starts = String::startsWith;
BiPredicate<User, Permission> has = authService::hasPermission;

if (has.test(user, Permission.REFUND)) { … }
```

کاربرد رایج: `Map` و کلید/مقدار؛ یا تست رابطه بین دو Aggregate.

## ۶. اعتبارسنجی ترکیبی

الگوی ساده بدون Framework:

```java
public final class OrderRules {
    public static final Predicate<Order> BASIC =
            o -> o != null && o.id() != null;

    public static final Predicate<Order> REFUNDABLE =
            BASIC.and(Order::isPaid).and(o -> !o.isRefunded());
}
```

برای پیام خطای جدا per-rule، یک Predicate تنها کافی نیست — یا چند تست جدا، یا تایپ سفارشی Validation (فصل ۱۱ و ۱۶).

## ۷. دام‌ها

1. **Null داخل `test`:** خود Predicate باید سیاست null را مشخص کند؛ `filter` مقدار null را به `test` می‌دهد اگر در Stream باشد.
2. **Predicate با اثر جانبی:** از نظر تایپ مجاز است، از نظر قرارداد ذهنی نه — برای اثر جانبی `Consumer` یا متد صریح.
3. **ترکیب و Generics:** پارامتر `and` از `Predicate<? super T>` است (PECS) — جزئیات در فصل ۱۴.

## ۸. جمع‌بندی

- `test` قلب Predicate است؛ Composition با `and` / `or` / `negate`.
- ترتیب در `and`/`or` به‌خاطر Short-circuit مهم است.
- `BiPredicate` برای رابطهٔ دو ورودی؛ Primitive معادل: `IntPredicate` و … .

---

**قبلی:** [۵. نقشهٔ پکیج](05-java-util-function-package-map.md) · **بعدی:** [۷. Function و Operatorها](07-function-bifunction-operators.md)
