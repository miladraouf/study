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

# ۲۰. WebClient — HTTP خروجی (outbound)

**هدف یادگیری:** WebClient را جای RestTemplate مسدود در پشتهٔ واکنش‌گرا به‌کار ببرید، retrieve و exchangeToMono را تفکیک کنید، وضعیت و کدک و مهلت و استخر اتصال را پیکربندی کنید، و فراخوان موازی را با zip و flatMap ترکیب کنید.

**پیش‌نیاز:** [فصل ۱۹](19-spring-webflux-nonblocking-request.md)؛ [فصل ۹](09-transforming-operators.md).

**خروجی پایان فصل:** کلاینت HTTP واکنش‌گرا با خطای قابل‌کنترل، مهلت، و چند درخواست موازی برای تجمیع می‌نویسید.

---

## ۲۰.۱ retrieve مسیر ساده است و exchange کنترل کامل پاسخ می‌دهد

RestTemplate همگام است و تا پاسخ مسدود می‌کند و روی حلقهٔ رویداد ضدالگوست. WebClient مونو و فلاکس و نتتی ناهم‌زمان است و پیش‌فرض توصیه‌شده در وب‌فلاکس. بنا با آدرس پایه و سرآیند پذیرش JSON. get کاربران با شناسه، retrieve، bodyToMono. برای چهارxx و پنجxx پیش‌فرض استثنای پاسخ. با onStatus بدنه را به خطای دامنه تبدیل کنید. وقتی باید سرآیند بخوانید یا بدنه را شرطی مصرف کنید exchangeToMono. وضعیت ok متا گزارش، پذیرفته‌شده کار ناهم‌زمان، وگرنه createException. exchange قدیمی اگر بدنه مصرف نشود نشت منبع داشت. exchangeToMono و exchangeToFlux امن‌ترند. موجودی پایین‌دست فروشگاه را این‌طور بدون مسدود روی نخ رویداد بگیرید.

post با نوع محتوا و bodyValue. برای فلاکس BodyInserters از ناشر. استراتژی مبادله حداکثر اندازهٔ حافظهٔ کدک را محدود می‌کند. HttpClient با مهلت پاسخ پنج ثانیه و مهلت اتصال سه ثانیه، بعد رابط نتتی رآکتور. در خط لوله timeout دو ثانیه روی بدنه. استخر پیش‌فرض نتتی اتصال را بازاستفاده می‌کند. برای پخش به بیرون maxConnections را تنظیم کنید. zip دو فراخوان موازی کاربر و کیف پول را تجمیع می‌کند. flatMap زنجیرهٔ وابسته. درگاه سفارش مشتری ۴۲ موجودی و قیمت را هم‌زمان می‌گیرد نه پشت‌سرهم مسدود.

## ۲۰.۲ جمع‌بندی

خروجی HTTP را واکنش‌گرا نگه دارید. وضعیت را صریح رسیدگی کنید. مهلت و استخر را پیکربندی کنید. موازی را با zip نه با block تو در تو. فصل بعد دادهٔ واکنش‌گرا و پیام را وصل می‌کند.

---

[← قبلی](19-spring-webflux-nonblocking-request.md) | [فهرست](00-README.md) | [بعدی →](21-reactive-data-r2dbc-and-messaging.md)
