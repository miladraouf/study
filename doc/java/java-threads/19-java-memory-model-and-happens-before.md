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

# ۱۹. Java Memory Model و Happens-Before

**هدف یادگیری:** بفهمید چرا بدون Synchronization ممکن است مقدار «غیرممکن» دیده شود، Happens-Before را به‌عنوان قرارداد برنامه‌نویس به کار ببرید، و Data Race را از Race منطقی جدا کنید.

**پیش‌نیاز:** [فصل ۵](05-shared-state-races-and-visibility-intro.md)، [فصل ۷](07-synchronized-monitors-and-intrinsic-locks.md)، [فصل ۹](09-volatile-publication-and-immutability.md). عمق JVM: [java-internals — فصل ۱۵](../java-internals/15-java-memory-model-and-happens-before.md)

**خروجی پایان فصل:** برای یک قطعه کد می‌گویید HB بین دو عمل هست یا نه؛ سه مسیر Publication امن را نام می‌برید؛ و می‌دانید `synchronized` روی دو Monitor جدا HB بین آن‌ها نمی‌سازد.

---

## ۱۹.۱ JMM چه مسئله‌ای را حل می‌کند؟

برنامهٔ چندنخی روی کاغذ ترتیبی به نظر می‌رسد. در ماشین واقعی:

- کامپایلر دستورات را جابه‌جا می‌کند (اگر از دید **یک** Thread معادل باشند)؛
- CPU Store Buffer و Cache دارد؛ نوشته دیر به حافظهٔ مشترک می‌رسد؛
- هر Core ممکن است نسخهٔ کهنه ببیند.

بدون قرارداد، حتی `ready = true` ممکن است برای حلقهٔ Thread دیگر نامرئی بماند. **JMM** همان قرارداد است: چه زمانی اثر نوشته‌ها برای Thread دیگر **قابل‌مشاهده و مرتب** است.

JMM رفتار را برای برنامه‌های **بدون Data Race** تعریف می‌کند (Sequential Consistency به‌معنای عملی برای آن برنامه‌ها). برنامهٔ با Data Race می‌تواند رفتار خلاف شهود ببیند.

## ۱۹.۲ Happens-Before (HB)

رابطهٔ HB بین دو عمل: اگر X HB Y، آنگاه اثر حافظه‌ای X برای Y دیده می‌شود و Y نمی‌تواند «قبل از X» Reorder شود به‌صورتی که آن اثر را خراب کند.

HB تراگذر است: X HB Y و Y HB Z ⇒ X HB Z. Unlock همهٔ نوشته‌های قبل در همان Thread را با Lock بعدی همان Monitor «منتشر» می‌کند — حتی نوشته‌های متغیرهای غیرvolatile.

## ۱۹.۳ قواعد کاربردی (برنامه‌نویس)

1. **Program Order:** در یک Thread، اگر A از نظر برنامه قبل از B است، A HB B (با قیود مدل؛ برای فهم روزمره کافی است).
2. **Monitor:** Unlock روی M  HB  Lock بعدی روی **همان** M.
3. **volatile:** نوشتن v  HB  خواندن بعدی همان v.
4. **Thread.start:** فراخوانی `start`  HB  اولین دستور در Thread جدید.
5. **Thread پایان:** آخرین دستور Thread  HB  بازگشت موفق `join` (و `isAlive==false` پس از پایان، با قیود).
6. **Interrupt:** Interrupt کردن  HB  تشخیص Interrupt در هدف (از جمله پرتاب `InterruptedException`).
7. **Default initialization:** صفر/null قبل از هر خواندن.
8. **final field:** بعد از اتمام سازنده، فیلد final برای Threadی که Reference را با Publication امن بگیرد، پایدار است (اگر `this` Escape نکرده باشد).
9. **Concurrent Collection / Executor:** `submit` HB شروع Task؛ پایان Task HB `Future.get` موفق.

اگر هیچ زنجیرهٔ HB بین Write A و Read B نیست و مکان یکی است → Data Race.

## ۱۹.۴ مثال: قفل، نه «هر synchronized»

```java
// Thread A
synchronized (lockA) { x = 1; }

// Thread B
synchronized (lockB) { r = x; }
```

دو Monitor مختلف: **HB نیست**. B می‌تواند `x==0` ببیند.

```java
synchronized (lock) { x = 1; }  // A
synchronized (lock) { r = x; }  // B بعد از گرفتن همان lock
```

اگر B قفل را بعد از Unlock A بگیرد، `r==1` تضمین است.

## ۱۹.۵ volatile و پیگ‌گیری (Piggybacking)

```java
int a;
volatile boolean pub;

// A
a = 1;
pub = true;

// B
if (pub) {
    int r = a; // باید 1 ببیند: نوشتهٔ a قبل از volatile write است؛ read pub HB است
}
```

اگر B `pub` را true ببیند، همهٔ نوشته‌های A قبل از آن write هم دیده‌اند. اگر B بدون خواندن `pub` سراغ `a` برود، تضمینی نیست.

همین ایده پشت انتشار Reference:

```java
volatile Config cfg;

cfg = new Config(...); // ساخت کامل، سپس write volatile
```

خواننده `Config c = cfg;` اگر غیرnull ببیند، فیلدهای (درست ساخته‌شدهٔ) Config را می‌بیند — برای DCL هم `volatile` روی instance لازم است.

## ۱۹.۶ Data Race در برابر Race Condition

- **Data Race:** دسترسی متضاد به مکان غیراتمی بدون HB. در جاوا ممنوع (Bug).
- **Race Condition:** درستی وابسته به Timing. ممکن است بدون Data Race باشد: دو `AtomicInteger` جدا، هنوز «برداشت دو حساب» غلط.

رفع Data Race با `volatile` روی یک پرچم، Race منطقی check-then-act را درست نمی‌کند.

## ۱۹.۷ دستورالعمل‌های اتمی ۶۴بیتی

خواندن/نوشتن `volatile long`/`double` اتمی است. بدون volatile، نوشتن `long` theoretically می‌تواند دو تکه دیده شود. در عمل روی بسیاری از JVMهای ۶۴بیتی نادر است؛ از نظر مشخصات، برای دادهٔ مشترک `volatile` یا Atomic بگذارید.

## ۱۹.۸ چه چیزی HB نمی‌سازد؟

- نوشتن فیلد معمولی.
- `Thread.yield`، `sleep` (sleep HB نسبت به بیدار شدن **همان** Thread می‌سازد، نه نسبت به Thread دیگر مگر Interrupt).
- چاپ روی console به‌عنوان قرارداد (ممکن است تصادفاً Fence ایجاد کند — تست را دروغگو می‌کند).
- `final` روی شیءای که `this` در سازنده منتشر شده.

## ۱۹.۹ آزمایش فکری

Singleton DCL بدون `volatile` روی `instance`. Thread B ممکن است Reference غیرnull ببیند و فیلدهای نیمه‌مقداردهی. چرا `synchronized` روی هر دو مسیر get کافی است اما کند است؟ چون همان Monitor HB می‌سازد. DCL می‌خواهد مسیر خواندن بدون قفل باشد → باید `volatile` (یا VarHandle) باشد.

## ۱۹.۱۰ جمع‌بندی

JMM با HB تعریف می‌شود نه با «بالاخره Cache یکسان می‌شود». قفل **همان** Monitor، volatile، start/join، و ساختارهای concurrent زنجیره می‌سازند. دو قفل مختلف یا دو فیلد بی‌ربط، حافظه را هم‌زمان نمی‌کنند. برنامهٔ بدون Data Race را هدف بگیرید؛ Race منطقی را جدا طراحی کنید.

---

**قبلی:** [۱۸. CompletableFuture](18-completablefuture-everyday-async.md) · **بعدی:** [۲۰. Deadlock و Dump](20-deadlock-livelock-starvation-and-dumps.md)
