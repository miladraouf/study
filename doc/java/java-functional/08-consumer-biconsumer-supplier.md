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

# ۸. Consumer، BiConsumer و Supplier

**هدف یادگیری:** اثر جانبی را با Consumer و تولید دیرهنگام مقدار را با Supplier مدل کنید، و فرق‌شان را با Function و Runnable بدانید.

**پیش‌نیاز:** [فصل ۷](07-function-bifunction-operators.md).

**خروجی پایان فصل:** بازخوانی ذخیره و لاگ را با Consumer می‌نویسید، کارخانهٔ تنبل را با Supplier می‌سازید، و می‌گویید چرا `Optional.orElseGet` برای هزینهٔ سنگین بهتر از `orElse` است.

---

## ۸.۱ مصرف‌کننده دنیا را عوض می‌کند و اگر اولی بترکد دومی اجرا نمی‌شود

`Consumer<T>` متد `void accept(T t)` دارد و `andThen` مصرف‌کنندهٔ بعدی را می‌چسباند. `BiConsumer<T, U>` یعنی `void accept(T t, U u)`. هر جا نتیجهٔ محاسباتی مهم نیست و اثر روی دنیا مهم است این‌جاست. چاپ، ارسال رویداد، پر کردن میانگیر، ذخیره در پایگاه. `msg -> logger.info(msg)` لاگ است. `orderRepository::save` ذخیره است. `batch.forEach(persist.andThen(o -> audit.trail("saved", o.id())))` اول ذخیره می‌کند و اگر زنده ماند رد ممیزی می‌نویسد. اگر `accept` اول استثنا بدهد دومی اجرا نمی‌شود. سفارش مشتری ۴۲ اگر ذخیره بترکد، رد «ذخیره شد» دروغ نمی‌نویسد.

`stock.forEach((sku, qty) -> System.out.println(sku + "=" + qty))` روی Map روزمره است. `BiConsumer<Path, byte[]> write = Files::write` به سربار و استثنای بررسی‌شونده دقت می‌خواهد. در رابط کاربری یا خط لوله، `(request, response) -> …` دو ورودی بدون مقدار برگشتی است. موجودی چای و تعدادش را چاپ کردن مصرف است نه تبدیل.

`Supplier<T>` فقط `T get()` دارد. بدون ورودی چیزی می‌سازد یا برمی‌گرداند. سه انگیزه است. ارزیابی تنبل، فقط اگر لازم شد حساب کن. کارخانه، هر بار نمونهٔ تازه. پیام به‌تعویق‌افتاده، متن خطا را فقط هنگام شکست بساز. `Uuid::randomUuid` شناسه می‌سازد. `ArrayList::new` فهرست خالی. `user.orElseGet(() -> loadDefault())` فقط اگر Optional خالی باشد پیش‌فرض را بار می‌کند. `user.orElse(loadDefault())` همیشه `loadDefault` را صدا می‌زند حتی اگر کاربر پیدا شده باشد. برای مشتری ۴۲ که در پایگاه هست، بار کردن پیش‌فرض در `orElse` کار بیهوده و گاهی اثر جانبی ناخواسته است. `Objects.requireNonNull(x, () -> "missing " + expensive())` هم پیام را با Supplier به تعویق می‌اندازد.

## ۸.۲ نقش را با نوع بگویید و در موازی مصرف‌کننده را روی فهرست معمولی نریزید

`Consumer<T>` ورودی دارد و خروجی ندارد و استثنای بررسی‌شونده در متد تک‌انتزاعی ندارد. `Supplier<T>` ورودی ندارد و خروجی دارد و استثنای بررسی‌شونده ندارد. `Runnable` هیچ‌کدام را ندارد و استثنا هم اعلام نمی‌کند. `Callable<V>` خروجی دارد و `Exception` اعلام می‌کند. `Runnable` تقریباً Consumer بدون آرگومان است و گاهی Supplierی که خروجی‌اش را دور می‌اندازید. برای قصد درست همان نوعی را انتخاب کنید که نقش را می‌گوید. اگر کار پس‌زمینه استثنا دارد، `Callable` یا نوع سفارشی فصل ۱۵ بهتر از قورت دادن در `Runnable` است.

الگوی قالب با قلاب الگوریتم را ثابت می‌گذارد و رفتار را از بیرون تزریق می‌کند. `processBatch` فهرست سفارش، یک Predicate، یک Consumer پذیرش، و یک Consumer خطا می‌گیرد. برای هر سفارش اگر فیلتر بگذرد پذیرش را صدا می‌زند و اگر استثنا آمد به مصرف‌کنندهٔ خطا می‌دهد. این به راهبرد نزدیک است بدون کلاس‌های متعدد. طراحی عمیق‌تر در [فصل ۱۶](16-api-design-with-functional-interfaces.md) است.

Consumer روی `parallelStream` ممکن است هم‌زمان صدا زده شود. `List<String> sink = new ArrayList<>()` و `parallel.forEach(sink::add)` مسابقه است. راه‌حل جمع‌کننده، ساختار هم‌زمان، یا `forEachOrdered` با هزینهٔ ترتیب، یا از اول ترتیبی است. Supplier اگر زمینهٔ سنگین را بگیرد، `String ctx = buildHugeContext()` و `() -> "fail: " + ctx`، تا وقتی Supplier زنده است شیء گرفته‌شده هم زنده می‌ماند. منبع نشت پنهان در کش کردن لامبداها همین است. پیام خطای سفارش را با کل کاتالوگ نبندید اگر Supplier را ساعت‌ها نگه می‌دارید.

## ۸.۳ جمع‌بندی

Consumer اثر جانبی روی T است. Supplier تولید T است. برای هزینهٔ مشروط همیشه `orElseGet` یا Supplier پیام. در موازی، Consumer باید thread-safe باشد یا موازی نباشد.

فصل بعد همین `andThen` و `and` و `or` را به‌عنوان لولهٔ قابل‌خواندن جمع می‌کند، نه به‌عنوان متد پراکنده.

---

**قبلی:** [۷. Function](07-function-bifunction-operators.md) · **بعدی:** [۹. Composition](09-composition-andthen-compose-and-or.md)
