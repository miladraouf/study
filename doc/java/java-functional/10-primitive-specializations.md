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

# ۱۰. Primitive Specialization: جلوگیری از Boxing

**هدف یادگیری:** بفهمید چرا `Function<Integer, Integer>` در حلقهٔ داغ هزینه دارد و کدام نوع اولیه جایگزین چیست.

**پیش‌نیاز:** [فصل ۵](05-java-util-function-package-map.md) و خانواده‌های اصلی ۶ تا ۸.

**خروجی پایان فصل:** برای جمع تعداد فنجان‌ها نوع درست را انتخاب می‌کنید و می‌گویید جعبه کردن کجا تخصیص می‌سازد.

---

## ۱۰.۱ هر عدد جعبه‌شده در میلیون تکرار به جمع‌آوری زباله می‌رسد

`Predicate<Integer>` روی `IntStream` یا حلقهٔ `int` هر عنصر را به `Integer` تبدیل می‌کند و برعکس. در میلیون‌ها عنصر تخصیص و GC دیده می‌شود. تخصص یعنی رابط جدا برای `int` و `long` و `double` بدون جنریک روی پوشاننده. تعداد فنجان اگر برای هر خط سفارش جعبه شود، جمع شبانهٔ فروشگاه بیشتر وقتش را صرف ساخت شیء می‌کند نه حساب.

شرط این‌هاست. `IntPredicate` با `boolean test(int)`. `LongPredicate` با `test(long)`. `DoublePredicate` با `test(double)`. مصرف و تولید این‌هاست. `IntConsumer` با `void accept(int)`. `IntSupplier` با `int getAsInt()`. همین الگو برای long و double با `getAsLong` و `getAsDouble`. `BooleanSupplier` با `boolean getAsBoolean()` است و نتیجه را جعبه نمی‌کند.

نگاشت را از جهت بخوانید. `IntFunction<R>` یعنی از int به R. `ToIntFunction<T>` یعنی از T به int. `IntUnaryOperator` یعنی از int به int. `IntToLongFunction` از int به long. `IntToDoubleFunction` از int به double. `ObjIntConsumer<T>` یعنی شیء به‌علاوهٔ int و بدون خروجی. همین الگو برای long و double تکرار می‌شود. `LongFunction`، `ToLongFunction`، `LongBinaryOperator`. نام را از «چه می‌گیرد و چه برمی‌گرداند» بخوانید نه از حفظ فهرست.

## ۱۰.۲ جریان عددی را با `mapToInt` روی عدد نگه دارید

جمع تعداد این مسیر است. `orders.stream().mapToInt(Order::quantity)` یک `ToIntFunction<Order>` است و به جریان int می‌رسد. `filter(q -> q > 0)` یک `IntPredicate` است. `map(q -> q * 2)` یک `IntUnaryOperator` است. `sum` همان int را جمع می‌کند. اگر بنویسید `.map(Order::quantity)` روی `Stream<Order>` به `Stream<Integer>` می‌رسید و جعبه کردن برمی‌گردد. دو فنجان مشتری ۴۲ اگر در جریانی از میلیون خط باشد، فرق این دو مسیر در پروفایل تخصیص دیده می‌شود نه در جواب درست.

تخصص وقتی می‌ارزد که حلقه یا جریان با حجم بالا روی عدد باشد، یا API عمومی کتابخانهٔ عددی، یا مسیر داغ پروفایل‌شده. لزوماً نمی‌ارزد برای چند ده عنصر در درخواست وب، یا کد دامنه‌ای که حول `BigDecimal` و شیء است، یا وقتی تخصص خوانایی را مثل ماکرو خراب می‌کند. مبلغ پول را به `double` نبرید تا جعبه کم شود. اول خوانایی، بعد پروفایل، بعد نوع اولیه. پیش‌بهینه‌سازی نکنید.

`ObjIntConsumer` در عمل بیشتر در API داخلی و پیمایش با اندیس است. یک حلقه `for` روی `rows` و `sink.accept(rows.get(i), i)`. کلاس ناشناس با `accept(String s, int i)` همان نوع است و معمولاً خود حلقه خواناتر است. جاوا تا امروز پارامتر نوع اولیه ندارد. پروژه‌هایی مثل Valhalla برای آینده‌اند. انفجار ترکیبی نوع‌ها همان راه‌حل دستی JDK است و برای همهٔ ترکیب‌ها کامل نیست. فقط پرتکرارها هستند. اگر به `float` یا `short` نیاز دارید معمولاً از `int` یا `double` یا پوشاننده استفاده می‌شود.

## ۱۰.۳ جمع‌بندی

تخصص یعنی حذف جعبه کردن برای int و long و double. نام نوع را از جهت تبدیل بخوانید. `ToInt` در برابر `IntFunction`. با `mapToInt` و `IntStream` هم‌مسیر شوید و بی‌دلیل به `Stream<Integer>` برنگردید.

فصل بعد می‌گوید کی همین `Predicate` کافی است و کی سیاست بازپرداخت باید نام دامنه و متد کمکی خودش را داشته باشد.

---

**قبلی:** [۹. Composition](09-composition-andthen-compose-and-or.md) · **بعدی:** [۱۱. Functional Interface سفارشی](11-custom-functional-interfaces.md)
