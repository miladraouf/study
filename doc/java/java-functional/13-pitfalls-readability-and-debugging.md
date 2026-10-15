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

# ۱۳. دام‌های رایج، خوانایی و عیب‌یابی

**هدف یادگیری:** اشتباهات پرتکرار Lambda / Method Reference / FI را بشناسید و سریع عیب‌یابی کنید.

**پیش‌نیاز:** فصل‌های ۳–۱۲.

**خروجی پایان فصل:** می‌توانید خطای Inference، Effectively Final، و Stack Trace ناشی از Lambda را تفسیر کنید و یک Lambda ناخوانا را بازآرایی کنید.

---

## ۱. دام‌های معنایی

### ۱.۱ اثر جانبی پنهان در `map`

```java
// بد: map باید تبدیل کند نه ذخیره
stream.map(o -> { repo.save(o); return o; });
```

درست: `peek` (با احتیاط) یا بهتر `forEach` / متد صریح با نام `saveAll`.

### ۱.۲ Predicate با State اشتباه

```java
AtomicInteger n = new AtomicInteger();
list.removeIf(x -> n.incrementAndGet() > 1);
```

کار می‌کند اما قصد مبهم است؛ برای «فقط اولی» الگوریتم صریح بنویسید.

### ۱.۳ Method Reference اشتباه شکل

`obj::m` در برابر `Type::m` — مرور [فصل ۴](04-method-references-four-kinds.md).

## ۲. دام‌های کامپایل

| پیام / پدیده | علت رایج | رفع |
|--------------|----------|-----|
| target type is not a functional interface | Interface بیش از یک SAM | Interface را اصلاح کنید |
| incompatible types / cannot infer | Overload مبهم | Cast یا متغیر میانی با Type |
| variable must be final or effectively final | Assign دوباره به Capture | متغیر جدا، یا بازطراحی |
| unreported exception | Checked در SAM بدون throws | catch یا FI سفارشی |

```java
// Overload مبهم
void exec(Consumer<String> c) {}
void exec(Function<String, String> f) {}
// exec(s -> s); // خطا
exec((Consumer<String>) s -> {});
```

## ۳. خواندن Stack Trace مربوط به Lambda

نام متدهای تولیدشده شبیه:

```text
com.example.Service.lambda$process$0(Service.java:42)
com.example.Service$$Lambda$123/0x0000000800ab1000.accept(Unknown Source)
```

عدد خط معمولاً به **بدنهٔ Lambda در Source** اشاره می‌کند. در IDE روی فریم Lambda کلیک کنید؛ اگر مبهم بود Lambda را به متد خصوصی با نام بخوانید:

```java
.filter(this::isRefundable)
```

تا Stack Trace بگوید `isRefundable`.

## ۴. خوانایی: قوانین عملی تیم

1. Lambda بیش از ~۵ خط → متد.
2. شرط تو در تو → `Predicate` نام‌دار.
3. زنجیرهٔ `andThen` بیش از سه مرحله بدون نام میانی → شکستن.
4. Nested Lambda (`a -> b -> …`) را فقط با دلیل قوی نگه دارید.
5. یک سبک برای Method Reference در Getterها: `User::id` نه `u -> u.getId()` مگر سازگاری با Bean قدیمی.

## ۵. Debug

- Breakpoint روی خط Lambda در IDEهای مدرن کار می‌کند.
- Conditional Breakpoint روی پارامتر SAM بگذارید.
- برای Capture، متغیرهای Effectively Final را در Watch ببینید؛ برای تغییر، State را به فیلد/آرایه نبرید مگر موقت.

## ۶. تست

Lambda ناشناس داخل تست سخت Assert می‌شود — منطق را به متد/`Predicate` ثابت استخراج کنید و واحدی تست کنید؛ Integration فقط Pipeline را.

## ۷. جمع‌بندی

- بیشتر باگ‌ها از اثر جانبی پنهان، Inference مبهم، یا Capture می‌آیند.
- نام‌دار کردن رفتار، هم خوانایی و هم Stack Trace را نجات می‌دهد.
- وقتی کامپایلر گیج است، Type را صریح کنید نه اینکه Syntax عجیب‌تر بنویسید.

---

**قبلی:** [۱۲. APIهای روزمره](12-everyday-apis-collections-stream-optional-comparator.md) · **بعدی:** [۱۴. Generics و PECS](14-generics-wildcards-and-pecs.md)
