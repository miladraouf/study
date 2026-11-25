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

# ۱۴. CORS (اشتراک منبع بین مبدأها) در مرز مرورگر و API

**هدف یادگیری:** تشخیص دهید CORS سیاست مرورگر است، Preflight (پیش‌پرواز) کجای SecurityFilterChain قطع می‌شود، و پیکربندی را طوری بنویسید که مبدأ مجاز، روش، هدر و Cookie با هم جور باشند.

**پیش‌نیاز:** جای `CorsFilter` در [فصل ۳](03-securityfilterchain-from-request-view.md) و تفاوت آن با CSRF در [فصل ۱۳](13-csrf-when-and-token-lifecycle.md). مبدأ و پورت در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای فرانت فروشگاه یک `CorsConfigurationSource` می‌نویسید، آن را به `http.cors` وصل می‌کنید، و توضیح می‌دهید چرا ستاره با Credential جمع نمی‌شود و چرا `curl` این دیوار را نمی‌بیند.

---

## ۱۴.۱ مرورگر پاسخ را دور می‌ریزد حتی اگر سرور ۲۰۰ داده باشد

Same-Origin یعنی scheme و میزبان و پورت یکی باشند. `https://app.example.com` و `https://api.example.com` دو مبدأ هستند. اسکریپت اول اگر `POST /api/orders` بزند، مرورگر پاسخ را به اسکریپت نمی‌دهد مگر سرور هدر CORS بگذارد. این اجازه احراز هویت نیست. curl و سرویس دیگر هدر را نادیده می‌گیرند و اگر API باز باشد همان داده را می‌گیرند. CORS را به‌جای `authenticated()` نگذارید. سرور بدون فیلتر هم ممکن است ۲۰۰ بدهد. در ابزار شبکه ۲۰۰ است و در صفحه خطا. بدنه به اسکریپت نرسیده است.

اگر درخواست ساده نباشد، اول OPTIONS می‌آید. بدنهٔ کسب‌وکار ندارد و معمولاً Cookie یا Authorization را به شکل درخواست اصلی نمی‌فرستد. `CorsFilter` هدر Allow-Origin و Allow-Methods و Allow-Headers را می‌گذارد. اگر مبدأ مجاز نباشد مرورگر پاسخ واقعی را دور می‌ریزد. درخواست واقعی بعد از اجازه وارد بقیهٔ زنجیره می‌شود، هویت و مجوز. اگر این OPTIONS به `authenticated()` یا کمبود توکن CSRF بخورد، مرورگر اجازه را نمی‌گیرد و POST اصلی هرگز فرستاده نمی‌شود. چای کم نمی‌شود، ولی فرانت خطا می‌بیند و لاگ شما شاید فقط ۴۰۱ روی OPTIONS باشد.

`http.cors(Customizer.withDefaults())` دنبال Bean از نوع `CorsConfigurationSource` می‌گردد. `addCorsMappings` در MVC فقط وقتی به درخواست می‌رسد که DispatcherServlet اجرا شود. درخواست محافظت‌شده ممکن است در امنیت رد شود و به MVC نرسد. برای API پشت زنجیره، منبع را Bean امنیتی بگذارید. اگر مسیر عمومی هم MVC می‌خواهد، دو سیاست را متضاد نگذارید.

## ۱۴.۲ مبدأ مشخص، و ستاره با Credential جمع نمی‌شود

`allowCredentials(true)` یعنی مرورگر اجازه دارد Cookie یا Authorization را بگذارد و پاسخ را به اسکریپت بدهد. در این حالت مبدأ باید مشخص باشد. `allowedOrigins("*")` همراه Credential از طرف مرورگر رد می‌شود و این خطا اغلب در لاگ سرور نیست. `allowedOriginPatterns` برای زیردامنهٔ کنترل‌شده است، نه برای باز کردن دنیا. `Access-Control-Allow-Origin` با Credential باید همان مبدأ درخواست باشد. روش‌ها و هدرهای مجاز را صریح بنویسید. `Vary: Origin` تا کش پروکسی پاسخ یک مبدأ را به مبدأ دیگر ندهد. `maxAge` فقط نتیجهٔ پیش‌پرواز را در مرورگر کش می‌کند. تغییر سیاست تا انقضای همان کش دیده نمی‌شود.

`Content-Type: application/json` درخواست را از حالت ساده خارج می‌کند و پیش‌پرواز می‌سازد. `Authorization` و `X-CSRF-TOKEN` باید در AllowedHeaders باشند وگرنه مرورگر پیش از رسیدن بدنه تسلیم می‌شود. هدر سفارشی را هم نام ببرید اگر فرانت می‌فرستد. `allowedHeaders("*")` در توسعه راحت است و در محصول هر هدر تازه‌ای را بی‌صدا مجاز می‌کند. اگر Cookie نشست بین دو مبدأ رد و بدل می‌شود، CSRF فصل ۱۳ باید زنده باشد. اگر فقط Bearer دارید، Credential مرورگر ممکن است هنوز true باشد چون Authorization برای مرورگر credentialed است. CSRF در آن حالت الزام جدا ندارد، به شرطی که Cookie هویت نباشد. بازتاب کور `Origin` در Allow-Origin همان سیاست باز است با شکل مودبانه.

`localhost:3000` و `localhost:5173` دو مبدأند. هر محیط فهرست خودش را از تنظیمات بخواند. Postman اگر ۴۰۱ می‌گیرد مشکل هویت است. باز کردن مبدأ برای «کار کردن Postman» بی‌اثر است. پراکسی توسعه که فرانت و API را یک مبدأ مجازی می‌کند CORS را از روزمره حذف می‌کند و قایع محصول را پنهان می‌کند. حداقل یک محیط با دو مبدأ واقعی داشته باشید. خاموش کردن CSRF چون «CORS را بسته‌ایم» غلط است. فرم همان سایت اصلاً پیش‌پرواز نیست.

## ۱۴.۳ سه تماس و سه لایهٔ متفاوت

OPTIONS با Origin فرانت و روش POST را `CorsFilter` جواب می‌دهد و کنترلر اجرا نمی‌شود. POST با JSON و Bearer بعد از پیش‌پرواز موفق، اگر رمز غلط باشد، به زنجیرهٔ امنیت می‌رسد و ۴۰۱ هویت است. CORS اگر مبدأ درست باشد همان ۴۰۱ را هم به اسکریپت نشان می‌دهد. POST از `https://evil.example.com` شاید هنوز ۴۰۱ از سرور بگیرد، ولی مرورگر بدنه را به اسکریپت آن مبدأ نمی‌دهد. curl این مورد سوم را اشتباه تفسیر می‌کند. curl مبدأ مرورگر نیست و دیوار CORS را دور می‌زند. اگر API بدون هویت باز باشد، curl سفارش را ثبت می‌کند.

## ۱۴.۴ جمع‌بندی

CORS اجازهٔ دیدن پاسخ به اسکریپت یک مبدأ دیگر است. پیش‌پرواز باید در `CorsFilter` داخل زنجیره جواب بگیرد، قبل از CSRF و ورود. مبدأ با Credential مشخص است و این مکانیزم جای احراز را نمی‌گیرد.

مبدأ و پورت در مدل HTTP [java-backend](../java-backend/00-README.md) است و ترتیب فیلتر نسبت به DispatcherServlet در [spring-boot](../spring-boot/00-README.md). فصل بعد هویت را به‌جای Session، در ادعاهای یک JWT می‌گذارد.

---

[← قبلی](13-csrf-when-and-token-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](15-jwt-issue-validate-and-claims.md)
