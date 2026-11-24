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

# ۷. Form Login (ورود فرمی)، Logout (خروج) و Session (نشست)

**هدف یادگیری:** چرخهٔ کامل یک ورود مرورگری را از POST فرم تا Cookie نشست، Request بعدی، و خروج بنویسید و بدانید هر قدم کدام Filter مالک آن است.

**پیش‌نیاز:** اسکلت Bean در [فصل ۶](06-basic-securityfilterchain-config.md) و عمر `SecurityContext` در [فصل ۴](04-securitycontext-and-holder.md). Cookie و Redirect (تغییر مسیر) در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** صفحهٔ لاگین، آدرس پردازش رمز، موفقیت و شکست، و Logout را طوری تنظیم می‌کنید که Session ساخته شود، در خروج باطل شود، و Cookie از مرورگر حذف گردد.

---

## ۷.۱ چرخهٔ ورود روی یک POST

`formLogin` فیلتر `UsernamePasswordAuthenticationFilter` را در Chain می‌گذارد. پیش‌فرض‌ها این‌اند: صفحهٔ ورود `GET /login`، پردازش `POST /login`، فیلدها `username` و `password`.

```text
GET /login          → صفحه (هنوز Authentication کامل نیست)
POST /login         → UsernamePasswordAuthenticationFilter
  → AuthenticationManager
  → PasswordEncoder.matches و UserDetailsService
  → موفقیت: SecurityContext پر می‌شود
  → Session ساخته یا ثابت می‌شود و شناسه عوض می‌شود
  → Set-Cookie: JSESSIONID
  → Redirect به مقصد یا صفحهٔ پیش‌فرض
  → شکست: AuthenticationException به FailureHandler
```

رمز خام فقط تا `matches` زنده است. شیء داخل Session همان `Authentication` احراز‌شده است، بدون نیاز به فرستادن دوبارهٔ رمز در Request بعدی. این ماندگاری همان Repository نشست در فصل ۴ است، نه «یادآوری رمز در Cookie».

```java
http.formLogin(form -> form
        .loginPage("/login")
        .loginProcessingUrl("/login")
        .defaultSuccessUrl("/home", false)
        .failureUrl("/login?error")
        .permitAll())
    .logout(logout -> logout
        .logoutUrl("/logout")
        .logoutSuccessUrl("/login?logout")
        .invalidateHttpSession(true)
        .deleteCookies("JSESSIONID")
        .permitAll());
```

`permitAll` روی خودِ فرم لازم است وگرنه صفحهٔ ورود پشت `authenticated()` گیر می‌کند و مرورگر حلقه می‌زند. `defaultSuccessUrl("/home", false)` یعنی اگر کاربر از اول صفحهٔ دیگری خواسته بود، بعد از ورود به همان برگردد؛ آرگومان `true` همیشه به `/home` می‌رود و `RequestCache` را نادیده می‌گیرد.

---

## ۷.۲ Session بعد از موفقیت چه نگه می‌دارد؟

با سیاست پیش‌فرض `IF_REQUIRED`، موفقیت لاگین یک `HttpSession` می‌سازد. `SecurityContextRepository` پیش‌فرض، Context را در همین Session ذخیره می‌کند. Request بعدی:

1. Cookie `JSESSIONID` می‌آید.
2. `SecurityContextHolderFilter` Context را روی Thread می‌گذارد.
3. فیلتر لاگین مسیر را مال خود نمی‌داند و رد می‌شود.
4. `AuthorizationFilter` با همان هویت تصمیم می‌گیرد.

تا Logout یا انقضا، رمز دوباره چک نمی‌شود. اگر بین دو Request نقش کاربر در پایگاه عوض شود، Session هنوز نقش قدیمی را دارد. تازه‌سازی نقش یا کوتاه کردن عمر Session تصمیم محصول است؛ فریم‌ورک هر Request را به دیتابیس برنمی‌گرداند.

شناسهٔ Session در ورود موفق عوض می‌شود (`changeSessionId`) تا Session Fixation (تثبیت نشست) سخت شود. جزئیات تثبیت، همزمانی و پرچم Cookie در [فصل ۱۸](18-session-fixation-concurrency-and-state.md) است. اینجا کافی است بدانید شناسهٔ قبل از لاگین را بعد از لاگین دور بریزید.

---

## ۷.۳ شکست ورود و شکل پاسخ

شکست رمز، کاربر نبودن، و حساب قفل همه `AuthenticationException` هستند. `failureUrl` مرورگر را به صفحهٔ ورود برمی‌گرداند. برای API که تصادفاً روی همین Chain مانده، این Redirect (۳۰۲) به‌جای ۴۰۱ است؛ قرارداد را با Chain جدا اصلاح کنید (فصل ۵ و ۶)، نه با خاموش کردن فرم.

پیام صفحه باید یک جملهٔ ثابت باشد: «نام کاربری یا رمز نادرست است». جدا نوشتن «چنین کاربری نیست» وجود حساب را لو می‌دهد. `AuthenticationFailureHandler` سفارشی اگر JSON می‌نویسید باید همین یک‌شکل بودن را حفظ کند و Stack Trace نریزد.

`RequestCache` نشانی اول را نگه می‌دارد. اگر آن نشانی را از روی Referer یا پارامتر آزاد و بدون اجازهٔ دامنه بسازید، بعد از لاگین Open Redirect (هدایت باز) می‌سازید. مقصد موفقیت را به مسیرهای داخلی محدود کنید.

---

## ۷.۴ چرخهٔ Logout

`LogoutFilter` پیش‌فرض متد POST روی `/logout` را می‌گیرد. GET برای خروج یعنی یک تصویر یا لینک شخص ثالث کاربر را بیرون می‌اندازد. CSRF روی همین POST فعال است؛ فرم خروج باید توکن را بفرستد (فصل ۱۳).

ترتیب کار فیلتر استاندارد:

1. `SecurityContextLogoutHandler` هویت را از Holder برمی‌دارد و Session را باطل می‌کند (`invalidateHttpSession`).
2. Cookie نام‌برده در پاسخ حذف می‌شود.
3. اگر Remember-Me روشن باشد، توکن ماندگارش پاک می‌شود.
4. `logoutSuccessUrl` یا `LogoutSuccessHandler` پاسخ را تمام می‌کند.

باطل کردن Session یعنی شناسهٔ قبلی دیگر در سرور نقشه به Context ندارد. فقط پاک کردن Holder روی همین Thread، خروج کامل نیست؛ تب دیگر همان Cookie را هنوز معتبر می‌بیند تا وقتی Session سرور باطل نشده باشد.

---

## ۷.۵ Remember-Me در حاشیهٔ همین چرخه

Remember-Me یک Cookie جدا با عمر طولانی است که بعد از انقضای Session می‌تواند `Authentication` تازه بسازد. توکن باید تصادفی و در سرور ذخیره‌شده باشد، یا امضاشده با کلیدی که در تنظیمات می‌چرخد. Cookie را `HttpOnly` و `Secure` بگذارید.

این مکانیزم جای Password Encoder نیست و نقش را «برای همیشه» منجمد می‌کند تا وقتی سری توکن را باطل کنید. اگر محصول خروج قطعی می‌خواهد، Remember-Me را روشن نکنید یا در Logout سری را حذف کنید. جزئیات رمزنگاری امضا در [cryptography](../../security/cryptography/00-README.md) است.

---

## ۷.۶ دام‌های رایج

- فراموش کردن `permitAll` برای `/login` و `/logout` و گرفتار شدن در حلقهٔ ۳۰۲.
- Logout با GET یا بدون توکن CSRF و تعجب از ۴۰۳.
- فرض اینکه بستن مرورگر Session سرور را همان لحظه پاک می‌کند. تا timeout سرور، شناسه اگر دزدیده شده باشد زنده است.
- ذخیرهٔ رمز یا کل `UserDetails` دارای فیلد password داخل Session.
- یک Chain مشترک برای فرم و `curl` که به API به‌جای ۴۰۱ صفحهٔ HTML می‌دهد.

---

## ۷.۷ آزمایش فکری

کاربر POST لاگین را درست می‌زند، Cookie می‌گیرد، سپس:

1. تب دوم همان سایت را باز می‌کند.
2. از فرم خروج بدون فیلد `_csrf` استفاده می‌کند.
3. مدیر نقش او را در دیتابیس حذف می‌کند و او هنوز Cookie قبلی را دارد.

هر مورد چه می‌بیند؟

پاسخ نمونه: ۱ همان Session و همان هویت را می‌بیند. ۲ `CsrfFilter` درخواست را قطع می‌کند و Session سر جایش می‌ماند. ۳ تا انقضا یا خروج، Authority داخل Session معتبر می‌ماند مگر خودتان در هر Request نقش را تازه کنید. مورد ۳ را با مدت Session کوتاه یا بارگذاری مجدد در نقاط حساس حل کنید، نه با امید به Filter پیش‌فرض.

---

## ۷.۸ جمع‌بندی

ورود فرم یک POST است که به `Authentication` داخل Session تبدیل می‌شود. Requestهای بعدی با Cookie همان هویت را روی Thread می‌گذارند. خروج باید Session را باطل کند، Cookie را حذف کند، و خودش در برابر CSRF محافظت شده باشد.

مسیر Redirect و Cookie در [java-backend](../java-backend/00-README.md) نشسته و صفحهٔ لاگین مثل بقیهٔ MVC در [spring-boot](../spring-boot/00-README.md) رندر می‌شود. فصل بعد همین هویت را بدون فرم، با HTTP Basic روی API می‌گذارد.

---

[← قبلی](06-basic-securityfilterchain-config.md) | [فهرست](00-README.md) | [بعدی →](08-http-basic-and-simple-apis.md)
