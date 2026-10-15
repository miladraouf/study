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

# ۱۴. Java Memory Model و Happens-Before

**هدف یادگیری:** قرارداد رسمی مشاهده و ترتیب را بلد شوید تا «روی سیستم من کار می‌کند» را با قاعده عوض کنید.

**پیش‌نیاز:** [فصل ۵](05-atomicity-visibility-and-ordering.md) و تجربهٔ `synchronized` / `volatile` از سطح دوم.

**خروجی پایان فصل:** Happens-Before را تعریف می‌کنید، Data Race را تشخیص می‌دهید، و برای Unlock/volatile/start/join زنجیره می‌کشید.

> نسخهٔ فشرده از دید JVM: [java-internals — فصل ۱۵](../java-internals/15-java-memory-model-and-happens-before.md). اینجا مسیر برنامه‌نویس قفل و همزمانی است.

---

## ۱. JMM چیست؟

**Java Memory Model** مشخص می‌کند چه زمانی نوشتهٔ یک Thread برای Thread دیگر **قابل مشاهده** و **مرتب** است. CPU و JIT اجازهٔ Reorder و Caching دارند مگر JMM منع کند.

بدون این قرارداد، حتی `int` تکی ممکن است برای خواننده «کهنه» بماند.

## ۲. Happens-Before (HB)

اگر عمل X نسبت به Y رابطهٔ HB داشته باشد، اثر حافظه‌ای X برای Y دیده می‌شود. HB **تراگذر** است: X HB Y و Y HB Z ⇒ اثر X برای Z.

HB ترتیب ساعت دیواری نیست. دو عمل بدون HB می‌توانند هر طور Interleave شوند.

## ۳. قواعد کاربردی که باید حفظ باشند

1. **Program Order:** در یک Thread، عمل قبل در سورس (با قیود) HB عمل بعد است.
2. **Monitor:** Unlock روی M ‏HB می‌کند Lock بعدی همان M توسط هر Thread.
3. **volatile:** نوشتن متغیر v ‏HB خواندن بعدی همان v.
4. **start:** فراخوانی `t.start()` ‏HB اولین دستور در `t`.
5. **join:** آخرین دستور در `t` ‏HB بازگشت موفق `t.join()` در Thread منتظر.
6. **Interrupt:** Interrupt کردن t با تشخیص بعدی Interrupt در t ارتباط HB دارد (جزئیات مشخصه).
7. **سازنده و `final`:** پس از اتمام سازنده، فیلدهای `final` (با قیود فرار نکردن `this`) برای Threadهایی که Reference را از مسیر امن می‌بینند پایدارند — [فصل ۱۵](15-safe-publication-immutability-and-dcl.md).
8. **Default initialization:** صفر/null قبل از هر خواندن.

ابزار `java.util.concurrent` (Atomic، ConcurrentHashMap، Future.get، …) روی همین قواعد (و معادل‌های مشخص‌شده در Javadoc) سوارند. `Future.get` موفق نوشته‌های Task را برای گیرنده منتشر می‌کند.

## ۴. Data Race

اگر دو دسترسی به **همان مکان غیر-`volatile`**، حداقل یکی Write، و بدون HB بین آن‌ها باشد → Data Race. مشخصه اجازهٔ رفتارهای خلاف شهود می‌دهد (حتی دیدن مقدار «غیرممکن» برای برخی انواع در مدل‌های ضعیف‌تر؛ در جاوا برای reference/int معمولاً کهنه یا پاره در long غیرvolatile).

برنامهٔ Data-Race-Free (طبق JMM) Sequential Consistency برای متغیرهای همگام‌شده را حفظ می‌کند: می‌توانید مثل Interleaving اتمی فکر کنید.

## ۵. مثال زنجیره

```text
Thread A:                 Thread B:
x = 1;                    lock.lock();
lock.unlock();            r = x;
                          lock.unlock();
```

Unlock A ‏HB Lock B ⇒ نوشتن `x` برای خواندن `r` دیده‌ می‌شود — حتی اگر `x` غیرvolatile باشد. قفل **پیگ‌بک** می‌سازد.

همین ایده برای volatile درگاه: نوشته‌های قبل از `ready = true` برای کسی که `ready` را true خوانده.

## ۶. آنچه HB نیست

- «تقریباً همزمان اجرا شدند»؛
- `Thread.sleep` به‌تنهایی (زمان می‌خرد، دژ حافظهٔ بین دو Thread نیست)؛
- نوشتن فیلد معمولی بدون قفل/volatile/atomic؛
- `System.out.println` به‌عنوان همگام‌سازی (ممکن است عملاً قفل داشته باشد ولی قرارداد برنامه نیست).

## ۷. Initialization Safety و static

کلاس با `<clinit>` قبل از اولین استفادهٔ فعال، با قفل داخلی کلاس Initialize می‌شود. انتشار `static final` از این مسیر امن است. `static` غیرfinal هنوز می‌تواند از چند Thread بدون همگام‌سازی جهش بخورد.

## ۸. آزمایش فکری

```java
int a = 0, b = 0;
// Thread1: a = 1; b = 1;
// Thread2: r1 = b; r2 = a;
```

بدون همگام‌سازی، `(r1, r2) == (1, 0)` مجاز است. با `synchronized` مشترک روی هر دو نوشتن و هر دو خواندن، خیر.

## ۹. جمع‌بندی

- ابزار همزمانی یعنی ساختن HB بین نویسنده و خواننده.
- Data Race را با حدس CPU حل نکنید؛ با قفل، volatile، atomic یا انتشار امن حل کنید.

---

**قبلی:** [۱۳. ExecutorService](13-executorservice-submitting-tasks.md) · **بعدی:** [۱۵. Safe Publication](15-safe-publication-immutability-and-dcl.md)
