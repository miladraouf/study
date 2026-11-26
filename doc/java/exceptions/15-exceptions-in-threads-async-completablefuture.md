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

# ۱۵. Exception در Thread، Async و CompletableFuture

**هدف یادگیری:** خطاهایی را که در نخ دیگر می‌میرند و در ترمینال گم یا جدا ظاهر می‌شوند پیدا و تفسیر کنید.

**پیش‌نیاز:** [فصل ۱](01-exception-mental-model.md) و [فصل ۷](07-hunting-in-noisy-terminal-logs.md)

**خروجی پایان فصل:** برای شارژ ناهمگام سفارش می‌دانید استثنا کجا می‌رود و در لاگ چه شکلی دارد.

---

## ۱۵.۱ استثنا بین نخ‌ها خودش سفر نمی‌کند

اگر در نخ ب پرتاب شود و کسی آن را به نخ الف برنگرداند، نخ الف خبردار نمی‌شود. فقط Handler گرفته‌نشده، یا لاگ داخل همان نخ، یا نتیجهٔ `Future` و بازخوانی ممکن است چیزی در ترمینال نشان دهد. شکل گرفته‌نشده این است. `Exception in thread "pool-1-thread-3" java.lang.RuntimeException: boom` و فریم `com.acme.jobs.SyncJob.run` خط ۲۰. عبارت `Exception in thread` نشانهٔ Uncaught است. نام نخ را برای ارتباط با Executor نگه دارید. برای سرویس‌ها همیشه Handler بگذارید که `log.error("uncaught", e)` بزند. کار پس‌زمینهٔ موجودی اگر این Handler را نداشته باشد، فقط یک خط stderr است و درخواست ۴۲ تمام شده.

`future.get` را در try بگذارید و `ExecutionException` را بگیرید. خطای واقعی `e.getCause` است. اگر در لاگ فقط `ExecutionException` دیدید Cause را بخوانید. همان کار فصل ۶. در `CompletableFuture` خطاها اغلب در `CompletionException` پیچیده می‌شوند. `supplyAsync` که `callRemote` را صدا می‌زند، در `whenComplete` اگر `ex` تهی نبود `log.error("async failed", ex)` بزنید. لاگر Cause را هم چاپ می‌کند. اگر هیچ `whenComplete` یا `exceptionally` یا `join` با رسیدگی نباشد، خطا ممکن است دیر یا در نخ دیگر دیده شود و همبستگی سخت شود. `join` در صورت خطا `CompletionException` می‌اندازد. باز هم `getCause`.

## ۱۵.۲ شناسهٔ ردیابی با کار به استخر نمی‌رود مگر کپی شود

MDC معمولاً به نخ چسبیده است. اگر کار را به استخر بدهید بدون کپی زمینه، لاگ ناهمگام بدون `traceId` می‌آید و شکار فصل ۷ می‌شکند. راه‌حل تزئین Task است که MDC را کپی کند، یا چارچوب مشاهده‌پذیری با انتشار زمینه. استثنای متد `@Async` به صداکننده نمی‌رسد مگر از طریق `Future`. بدون رسیدگی فقط در لاگ Handler دیده می‌شود، گاهی بعد از این‌که درخواست HTTP با ۲۰۰ برگشته. در ترمینال دنبال نام نخ ناهمگام و همان `traceId` بگردید، اگر منتشر شده باشد. مشتری ممکن است پاسخ موفق دیده باشد و شارژ بعداً در `pool-1-thread-3` مرده باشد.

برای خطایی که فقط در لاگ پس‌زمینه است این‌ها را بپرسید. نام نخ در خط استثنا چیست. آیا `ExecutionException` یا `CompletionException` است و Cause دارد. آیا درخواست HTTP موفق بوده و کار بعداً شکست خورده. آیا `traceId` در آن خط هست. آیا Handler گرفته‌نشده لاگ می‌کند.

## ۱۵.۳ جمع‌بندی

در ناهمگام اول بپرسید استثنا در کدام نخ مرده و چطور به لاگ رسیده. بعد همان قانون Cause و فریم اپلیکیشن را اعمال کنید.

فصل بعد هزینهٔ ساخت همین پشته را می‌گوید، و این‌که حذف Cause برای سریع‌تر شدن مسیر داغ، اشکال‌زدایی را کور می‌کند.

---

**قبلی:** [۱۴. استراتژی لایه‌ها](14-exception-strategy-across-application-layers.md) · **بعدی:** [۱۶. هزینه و Performance](16-exception-cost-fillinstacktrace-performance.md)
