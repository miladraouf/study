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

# ۲. Functional Interface: SAM، `@FunctionalInterface` و قراردادها

**هدف یادگیری:** تعریف دقیق Functional Interface را بلد شوید، استثناهای شمارش Abstract Method را بشناسید، و نقش `@FunctionalInterface` را درست به‌کار ببرید.

**پیش‌نیاز:** [فصل ۱](01-from-anonymous-class-to-behavior-as-data.md).

**خروجی پایان فصل:** می‌توانید بگویید آیا یک Interface مفروض SAM است یا نه، و در صورت نیاز با `@FunctionalInterface` آن را قفل کنید.

---

## ۱. تعریف رسمی

**Functional Interface** (رابط تابعی) Interfaceای است که **دقیقاً یک Abstract Method** دارد. به این متد غالباً **SAM** می‌گویند: Single Abstract Method.

همین یک متد است که Lambda یا Method Reference آن را پیاده می‌کند.

```java
@FunctionalInterface
public interface Greeter {
    void greet(String name); // SAM
}
```

```java
Greeter g = name -> System.out.println("Hi " + name);
g.greet("Ada");
```

## ۲. چه چیزهایی Abstract Method شمرده نمی‌شوند؟

این‌ها شمارش SAM را به هم نمی‌زنند:

| عضو | اثر روی SAM |
|-----|-------------|
| `default` method | شمارش نمی‌شود |
| `static` method | شمارش نمی‌شود |
| متدهای `public` ارث‌برده از `Object` که دوباره به‌صورت abstract اعلام شوند | معمولاً شمارش نمی‌شوند (مثلاً `equals` در Comparator) |
| متدهای `private` (از Java 9) | شمارش نمی‌شوند |

مثال معتبر:

```java
@FunctionalInterface
interface Parser {
    int parse(String s);           // تنها SAM

    default Parser andThenLog() {
        return s -> {
            int v = parse(s);
            System.out.println(v);
            return v;
        };
    }

    static Parser ofInt() {
        return Integer::parseInt;
    }
}
```

## ۳. حاشیهٔ `@FunctionalInterface`

این Annotation (حاشیه):

- **اجباری نیست** — اگر ننویسید و Interface واقعاً یک SAM داشته باشد، باز هم Functional است.
- **توصیه می‌شود** برای API عمومی — کامپایلر اگر متد Abstract دوم اضافه شود خطا می‌دهد.
- فقط روی Interface معنا دارد.

```java
@FunctionalInterface
interface Broken {
    void a();
    void b(); // خطای کامپایل با @FunctionalInterface
}
```

## ۴. نمونه‌های JDK که از قبل Functional بودند

قبل از پکیج `java.util.function` هم SAM وجود داشت:

| Interface | SAM | نقش |
|-----------|-----|-----|
| `Runnable` | `run()` | کار بدون ورودی/خروجی |
| `Callable<V>` | `call()` | کار با خروجی + Checked Exception |
| `Comparator<T>` | `compare(T,T)` | مقایسه |
| `ActionListener` | `actionPerformed` | رویداد UI |

از Java 8 به بعد بسیاری Default Method گرفتند (`Comparator.thenComparing`) بدون از دست دادن Functional بودن.

## ۵. Functional بودن ≠ «بدون حالت»

Interface می‌تواند Functional باشد و پیاده‌سازی‌اش State نگه دارد:

```java
@FunctionalInterface
interface Counter {
    int next();
}

Counter c = new Counter() {
    int n = 0;
    public int next() { return ++n; }
};
```

با Lambda هم می‌توانید از فیلدهای بیرونی یا آرایهٔ تک‌عنصری State بسازید — اما برای State پیچیده معمولاً کلاس صریح خواناتر است. جزئیات Capture در [فصل ۳](03-lambda-syntax-target-typing-and-capture.md).

## ۶. چند SAM پنهان در ارث‌بری

اگر Interface از چند Interface دیگر ارث ببرد و در مجموع بیش از یک Abstract Method متمایز بماند، دیگر Functional نیست.

```java
interface A { void a(); }
interface B { void b(); }
interface C extends A, B {} // دو SAM → Functional نیست
```

اگر دو Interface همان Signature را داشته باشند، ادغام می‌شوند:

```java
interface A { void go(); }
interface B { void go(); }
interface C extends A, B {} // یک SAM → Functional است
```

## ۷. قرارداد نام‌گذاری ذهنی (پیش‌نمایش)

هنوز وارد پکیج نشده‌ایم، اما قرارداد ذهنی مفید است:

- `…able` / نقش واضح: `Runnable`, `Comparable` (دقت: `Comparable` برای Lambda کمتر رایج است)
- در `java.util.function`: نام نقش — `Predicate`, `Function`, `Consumer`, `Supplier`

برای API خودتان: یا از تایپ استاندارد استفاده کنید، یا نامی بگذارید که کسب‌وکار را بگوید (`RefundPolicy`, `TaxCalculator`) نه اینکه دوباره `MyFunction2` بسازید. راهنمای کامل در [فصل ۱۱](11-custom-functional-interfaces.md).

## ۸. جمع‌بندی

- Functional Interface = دقیقاً یک Abstract Method (SAM).
- `default` / `static` / متدهای `Object` مانع نیستند.
- `@FunctionalInterface` قرارداد را در Compile-time قفل می‌کند.
- Lambda فقط جایی Compile می‌شود که Target Type یک Functional Interface باشد.

---

**قبلی:** [۱. مدل ذهنی](01-from-anonymous-class-to-behavior-as-data.md) · **بعدی:** [۳. Lambda](03-lambda-syntax-target-typing-and-capture.md)
