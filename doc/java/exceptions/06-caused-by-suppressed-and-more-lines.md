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

# ۶. زنجیرهٔ Cause، Suppressed و «... N more»

**هدف یادگیری:** وقتی چند بلوک استثنا پشت سر هم می‌بینید، علت ریشه را از پوشش تشخیص دهید و معنی `Suppressed` و `... N more` را بدانید.

**پیش‌نیاز:** [فصل ۵](05-stack-trace-anatomy-top-to-bottom.md)

**خروجی پایان فصل:** در Trace ثبت سفارش با سه سطح `Caused by` می‌گویید کدام را اول بفهمید و کدام فقط ترجمهٔ لایه است.

---

## ۶.۱ بیرونی نام دامنه است و آخرین Cause اغلب دقیق‌ترین پیام است

الگوی رایج این است. بالا `org.springframework.dao.DataIntegrityViolationException: could not execute statement` از گویش JPA هایبرنت. بعد `Caused by: org.hibernate.exception.ConstraintViolationException`. آخر `Caused by: java.sql.SQLIntegrityConstraintViolationException: Duplicate entry '42' for key 'uk_order_code'` از درایور. لایهٔ بیرونی ترجمهٔ چارچوب برای اپلیکیشن است. چه نوع خطای دامنه‌ای. لایهٔ میانی پل ORM است. آخرین `Caused by` علت ریشه است و اغلب دقیق‌ترین پیام را دارد. این‌جا ورود تکراری برای کلید کد سفارش. قانون عملی تقریباً همیشه این است. اول آخرین `Caused by` را بخوانید و بعد برای زمینه به بالا برگردید. مشتری ۴۲ دو بار با همان کد سفارش آمده. پیام اسپرینگ فقط می‌گوید دستور اجرا نشد. حقیقت در خط MySQL است.

استثنا وقتی است که آخرین Cause یک NPE عمومی داخل کتابخانه باشد و پیام لایهٔ بالا اطلاعات دامنه داشته باشد. هر دو را بخوانید، ولی محل اشکال را با فریم اپلیکیشن پیدا کنید. Cause این‌طور ساخته می‌شود. `catch (SQLException e)` و `throw new OrderPersistenceException("cannot save order " + order.getId(), e)`. آرگومان دوم همان Cause است. اگر فراموش شود و فقط پیام ساخته شود، در لاگ علت گم می‌شود و تکراری بودن یا مهلت دیده نمی‌شود. بدترین الگو همین است. پوشش بدون پیوند به شیء اصلی.

اسکن را این‌طور انجام دهید. کل بلوک را از اولین نام استثنا تا پیش از لاگ بعدی جدا کنید. همهٔ خط‌هایی که با `Caused by:` شروع می‌شوند را پیدا کنید. از آخرین Cause شروع کنید، نوع و پیام. فریم اپلیکیشن همان Cause، یا نزدیک‌ترین، را باز کنید. پیام لایه‌های بالاتر را فقط برای نام API و عملیات بخوانید. برای سفارش، عملیات «ذخیره» را از بالا می‌فهمید و قید `uk_order_code` را از پایین.

## ۶.۲ `... N more` حذف تکرار است و Suppressed خطای بغل است نه جایگزین

`... 48 more` یعنی ۴۸ فریم بعدی عیناً با انتهای Trace سطح بالاتر مشترک است و برای کوتاهی تکرار نشده. این خطا نیست. فشرده‌سازی است. نقص اطلاعات نیست. فریم‌های مشترک را از بلوک بالاتر بخوانید. اگر `OrderRepo.save` خط ۵۵ را دیدید و بعد `... 48 more`، بقیهٔ مسیر تا کنترلر در بلوک `DataIntegrityViolationException` بالاست. لازم نیست خیال کنید درایور پشته را بریده.

`Suppressed:` معمولاً از try-with-resources می‌آید یا از `addSuppressed` دستی. استثنای اصلی همان بالاست. Suppressed مشکل جانبی است، مثلاً بستن منبع. نادیده نگیرید، ولی اولی را اولویت بدهید مگر بستن وضعیت را فاسد کرده باشد. خواندن موجودی که `read failed` داده و بستن هم `close failed` داده، اول بفهمید خواندن چرا مرده. اگر بستن تراکنش را نیمه‌کاره رها کرده، آن وقت Suppressed خودش حادثه است.

گاهی خود نوع بیرونی گمراه‌کننده است. `ExceptionInInitializerError` و زیرش `Caused by: IllegalStateException: missing env DB_URL` در `com.example.Config.<clinit>` خط ۱۲. علت ریشه داخل Cause است. `<clinit>` یعنی هنگام بار ایستای کلاس، پیش از این‌که اصلاً `POST /orders` به `place` برسد. مشابهش `InvocationTargetException` در بازتاب است. همیشه Cause درونی را باز کنید. متد بازتابی خودش شکست نخورده. متدی که بازتاب صدا زده شکست خورده.

این نمونه را ببینید. `com.example.api.ApiException: payment failed` در `PaymentFacade.pay` خط ۲۰، و `Caused by: TimeoutException` در `BankClient.transfer` خط ۸۸. اول `BankClient.transfer` را باز کنید. مهلت واقعی آن‌جاست. بعد بپرسید چرا نما آن را به `ApiException` ترجمه کرده و آیا تلاش دوباره و مهلت درست تنظیم شده. فایل نما را برای حقیقت مهلت باز نکنید.

## ۶.۳ جمع‌بندی

زنجیرهٔ Cause داستان کامل است. بیرونی ترجمه است و درونی حقیقت. `... N more` تکرار حذف‌شده است. `Suppressed` خطای جانبی است. ثبت سفارش با کد تکراری را از آخرین خط SQL بفهمید نه از نام استثنای اسپرینگ.

فصل بعد همین خواندن را وقتی ترمینال پر از تکرار و لاگ INFO است به یک ترتیب ثابت تبدیل می‌کند.

---

**قبلی:** [۵. آناتومی Trace](05-stack-trace-anatomy-top-to-bottom.md) · **بعدی:** [۷. شکار در لاگ شلوغ](07-hunting-in-noisy-terminal-logs.md)
