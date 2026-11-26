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

# ۸. فیلتر ذهنی: کد من در برابر Framework و Library

**هدف یادگیری:** فریم‌های پشته را در چند سطل ذهنی بریزید تا بیشتر خط‌ها را عمداً نادیده بگیرید و روی بخش مفید تمرکز کنید.

**پیش‌نیاز:** [فصل ۷](07-hunting-in-noisy-terminal-logs.md)

**خروجی پایان فصل:** روی Trace اسپرینگی ثبت سفارش، سه فریم اپلیکیشن را علامت می‌زنید و بقیه را نویز مسیر می‌گذارید.

---

## ۸.۱ چشم باید روی پکیج شما قفل شود نه روی هر `at`

چهار سطل کافی است. سطل اپلیکیشن پکیج شرکت شماست، گاهی `com.example`. اولویت باز کردن همان است. سطل کتابخانهٔ دامنه درایور پایگاه، کلاینت HTTP، و کلاینت پیام است. وقتی علت ریشه آن‌جاست بخوانید. سطل چارچوب `org.springframework` و `jakarta.servlet` است و معمولاً نویز مسیر است. سطل JDK و ظرف `java.base`، `org.apache.catalina`، و `jdk.internal.reflect` است و تقریباً همیشه نادیده گرفته می‌شود. هدف این است که چشم روی سطل اول بماند و سطل دوم را فقط وقتی پیام علت ریشه به آن اشاره دارد باز کنید.

تا وقتی فرضیه ندارید این الگوها را رد کنید. `org.springframework`. `org.apache.catalina` و `tomcat`. `org.hibernate` و `org.apache.ibatis`، جز برای فهم لایهٔ SQL. `net.sf.cglib` و `javassist` و `bytebuddy`. `jdk.internal.reflect` و `sun.reflect` و `java.lang.reflect`. نام‌های `$$EnhancerBySpringCGLIB$$` و `$$SpringCGLIB$$` و `$Proxy`. این‌ها می‌گویند از چه مسیری آمده. به‌ندرت می‌گویند چرا منطقاً غلط بوده. `DispatcherServlet` مقصر تهی بودن نام سفارش نیست.

از بالای Trace، یا بالای آخرین Cause، به پایین بیایید. اولین خط `at` با پکیج شما نامزد اصلی است. اگر آن خط فقط یک نگاشت یا ابزار یک‌خطی است، صداکنندهٔ بعدی اپلیکیشن را هم ببینید. اگر هیچ فریم اپلیکیشن نیست، خطا داخل کتابخانه یا فیلتر سراسری است. پیام و تنظیمات را جدی بگیرید نه صد خط Valve را.

## ۸.۲ سه فریم شما مسیر را می‌سازند و پراکسی هنوز کد شماست

یک بلوک این‌طور خوانده می‌شود. بیرون `NestedServletException: Request processing failed` از `FrameworkServlet.processRequest` است و سطل چارچوب است. نادیده. `Caused by: NullPointerException` در `com.acme.order.PricingService.discount` خط ۳۳ ستاره است. بازش کنید. `OrderService.place` خط ۵۱ مسیر است. `OrderController.create` خط ۲۸ ورود API است. `jdk.proxy2.$Proxy158.create` و `InvocableHandlerMethod.doInvoke` نادیده. جمله این است. NPE در `PricingService.discount:33` هنگام ایجاد سفارش از `OrderController`. تخفیف فنجان روی نام یا قیمت تهی افتاده. اسپرینگ فقط درخواست را به متد رسانده.

مقصر ظاهراً چارچوب است وقتی پیام از پیکربندی غلط می‌گوید، مثل `NoSuchBeanDefinition` یا نگاشت تکراری، یا اصلاً فریم اپلیکیشن در Trace نیست، یا خطا هنگام شروع است نه هنگام درخواست. آن وقت فریم‌های اسپرینگ معنی‌دار می‌شوند. باز هم پیام و Cause را اول بخوانید نه صد خط Valve. اگر دیدید `OrderService$$SpringCGLIB$$0.place`، همان `OrderService` شماست که پراکسی شده، برای تراکنش یا کش. فایل سورس همان کلاس را باز کنید. شمارهٔ خط معمولاً به متد واقعی نزدیک است.

اگر چند فریم `com.acme` هست، بالاترین فریم معنی‌دار در Cause درست را باز کنید. اگر فقط اسپرینگ و JDK است، پیکربندی یا اتصال بدنه یا فیلتر. اگر ریشه در درایور MySQL است، SQL و شما و قید، بعد مخزن شما. اگر فقط `$Proxy` است، یک فریم پایین یا بالا اینترفیس واقعی را نشان می‌دهد. در این Trace فقط `Order.cancel` خط ۸۰ را اول باز کنید. `IllegalStateException: cannot cancel`. بعد در صورت نیاز `OrderService.cancel` خط ۱۲۰ برای زمینهٔ فراخوانی. `OrderController.cancel` خط ۶۶ ورود است. `org.springframework.web` و `org.apache.catalina` را باز نکنید. لغو سفارش در حالت غلط داخل موجودیت تصمیم گرفته شده نه داخل تامکت.

## ۸.۳ جمع‌بندی

خواندن Trace یعنی فیلتر کردن. پکیج خودتان ستاره است. چارچوب معمولاً صحنه است نه قاتل. جزئیات نویز اسپرینگ در فصل ۱۱ است.

فصل بعد با دیدن نام کلاس در خط اول، پیش از باز کردن فایل، فرضیهٔ اول را می‌سازد. تهی، قید، مهلت، و کلاس گم‌شده هر کدام سوال جدا دارند.

---

**قبلی:** [۷. شکار در لاگ](07-hunting-in-noisy-terminal-logs.md) · **بعدی:** [۹. کاتالوگ Exceptionهای رایج](09-common-jdk-exceptions-catalog.md)
