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

# ۱۱. ساخت Functional Interface سفارشی و راهنمای طراحی

**هدف یادگیری:** بدانید کی نوع استاندارد کافی است و کی باید متد تک‌انتزاعی دامنهٔ خودتان را بسازید، و قرارداد نام و سند را رعایت کنید.

**پیش‌نیاز:** [فصل ۲](02-functional-interface-sam-and-annotation.md) و نقشهٔ پکیج [۵](05-java-util-function-package-map.md).

**خروجی پایان فصل:** برای قلاب بازپرداخت یک رابط می‌نویسید، حاشیه می‌گذارید، و متد پیش‌فرض کمکی اضافه می‌کنید بدون این‌که تک‌متدی بودن بشکند.

---

## ۱۱.۱ نام دامنه وقتی ارزش دارد که استاندارد فقط شکل را می‌گوید نه معنی را

اگر نقش دقیقاً از T به بولی یا از T به R است و نام کسب‌وکار ارزش اضافه ندارد، از `Predicate` یا `Function` استفاده کنید. سفارشی وقتی ارزش دارد که نام دامنه خوانایی API را بالا ببرد، مثل `RefundPolicy` و `RateLimiter` و `SkuNormalizer`. یا استثنای بررسی‌شونده بخشی از قرارداد باشد. یا معنای اضافه دارید، مثلاً همیشه idempotent یا باید thread-safe باشد، و باید در Javadoc نوع بیاید. یا متد پیش‌فرض دامنه می‌خواهید، مثل `RefundPolicy.andThenPolicy`، نه فقط `Predicate.and`. «پرداخت شده» همان Predicate است. «سیاست بازپرداخت فروشگاه» اگر چند قاعده و نام کسب‌وکار دارد، رابط خودش را می‌خواهد.

اسکلت این است. `@FunctionalInterface` روی `RefundPolicy`. متد `boolean allows(Order order)` با سندی که می‌گوید true یعنی سفارش واجد شرایط بازپرداخت است. `default and` دیگری را `requireNonNull` می‌کند و سفارشی برمی‌گرداند که هر دو `allows` را با `&&` می‌سنجد. `static paidOnly` یعنی `Order::isPaid`. حاشیه را بگذارید. متد تک‌انتزاعی را با فعل دامنه نام بگذارید نه لزوماً `test` یا `apply`، مگر بخواهید با استاندارد هم‌نام بمانید. در متد پیش‌فرض مثل JDK `Objects.requireNonNull` بگذارید. سفارش مشتری ۴۲ اگر پرداخت نشده `paidOnly` ردش می‌کند. اگر با قاعدهٔ «هنوز برنگشته» `and` شود، هر دو باید بگذرند و دومی اگر اولی رد کرد به‌خاطر `&&` خودتان صدا زده نمی‌شود، نه به‌خاطر متد پیش‌فرض JDK.

## ۱۱.۲ پل به Predicate مفید است و سه آرگومان لخت معمولاً نه

گاهی هر دو را می‌خواهید. `RefundPolicy` می‌تواند `Predicate<Order>` را گسترش دهد، `allows` را انتزاعی بگذارد، و `test` را پیش‌فرض به `allows` وصل کند. مزیت این است که به `stream.filter(policy)` می‌چسبد. هزینه دو نام برای یک مفهوم است. در Javadoc روشن کنید کدام نام معیار است. جایگزین بدون گسترش، متد آداپتر `asPredicate` است. اگر بیش از دو پارامتر دارید، به‌جای `TriFunction` خودساخته یک نوع زمینه بسازید. `PricingContext` مشتری و سبد و لحظه را در یک رکورد نگه می‌دارد و `Pricer` فقط `Money price(PricingContext ctx)` دارد. خوانایی و تکامل API بهتر از `fn(a,b,c,d)` است. قیمت فنجان اگر بعداً منطقه هم بخواهد، رکورد یک فیلد می‌گیرد و امضای `price` نمی‌شکند.

`SqlQuery<T>` با `T execute(Connection c) throws SQLException` دقیقاً دلیلی است که `Function` کافی نیست. الگوهای آداپتر به Function در [فصل ۱۵](15-checked-exceptions-in-lambdas.md) است. این‌ها را نکنید. انفجار `Function2` و `Function3` بدون نیاز. رابط بدون معنای دامنه فقط برای دور زدن جنریک. گذاشتن حالت اجباری داخل رابط تابعی، فیلد در پیاده‌سازی ناشناس پیچیده. برای حالت کلاس واقعی. شکستن تک‌متدی بودن با متد انتزاعی دوم «برای راحتی». تست مثل هر قرارداد است. `paidOnly().allows(paidOrder)` درست است. `paidOnly().and(o -> false).allows(paidOrder)` نادرست است.

## ۱۱.۳ جمع‌بندی

استاندارد برای نقش عمومی است. سفارشی برای زبان دامنه، استثنا، یا قرارداد معنایی. یک متد انتزاعی به‌علاوهٔ پیش‌فرض و ایستای کمکی، با نام فعلی. در صورت نیاز پل به `Predicate` یا `Function` بزنید نه این‌که چرخ را از صفر تکرار کنید.

فصل بعد همین نوع‌ها را در متدهایی نشان می‌دهد که هر روز صدا می‌زنید. `removeIf`، `computeIfAbsent`، `Optional.map`، و `Comparator.comparing`.

---

**قبلی:** [۱۰. Primitive](10-primitive-specializations.md) · **بعدی:** [۱۲. APIهای روزمره](12-everyday-apis-collections-stream-optional-comparator.md)
