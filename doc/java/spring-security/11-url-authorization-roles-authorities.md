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

# ۱۱. مجوز URL و Role (نقش) / Authority (اختیار) روزمره

**هدف یادگیری:** قانون دسترسی را روی مسیر و متد HTTP بنویسید، تفاوت `hasRole` و `hasAuthority` را روی رشتهٔ واقعی `GrantedAuthority` نشان دهید، و ترتیب تطبیق را طوری بچینید که قانون خاص قبل از قانون عام باشد.

**پیش‌نیاز:** مدل اختیار در [فصل ۲](02-principal-authority-and-identity-model.md) و اسکلت `authorizeHttpRequests` در [فصل ۶](06-basic-securityfilterchain-config.md). نگاشت مسیر در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای API فروشگاه، خواندن کاتالوگ، ساخت سفارش، و مسیر مدیریت را جدا می‌کنید و می‌گویید چرا ۴۲ «نقش دارد» ولی هنوز ۴۰۳ می‌گیرد و چای کم نمی‌شود.

---

## ۱۱.۱ فیلتر مجوز بعد از هویت است و اولین خط برنده است

تا این فصل زنجیره هویت را در `SecurityContext` گذاشته است. `AuthorizationFilter` برای همان درخواست یک `AuthorizationManager` را صدا می‌زند. رد شدن `AccessDeniedException` است و `ExceptionTranslationFilter` آن را به ۴۰۳ تبدیل می‌کند. اگر هویت هنوز Anonymous باشد و قانون `authenticated` بخواهد، همان مسیر به ۴۰۱ و Entry Point می‌رود. قانون URL مرز درشت است. این مسیر برای چه جمعی است. مالکیت یک سفارش خاص قانون URL نیست. یا امنیت متد است یا قاعدهٔ دامنه. URL را با شناسه‌ای که فقط وجود رکورد را چک می‌کند شلوغ نکنید.

فهرست از بالا به پایین است. `GET /api/catalog/**` می‌تواند `permitAll` باشد. `POST /api/orders/**` با `hasAuthority("invoice:create")`. `/api/admin/**` با `hasRole("ADMIN")`. آخر `anyRequest().authenticated()`. اگر `anyRequest().permitAll()` بالا بنشیند، خط نقش هرگز دیده نمی‌شود و هر کسی سفارش را ثبت می‌کند. اگر `/api/**` با `authenticated` بالاتر از GET کاتالوگ باشد، کاتالوگ دیگر عمومی نیست. `**` چند بخش است و `*` یک بخش. `/api/orders` با اسلش ته یکی نیست مگر Matcher هر دو را بپوشاند. همان رشته‌ای را که کلاینت می‌فرستد آزمون کنید. `requestMatchers` در Boot 3 مسیر Servlet را می‌فهمد و اگر MVC باشد الگوی سازگار با کنترلر را. باز بودن GET دلیل باز بودن POST روی همان الگو نیست. DELETE مدیریتی را با GET گزارش یکی ننویسید.

## ۱۱.۲ پیشوند را عبارت اضافه می‌کند، نه پایگاه به‌تنهایی

`hasRole("ADMIN")` دنبال `ROLE_ADMIN` می‌گردد. `hasAnyRole` یکی از نقش‌های پیشونددار را می‌خواهد. `hasAuthority("invoice:create")` دقیقاً همان رشته است. `hasAuthority("ROLE_ADMIN")` پیشوند اضافه نمی‌چسباند. اگر Store با `authorities("ADMIN")` ساخته شده، `hasRole("ADMIN")` رد می‌کند چون رشته `ROLE_ADMIN` نیست. اگر با `roles("ADMIN")` ساخته شده، `hasAuthority("ADMIN")` رد می‌کند چون واقعیت `ROLE_ADMIN` است. Scope را با نقش قاطی نکنید. `SCOPE_orders.read` با `hasAuthority` خوانده می‌شود. `hasRole` روی آن دنبال `ROLE_SCOPE_orders.read` می‌گردد و همیشه رد است. قانون URL باید همان رشته‌ای را بخواهد که Converter واقعاً می‌سازد.

`permitAll` حتی Anonymous را از این قانون رد نمی‌کند. `authenticated` ناشناس را رد می‌کند. `denyAll` برای قفل موقت مسیر خطرناک مفید است. `anonymous` فقط ناشناس را می‌گذارد و کاربر واردشده را رد می‌کند. کمتر در API لازم می‌شود. اعتماد به پنهان بودن دکمه در رابط کافی نیست. اگر URL باز باشد کلاینت دیگر همان را صدا می‌زند. `requestMatchers("/**").hasRole("USER")` پیش از `/login` حلقهٔ ورود می‌سازد. ۴۰۳ همیشه یعنی «نقش در پایگاه نیست» نیست. ممکن است زنجیرهٔ اشتباه، CSRF، یا پیشوند اختیار باشد.

Servlet بعضی مسیرها را با DispatcherType دیگر دوباره وارد زنجیره می‌کند، از جمله ERROR. اگر فقط REQUEST مجاز باشد و `/error` فراموش شود، صفحهٔ خطا ۴۰۱ می‌شود و کلاینت دلیل اصلی را نمی‌بیند. ایستا و `favicon.ico` و پیش‌نمایش OpenAPI را عمدی بنویسید. سکوت یعنی افتادن در `anyRequest`. Actuator را جدا کنید و فقط health عمومی باشد.

`securityMatcher("/api/**")` انتخاب زنجیره است. داخل آن، GET کاتالوگ می‌تواند باز باشد و بقیه هویت بخواهد. یک `permitAll` روی کل `/api/**` در زنجیرهٔ دیگر، اگر `@Order` زودتر داشته باشد، این قوانین را بی‌اثر می‌کند. وقتی ۴۰۳ منطقی نیست، اول بپرسید کدام زنجیره انتخاب شده، بعد کدام خط.

## ۱۱.۳ آدرس بدنهٔ JSON را نمی‌بیند

`POST /api/orders` برای شعبهٔ خود ۴۲ و همان مسیر با `branchId` شعبهٔ دیگران از نظر URL یکی‌اند. `GET /api/orders/18` وقتی سفارش مال این Principal نیست هم از نظر مسیر مجاز است اگر خانوادهٔ مسیر باز باشد. قانون URL حداکثر می‌گوید این متد برای اختیار ساخت سفارش است. تطبیق شعبه یا مالکیت مال `@PreAuthorize` یا سرویس است، جایی که موجودیت بار شده. تکرار `hasRole` داخل `if` کنترلر، در حالی که URL همان را گفته، دو منبع حقیقت می‌سازد. عبارت اسپِل روی URL ممکن است و خواندنش سخت است. نقش ساده را با `hasRole` و `hasAuthority` نگه دارید.

کاربر با `ROLE_USER` و `invoice:create`، GET کاتالوگ را حتی بدون ورود می‌گیرد اگر `permitAll` باشد. POST سفارش مجاز است. GET گزارش مدیر ۴۰۳ است چون `ROLE_ADMIN` نیست و چای کم نمی‌شود. DELETE کاتالوگ اگر قانون جدا نداشته باشد به `anyRequest` می‌خورد و کاربر واردشده حذف می‌کند. آن خط را با `denyAll` یا نقش جدا ببندید و با MockMvc ثابت کنید.

## ۱۱.۴ جمع‌بندی

مجوز URL اولین تطبیق در `AuthorizationFilter` است. `hasRole` پیشوند `ROLE_` می‌خواهد و `hasAuthority` رشتهٔ دقیق. GET عمومی را پیش از قانون عام بنویسید و مالکیت رکورد را به لایهٔ نزدیک دامنه بسپارید.

نقشهٔ مسیرها نسبت به کنترلر در [spring-boot](../spring-boot/00-README.md) است و جای این تصمیم در چرخهٔ درخواست در [java-backend](../java-backend/00-README.md). فصل بعد همان اختیار را روی خود متد، بعد از عبور URL، اعمال می‌کند.

---

[← قبلی](10-password-encoder-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](12-method-security-and-preauthorize.md)
