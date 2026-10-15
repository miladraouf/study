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

# ۱۸. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مفاهیم فصل‌های قبل را با تمرین دست‌به‌کیبورد تثبیت کنید.

**پیش‌نیاز:** تا فصل ۱۷ به‌صورت مفهومی؛ برای هر Lab همان فصل‌های اشاره‌شده کافی است.

**خروجی پایان فصل:** حداقل سه Lab را کامل کرده‌اید و یک مینی‌پروژهٔ Policy Engine دارید که با FI کار می‌کند.

---

## Lab A — بازنویسی Anonymous به Lambda و Reference (فصل ۱–۴)

1. یک `Comparator<String>` با Anonymous Class بنویسید که طول را مقایسه کند.
2. به Lambda تبدیل کنید.
3. به Method Reference برسید اگر ممکن است (`Comparator.comparingInt(String::length)`).
4. یک `Runnable` بنویسید که متد Instance `cleanup` را صدا بزند — با `this::cleanup`.

**قبول:** هر سه شکل Compile و تست واحد ساده پاس شود.

## Lab B — جدول تصمیم `java.util.function` (فصل ۵–۸)

برای دامنهٔ `Transaction`:

| نیاز | تایپ انتخابی شما | پیاده‌سازی یک‌خطی |
|------|------------------|-------------------|
| فقط تراکنش‌های موفق | ؟ | ؟ |
| استخراج مبلغ | ؟ | ؟ |
| گرد کردن مبلغ به همان نوع | ؟ | ؟ |
| ارسال به Audit | ؟ | ؟ |
| ساخت Id جدید | ؟ | ؟ |

پاسخ نمونه: Predicate، Function، UnaryOperator، Consumer، Supplier.

## Lab C — Composition قوانین (فصل ۶ و ۹)

`Predicate<Order>`های `isPaid`, `notRefunded`, `createdAfter(Instant)` بسازید و `REFUNDABLE = …` را با `and` ترکیب کنید. ترتیب را طوری بچینید که ارزان‌ها اول باشند. تست واحد برای Short-circuit با Predicate گران جعلی (`failing`) که اگر صدا زده شود Assert می‌خورد.

## Lab D — Optional و Map (فصل ۱۲)

سرویس `UserService.findEmail(UserId)` با `Optional` و زنجیرهٔ `map/filter/orElseGet`. سپس `Map<String, Integer>` فرکانس کلمه با `merge` و `Integer::sum`.

## Lab E — Primitive (فصل ۱۰)

یک `List<Order>` بزرگ (مثلاً ۱ میلیون عنصر ساختگی) بسازید. یک‌بار `stream().map(Order::qty).mapToInt(Integer::intValue).sum()` و یک‌بار `mapToInt(Order::qty).sum()` را با `System.nanoTime` یا JMH ساده مقایسه کنید. نتیجه را در یک پاراگراف تفسیر کنید (نه فقط عدد).

## Lab F — Checked IO (فصل ۱۵)

`Function<Path, String>` خواندن فایل با `UncheckedIOException`. سپس همان را با `IoFunction` سفارشی و متد `withIO`. تفاوت امضای فراخوان را در README کوتاه Lab بنویسید.

## Lab G — javap (فصل ۱۷)

کلاس با دو Lambda: یکی بدون Capture، یکی با Capture از متغیر محلی. `javap -c -p` بگیرید. تفاوت Bytecode / فیلدهای کلاس تولیدشده را یادداشت کنید.

---

## پروژهٔ Expert: Mini Policy Engine

بسازید:

1. `@FunctionalInterface Policy<T> { Decision evaluate(T input); }` با `Decision = ALLOW | DENY | ABSTAIN`.
2. Composition: `allOf`, `anyOf`, `not` با Sematics مشخص برای ABSTAIN.
3. Adapter: `asPredicate()` فقط وقتی Decision دودویی معنی دارد.
4. نمونهٔ دامنه: `Order` با چند Policy نام‌دار + موتور که لیست Policy را اجرا و Audit کند (`Consumer`).
5. تست واحد برای Short-circuit و ترتیب.
6. (اختیاری) نسخهٔ `throws ValidationException` برای یکی از Policyها و آداپتر unchecked.

معیار Done:

- بدون Framework خارجی؛
- Javadoc قرارداد روی Composition؛
- حداقل ۸ تست؛
- README یک‌صفحه‌ای توضیح مدل ذهنی.

---

## بعد از Labs

برگردید به [فصل ۱۹](19-reference-glossary-and-checklists.md) و چک‌لیست را روی پروژهٔ خودتان علامت بزنید.

---

**قبلی:** [۱۷. Runtime](17-runtime-internals-invokedynamic-and-performance.md) · **بعدی:** [۱۹. مرجع و واژه‌نامه](19-reference-glossary-and-checklists.md)
