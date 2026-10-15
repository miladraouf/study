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

# ۳. Lambda: نحو، Target Typing، Capture و Effectively Final

**هدف یادگیری:** نحو Lambda را مسلط شوید، بفهمید تایپ از کجا می‌آید، و قوانین Capture / Effectively Final را بدون حفظ طوطی‌وار درونی کنید.

**پیش‌نیاز:** [فصل ۲](02-functional-interface-sam-and-annotation.md).

**خروجی پایان فصل:** می‌توانید Lambda چندشکلی بنویسید، خطای «variable used in lambda should be final or effectively final» را توضیح دهید، و Target Type را در یک انتساب یا آرگومان متد مشخص کنید.

---

## ۱. شکل کلی نحو

```text
(parameters) -> body
```

`body` یا یک Expression است یا یک Block با `{}`.

```java
Runnable r = () -> System.out.println("go");
Comparator<String> c = (a, b) -> a.length() - b.length();
Function<String, Integer> f = s -> s.length();
Function<String, Integer> g = s -> {
    if (s == null) return 0;
    return s.length();
};
```

قواعد خلاصه:

| وضعیت | اجازه |
|--------|--------|
| یک پارامتر بدون Type صریح | پرانتز اختیاری: `s -> …` |
| صفر یا بیش از یک پارامتر | پرانتز اجباری |
| Type صریح روی پارامتر | پرانتز اجباری: `(String s) -> …` |
| Block body | `return` برای مقدار خروجی SAM لازم است (اگر SAM مقدار برگرداند) |

از Java 11: `var` روی پارامتر Lambda با پرانتز مجاز است: `(var x, var y) -> …` — مفید وقتی Annotation روی پارامتر می‌خواهید.

## ۲. Target Typing (نوع‌هدف)

Lambda به‌تنهایی تایپ مستقلی مثل `int` ندارد. کامپایلر از **Context** تایپ Functional Interface را استنباط می‌کند:

1. انتساب به متغیر؛
2. آرگومان متد / سازنده؛
3. مقدار `return`؛
4. Cast صریح؛
5. عملگر شرطی و چند Context ترکیبی.

```java
Predicate<String> p = s -> s.isBlank();          // از انتساب
list.removeIf(s -> s.isBlank());                 // از پارامتر removeIf
Object o = (Predicate<String>) s -> s.isBlank(); // از Cast
```

اگر Context مبهم باشد، کامپایلر خطا می‌دهد:

```java
// مبهم: کدام Overload؟
process(s -> s.length());
```

راه‌حل: Type صریح روی متغیر میانی، Cast، یا Type شاهد روی پارامتر: `(String s) -> s.length()`.

## ۳. Type Inference روی پارامترها

معمولاً Type پارامترها را نمی‌نویسید؛ از SAM استنباط می‌شود:

```java
BiFunction<String, Integer, String> bf = (s, n) -> s.repeat(n);
```

وقتی Inference شکست می‌خورد (Generic پیچیده، Overload)، Type را صریح بنویسید — شرم ندارد.

## ۴. Capture: گرفتن متغیر از بیرون

Lambda می‌تواند به متغیرهای Scope بیرونی اشاره کند:

```java
String prefix = "ORD-";
Function<Integer, String> id = n -> prefix + n;
```

آنچه Capture می‌شود:

- متغیرهای محلی و پارامترهای متد (با شرط Effectively Final)؛
- فیلدهای Instance و Static (بدون آن محدودیت؛ در واقع از طریق `this` یا کلاس)؛
- `this` و `super` — با معنی **کلاس احاطه‌کننده**، نه «شیء Lambda جدا».

```java
class Service {
    String name = "billing";
    Runnable r = () -> System.out.println(this.name); // Service.this
}
```

> تفاوت مهم با Anonymous Class: داخل Anonymous Class، `this` به Anonymous اشاره می‌کند؛ داخل Lambda، `this` به Instance بیرونی.

## ۵. Effectively Final

متغیر محلی Captureشده باید **final** یا **effectively final** باشد: بعد از مقداردهی اولیه دوباره Assign نشود.

```java
int factor = 2;
IntUnaryOperator times = x -> x * factor; // OK

factor = 3; // اگر این خط باشد، Lambda بالا Compile نمی‌شود
```

چرا؟ مدل حافظه و طول عمر: Lambda ممکن است بعد از پایان متد اجرا شود؛ کپی کردن یک مقدار ثابت ساده‌تر و ایمن‌تر از «مرجع به اسلات متغیر قابل‌تغییر روی Stack» است.

دور زدن‌های رایج (گاهی بوی بد طراحی):

```java
int[] box = {0};
Runnable inc = () -> box[0]++; // مجاز؛ مرجع آرایه final است
```

برای State واقعی، کلاس یا ساختار صریح بهتر از آرایهٔ تک‌خانه است.

## ۶. Exception داخل بدنه

اگر SAM، Checked Exception اعلام نکرده باشد، Lambda نمی‌تواند آن را بدون Catch پرتاب کند:

```java
Runnable r = () -> {
    // Files.readString(path); // IOException → باید catch یا wrapper
};
```

الگوهای کامل در [فصل ۱۵](15-checked-exceptions-in-lambdas.md).

## ۷. خوانایی: کی Lambda را بشکنید؟

نشانه‌های «این Lambda باید متد شود»:

- بیش از چند خط یا تو در تو؛
- نام منطق از بدنه واضح‌تر است (`isEligible` بهتر از شرط ده‌تکه)؛
- تکرار در چند نقطه → Method Reference به متد خصوصی.

## ۸. جمع‌بندی

- نحو: `(params) -> body`؛ تایپ از Target Type می‌آید.
- Capture محلی فقط برای Effectively Final.
- `this` در Lambda = کلاس احاطه‌کننده.
- ابهام Overload را با Type صریح حل کنید.

---

**قبلی:** [۲. Functional Interface](02-functional-interface-sam-and-annotation.md) · **بعدی:** [۴. Method Reference](04-method-references-four-kinds.md)
