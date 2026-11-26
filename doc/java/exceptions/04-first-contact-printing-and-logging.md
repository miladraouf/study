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

# ۴. اولین تماس عملی: چاپ، لاگ و تفاوت printStackTrace با Logger

**هدف یادگیری:** بفهمید استثنا چطور به ترمینال می‌رسد و چرا شکل لاگ در IDE، اسپرینگ بوت و `System.err` فرق می‌کند.

**پیش‌نیاز:** [فصل ۳](03-language-tools-try-catch-finally-twr.md)

**خروجی پایان فصل:** استثنای موجودی فنجان را هم با `printStackTrace` و هم با Logger ثبت می‌کنید و می‌دانید در تولید کدام نقشهٔ مسیر را نگه می‌دارد.

---

## ۴.۱ اگر کسی نگیرد JVM روی خطا می‌نویسد و اگر بگیرید باید خود شیء را به لاگر بدهید

اگر استثنا از تمام `catch`ها رد شود، برای نخ اصلی JVM معمولاً Trace را روی `System.err` چاپ می‌کند و برنامه تمام می‌شود. برای نخ پس‌زمینه به `UncaughtExceptionHandler` می‌رود و پیش‌فرض همان چاپ روی err است. شکل تقریبی این است. `Exception in thread "main"` و بعد `NullPointerException: Cannot invoke "String.length()" because "s" is null` و یک `at com.example.Demo.main(Demo.java:12)`. عبارت `Exception in thread` یعنی گرفته‌نشده بوده. قوانین خواندن Trace هنوز همان است. در سرور سفارش، اگر هیچ مرزی نگیرد، ظرف وب معمولاً پیش از مرگ فرآیند همان نخ درخواست را می‌گیرد. پس ندیدن این جمله به معنی نبودن استثنا نیست. ممکن است اسپرینگ آن را به پاسخ خطا ترجمه کرده باشد.

`e.printStackTrace()` معمولاً به `System.err` می‌رود. در تمرین کنسولی سریع است. در سرویس واقعی با خروجی استاندارد قاطی می‌شود، Timestamp و شناسهٔ همبستگی ندارد، سطح ERROR یا WARN ندارد، و جمع‌آوری لاگ سخت می‌شود. تمام‌شدن فنجان اگر فقط این‌طور چاپ شود، بین خط‌های عادی دسترسی گم می‌شود و نمی‌دانید مال مشتری ۴۲ بوده یا درخواست بعدی.

با SLF4J این شکل درست است. `log.error("Failed to place order orderId={}", orderId, e)`. نکتهٔ حیاتی این است که خود استثنا آخرین آرگومان باشد تا Stack Trace به لاگ وصل شود. اگر فقط `e.getMessage()` بنویسید نقشهٔ مسیر را دور ریخته‌اید. `log.error("failed: " + e)` فقط `toString` است و فریم ندارد. `log.error("failed: {}", e.getMessage())` بدتر است. نه نوع کامل می‌ماند نه Trace. `getMessage` فقط پیام است و ممکن است null باشد. `toString` یعنی نام کلاس و پیام. `log.error("...", e)` پیام به‌علاوهٔ کل پشته به‌علاوهٔ Causeهاست. برای شکار در ترمینال به بلوک کامل Trace نیاز دارید. یک خط «cannot save order» نمی‌گوید قید یکتا بوده یا مهلت پایگاه.

## ۴.۲ یک عالمه خط همیشه چند علت نیست

یک درخواست یک استثنا و Trace پنجاه‌خطی طبیعی است. چارچوب همان خطا را چند بار لاگ می‌کند، فیلتر به‌علاوهٔ Advice به‌علاوهٔ ErrorController. تلاش دوباره پنج Trace یکسان می‌سازد. چند نخ هم‌زمان شکست می‌خورند. زنجیرهٔ Cause چند بخش `Caused by` دارد که شبیه تکرار به نظر می‌رسد. فصل ۷ ترتیب اسکن را برای این نویز مشخص می‌کند. تا آن‌جا نرسیده‌اید، همین را نگه دارید که طول صفحه با تعداد اشکال یکی نیست.

این برنامه را اجرا کنید و سه بخش خروجی را کنار هم بگذارید.

```java
public class Boom {
    public static void main(String[] args) {
        try {
            String s = null;
            System.out.println(s.length());
        } catch (Exception e) {
            System.out.println("--- getMessage ---");
            System.out.println(e.getMessage());
            System.out.println("--- toString ---");
            System.out.println(e.toString());
            System.out.println("--- printStackTrace ---");
            e.printStackTrace();
        }
    }
}
```

بدون Trace می‌بینید چقدر کم دارید. پیام می‌گوید چه شده، `toString` نوع را هم می‌گوید، و فقط چاپ پشته می‌گوید در کدام فایل و کدام خط `length` روی null صدا شده. برای فنجان، معادلش این است که پیام «موجودی صفر» بدون فریم `reserve` نگوید کدام متد تعداد را نسنجیده.

## ۴.۳ جمع‌بندی

ترمینال فقط کانال نمایش است. کیفیت اطلاعات به این بستگی دارد که استثنا با Trace کامل لاگ شده باشد. از این‌جا به بعد فرض می‌کنیم یک بلوک Trace کامل جلوی شماست.

فصل بعد همان بلوک را از بالا به پایین می‌خواند. خط اول نوع و پیام است، فریم بالا نقطهٔ پرتاب است، و فریم پایین نزدیک ورود `POST /orders` است.

---

**قبلی:** [۳. ابزار زبان](03-language-tools-try-catch-finally-twr.md) · **بعدی:** [۵. آناتومی Stack Trace](05-stack-trace-anatomy-top-to-bottom.md)
