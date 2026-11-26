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

# ۶. Predicate و BiPredicate: فیلتر، ترکیب و نفی

**هدف یادگیری:** `Predicate<T>` و `BiPredicate<T,U>` را در فیلتر، اعتبارسنجی، و ترکیب منطقی به کار ببرید.

**پیش‌نیاز:** [فصل ۵](05-java-util-function-package-map.md).

**خروجی پایان فصل:** چند شرط سفارش را با `and` و `or` و `negate` ترکیب می‌کنید، اتصال کوتاه را توضیح می‌دهید، و `removeIf` و `filter` را درست می‌نویسید.

---

## ۶.۱ `test` قلب شرط است و ترکیب مثل عملگر منطقی زود برمی‌گردد

`Predicate<T>` یک متد انتزاعی `boolean test(T t)` دارد. متدهای پیش‌فرض `and` و `or` و `negate` روی `Predicate<? super T>` کار می‌کنند. `isEqual` ایستا است. `not` از جاوا ۱۱ ایستا است و یک Predicate را نفی می‌کند. `BiPredicate<T,U>` همان ایده با `boolean test(T t, U u)` و همان سه ترکیب است. برای خط سفارش، یک ورودی یعنی «این سفارش بماند». دو ورودی یعنی «این کاربر این مجوز را دارد».

`nonBlank` یعنی رشته نه null باشد نه خالی. `positive` یعنی عدد نه null باشد و بزرگ‌تر از صفر. فهرست `"Ada"` و `""` و `"  "` و `"Lin"` اگر `removeIf(Predicate.not(nonBlank))` شود فقط غیرخالی می‌ماند. به تعریف دقت کنید. ساده‌تر برای حذف خالی‌ها خود شرط حذف است، `s == null || s.isBlank()`. در جریان، `orders.stream().filter(Order::isPaid).filter(o -> o.amount().compareTo(min) >= 0).toList()` اول پرداخت‌شده را نگه می‌دارد و بعد سقف مبلغ را. دو فیلتر پشت‌سرهم دو Predicate جدا هستند و ترکیب‌شان را خودتان با `and` هم می‌توانید یک‌جا کنید.

`paid` یعنی `Order::isPaid`. `heavy` یعنی مبلغ از هزار بزرگ‌تر یا مساوی. `paid.and(heavy)` هر دو را می‌خواهد. `paid.or(heavy)` یکی را. `paid.negate()` پرداخت‌نشده است. اتصال کوتاه مثل `&&` و `||` است. اگر `paid` در `and` false باشد، `heavy` صدا زده نمی‌شود. برای شرط گران، ورودی‌خروجی یا شبکه، ترتیب مهم است. ارزان و ردکننده را اول بگذارید. `User::isActive` ارزان است. `checkRemoteAcl` گران است. `active.and(allowed)` اگر کاربر غیرفعال باشد اصلاً به شبکه نمی‌رود. برای مشتری ۴۲، «سفارش وجود دارد» را پیش از «موجودی را از انبار بپرس» بگذارید.

## ۶.۲ برابری و رابطهٔ دو شیء و قاعده‌ای که پیام خطا می‌خواهد Predicate تنها نیست

`Predicate.isEqual("admin")` فقط همان رشته را true می‌کند. `Predicate.not(isAdmin)` از جاوا ۱۱ نفی‌اش است. `isEqual(null)` فقط برای null مقدار true می‌دهد و در بعضی بافت‌ها جایگزین خوانای `Objects::isNull` است. `BiPredicate<String, String> starts = String::startsWith` رابطهٔ دو رشته است. `BiPredicate<User, Permission> has = authService::hasPermission` و `has.test(user, Permission.REFUND)` یعنی این کاربر مجوز بازپرداخت را دارد. کاربرد رایج Map با کلید و مقدار است، یا رابطه بین دو تجمیع. سفارش و مجوز بازپرداخت دو ورودی‌اند نه یک فیلد.

الگوی ساده بدون چارچوب این است که `OrderRules.BASIC` بگوید سفارش و شناسه‌اش تهی نیستند، و `REFUNDABLE` همان را با `Order::isPaid` و «هنوز بازپرداخت نشده» `and` کند. برای پیام خطای جدا به‌ازای هر قاعده، یک Predicate تنها کافی نیست. یا چند آزمون جدا، یا نوع سفارشی اعتبارسنجی. فصل ۱۱ و ۱۶. اگر فقط `REFUNDABLE.test` false شود نمی‌دانید شناسه تهی بوده یا پرداخت نشده یا قبلاً برگردانده شده.

دام‌ها این‌هاست. خود Predicate باید سیاست null را مشخص کند. `filter` اگر در جریان مقدار null باشد آن را به `test` می‌دهد. Predicate با اثر جانبی از نظر نوع مجاز است و از نظر قرارداد ذهنی نه. اثر جانبی مال Consumer یا متد صریح است. پارامتر `and` از نوع `Predicate<? super T>` است. این PECS است و جزئیات در فصل ۱۴.

## ۶.۳ جمع‌بندی

`test` قلب Predicate است. ترکیب با `and` و `or` و `negate` است. ترتیب به‌خاطر اتصال کوتاه مهم است. `BiPredicate` برای رابطهٔ دو ورودی است. معادل نوع اولیه `IntPredicate` و مانند آن است.

فصل بعد تبدیل را از شرط جدا می‌کند. مبلغ سفارش به عدد، و این‌که `andThen` و `compose` جهت همان لوله را عوض می‌کنند.

---

**قبلی:** [۵. نقشهٔ پکیج](05-java-util-function-package-map.md) · **بعدی:** [۷. Function و Operatorها](07-function-bifunction-operators.md)
