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

# ۱۴. Generics، Wildcard و PECS در تایپ‌های تابعی

**هدف یادگیری:** بفهمید چرا امضای JDK می‌گوید `Predicate<? super T>` و `Function<? super T, ? extends R>`، و خودتان API ایمن بنویسید.

**پیش‌نیاز:** جنریک پایه به‌علاوهٔ فصل‌های ۵ تا ۸.

**خروجی پایان فصل:** PECS را روی Consumer و Predicate و Function اعمال می‌کنید و خطای گرفتن wildcard را با متد کمکی جنریک برمی‌دارید.

---

## ۱۴.۱ تولیدکننده extends است و مصرف‌کننده super

اگر نوع خروجی می‌دهد و از آن می‌خوانید، `? extends T`. اگر نوع ورودی می‌گیرد و در آن می‌نویسید، `? super T`. این همان PECS است. روی `Function<T, R>` پارامتر ورودی نقش مصرف‌کنندهٔ T را دارد، پس در API اغلب `Function<? super T, …>`. خروجی نقش تولیدکنندهٔ R را دارد، پس `Function<…, ? extends R>`. `Stream.map` این است. `<R> Stream<R> map(Function<? super T, ? extends R> mapper)`. نگاشت باید حداقل بتواند T یا پدرش را بگیرد و چیزی برگرداند که R است یا زیرنوعش. سفارش را به نامه تبدیل کردن می‌تواند تابعی باشد که `Object` می‌گیرد اگر فقط متدهای پدر لازم باشد، و `OrderView` یا زیرنوعش را برگرداند.

`removeIf(Predicate<? super E> filter)` اجازه می‌دهد `Predicate<Object>` روی `List<String>` کار کند اگر فقط متدهای `Object` لازم باشد. `? super E` همین را مجاز می‌کند. `forEach(Consumer<? super T> action)` اجازه می‌دهد `Consumer<Object>` روی `Stream<String>` باشد چون هر رشته یک شیء است. چاپ هر سفارش با مصرف‌کننده‌ای که `Object` می‌گیرد مجاز است. لازم نیست امضا را به `Consumer<Order>` تنگ کنید و صداکننده را مجبور کنید فقط همان نوع را بسازد.

`Predicate.and` این شکلی است. `default Predicate<T> and(Predicate<? super T> other)`. دیگری باید بتواند همان T را بپذیرد، پس `? super T`. نتیجه هنوز `Predicate<T>` است. قاعدهٔ «پرداخت شده» که روی `Order` است می‌تواند با قاعده‌ای که `Object` را می‌آزماید ترکیب شود، اگر آن قاعده فقط تهی نبودن را ببیند.

## ۱۴.۲ امضای پذیرنده را از Stream کپی کنید و wildcard لخت را به متد جنریک ببرید

`batch` روی `List<T>` یک `Predicate<? super T>` و یک `Consumer<? super T>` می‌گیرد و فقط آن‌هایی را که فیلتر رد می‌کنند به مصرف‌کننده می‌دهد. فراخوان با `List<String>` و `Predicate<Object>` یا `Consumer<CharSequence>` در محدودهٔ درست نظام نوع می‌گنجد. فهرست کد کالا می‌تواند فیلتری داشته باشد که هر شیء را می‌سنجد و مصرف‌کننده‌ای که `CharSequence` را لاگ می‌کند.

`void sink(List<?> list)` نمی‌تواند `list.add(list.get(0))` کند. گرفتن ناشناخته است و کامپایل نمی‌شود. برای تابع‌ها مشابه است. وقتی `Function<?, ?>` دارید، `apply` ورودی را به‌سختی می‌پذیرد. رفع رایج متد کمکی جنریک است. `<T> void move(List<T> list, Consumer<? super T> c)` روی هر عنصر `accept` می‌کند. `UnaryOperator<T>` یعنی `Function<T,T>`. انعطاف `? super` و `? extends` کمتر در خود نوع است. وقتی فقط تبدیل هم‌نوع می‌خواهید خوب است. برای API عمومی پذیرنده، گاهی `Function<? super T, ? extends T>` از `UnaryOperator<T>` انعطاف بیشتری می‌دهد. نرمال کردن کد کالا اگر باید هم پدر را بپذیرد و هم زیرنوع برگرداند، عملگر یکانی تنگ است.

## ۱۴.۳ جمع‌بندی

در امضای پذیرنده ورودی تابعی با `? super` است و خروجی با `? extends`. کپی کردن امضای `Stream` و `Optional` الگوی امن است. برای خطای گرفتن، متد جنریک کمکی بنویسید.

فصل بعد می‌گوید چرا `Files.readString` مستقیم به `Function` وصل نمی‌شود و سه راه بیرون آوردن استثنای بررسی‌شونده چیست.

---

**قبلی:** [۱۳. دام‌ها](13-pitfalls-readability-and-debugging.md) · **بعدی:** [۱۵. Checked Exception](15-checked-exceptions-in-lambdas.md)
