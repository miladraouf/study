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

# ۱۷. داخلی Runtime: invokedynamic، Metafactory و Performance

**هدف یادگیری:** ببینید کامپایلر Lambda را چطور به Bytecode تبدیل می‌کند، نقش `LambdaMetafactory` چیست، و چه عوامل Performance واقعاً مهم‌اند.

**پیش‌نیاز:** فصل‌های ۳–۴؛ آشنایی سطحی با `javap` مفید است. عمق JVM در [java-internals](../java-internals/00-README.md).

**خروجی پایان فصل:** می‌توانید با `javap` یک متد دارای Lambda را باز کنید، `invokedynamic` را پیدا کنید، و بین هزینهٔ Allocation / Capture / Boxing تصمیم بگیرید.

---

## ۱. Lambda کلاس Anonymous دائمی روی دیسک نیست

قبل از Java 8، Anonymous Class یک `.class` جدا می‌ساخت. برای Lambda، استراتژی اصلی:

1. در Bytecode محل استفاده، دستور **`invokedynamic`**؛
2. Bootstrap Method به **`LambdaMetafactory`**؛
3. در Link-time، یک CallSite می‌سازد که Instance پیاده‌کنندهٔ FI را تولید می‌کند (اغلب کلاس سبک تولیدشده در Runtime).

نتیجه: انعطاف برای JVM تا استراتژی را عوض کند (مثلاً Instance بدون فیلد را Cache کند).

## ۲. آزمایش با javap

```bash
javac -g Service.java
javap -c -p Service.class
```

به‌دنبال چیزی شبیه:

```text
invokedynamic #X, 0  // … LambdaMetafactory.metafactory …
```

و متدهای `private static` یا Instance با نام `lambda$…` که بدنه را نگه می‌دارند.

Method Reference معمولاً همان مکانیزم را دارد؛ گاهی مستقیم‌تر به متد موجود Bind می‌شود.

## ۳. Capture و Allocation

- Lambda **بدون Capture** (Stateless): JVM اغلب یک Instance مشترک بازاستفاده می‌کند → Allocation نزدیک صفر در مسیر پایدار.
- Lambda **با Capture**: باید شیء حاملی فیلدهای Captureشده ساخته شود → شبیه بستن روی متغیرها.

```java
Function<Integer, Integer> add = x -> x + 1;          // غالباً بدون Capture از بیرون
int k = 5;
Function<Integer, Integer> addK = x -> x + k;         // Capture کپی k
```

اگر در حلقهٔ داغ هر بار Lambda Captureدار بسازید، فشار GC می‌آید. الگو: Lambda را بیرون حلقه بسازید یا متد/ثابت Static بدون Capture.

## ۴. Boxing همچنان دشمن شمارهٔ یک است

خود `invokedynamic` معمولاً مشکل Performance روزمره نیست؛ بیشتر:

- `Stream<Integer>` به‌جای `IntStream`؛
- Autobox در `map`؛
- ساختارهای میانی اضافی.

Profile کنید (`JFR`, async-profiler) قبل از بازنویسی میکرو.

## ۵. Inlining و JIT

بعد از گرم شدن، JIT بدنهٔ Lambda را مثل متد عادی Inline می‌کند. تفاوت معنایی ماندگار با Anonymous Class از نظر `this` و فایل کلاسی است، نه اینکه «Lambda همیشه کندتر است».

در عمل Lambda کوتاه غالباً **هم‌سطح یا بهتر** از Anonymous Class قدیمی است (کمتر Metadata، امکان Cache).

## ۶. Serialization

بیشتر FIهای `java.util.function` `Serializable` نیستند. اگر Lambda را باید Serialize کنید (مثلاً برخی Frameworkهای توزیع‌شده):

- Target Type باید `Serializable` باشد (Intersection Type: `Runnable & Serializable`)؛
- شکننده و نسخه وابسته است — ترجیحاً اجتناب؛ به‌جای آن کلاس صریح یا شناسهٔ استراتژی بفرستید.

```java
Runnable r = (Runnable & Serializable) () -> doIt();
```

## ۷. Reflection و Debugging

کلاس‌های `$$Lambda$…` در Stack Trace دیده می‌شوند. برای tooling قدیمی گاهی نام‌ها گیج‌کننده‌اند — استخراج به متد نام‌دار کمک می‌کند.

## ۸. جمع‌بندی

- Lambda ≈ `invokedynamic` + `LambdaMetafactory`، نه لزوماً فایل `.class` از قبل.
- هزینهٔ واقعی: Capture، Boxing، Parallel نادرست — نه «وجود Lambda».
- Serialization روی Lambda را پیش‌فرض نکنید.

---

**قبلی:** [۱۶. طراحی API](16-api-design-with-functional-interfaces.md) · **بعدی:** [۱۸. آزمایشگاه](18-hands-on-labs-and-expert-projects.md)
