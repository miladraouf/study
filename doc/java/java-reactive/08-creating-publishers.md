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

# ۸. ساخت Publisherها در Reactor

**هدف یادگیری:** کارخانه‌های رایج just و empty و error و fromIterable و range و defer و fromCallable را بشناسید، فرق create و generate و push را بدانید، بفهمید چرا defer به‌ازای هر اشتراک مهم است، و دام‌های create را اجتناب کنید.

**پیش‌نیاز:** [فصل ۷](07-reactor-setup-mono-and-flux.md).

**خروجی پایان فصل:** برای دادهٔ ثابت و تنبل و حالت‌دار مناسب‌ترین کارخانه را انتخاب می‌کنید.

---

## ۸.۱ ثابت را همین حالا بسازید و تنبل را موقع اشتراک

مقادیر ثابت just و fromArray و fromIterable. بازهٔ عددی range. بدون مقدار empty. شکست فوری error. اجرا هنگام اشتراک defer و fromCallable. ماشین حالت و آگاه از تقاضا generate. حلقهٔ رویداد محدود push. پل فراخوان برگشتی قدیمی create با احتیاط. `just("a","b")`، مونو خالی، مونو خطا. just تهی قبول نمی‌کند و در ساخت NPE می‌دهد. fromIterable روی فهرست، fromArray، range از یک با شمار ده یعنی یک تا ده. برای مجموعهٔ متناهی در حافظه مناسب و فشار معکوس را رآکتور مدیریت می‌کند. خطوط ثابت سفارش را این‌طور بسازید.

`just(counter.incrementAndGet())` یک‌بار ارزیابی می‌شود و برای همهٔ اشتراک‌ها همان مقدار را می‌دهد. defer هر اشتراک را تازه می‌سازد و شمارنده یکی یکی بالا می‌رود. fromCallable و fromSupplier یک مقدار را موقع اشتراک تولید می‌کنند. پایهٔ پیچیدن مخزن مسدود، بعداً با زمان‌بند. بار پیکربندی فروشگاه را defer کنید تا هر درخواست پیکربندی تازه ببیند نه عکس فوری ساخت کلاس.

## ۸.۲ generate تقاضا را احترام می‌کند و create قدرت خطرناک است

generate با حالت اولیه صفر و سینک همگام. اگر حالت بزرگ‌تر از سه تکمیل، وگرنه بعدی و حالت به‌علاوهٔ یک. ترجیح نسبت به create وقتی الگوی حالت‌دار و دوست فشار معکوس می‌خواهید. push برای صف یک‌مصرفه از یک نخ تولیدکننده مثل شنونده با سیاست سرریز مهم. برای مبتدی کمتر از generate یا create با میانگیر فشار معکوس. create با onRequest حلقه تا n، چک لغو، بعدی، و راهبرد میانگیر. دام‌ها: گسیل بدون توجه به درخواست نقض فشار معکوس، نگه داشتن ارجاع سینک بعد از لغو نشت، میانگیر بی‌حد زیر بار حافظه. اشتباه رایج create برای هر چیز است. اول fromCallable و generate و عملگر موجود را ببینید.

generate فشار داخلی همگام برای شمارنده و پارسر. push با راهبرد برای یک نخ تولیدکننده. create با onRequest دستی برای API فراخوان برگشتی قدیمی. مثال ترکیبی: defer بار پیکربندی، flatMapMany روی نقاط پایانی، صافی فعال، اشتراک لاگ آدرس یا پشتهٔ خطا. ساخت صحیح منبع پایهٔ عملگرهای بعدی است.

## ۸.۳ جمع‌بندی

ثابت را just کنید. تنبل را defer یا callable. حالت و تقاضا را generate. create را آخرین انتخاب و با احترام به درخواست. فصل بعد عملگرهای تبدیل map و flatMap روی همین ناشرها کار می‌کنند.

---

[← قبلی](07-reactor-setup-mono-and-flux.md) | [فهرست](00-README.md) | [بعدی →](09-transforming-operators.md)
