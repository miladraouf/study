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

# ۵. آناتومی Stack Trace: از بالا به پایین چه می‌خوانیم

**هدف یادگیری:** یک Stack Trace را مثل نقشه بخوانید. خط اول نوع و پیام، فریم‌های بالا نقطهٔ پرتاب، فریم‌های پایین نزدیک ورود درخواست.

**پیش‌نیاز:** [فصل ۴](04-first-contact-printing-and-logging.md)

**خروجی پایان فصل:** روی Trace نرمال‌سازی نام سفارش، در کمتر از نیم‌دقیقه نوع، پیام، و فایل و خط مشکوک اپلیکیشن را مشخص می‌کنید.

---

## ۵.۱ بالا محل حادثه است و پایین فقط می‌گوید درخواست از کدام در وارد شده

یک بلوک کامل این شکل را دارد. نوع `java.lang.NullPointerException` و پیام `Cannot invoke "String.trim()" because "name" is null`. اولین `at` یعنی `com.example.order.OrderService.normalize(OrderService.java:47)`. بعدی `place` در خط ۲۲ همان کلاس است. بعد `com.example.web.OrderController.create` در خط ۳۵. بعد فریم بازتاب `NativeMethodAccessorImpl.invoke0` با برچسب Native Method، بعد `FrameworkServlet.service` حول خط ۸۸۵، و `StandardWrapperValve.invoke` حول خط ۱۶۷. خط نوع، نوع استثناست. پیام، از JDK ۱۴ به بعد برای NPE خیلی گویاتر است و می‌گوید کدام متغیر تهی بوده. اولین `at` نقطهٔ پرتاب است، جایی که JVM شیء را ساخته یا پرتاب کرده. خط‌های بعدی صداکننده‌اند. هر چه پایین‌تر، به ورودی برنامه نزدیک‌تر. پکیج‌های `org.springframework` و `org.apache` چارچوب و ظرف‌اند و معمولاً مقصر منطقی نیستند.

بسیاری Trace را از پایین شروع می‌کنند چون شبیه پشتهٔ ذهنی صدا زدن است. در جاوا اول خط نوع و پیام را بخوانید. بعد اولین فریم‌های اپلیکیشن را از بالا پیدا کنید. فصل ۸ همین فیلتر را عمیق می‌کند. در صورت نیاز پایین بروید تا بفهمید درخواست از کدام مسیر آمده. قانون این است. اولین فریم متعلق به کد شما، نزدیک بالای Trace، معمولاً جایی است که باید فایل را باز کنید، مگر Cause بگوید علت درونی‌تر است. برای این نمونه `normalize` خط ۴۷ را باز کنید نه `StandardWrapperValve` را. سوال بعدی این است که `name` از کجا null آمده. احتمالاً بدنهٔ درخواست یا نگاشت فیلد. `place` خط ۲۲ و `create` خط ۳۵ مسیر را مشخص می‌کنند. اسپرینگ و کاتالینا را برای علت این NPE باز نکنید.

هر خط `at` بسته، کلاس، متد، فایل و شمارهٔ خط است. `OrderService.normalize(OrderService.java:47)` یعنی فایل و خط معلوم است و در IDE می‌شود همان خط را باز کرد. `(Native Method)` متد بومی داخل JVM یا سیستم‌عامل است. `(Unknown Source)` یعنی اطلاعات اشکال‌زدایی در فایل کلاس نیست. `Lambda$` یا `$$FastClass` لامبدا یا پراکسی است و گاهی خوانایی کمتر دارد. اگر شمارهٔ خط دیدید همان خط را باز کنید. اگر Unknown Source دیدید اول مطمئن شوید بیلد با اطلاعات خط ساخته شده، بعد حدس نزنید کدام دستور null بوده.

## ۵.۲ اگر اولین فریم مال JDK باشد یک پله پایین‌تر کد شماست

بدون Cause این ترتیب را بروید. نوع را بلند بخوانید. NPE است یا آرگومان نامعتبر یا SQL. پیام را بخوانید. واژه‌های null، timeout، duplicate، permission. از بالا فریم‌ها را بروید تا به پکیج خودتان برسید. همان فایل و خط را باز کنید. اگر منطق آن‌جا واضح نبود یک یا دو فریم اپلیکیشن بالاتر یا پایین‌تر را ببینید. فریم چارچوب را فعلاً نادیده بگیرید. دام این است که اولین `at` اگر مال JDK باشد، مثلاً NPE داخل `HashMap.get`، همان خط را مقصر بدانید. یک فریم پایین‌تر اپلیکیشن را ببینید که چه کلیدی فرستاده. دام دوم این است که پایین Trace را مهم‌تر بدانید. پایین فقط زمینهٔ ورود است. دام سوم نادیده گرفتن پیام است. در JDK جدید پیام NPE نصف مسیر را می‌گوید. `name` تهی است. لازم نیست همهٔ متد را برای هر متغیر بگردید.

این Trace را برچسب بزنید.

```text
java.lang.IllegalArgumentException: amount must be positive
	at com.shop.payment.Money.requirePositive(Money.java:18)
	at com.shop.payment.PaymentService.charge(PaymentService.java:40)
	at com.shop.api.PaymentController.post(PaymentController.java:29)
	at org.springframework.web.method.support.InvocableHandlerMethod.doInvoke(...)
```

نوع `IllegalArgumentException` است. پیام می‌گوید مبلغ باید مثبت باشد. فایل اول `Money.java` خط ۱۸ است، یا صداکننده در `PaymentService` خط ۴۰ که مقدار منفی یا صفر فرستاده. مسیر ورود `PaymentController.post` است. اسپرینگ را باز نکنید. اگر همین سفارش مبلغ فنجان را منفی بفرستد، نقطهٔ پرتاب اعتبارسنجی پول است نه دیسپچر.

## ۵.۳ جمع‌بندی

Stack Trace نقشه است نه دیوار متن. نوع، بعد پیام، بعد اولین فریم کد شما از بالا. پایین می‌گوید `POST` از کجا آمده. چارچوب معمولاً مقصر NPE نام سفارش نیست.

فصل بعد وقتی چند بلوک پشت سر هم است، ترجمهٔ لایه را از علت ریشه جدا می‌کند. آخرین `Caused by` اغلب همان حقیقت است.

---

**قبلی:** [۴. اولین تماس](04-first-contact-printing-and-logging.md) · **بعدی:** [۶. Cause و Suppressed](06-caused-by-suppressed-and-more-lines.md)
