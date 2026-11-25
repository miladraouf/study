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

# ۹. UserDetailsService (سرویس جزئیات کاربر) و User Store (مخزن کاربر)

**هدف یادگیری:** نقطهٔ بارگذاری کاربر را در چرخهٔ Authentication مشخص کنید و یک `UserDetailsService` بنویسید که نام را به حساب، وضعیت و Authority تبدیل کند، بدون اینکه رمز را خودش مقایسه کند.

**پیش‌نیاز:** مدل `UserDetails` در [فصل ۲](02-principal-authority-and-identity-model.md) و Basic یا فرم در [فصل ۷](07-form-login-logout-and-session.md) و [فصل ۸](08-http-basic-and-simple-apis.md). لایهٔ داده در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای مشتری ۴۲ مخزن آزمایش را از مخزن محصول جدا می‌کنید، `UsernameNotFoundException` را درست پرتاب می‌کنید، و می‌دانید در حالت نشست این متد روی هر `POST /orders` صدا نمی‌شود.

---

## ۹.۱ این متد فقط حساب را پیدا می‌کند

`UserDetailsService` یک متد دارد. `loadUserByUsername` نام حساب را می‌گیرد و `UserDetails` برمی‌گرداند. مقایسهٔ رمز، ساخت `Authentication`، و نوشتن `SecurityContext` کار `DaoAuthenticationProvider` است. فیلتر فرم یا Basic به `AuthenticationManager` می‌رسد. Provider اول بار می‌کند. اگر کاربر نبود، `UsernameNotFoundException` می‌آید. بعد پرچم قفل و انقضا و غیرفعال سنجیده می‌شود. بعد `PasswordEncoder.matches`. در موفقیت، Authentication احرازشده بدون رمز خام ساخته می‌شود. اگر در همین متد رمز را با `equals` مقایسه کنید، نمک و زمان ثابت و ارتقای هش فصل ۱۰ را دور زده‌اید. برگرداندن `null` قرارداد رابط نیست.

هش ذخیره‌شده را در `password` بگذارید، نه رمز خام. `roles("USER")` پیشوند `ROLE_` را می‌چسباند. اگر پایگاه از قبل `ROLE_USER` دارد، `authorities` را صدا بزنید تا `ROLE_ROLE_USER` ساخته نشود. `disabled` همان پرچم فعال بودن حساب است. کاربر تولیدشدهٔ Boot، نام `user` و رمز تصادفی لاگ، با ثبت این سرویس کنار می‌رود. محیط واقعی نباید به آن رمز راه‌اندازی تکیه کند.

## ۹.۲ نشست یک‌بار بار می‌کند و Basic بی‌نشست هر بار

ورود فرم یا Basic در همان درخواست، Store را یک‌بار در Provider می‌بیند. درخواست بعدی با نشست معتبر، `Authentication` را از Session روی نخ کپی می‌کند و `loadUserByUsername` را صدا نمی‌زند. Basic با `STATELESS` هر درخواست دوباره بار می‌کند، چون نشستی نیست. JWT که Principal را از Claim می‌سازد Store را نمی‌بیند، مگر Converter را عمداً وصل کنید.

برای ۴۲ این یعنی تغییر نقش در پایگاه، روی وب نشستی، تا ورود دوباره یا تا ابطال Session دیده نمی‌شود. GET بعدی با همان Cookie هنوز اختیار قدیم را دارد. همان GET با Basic بی‌نشست دوباره `load` می‌کند و نقش تازه را می‌گیرد. وصل کردن اجباری Store به هر JWT، بی‌نشست بودن را نصف می‌کند و تازگی وضعیت را می‌دهد. یا Claim کافی است، یا یک بررسی سبک «حساب هنوز فعال است» فقط در نقطهٔ حساس. کش کردن `UserDetails` در فیلد Singleton بدون انقضا، قفل حساب را تا Restart پنهان می‌کند.

سه مخزن یک رابط‌اند. `InMemoryUserDetailsManager` فهرست داخل فرآیند است و برای آزمایش. با بالا آمدن دوباره خالی می‌شود و بین چند نمونه مشترک نیست. `JdbcUserDetailsManager` جدول پیش‌فرض JDBC است و برای شروع سریع. اگر سازمان و شعبه و دعوت دارید، Repository دامنه تمیزتر از وفق دادن زورکی اسکیما است. `encode` فقط هنگام ساخت کاربر آزمایشی است. در محصول هش را موقع ثبت‌نام می‌سازید و در `load` همان رشته را برمی‌گردانید. بدون Bean رمز، Provider در Security 6 راهی برای `matches` ندارد.

## ۹.۳ وضعیت حساب هنوز احراز است و موجودیت زنده Principal نیست

پرچم‌های غیرفعال، قفل، انقضای حساب، و انقضای رمز پیش از صدور هویت پذیرفته بررسی می‌شوند و `AuthenticationException` می‌سازند. کاربر فعال بدون نقش مناسب از این مرحله رد می‌شود و بعد در مجوز می‌افتد. پیام بیرونی هر چهار شکست ورود را یکی کنید تا مهاجم نفهمد حساب هست یا قفل است. در لاگ داخلی کد دلیل را با شناسه نگه دارید، نه در JSON عمومی. نام را پیش از جست‌وجو نرمال کنید و همان شکل را یکتا ذخیره کنید. `Ada` و `ada` نباید دو حساب بسازند.

Principal بعد از موفقیت ممکن است در نشست بماند. هش را بعد از موفقیت در پاسخ REST سریال نکنید. عکس و درخت سازمان جای Session نیست. شناسه و Authority کافی است و بقیه را با شناسه از سرویس دامنه بخوانید. موجودیت JPA زنده را Principal نکنید. نشست وب از نشست پایگاه جداست و پروکسی تنبل بیرون از تراکنش می‌شکند. اگر دامنه Principal غنی می‌خواهد، یک رکورد کوچک بسازید. نام معتبر کاربر جاری از `SecurityContext` است، نه از JSON بدنه. خواندن نام از فیلد `userId` سفارش، مشتری ۴۲ را صاحب حساب کس دیگری می‌کند.

ثبت‌نام هش را ذخیره می‌کند. ورود فرم یک‌بار `load` می‌کند. پنج دقیقه بعد GET با همان Cookie نقش تازه‌شدهٔ پایگاه را نمی‌بیند. Basic بی‌نشست همان GET را دوباره بار می‌کند و نقش تازه را می‌گیرد. اگر وب هم تازگی می‌خواهد، هنگام تغییر نقش Session را باطل کنید یا در نقطهٔ حساس دوباره بار کنید.

## ۹.۴ جمع‌بندی

`UserDetailsService` حساب ۴۲ را پیدا می‌کند و وضعیت و اختیار را به Provider می‌دهد. مقایسهٔ رمز مرحلهٔ بعد است. در نشست این متد مال لحظهٔ ورود است و در Basic بی‌نشست مال هر درخواست.

نگاشت موجودیت به مخزن در [java-backend](../java-backend/00-README.md) است و تزریق همین `@Service` مثل بقیهٔ Beanها در [spring-boot](../spring-boot/00-README.md). فصل بعد چرخهٔ `encode` و `matches` را روی همین حساب می‌بندد.

---

[← قبلی](08-http-basic-and-simple-apis.md) | [فهرست](00-README.md) | [بعدی →](10-password-encoder-lifecycle.md)
