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

# ۷. Function، BiFunction، UnaryOperator و BinaryOperator

**هدف یادگیری:** خانوادهٔ تبدیل از `T` به `R` را بشناسید و Operator را وقتی نوع یکی است درست انتخاب کنید.

**پیش‌نیاز:** [فصل ۶](06-predicate-and-bipredicate.md).

**خروجی پایان فصل:** `map` و `compute` و کاهش دوتایی را با Function یا Operator بیان می‌کنید و `identity` و `andThen` و `compose` را از هم جدا می‌کنید.

---

## ۷.۱ نگاشت نوع را عوض می‌کند و عملگر می‌گوید نوع همان می‌ماند

`Function<T, R>` متد `R apply(T t)` دارد. `andThen` تابع بعدی را روی نتیجه می‌گذارد. `compose` تابع قبلی را روی ورودی می‌گذارد. `identity` ایستا همان مقدار را برمی‌گرداند. `BiFunction<T, U, R>` یعنی `R apply(T t, U u)`. `Order::amount` سفارش را به `BigDecimal` می‌برد. `String::length` رشته را به عدد. `String::repeat` از جاوا ۱۱ دو آرگومان می‌گیرد و رشته می‌دهد. `BigDecimal::max` دو مبلغ را به مبلغ بزرگ‌تر می‌برد. مبلغ سفارش مشتری ۴۲ از خود سفارش درمی‌آید. این تبدیل است نه شرط.

`UnaryOperator<T>` همان `Function<T, T>` است و `identity` خودش را دارد. `BinaryOperator<T>` همان `BiFunction<T, T, T>` است و `minBy` و `maxBy` با مقایسه‌گر می‌سازد. Operator را وقتی انتخاب کنید که می‌خواهید در امضا به خواننده بگویید نوع عوض نمی‌شود. `String::toUpperCase` یک‌عملی است. `BigDecimal::add` دوعملی است. `names.replaceAll(String::strip)` امضایش `UnaryOperator<String>` است. `Stream.reduce` با یک `BinaryOperator`، یا با مقدار شروع به‌علاوهٔ همان عملگر، روی همین قرارداد سوار است. جمع مبالغ خطوط سفارش نوع را عوض نمی‌کند. تبدیل سفارش به نامه نوع را عوض می‌کند و Function می‌ماند نه Operator.

## ۷.۲ `andThen` یعنی بعدش و `compose` یعنی قبلش

هر دو لوله می‌سازند و فرق در ترتیب خواندن است. `times2` ضرب در دو است و `plus3` به‌علاوهٔ سه. `times2.andThen(plus3)` اول ضرب می‌کند بعد جمع. `times2.compose(plus3)` اول جمع می‌کند بعد ضرب. `a.apply(10)` می‌شود ۲۳. `b.apply(10)` می‌شود ۲۶. `f.andThen(g)` یعنی `g(f(x))`، بعدش g. `f.compose(g)` یعنی `f(g(x))`، قبلش g. برای خوانایی تیم اغلب فقط `andThen` را استاندارد کنید تا جهت ذهنی یکی بماند. مالیات را بعد از تخفیف حساب کردن با برعکس فرق مبلغ مشتری ۴۲ را عوض می‌کند.

`Function.identity()` بهتر از `o -> o` است چون قصد را روشن می‌کند و گاهی JVM همان نمونهٔ ثابت را به اشتراک می‌گذارد. `orders.stream().collect(Collectors.toMap(Order::id, Function.identity()))` نقشهٔ شناسه به خود سفارش است. در Map، `merge(key, 1, Integer::sum)` و `compute(key, (k, v) -> v == null ? 1 : v + 1)` و `computeIfAbsent(key, k -> new ArrayList<>())` روزمره‌اند. `Integer::sum` یک `BinaryOperator<Integer>` یا BiFunction است. لامبدای فهرست تازه یک `Function` از کلید به مقدار است. شمارندهٔ موجودی چای با `merge` بدون قفل دستی روی یک خانه جلو می‌رود، به شرطی که خود Map هم‌زمان باشد اگر چند نخ بنویسند. این فصل هنوز آن ایمنی را تضمین نمی‌کند.

استخراج چندمرحله‌ای متغیر میانی می‌خواهد. `Invoice::customer` و بعد `Customer::email` با `customer.andThen(email)` ایمیل فاکتور را می‌دهد. ارجاع به متد زنجیره نمی‌شود مگر با ترکیب. `Invoice::customer.andThen` به‌خاطر اولویت نحوی `::` لازم است پرانتز یا تبدیل داشته باشد، `((Function<Invoice, Customer>) Invoice::customer).andThen(Customer::email)`. معمولاً متغیر میانی خواناتر است.

## ۷.۳ جمع‌بندی

`apply` می‌تواند null بگیرد یا برگرداند. قرارداد را بنویسید. اثر جانبی در Function ممکن است ولی قرارداد ذهنی تبدیل خالص است. لاگ سنگین را در Consumer بگذارید. `subtract` جابه‌جاپذیر نیست. در `reduce` موازی فقط عمل شرکت‌پذیر و ترجیحاً بدون حالت بیرونی. Function نگاشت نوعی به نوع دیگر است. Operator هم‌نوع است. `andThen` و `compose` ترتیب را عوض می‌کنند. یکی را در تیم استاندارد کنید. `identity` و `minBy` و `maxBy` ابزار آمادهٔ کاهش و جمع‌کننده هستند.

فصل بعد اثری را مدل می‌کند که مقداری برنمی‌گرداند، و مقداری را که فقط اگر لازم شد ساخته می‌شود.

---

**قبلی:** [۶. Predicate](06-predicate-and-bipredicate.md) · **بعدی:** [۸. Consumer و Supplier](08-consumer-biconsumer-supplier.md)
