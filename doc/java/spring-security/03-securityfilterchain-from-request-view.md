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

# ۳. SecurityFilterChain (زنجیرهٔ فیلتر امنیتی) از دید Request

**هدف یادگیری:** ببینید یک Request قبل از DispatcherServlet از کدام در وارد امنیت می‌شود، چطور یک Chain (زنجیره) انتخاب می‌شود، و فیلترهای مؤثر روزمره به چه ترتیبی هویت را می‌سازند یا رد می‌کنند.

**پیش‌نیاز:** [فصل ۱](01-authentication-vs-authorization.md) و [فصل ۲](02-principal-authority-and-identity-model.md). مدل Filter در Servlet از [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای `POST /orders` مشتری ۴۲ مسیر را از `DelegatingFilterProxy` تا `AuthorizationFilter` می‌کشید و می‌گویید چرا فقط یک SecurityFilterChain انتخاب می‌شود و کی موجودی اصلاً دست نمی‌خورد.

---

## ۳.۱ کانتینر فقط یک نام می‌شناسد و آن نام سه لایه است

درخواست ۴۲ از سوکت وارد زنجیرهٔ فیلتر Servlet می‌شود. کانتینر یک فیلتر با نام `springSecurityFilterChain` را می‌شناسد. این نام `DelegatingFilterProxy` است. پل است از دنیای Servlet به Bean اسپرینگ. خود تصمیم امنیتی نمی‌گیرد. Bean همان نام، `FilterChainProxy` است. اول `HttpFirewall` درخواست بدشکل را رد می‌کند و بعد یک زنجیره انتخاب می‌کند. `SecurityFilterChain` یک یا چند Bean است. هر کدام فهرست مرتب فیلتر برای یک الگوی URL است.

`FilterChainProxy` اولین زنجیره‌ای را برمی‌دارد که `securityMatcher` آن با درخواست جور است و بقیه را نادیده می‌گیرد. اگر هیچ زنجیره جور نشود، درخواست بدون فیلتر امنیتی شما به Servlet بعدی می‌رود. این با رد شدن فرق دارد. قفلی در کار نبوده. `POST /orders` ممکن است به کنترلر برسد در حالی که خیال می‌کنید Basic اجباری است. `StrictHttpFirewall` قبل از زنجیره، مسیر با کاراکتر غیرمجاز را قطع می‌کند. این هنوز احراز هویت نیست. بهداشت HTTP است. موجودی دست نمی‌خورد چون اصلاً به DispatcherServlet نمی‌رسید، ولی Principal هم ساخته نمی‌شود.

## ۳.۲ ترتیب فیلتر را پیکربندی شما کوتاه می‌کند

همهٔ فیلترهای ممکن همیشه نصب نیستند. `HttpSecurity` فقط آنچه را پیکربندی کرده‌اید اضافه می‌کند. برای یک برنامهٔ Boot 3 با فرم، Basic، CSRF و قانون URL، ترتیب ذهنی این است. اول `SecurityContextHolderFilter` هویت ذخیره‌شده را روی نخ می‌گذارد و در بازگشت پاک می‌کند. بعد `HeaderWriterFilter` هدر پاسخ را می‌نویسد. `CorsFilter` پاسخ مرورگر و Preflight را می‌بیند. `CsrfFilter` توکن را روی متد ناامن می‌سنجد. `LogoutFilter` اگر مسیر خروج باشد همین‌جا تمام می‌کند.

بعد نوبت فیلترهای ورود است. `UsernamePasswordAuthenticationFilter` و `BasicAuthenticationFilter` فقط اگر مسیر و هدر مال آن‌ها باشد Principal می‌سازند. `RequestCacheAwareFilter` درخواست ذخیره‌شده را به یاد می‌آورد. `AnonymousAuthenticationFilter` اگر هنوز هویتی نیست یک Principal با نام `anonymousUser` و اختیار `ROLE_ANONYMOUS` می‌گذارد. فصل ۲ همین ناشناس را از `null` جدا کرد. سپس `ExceptionTranslationFilter` زنجیرهٔ بعد از خودش را در `try/catch` می‌گذارد. `AuthorizationFilter` قانون URL را می‌سنجد. اگر بگذارد، بقیهٔ فیلترهای Servlet و DispatcherServlet اجرا می‌شوند و کنترلر سفارش صدا زده می‌شود.

فیلتر بالاتر زودتر اجرا می‌شود. `BearerTokenAuthenticationFilter` وقتی OAuth2 Resource Server روشن باشد، قبل از Basic در همین منطقهٔ احراز می‌نشیند. فصل ۱۶ آن را باز می‌کند. نکتهٔ ظریف این است که استثنای دسترسی از `AuthorizationFilter` را مترجم می‌بیند، چون مترجم دورِ بعد از خودش است. فیلترهای احراز که قبل از مترجم هستند معمولاً شکست را خودشان به Handler می‌دهند، نه با پرتاب استثنا به عقب. فیلتر سفارشی در جای غلط یعنی ۴۰۱ ترجمه نمی‌شود. فصل ۱۷ همان جایگذاری را دارد.

## ۳.۳ یک سفارش با نشست، قدم‌به‌قدم، و دو زنجیره که هم‌زمان اجرا نمی‌شوند

`POST /api/orders` با Session و CSRF، و کاربر ۴۲ که قبلاً وارد شده، این مسیر را می‌رود. `FilterChainProxy` زنجیرهٔ `/api/**` را انتخاب می‌کند. `SecurityContextHolderFilter` هویت نشست را روی نخ می‌گذارد. `CsrfFilter` توکن را با مخزن مقایسه می‌کند. شکست یعنی همین‌جا قطع، بدون کنترلر و بدون کم شدن چای. فیلترهای لاگین مسیر را مال خودشان نمی‌دانند و رد می‌شوند. Anonymous چیزی نمی‌گذارد چون Authentication از قبل هست. `AuthorizationFilter` قانون `authenticated()` یا نقش را می‌سنجد. با اجازه، DispatcherServlet و کنترلر اجرا می‌شوند. در بازگشت، Context از نخ پاک می‌شود تا استخر نخ هویت ۴۲ را به درخواست بعدی قرض ندهد.

اگر زنجیرهٔ دیگری `securityMatcher("/admin/**")` داشته باشد، برای این مسیر انتخاب نمی‌شود. `@Order` بین Beanها یعنی اولین تطبیق برنده است، نه اینکه همه اجرا شوند. زنجیرهٔ مشخص‌تر باید `@Order` کوچک‌تر، یعنی زودتر، بگیرد. نمونهٔ رایج این است که زنجیرهٔ اول `/api/**` باشد، CSRF آن خاموش باشد، نشست Stateless باشد، و Basic بخواهد. زنجیرهٔ دوم بدون `securityMatcher` بقیه را با فرم و نشست بگیرد. اگر فقط زنجیرهٔ اول را بنویسید، `/` و Actuator از امنیت اسپرینگ رد نمی‌شوند. باز می‌مانند، نه اینکه رد شوند.

`securityMatcher` می‌گوید این زنجیره مسئول است یا نه. `requestMatchers` داخل `authorizeHttpRequests` می‌گوید داخل این زنجیره اجازه چیست. قاطی کردنشان یعنی یا همه‌چیز باز می‌ماند یا قانونی که فکر می‌کنید فعال است هرگز دیده نمی‌شود. `GET /api/orders` و `POST /api/orders` زنجیرهٔ اول را می‌بینند و CSRF همان زنجیره ملاک است. اگر آنجا خاموش باشد، توکن فرم لازم نیست. `GET /login` زنجیرهٔ دوم است و CSRF فرم روشن است. خاموش بودن CSRF در API به‌معنی خاموش بودن در صفحهٔ فرم نیست.

## ۳.۴ فیلتر بیرون از زنجیره به Context خالی نگاه می‌کند

امنیت قبل از DispatcherServlet است، به شرطی که `DelegatingFilterProxy` در زنجیرهٔ Servlet ثبت شده باشد. Starter این ثبت را می‌کند. یک `OncePerRequestFilter` که خودتان `@Component` کنید بیرون از این نظم است. ممکن است قبل یا بعد از امنیت اجرا شود و به Context خالی نگاه کند و خیال کند ۴۲ ناشناس است، در حالی که چند فیلتر بعد Principal نشسته است. فیلتر هویتی باید داخل SecurityFilterChain درج شود. فصل ۱۷ همان درج را نشان می‌دهد.

مقایسه با چرخهٔ سوکت تا پاسخ در [java-backend](../java-backend/00-README.md) است. امنیت یکی از ایستگاه‌های همان مسیر است، نه لایه‌ای جدا از HTTP. لاگ انداختن فقط در کنترلر و نتیجه‌گیری اینکه «امنیت صدا نشده» دام رایج است. ۴۰۱ و ۴۰۳ اغلب پیش از MVC تمام می‌شوند و موجودی دست نخورده می‌ماند. غیرفعال کردن Firewall برای اینکه یک URL عجیب کار کند، بدون دانستن کدام کاراکتر رد شده، بهداشت را برمی‌دارد نه یک باگ را. انتظار اجرای هر دو زنجیره برای یک درخواست هم غلط است. اولین تطبیق تمام است.

## ۳.۵ جمع‌بندی

درخواست ۴۲ از یک Proxy وارد می‌شود، دقیقاً یک SecurityFilterChain انتخاب می‌شود، و فیلترها به‌ترتیب Context را پر می‌کنند یا همان‌جا قطع می‌کنند. بعد از اجازه، کنترلر می‌بیند کیست. در بازگشت، نخ پاک می‌شود. نبودن تطبیق با رد شدن یکی نیست.

فصل بعد خود `SecurityContext` را روی همین نخ دنبال می‌کند. کی پر می‌شود، کی خوانده می‌شود، و چرا بعد از بازگشت پاسخ نباید برای درخواست بعدی بماند.

---

[← قبلی](02-principal-authority-and-identity-model.md) | [فهرست](00-README.md) | [بعدی →](04-securitycontext-and-holder.md)
