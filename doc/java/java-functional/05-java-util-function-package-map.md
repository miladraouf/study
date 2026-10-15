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

# ۵. نقشهٔ پکیج `java.util.function` و طبقه‌بندی تایپ‌ها

**هدف یادگیری:** کل پکیج را به‌صورت یک جدول ذهنی سازماندهی کنید تا قبل از حفظ Signature، نقش هر خانواده را بشناسید.

**پیش‌نیاز:** [فصل‌های ۱–۴](00-README.md) (مفاهیم Lambda و Functional Interface).

**خروجی پایان فصل:** با دیدن یک نیاز («شرط»، «تبدیل»، «اثر جانبی»، «تولید») بلافاصله خانوادهٔ درست را نام می‌برید و می‌دانید سراغ Primitive بروید یا Reference Type.

---

## ۱. چرا این پکیج وجود دارد؟

`java.util.function` از Java 8، واژگان مشترک برای رفتارهای پرتکرار است تا:

- APIهای JDK (`Stream`, `Optional`, `Map.compute…`) یک شکل داشته باشند؛
- شما برای هر پروژه `MyFilter` / `MyMapper` اختراع نکنید؛
- Composition و نسخهٔ Primitive یک‌جا متمرکز شود.

Package-info رسمی تأکید می‌کند: این تایپ‌ها **عمومی**اند؛ برای دامنهٔ خاص، Functional Interface با نام کسب‌وکار بسازید (فصل ۱۱).

## ۲. چهار ستون اصلی

| خانواده | شکل ذهنی | مثال SAM | کاربرد |
|---------|----------|----------|--------|
| **Predicate** | `T → boolean` | `test(T)` | فیلتر، اعتبارسنجی |
| **Function** | `T → R` | `apply(T)` | نگاشت، استخراج |
| **Consumer** | `T → void` | `accept(T)` | اثر جانبی (لاگ، ذخیره) |
| **Supplier** | `() → T` | `get()` | تولید دیرهنگام، Factory |

این چهار تا را مثل افعال زبان یاد بگیرید: *آزمودن، تبدیل کردن، مصرف کردن، تأمین کردن*.

## ۳. گسترش با arity (تعداد آرگومان)

| پایه | دو آرگومان | یادداشت |
|------|------------|---------|
| `Predicate<T>` | `BiPredicate<T,U>` | |
| `Function<T,R>` | `BiFunction<T,U,R>` | |
| `Consumer<T>` | `BiConsumer<T,U>` | |
| `Supplier<T>` | — | معمولاً بدون Bi |

`Operator`ها زیرمجموعهٔ Function هستند وقتی ورودی و خروجی هم‌نوع‌اند:

| تایپ | معنی |
|------|------|
| `UnaryOperator<T>` | `T → T` (extends `Function<T,T>`) |
| `BinaryOperator<T>` | `(T,T) → T` (extends `BiFunction<T,T,T>`) |

مثال: `String::toUpperCase` به‌عنوان `UnaryOperator<String>`؛ `Integer::sum` به‌عنوان `BinaryOperator<Integer>`.

## ۴. Primitive Specialization (نمای کلی)

برای `int` / `long` / `double` نسخه‌های بدون Boxing وجود دارد، مثلاً:

- `IntPredicate`, `LongPredicate`, `DoublePredicate`
- `IntFunction<R>`, `ToIntFunction<T>`, `IntUnaryOperator`, …
- `ObjIntConsumer<T>`, `IntSupplier`, …

نقشهٔ کامل و معیار انتخاب در [فصل ۱۰](10-primitive-specializations.md).

قانون سرانگشتی: در Stream عددی (`IntStream`) یا حلقه‌های داغ، Primitive را ترجیح دهید؛ در کد تجاری معمولی با تعداد کم، خوانایی `Function<Integer, …>` اغلب کافی است.

## ۵. تایپ‌های کمتر دیده‌شده اما مفید

| تایپ | نقش |
|------|-----|
| `BooleanSupplier` | `() → boolean` بدون Boxing برآمد | 
| `IntConsumer` و دوستان | مصرف Primitive |
| `ObjIntConsumer<T>` | `(T, int) → void` — مثلاً `List` + Index |

همچنین در جاهای دیگر JDK: `java.util.concurrent` تایپ جدا دارد (`Callable`) چون Checked Exception جزء قرارداد است.

## ۶. جدول تصمیم ۳۰ ثانیه‌ای

```text
آیا خروجی دارید؟
  خیر → Consumer / BiConsumer / Runnable
  بله → آیا ورودی دارید؟
           خیر → Supplier / BooleanSupplier / *Supplier
           بله → آیا خروجی boolean است؟
                    بله → Predicate / BiPredicate
                    خیر → آیا ورودی و خروجی هم‌نوع‌اند؟
                             بله → UnaryOperator / BinaryOperator
                             خیر → Function / BiFunction
```

## ۷. وابستگی به Default Methodها

تقریباً همهٔ این Interfaceها Default Method برای Composition دارند:

- Predicate: `and`, `or`, `negate`, `isEqual`
- Function: `compose`, `andThen`, `identity`
- Consumer: `andThen`
- BiFunction: `andThen`

جزئیات عملی در [فصل ۹](09-composition-andthen-compose-and-or.md).

## ۸. آنچه داخل این پکیج نیست

- `Runnable` / `Callable` / `Comparator` / `Closeable` — تاریخی در پکیج‌های دیگرند ولی Functional هستند.
- Stream API — مصرف‌کنندهٔ این تایپ‌هاست، نه بخشی از همین پکیج.
- Reactive Types (`Publisher`) — داستان جدا.

## ۹. جمع‌بندی

- چهار ستون: Predicate، Function، Consumer، Supplier.
- Bi* برای دو آرگومان؛ Operator وقتی Type یکسان است.
- Primitiveها برای حذف Boxing در مسیر داغ.
- اول نقش را انتخاب کنید، بعد Signature دقیق.

---

**قبلی:** [۴. Method Reference](04-method-references-four-kinds.md) · **بعدی:** [۶. Predicate](06-predicate-and-bipredicate.md)
