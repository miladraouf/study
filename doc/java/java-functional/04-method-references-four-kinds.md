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

# ۴. Method Reference: چهار شکل و معیار انتخاب

**هدف یادگیری:** چهار شکل Method Reference را بشناسید، معادل Lambda هر کدام را بنویسید، و تصمیم بگیرید کجا Reference خواناتر از Lambda است.

**پیش‌نیاز:** [فصل ۳](03-lambda-syntax-target-typing-and-capture.md).

**خروجی پایان فصل:** می‌توانید هر Method Reference را به Lambda برگردانید و برعکس، و برای یک خط Stream بگویید کدام شکل درست است.

---

## ۱. ایده

وقتی بدنهٔ Lambda فقط یک متد موجود را صدا می‌زند، می‌توانید به‌جای تکرار پارامترها، به خود متد ارجاع دهید:

```java
list.forEach(s -> System.out.println(s));
list.forEach(System.out::println);
```

نحو کلی: `Qualifier::methodName`

## ۲. چهار شکل استاندارد

### ۲.۱ ارجاع به متد Static

```text
ClassName::staticMethod
```

```java
Function<String, Integer> f1 = s -> Integer.parseInt(s);
Function<String, Integer> f2 = Integer::parseInt;
```

پارامترهای SAM همان آرگومان‌های متد Static می‌شوند.

### ۲.۲ ارجاع به متد Instance روی شیء مشخص

```text
instance::instanceMethod
```

```java
String prefix = "ID-";
Function<String, String> f1 = s -> prefix.concat(s);
Function<String, String> f2 = prefix::concat;
```

شیء Capture می‌شود؛ متد روی همان Instance اجرا می‌شود. اولین پارامتر SAM → اولین آرگومان متد (بعد از Receiver ثابت).

### ۲.۳ ارجاع به متد Instance روی نوع (Receiver به‌عنوان پارامتر)

```text
ClassName::instanceMethod
```

```java
Function<String, Integer> f1 = s -> s.length();
Function<String, Integer> f2 = String::length;

BiPredicate<String, String> p1 = (a, b) -> a.startsWith(b);
BiPredicate<String, String> p2 = String::startsWith;
```

اینجا **اولین پارامتر SAM = Receiver** (`this` متد)، بقیه = آرگومان‌ها.

### ۲.۴ ارجاع به سازنده (Constructor Reference)

```text
ClassName::new
```

```java
Supplier<List<String>> s1 = () -> new ArrayList<>();
Supplier<List<String>> s2 = ArrayList::new;

Function<Integer, int[]> arr1 = n -> new int[n];
Function<Integer, int[]> arr2 = int[]::new;

Function<String, Person> p = Person::new; // سازندهٔ Person(String)
```

برای Generic: `ArrayList::new` با Target Type استنباط می‌شود؛ گاهی به `ArrayList<String>::new` نیاز نیست چون از Context می‌آید.

## ۳. جدول تبدیل سریع

| Method Reference | معادل Lambda تقریبی |
|------------------|---------------------|
| `StaticClass::m` | `(a,b,…) -> StaticClass.m(a,b,…)` |
| `obj::m` | `(a,b,…) -> obj.m(a,b,…)` |
| `Type::m` | `(recv, a,…) -> recv.m(a,…)` |
| `Type::new` | `(a,…) -> new Type(a,…)` |
| `Type[]::new` | `n -> new Type[n]` |

Signature باید با SAM سازگار باشد (تعداد پارامتر، Type، Return، Exception).

## ۴. کی Method Reference بهتر است؟

**ترجیح Reference:**

- بدنه فقط یک فراخوانی است؛
- نام متد قصد را کامل می‌رساند (`String::isBlank`, `User::getId`)؛
- می‌خواهید نویز پارامترها را حذف کنید.

**ترجیح Lambda:**

- قبل/بعد فراخوانی منطق اضافه دارید (`s -> log(s) || keep(s)` — مثال مفهومی)؛
- نیاز به Cast، null-check، یا ترتیب آرگومان غیرمستقیم؛
- Reference مبهم می‌شود (چند Overload؛ Inference شکست می‌خورد).

```java
// مبهم یا گیج‌کننده؟ Lambda واضح‌تر است
map.computeIfAbsent(key, k -> new ArrayList<>());
// گاهی OK: map.computeIfAbsent(key, ArrayList::new);
```

## ۵. دام‌های رایج

### ۵.۱ اشتباه گرفتن شکل ۲ و ۳

```java
Predicate<String> p = String::isEmpty; // OK: Type::instanceMethod
String s = "x";
Predicate<String> wrong = s::isEmpty;  // Supplierگونه؟ در واقع () -> s.isEmpty() با SAM بدون پارامتر
Supplier<Boolean> b = s::isEmpty;      // درست برای این شکل
```

`s::isEmpty` معادل `() -> s.isEmpty()` است نه `x -> x.isEmpty()`.

### ۵.۲副作用 پنهان در نام «زیبا»

`System.out::println` خوانا است اما اثر جانبی دارد؛ در Pipeline موازی Stream باید حواستان به Thread-Safety باشد.

### ۵.۳ سازنده و Checked Exception

اگر سازنده `IOException` پرتاب کند، فقط SAMهایی که همان Exception را اجازه می‌دهند Target Type می‌شوند — وگرنه Compile error.

## ۶. ارجاع به متد روی `super` و `this`

```java
Runnable r1 = this::cleanup;
Runnable r2 = Outer.super::cleanup; // در سناریوی default method / ارث‌بری پیچیده
```

کمتر روزمره است؛ بیشتر در پیاده‌سازی Interface با Delegation دیده می‌شود.

## ۷. تمرین کوتاه

معادل را بنویسید:

1. `files.forEach(File::delete)` → ؟
2. `(String a, String b) -> a.compareToIgnoreCase(b)` → ؟
3. `() -> new HashMap<String, Long>()` → ؟
4. `user -> user.getEmail()` → ؟

پاسخ: ۱) `f -> f.delete()` ۲) `String::compareToIgnoreCase` ۳) `HashMap::new` ۴) `User::getEmail`

## ۸. جمع‌بندی

- چهار شکل: Static، Instance روی شیء، Instance روی نوع، Constructor.
- Reference کوتاه‌نوشت Lambda تک‌فراخوانی است، نه قابلیت جدید Runtime جدا.
- وقتی Intent در نام متد است Reference؛ وقتی منطق اطراف دارید Lambda.

---

**قبلی:** [۳. Lambda](03-lambda-syntax-target-typing-and-capture.md) · **بعدی:** [۵. نقشهٔ پکیج](05-java-util-function-package-map.md)
