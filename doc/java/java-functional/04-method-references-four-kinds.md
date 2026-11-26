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

# ۴. Method Reference: چهار شکل و معیار انتخاب

**هدف یادگیری:** چهار شکل ارجاع به متد را بشناسید، معادل لامبدای هر کدام را بنویسید، و تصمیم بگیرید کجا ارجاع از لامبدا خواناتر است.

**پیش‌نیاز:** [فصل ۳](03-lambda-syntax-target-typing-and-capture.md).

**خروجی پایان فصل:** هر `::` را به لامبدا برمی‌گردانید و برعکس، و برای یک خط جریان سفارش می‌گویید کدام شکل درست است.

---

## ۴.۱ اگر بدنه فقط یک فراخوانی است پارامترها را تکرار نکنید

`list.forEach(s -> System.out.println(s))` همان `list.forEach(System.out::println)` است. نحو کلی `Qualifier::methodName` است. این قابلیت تازهٔ زمان اجرا نیست. کوتاه‌نوشت لامبدایی است که فقط یک متد را صدا می‌زند. امضا باید با متد تک‌انتزاعی جور باشد. تعداد پارامتر، نوع، مقدار برگشتی، و استثنا.

شکل اول متد ایستا است. `ClassName::staticMethod`. `Function<String, Integer>` هم `s -> Integer.parseInt(s)` است هم `Integer::parseInt`. پارامترهای رابط همان آرگومان‌های متد ایستا می‌شوند. کد سفارش متنی اگر به عدد تبدیل شود همین شکل است.

شکل دوم متد نمونه روی یک شیء مشخص است. `instance::instanceMethod`. `String prefix = "ID-"` و بعد `s -> prefix.concat(s)` معادل `prefix::concat` است. شیء گرفته می‌شود و متد روی همان نمونه اجرا می‌شود. اولین پارامتر رابط اولین آرگومان متد است، بعد از گیرندهٔ ثابت. پیشوند شناسهٔ سفارش روی همان رشتهٔ `ID-` می‌چسبد نه روی هر رشتهٔ تازه‌ای که از پارامتر بیاید.

شکل سوم متد نمونه روی نوع است و گیرنده خودش پارامتر است. `ClassName::instanceMethod`. `s -> s.length()` معادل `String::length` است. `(a, b) -> a.startsWith(b)` معادل `String::startsWith` روی `BiPredicate<String, String>` است. این‌جا اولین پارامتر رابط همان گیرنده است، یعنی `this` متد، و بقیه آرگومان‌ها. شکل چهارم سازنده است. `ClassName::new`. `() -> new ArrayList<>()` معادل `ArrayList::new` روی `Supplier<List<String>>` است. `n -> new int[n]` معادل `int[]::new` است. `Person::new` سازندهٔ `Person(String)` را به `Function<String, Person>` وصل می‌کند. برای جنریک، `ArrayList::new` از نوع هدف استنباط می‌شود و اغلب لازم نیست `ArrayList<String>::new` بنویسید چون بافت نوع را می‌آورد.

تبدیل سریع این است. `StaticClass::m` یعنی آرگومان‌ها را به متد ایستا بده. `obj::m` یعنی همان شیء متد را با آرگومان‌ها صدا بزند. `Type::m` یعنی پارامتر اول گیرنده باشد و بقیه آرگومان. `Type::new` یعنی `new Type` با همان آرگومان‌ها. `Type[]::new` یعنی آرایه به طول پارامتر.

## ۴.۲ ارجاع وقتی نام متد قصد را می‌گوید بهتر است و وقتی منطق اطراف دارید لامبدا

ارجاع را ترجیح دهید وقتی بدنه فقط یک فراخوانی است، نام متد قصد را کامل می‌رساند مثل `String::isBlank` یا `User::getId`، و می‌خواهید نویز پارامتر را حذف کنید. لامبدا را ترجیح دهید وقتی قبل یا بعد از فراخوانی منطق اضافه دارید، وقتی تبدیل یا بررسی null یا ترتیب آرگومان غیرمستقیم لازم است، و وقتی ارجاع مبهم می‌شود چون چند سربار هست و استنباط می‌شکند. `map.computeIfAbsent(key, k -> new ArrayList<>())` اغلب واضح‌تر است و گاهی `ArrayList::new` هم درست است. برای فهرست خطوط سفارش، `OrderLine::sku` خواناست اگر فقط شناسهٔ کالا را می‌خواهید. اگر باید تهی را به رشتهٔ خالی تبدیل کنید، لامبدا بماند.

دام عوض کردن شکل دوم و سوم است. `Predicate<String> p = String::isEmpty` درست است چون متد نمونه روی نوع است، یعنی `x -> x.isEmpty()`. `String s = "x"` و `Predicate<String> wrong = s::isEmpty` آن شکل نیست. `s::isEmpty` معادل `() -> s.isEmpty()` است. برای این شکل `Supplier<Boolean> b = s::isEmpty` درست است. `System.out::println` خواناست و اثر جانبی دارد. در خط لولهٔ موازی جریان باید به ایمنی نخ فکر کنید. اگر سازنده `IOException` پرتاب کند، فقط متدهای تک‌انتزاعی که همان استثنا را اجازه می‌دهند نوع هدف می‌شوند وگرنه خطای کامپایل است. `this::cleanup` و در سناریوی متد پیش‌فرض یا ارث پیچیده `Outer.super::cleanup` کمتر روزمره‌اند و بیشتر در پیاده‌سازی رابط با واگذاری دیده می‌شوند.

معادل‌ها این‌هاست. `files.forEach(File::delete)` یعنی `f -> f.delete()`. `(String a, String b) -> a.compareToIgnoreCase(b)` یعنی `String::compareToIgnoreCase`. `() -> new HashMap<String, Long>()` یعنی `HashMap::new`. `user -> user.getEmail()` یعنی `User::getEmail`.

## ۴.۳ جمع‌بندی

چهار شکل ایستا، نمونه روی شیء، نمونه روی نوع، و سازنده است. ارجاع کوتاه‌نوشت لامبدای تک‌فراخوانی است نه قابلیت جدا در زمان اجرا. وقتی قصد در نام متد است ارجاع. وقتی منطق اطراف دارید لامبدا.

فصل بعد واژگان مشترک این رفتارها را روی نقشهٔ `java.util.function` می‌چیند تا برای شرط و تبدیل و اثر جانبی نوع آماده داشته باشید نه رابط تازه.

---

**قبلی:** [۳. Lambda](03-lambda-syntax-target-typing-and-capture.md) · **بعدی:** [۵. نقشهٔ پکیج](05-java-util-function-package-map.md)
