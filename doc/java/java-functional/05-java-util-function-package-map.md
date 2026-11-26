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

# ۵. نقشهٔ پکیج `java.util.function` و طبقه‌بندی تایپ‌ها

**هدف یادگیری:** کل پکیج را به‌صورت یک جدول ذهنی سازمان دهید تا پیش از حفظ امضا، نقش هر خانواده را بشناسید.

**پیش‌نیاز:** [فصل‌های ۱–۴](00-README.md)، مفاهیم لامبدا و رابط تابعی.

**خروجی پایان فصل:** با دیدن نیاز سفارش، شرط یا تبدیل یا اثر جانبی یا تولید، خانوادهٔ درست را نام می‌برید و می‌دانید سراغ نوع اولیه بروید یا نوع ارجاعی.

---

## ۵.۱ چهار فعل برای رفتارهای پرتکرار کافی است و هر پروژه فیلتر خودش را اختراع نمی‌کند

`java.util.function` از جاوا ۸ واژگان مشترک رفتارهای پرتکرار است. APIهای JDK مثل جریان، `Optional`، و `Map.compute` یک شکل دارند. شما برای هر پروژه `MyFilter` و `MyMapper` نمی‌سازید. ترکیب و نسخهٔ نوع اولیه یک‌جا متمرکز است. سند پکیج تأکید می‌کند این نوع‌ها عمومی‌اند. برای دامنهٔ خاص، رابط تابعی با نام کسب‌وکار بسازید. فصل ۱۱. `RefundPolicy` فروشگاه از این جنس است. `Predicate<Order>` برای «پرداخت شده» از جنس واژگان مشترک است.

چهار ستون را مثل فعل یاد بگیرید. Predicate یعنی آزمودن، `T` به بولی، متد `test`. فیلتر و اعتبارسنجی. Function یعنی تبدیل کردن، `T` به `R`، متد `apply`. نگاشت و استخراج. Consumer یعنی مصرف کردن، `T` به void، متد `accept`. اثر جانبی مثل لاگ و ذخیره. Supplier یعنی تأمین کردن، بدون ورودی به `T`، متد `get`. تولید دیرهنگام و کارخانه. سفارش مشتری ۴۲ اگر باید بماند یا نماند Predicate است. اگر به نامه تبدیل شود Function است. اگر ذخیره شود Consumer است. اگر شناسهٔ تازه بخواهد Supplier است.

تعداد آرگومان ستون را پهن می‌کند. `BiPredicate`، `BiFunction`، و `BiConsumer` دو ورودی دارند. Supplier معمولاً نسخهٔ Bi ندارد. Operator زیرمجموعهٔ Function است وقتی ورودی و خروجی هم‌نوع‌اند. `UnaryOperator<T>` یعنی `T` به `T` و `Function<T,T>` را گسترش می‌دهد. `BinaryOperator<T>` یعنی دو `T` به یک `T` و `BiFunction<T,T,T>` را گسترش می‌دهد. `String::toUpperCase` به‌عنوان `UnaryOperator<String>` و `Integer::sum` به‌عنوان `BinaryOperator<Integer>` از این جنس‌اند. کد کالا که بزرگ‌نویس می‌شود نوعش عوض نمی‌شود. جمع دو مبلغ هم نوعش مبلغ می‌ماند.

## ۵.۲ نوع اولیه برای مسیر داغ است و تصمیم سی‌ثانیه‌ای از خروجی شروع می‌شود

برای `int` و `long` و `double` نسخهٔ بدون جعبه‌بندی هست. `IntPredicate`، `LongPredicate`، `DoublePredicate`. `IntFunction<R>`، `ToIntFunction<T>`، `IntUnaryOperator`. `ObjIntConsumer<T>` و `IntSupplier`. نقشهٔ کامل و معیار انتخاب در [فصل ۱۰](10-primitive-specializations.md) است. در جریان عددی مثل `IntStream` یا حلقهٔ داغ، نوع اولیه را ترجیح دهید. در کد تجاری معمولی با تعداد کم، خوانایی `Function<Integer, …>` اغلب کافی است. شمارش موجودی چای در حلقهٔ میلیون‌تایی جای `IntUnaryOperator` است. تبدیل یک سفارش جای خوانایی است.

`BooleanSupplier` یعنی بدون ورودی به بولی، بدون جعبه کردن نتیجه. `IntConsumer` و دوستان مصرف نوع اولیه‌اند. `ObjIntConsumer<T>` یعنی `(T, int)` به void، مثلاً فهرست به‌علاوهٔ اندیس. جای دیگر JDK هم نوع تابعی دارد. `Callable` در `java.util.concurrent` جداست چون استثنای بررسی‌شونده جزء قرارداد است. تصمیم را این‌طور طی کنید. اگر خروجی ندارید Consumer یا BiConsumer یا Runnable. اگر خروجی دارید و ورودی ندارید Supplier یا BooleanSupplier یا Supplierهای ستاره‌دار نوع اولیه. اگر خروجی بولی است Predicate یا BiPredicate. اگر ورودی و خروجی هم‌نوع‌اند UnaryOperator یا BinaryOperator. وگرنه Function یا BiFunction.

تقریباً همهٔ این رابط‌ها متد پیش‌فرض ترکیب دارند. Predicate با `and` و `or` و `negate` و `isEqual`. Function با `compose` و `andThen` و `identity`. Consumer با `andThen`. BiFunction با `andThen`. جزئیات در [فصل ۹](09-composition-andthen-compose-and-or.md) است. داخل این پکیج نیست `Runnable` و `Callable` و `Comparator` و `Closeable`. تاریخی در پکیج‌های دیگرند و تابعی هستند. Stream API مصرف‌کنندهٔ این نوع‌هاست نه بخشی از همین پکیج. نوع‌های واکنشی مثل `Publisher` داستان جدا هستند.

## ۵.۳ جمع‌بندی

چهار ستون Predicate و Function و Consumer و Supplierاند. Bi برای دو آرگومان است. Operator وقتی نوع یکی است. نوع اولیه جعبه‌بندی را در مسیر داغ برمی‌دارد. اول نقش را انتخاب کنید، بعد امضای دقیق را.

فصل بعد همان آزمودن را روی سفارش باز می‌کند. `and` ارزان را اول می‌گذارد تا بررسی گران شبکه بی‌جهت صدا زده نشود.

---

**قبلی:** [۴. Method Reference](04-method-references-four-kinds.md) · **بعدی:** [۶. Predicate](06-predicate-and-bipredicate.md)
