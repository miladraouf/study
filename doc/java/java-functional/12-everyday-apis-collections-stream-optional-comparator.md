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

# ۱۲. اتصال به APIهای روزمره: Collection، Stream، Optional، Comparator

**هدف یادگیری:** ببینید نوع‌های `java.util.function` دقیقاً کجای JDK روزمره می‌نشینند و الگوی درست استفاده را تمرین کنید.

**پیش‌نیاز:** فصل‌های ۵ تا ۹.

**خروجی پایان فصل:** `removeIf` و `compute` و `Optional.map` و `Comparator.comparing` و یک خط لولهٔ ساده را با نوع درست می‌خوانید و برای فهرست سفارش باز می‌نویسید.

---

## ۱۲.۱ فهرست و نقشه همان چهار خانواده را می‌گیرند نه رابط تازه را

`Iterable.forEach` یک `Consumer` می‌گیرد. `Collection.removeIf` یک `Predicate`. `List.replaceAll` یک `UnaryOperator`. `Map.forEach` یک `BiConsumer`. `Map.compute` یک `BiFunction` از کلید و مقدار فعلی به مقدار تازه. `computeIfAbsent` یک `Function` از کلید به مقدار. `merge` یک `BiFunction` از دو مقدار به مقدار ادغام‌شده. در عمل `computeIfAbsent(userId, id -> new ArrayList<>()).add(order)` اگر فهرست آن کاربر نبود می‌سازد و سفارش را اضافه می‌کند. `merge(sku, qty, Integer::sum)` موجودی را جمع می‌کند. `removeIf(Order::isCancelled)` لغوشده‌ها را برمی‌دارد. `replaceAll(String::strip)` فاصلهٔ کنار رشته را در جا عوض می‌کند. سفارش مشتری ۴۲ اگر لغو شده از فهرست بازها می‌رود بدون این‌که خودتان حلقه و حذف هم‌زمان بنویسید. حذف داخل حلقهٔ معمولی همان `ConcurrentModificationException` فصل‌های قبلی را بیدار می‌کند.

`Optional.map` یک Function است. `flatMap` تابعی است که خود Optional برمی‌گرداند تا تودرتو صاف شود. `filter` یک Predicate است. `ifPresent` یک Consumer. `ifPresentOrElse` یک Consumer به‌علاوهٔ یک Runnable برای حالت خالی. `orElseGet` یک Supplier. `orElseThrow` هم Supplier استثناست. زنجیرهٔ پیدا کردن کاربر، `map` به نمایه، `map` به ایمیل، `filter` که `@` داشته باشد، و `orElseGet` که اگر هیچ نبود `nobody@example.com` بسازد، فقط در نبودن مقدار پیش‌فرض را می‌سازد. دام این است که `optional.map(f).orElse(null)` را با زنجیرهٔ null قدیمی قاطی کنید. اگر به null معنادار نیاز دارید صریح باشید. ایمیل خالی سفارش با null برگشتی از `map` یکی نیست.

## ۱۲.۲ جریان تبدیل می‌کند و مقایسه‌گر ترتیب بیرونی است

این فصل جریان را کامل یاد نمی‌دهد. فقط اتصال به رابط تابعی است. `users.stream().filter(User::isActive)` یک Predicate است. `map(User::email)` و `map(String::toLowerCase)` نگاشت‌اند، دومی می‌تواند عملگر یکانی هم خوانده شود. بعد `distinct` و `sorted(Comparator.naturalOrder())` و `toList`. `forEach(audit::seen)` مصرف‌کننده است و برای اثر جانبی. برای ساخت مجموعه از جمع‌کننده استفاده کنید نه از افزودن داخل `forEach`. `reduce` و `collect` و `anyMatch` هم روی Predicate و BinaryOperator و مانند آن سوارند. ایمیل کاربران فعال فروشگاه از همین لوله درمی‌آید. ذخیرهٔ ممیزی اگر داخل `map` باشد قرارداد ذهنی تبدیل را می‌شکند.

`Comparator<T>` یک متد تک‌انتزاعی `compare` دارد و متدهای پیش‌فرض غنی. `comparing(User::lastName)` یک Function از کاربر به کلید مرتب‌سازی می‌گیرد. `thenComparingInt(User::age)` سن را با تخصص int اضافه می‌کند. `reversed` جهت را برمی‌گرداند. `comparing(User::nickname, Comparator.nullsLast(String::compareToIgnoreCase))` تهی را آخر می‌گذارد. پل مستقیم به گیرنده است. `Comparable` یعنی من خودم ترتیب طبیعی‌ام را بلدم، `compareTo`. `Comparator` ترتیب بیرونی یا جایگزین است. برای لامبدا معمولاً مقایسه‌گر می‌سازید نه این‌که `Comparable` را با لامبدا پیاده کنید. سفارش‌ها را «جدیدتر اول» با مقایسه‌گر نام‌دار مرتب کنید، نه با عوض کردن `compareTo` موجودیت.

در سرویس، `orderRepo.findByAccount(id).stream().filter(OrderRules.OPEN).sorted(OrderRules.BY_CREATED_DESC).map(OrderMapper::toView).toList()` منطق دامنه را در ثابت‌های نام‌دار Predicate و Comparator نگه می‌دارد تا کنترلر لاغر بماند. فهرست باز مشتری ۴۲ از مخزن می‌آید، قاعدهٔ باز بودن فیلتر می‌کند، تاریخ نزولی مرتب می‌کند، و نما می‌سازد.

## ۱۲.۳ جمع‌بندی

تقریباً هر API مدرن JDK یک گوشه به `java.util.function` بند است. Optional برای نبود مقدار است. جریان برای مجموعه. مقایسه‌گر برای ترتیب. همه با همان واژگان. اثر جانبی را در `forEach` و `ifPresent` متمرکز کنید. تبدیل را در `map`.

فصل بعد دام‌هایی را جمع می‌کند که این لوله‌ها را ناخوانا یا کند یا غیرقابل‌اشکال‌زدایی می‌کنند. لامبدای تو در تو، اثر جانبی پنهان، و نقطه‌ای که دیباگر روی آن نمی‌ایستد.

---

**قبلی:** [۱۱. سفارشی](11-custom-functional-interfaces.md) · **بعدی:** [۱۳. دام‌ها و عیب‌یابی](13-pitfalls-readability-and-debugging.md)
