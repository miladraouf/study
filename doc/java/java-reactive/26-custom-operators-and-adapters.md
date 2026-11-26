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

# ۲۶. Custom Operator و Adapter

**هدف یادگیری:** بدانید کی عملگر سفارشی بنویسید و کی با map و flatMap و transform ترکیب کنید، هستهٔ مشترک را در حد lift بشناسید، API فراخوان و فشار را با create و سینک وصل کنید، آینده را پل بزنید، و مسدود را فقط روی کشسان محدود با لغو ایمن بپیچید.

**پیش‌نیاز:** [فصل ۲۵](25-operator-internals-and-fusion.md)؛ [فصل ۸](08-creating-publishers.md)؛ [فصل ۱۶](16-sinks-and-multicast.md)؛ [فصل ۱۴](14-schedulers-subscribeon-publishon.md).

**خروجی پایان فصل:** برای نیاز مشخص تصمیم می‌گیرید ترکیب کافی است یا lift؛ آداپتر فراخوان بدون نشت می‌نویسید؛ آیندهٔ کامل را بدون block ادغام می‌کنید؛ و قدیمی مسدود را روی کشسان با مهلت می‌پیچید.

---

## ۲۶.۱ اول ترکیب کنید بعد lift

تبدیل همگام map یا handle. ترکیب چند مونو flatMap و zip و merge. دسته buffer و window و groupBy. ماشین حالت handle و transform و scan. ادغام با API غیرواکنش‌گرا create یا سینک یا آداپتر. بهینه‌سازی همجوشی lift کم‌تکرار. اگر با دو سه عملگر استاندارد خوانا می‌ماند ترکیب کنید. سفارشی وقتی قرارداد درخواست و همجوشی و لغو را دقیق باید کنترل کنید یا همان منطق در ده مسیر تکرار شده و transform یکپارچه می‌خواهید. تابع ردیابی با doOnSubscribe و doOnNext و doOnCancel را با transform روی ورودی اعمال کنید. transformDeferred وقتی هر اشتراک نمونهٔ تازه می‌خواهد.

lift گرهٔ سفارشی بین بالادست و پایین‌دست می‌گذارد. هستهٔ مشترک زمینهٔ فعلی دارد و قلاب‌های ردیابی و همجوشی. درخواست را جلو بفرستید. لغو را به بالادست برسانید. برای تولید ترجیح ترکیب مگر واقعاً به کنترل درخواست نیاز دارید. پل فراخوان قدیمی با سینک یا create با احترام به درخواست و لغو ثبت. آیندهٔ کامل با Mono.fromFuture نه block داخل map. JDBC قدیمی fromCallable با اشتراک روی کشسان محدود و مهلت و لغو که کار را اگر ممکن قطع کند. کلاینت قدیمی فروشگاه را این‌طور وارد خط لوله کنید نه با اشتراک تودرتو.

## ۲۶.۲ جمع‌بندی

ترکیب پیش‌فرض است. lift استثنا. آداپتر باید لغو و فشار معکوس را جدی بگیرد. فصل بعد همین ابزار را در الگوهای معماری سرویس می‌چیند.

---

[← قبلی](25-operator-internals-and-fusion.md) | [فهرست](00-README.md) | [بعدی →](27-reactive-architecture-patterns.md)
