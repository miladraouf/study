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

# ۱۰. Primitive Specialization: جلوگیری از Boxing

**هدف یادگیری:** بفهمید چرا `Function<Integer, Integer>` در حلقهٔ داغ هزینه دارد و کدام تایپ Primitive جایگزین چیست.

**پیش‌نیاز:** [فصل ۵](05-java-util-function-package-map.md) و خانواده‌های اصلی ۶–۸.

**خروجی پایان فصل:** می‌توانید برای یک Pipeline عددی تایپ درست (`IntPredicate`, `ToIntFunction`, `IntUnaryOperator`, …) انتخاب کنید و هزینهٔ Boxing را توضیح دهید.

---

## ۱. مشکل Boxing / Unboxing

`Predicate<Integer>` روی `IntStream` یا حلقهٔ `int` باعث می‌شود هر عنصر به `Integer` تبدیل شود (Boxing) و برعکس. در میلیون‌ها عنصر، تخصیص و GC دیده می‌شود.

Specialization یعنی Interface جدا برای `int` / `long` / `double` بدون Generic روی Wrapper.

## ۲. نقشهٔ خانواده‌ها

### ۲.۱ شرط

| تایپ | SAM |
|------|-----|
| `IntPredicate` | `boolean test(int)` |
| `LongPredicate` | `boolean test(long)` |
| `DoublePredicate` | `boolean test(double)` |

### ۲.۲ مصرف و تولید

| تایپ | SAM |
|------|-----|
| `IntConsumer` | `void accept(int)` |
| `IntSupplier` | `int getAsInt()` |
| همین الگو برای Long/Double | `getAsLong` / `getAsDouble` |
| `BooleanSupplier` | `boolean getAsBoolean()` |

### ۲.۳ نگاشت — چند جهت

نام‌گذاری از روی «چه چیزی می‌گیرد / چه برمی‌گرداند» است:

| تایپ | معنی |
|------|------|
| `IntFunction<R>` | `int → R` |
| `ToIntFunction<T>` | `T → int` |
| `IntUnaryOperator` | `int → int` |
| `IntToLongFunction` | `int → long` |
| `IntToDoubleFunction` | `int → double` |
| `ObjIntConsumer<T>` | `(T, int) → void` |

همین الگو برای Long/Double تکرار می‌شود (`LongFunction`, `ToLongFunction`, `LongBinaryOperator`, …).

## ۳. ارتباط با Stream عددی

```java
int sum = orders.stream()
        .mapToInt(Order::quantity)   // ToIntFunction<Order>
        .filter(q -> q > 0)          // IntPredicate
        .map(q -> q * 2)             // IntUnaryOperator
        .sum();
```

اگر بنویسید `.map(Order::quantity)` با `Stream<Order>` به `Stream<Integer>` می‌رسید — Boxing.

## ۴. کی Primitive ارزش دارد؟

**بله:**

- حلقه / Stream با حجم بالا روی عدد؛
- API عمومی کتابخانهٔ عددی؛
- Hot path پروفایل‌شده.

**نه لزوماً:**

- چند ده عنصر در درخواست وب؛
- کد دامنه که حول `BigDecimal` / Object است؛
- وقتی Specialization خوانایی را macroگونه خراب می‌کند.

> پیش‌بهینه‌سازی نکنید؛ اول خوانایی، بعد Profile، بعد Primitive.

## ۵. مثال `ObjIntConsumer`

```java
List<String> rows = …;
rows.forEach(new ObjIntConsumer<>() { // معمولاً با حلقهٔ index
    public void accept(String s, int i) { … }
});
```

در عمل بیشتر در APIهای داخلی و `forEach` با Index دستی:

```java
BiConsumer-like:
for (int i = 0; i < rows.size(); i++) {
    sink.accept(rows.get(i), i); // ObjIntConsumer
}
```

## ۶. نبود Generic روی Primitive

جاوا تا امروز Primitive Type Parameter ندارد (پروژه‌هایی مثل Valhalla در آینده). بنابراین انفجار ترکیبی تایپ‌ها (`IntFunction`, `LongFunction`, …) همان راه‌حل دستی JDK است — کامل برای همهٔ ترکیب‌ها نیست؛ فقط پرتکرارها.

اگر به `float` / `short` نیاز دارید، معمولاً از `int`/`double` یا Wrapper استفاده می‌شود.

## ۷. جمع‌بندی

- Specialization = حذف Boxing برای int/long/double.
- نام تایپ را از جهت تبدیل بخوانید: `ToInt` در برابر `IntFunction`.
- با `mapToInt` / `IntStream` هم‌مسیر شوید؛ بی‌دلیل به `Stream<Integer>` برنگردید.

---

**قبلی:** [۹. Composition](09-composition-andthen-compose-and-or.md) · **بعدی:** [۱۱. Functional Interface سفارشی](11-custom-functional-interfaces.md)
