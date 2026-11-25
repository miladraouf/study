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

# ۱۷. Filter سفارشی و جای درست در Chain

**هدف یادگیری:** یک Filter هویتی را داخل SecurityFilterChain درج کنید، نه کنار آن. بدانید نسبت به `ExceptionTranslationFilter` و `AuthorizationFilter` کجا ۴۰۱ ساخته می‌شود و کجا دیر است.

**پیش‌نیاز:** ترتیب Chain در [فصل ۳](03-securityfilterchain-from-request-view.md)، نوشتن Context در [فصل ۴](04-securitycontext-and-holder.md)، و Bean در [فصل ۶](06-basic-securityfilterchain-config.md). فیلتر Servlet معمولی در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای کلید داخلی صورتحساب می‌گویید `addFilterBefore` نسبت به کدام کلاس باشد، چرا `@Component` تنها Context را خالی می‌گذارد، و چرا کلید غلط نباید به `POST /orders` برسد.

---

## ۱۷.۱ فیلتر تنها ترتیبش با پروکسی امنیت تضمین نیست

`@Component` از نوع `OncePerRequestFilter` در زنجیرهٔ Servlet ثبت می‌شود. ترتیبش نسبت به `DelegatingFilterProxy` تضمین نیست. ممکن است وقتی اجرا شود که `SecurityContext` هنوز خالی است یا قبلاً پاک شده. فیلتری که هویت می‌سازد باید با `addFilterBefore` یا `addFilterAfter` یا `addFilterAt` به یک SecurityFilterChain مشخص سنجاق شود. ساخت Authentication کنار Basic یا قبل از `AuthorizationFilter` و بعد از بارگذاری Context است، تا بقیهٔ زنجیره هویت را ببینند. رد کردن خیلی زود یک مسیر سمی نزدیک ابتدای همان زنجیره است. خواندن هویت برای لاگ بعد از فیلترهای احراز است، وگرنه همیشه anonymous است. تصمیم نقش را به این فیلتر نسپارید. `AuthorizationFilter` همان کار را می‌کند و دو موتور مجوز دو باگ می‌سازد.

اگر زنجیرهٔ `/api/**` از وب جداست، فیلتر کلید را فقط به زنجیرهٔ API اضافه کنید. اضافهٔ سراسری یعنی صفحهٔ ورود هم منتظر API Key بماند و ۴۲ به فرم نمی‌رسد. `addFilterAfter` نسبت به `AuthorizationFilter` برای ساخت هویت دیر است. مجوز قبلاً رد شده است.

## ۱۷.۲ استثنا قبل از مترجم ۵۰۰ می‌شود

`ExceptionTranslationFilter` فقط استثنای فیلترهای بعد از خودش را به ۴۰۱ و ۴۰۳ تبدیل می‌کند. Bearer پیش از آن است و Entry Point را خودش صدا می‌زند. دو الگوی درست دارید. یا فیلتر شکست را خودش ۴۰۱ می‌نویسد و زنجیره را ادامه نمی‌دهد، یا فیلتر را بعد از مترجم و قبل از مجوز می‌گذارید و `AuthenticationException` پرتاب می‌کنید تا ترجمهٔ استاندارد انجام شود. پرتاب استثنا قبل از مترجم و انتظار ۴۰۱ تمیز، اغلب ۵۰۰ و پشته است.

نبودن `X-Api-Key` یعنی این فیلتر مسئول نیست. `chain.doFilter` را صدا بزنید تا Basic یا Bearer هنوز شانس داشته باشند. کلید غلط یعنی Status را بنویسید و برنگردید به زنجیره. مقایسه زمان‌ثابت باشد. بعد از کلید درست، `UsernamePasswordAuthenticationToken.authenticated` را در یک Context خالی بگذارید و بعد `doFilter` اجباری است، وگرنه به کنترلر نمی‌رسید. ادامه بعد از کلید غلط، به امید اینکه مجوز خودش بفهمد، خطرناک است. اگر اشتباهی authenticated شود، `permitAll` بعدی همان هویت جعلی را رد می‌کند. روی شکست اصلاً `doFilter` نکنید. ثبت نمونهٔ بالا قبل از `UsernamePasswordAuthenticationFilter` است، پس Status را خودش می‌نویسد. اگر Entry Point مشترک می‌خواهید، موقعیت را به قبل از مجوز ببرید و به‌جای نوشتن پاسخ، استثنای احراز پرتاب کنید.

`OncePerRequestFilter` جلوی اجرای دوباره در dispatch ناهمگام را می‌گیرد. `GenericFilterBean` این محافظت را ندارد و ممکن است دو بار هویت بسازد. بدنهٔ JSON را این‌جا نخوانید. Stream یک‌بارمصرف است و کنترلر بعداً خالی می‌بیند. در `shouldNotFilter` مسیر سلامت را رد کنید تا وابستگی خارجی فیلتر، Liveness را گروگان نگیرد. کار شبکه‌ای سنگین را با مهلت کوتاه و ۴۰۱ مشخص تمام کنید، نه با نخ معلق. `SecurityContextHolderFilter` را برندارید. پاک‌سازی پایان درخواست مال اوست. در تستی که فیلتر را تنها صدا می‌زنید، `clearContext` در `finally` مال شماست. مقدار کلید و Bearer را لاگ نکنید. نقش را از هدر دوم `X-Role` نخوانید. آن ادعا از سمت کلاینت است.

JWT استاندارد مال `oauth2ResourceServer` است. CORS مال فیلتر خودش است. شناسهٔ رهگیری لاگ فیلتر معمولی Servlet است و Authentication را دست نمی‌زند. قفل یک رکورد مال سرویس است، بعد از هویت. پارس دستی JWT بررسی مخاطب و چرخش کلید را از شما می‌گیرد و معمولاً از فیلتر Bearer ضعیف‌تر است.

## ۱۷.۳ Attribute روی درخواست برای مجوز غریبه است

فیلتر API Key با `@Order` به‌صورت Servlet Filter، بیرون `HttpSecurity`، اول اجرا می‌شود و Context خالی است چون هنوز وارد SecurityFilterChain نشده‌اید. بعد Basic کاربر را می‌گذارد. انتقال به `addFilterBefore` نسبت به Basic، آن را کنار بقیهٔ سازندگان هویت و قبل از مجوز می‌گذارد تا Context را آن‌ها ببینند. اگر کلید غلط باشد و شما فقط یک Attribute روی درخواست بگذارید، `AuthorizationFilter` هیچ هویتی نمی‌بیند مگر خودتان Authentication بسازید. `@PreAuthorize` آن Attribute را نمی‌فهمد.

## ۱۷.۴ جمع‌بندی

فیلتر هویتی عضو همان SecurityFilterChain است، بعد از آماده‌شدن قفسه و قبل از تصمیم نهایی مجوز، با شکست صریح و بدون خواندن بدنه. JWT و نقش را دوباره اختراع نکنید.

مسیر کلی فیلتر تا کنترلر در [java-backend](../java-backend/00-README.md) و تفاوت فیلتر Servlet با Bean امنیت در [spring-boot](../spring-boot/00-README.md) است. فصل بعد حالت نشست را سخت‌تر می‌کند. تثبیت شناسه و نشست هم‌زمان.

---

[← قبلی](16-oauth2-resource-server.md) | [فهرست](00-README.md) | [بعدی →](18-session-fixation-concurrency-and-state.md)
