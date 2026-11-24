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

**هدف یادگیری:** نقطهٔ بارگذاری کاربر را در چرخهٔ Authentication (احراز هویت) مشخص کنید و یک `UserDetailsService` بنویسید که نام را به حساب، وضعیت و Authority (اختیار) تبدیل کند، بدون اینکه رمز را خودش مقایسه کند.

**پیش‌نیاز:** مدل `UserDetails` در [فصل ۲](02-principal-authority-and-identity-model.md) و Basic یا فرم در [فصل ۷](07-form-login-logout-and-session.md) و [فصل ۸](08-http-basic-and-simple-apis.md). لایهٔ داده در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** مخزن حافظه را برای آزمایش و مخزن واقعی را برای برنامه جدا می‌کنید، `UsernameNotFoundException` را درست پرتاب می‌کنید، و می‌دانید این متد در حالت Session روی هر Request صدا نمی‌شود.

---

## ۹.۱ این رابط فقط «پیدا کن» است

`UserDetailsService` یک متد دارد: `loadUserByUsername`. ورودی نام حساب است، خروجی `UserDetails` است. مقایسهٔ رمز، ساخت `Authentication` و نوشتن `SecurityContext` کار `DaoAuthenticationProvider` است.

```text
فیلتر (فرم یا Basic)
  → AuthenticationManager
  → DaoAuthenticationProvider
      1. loadUserByUsername
      2. اگر کاربر نبود: UsernameNotFoundException
      3. پرچم‌های قفل، انقضا، غیرفعال
      4. PasswordEncoder.matches
      5. Authentication احراز‌شده، بدون رمز خام
```

اگر در همین متد رمز را با `equals` مقایسه کنید، Salt، زمان ثابت، و ارتقای هش (فصل ۱۰) را دور زده‌اید. اگر کاربر را پیدا نکردید، `UsernameNotFoundException` پرتاب کنید تا Provider مسیر شکست یکسان را برود. برگرداندن `null` قرارداد رابط نیست.

```java
@Service
public class DbUserDetailsService implements UserDetailsService {

    private final UserAccountRepository accounts;

    public DbUserDetailsService(UserAccountRepository accounts) {
        this.accounts = accounts;
    }

    @Override
    public UserDetails loadUserByUsername(String username) {
        UserAccount account = accounts.findByUsername(username)
            .orElseThrow(() -> new UsernameNotFoundException("user"));
        return User.withUsername(account.getUsername())
            .password(account.getPasswordHash())
            .roles(account.getRoles().toArray(String[]::new))
            .disabled(!account.isEnabled())
            .build();
    }
}
```

`roles("ADMIN")` پیشوند `ROLE_` را می‌گذارد. اگر در پایگاه از قبل `ROLE_ADMIN` ذخیره کرده‌اید، از `authorities(...)` استفاده کنید تا پیشوند دوباره چسبانده نشود. رمز داخل `password` باید هش ذخیره‌شده باشد، نه رمز خام.

---

## ۹.۲ کی صدا زده می‌شود و کی نه؟

| حالت | بارگذاری از Store |
|------|-------------------|
| POST لاگین یا Basic در همان Request | بله، یک‌بار در Provider |
| Request بعدی با Session معتبر | خیر؛ `Authentication` از Session روی Thread کپی می‌شود |
| Basic با `STATELESS` | هر Request، چون نشست نگه داشته نمی‌شود |
| JWT که Principal را از Claim می‌سازد | خیر، مگر Converter را عمداً به Store وصل کنید |

این تفاوت بار پایگاه و تازگی نقش را تعیین می‌کند. در وب نشستی، تغییر نقش تا Login دوباره یا تا کدی که Session را باطل کند دیده نمی‌شود. در Basic بی‌نشست، هر تماس وضعیت تازه را می‌بیند و در عوض به Store فشار می‌آورد.

برای JWT، وصل کردن اجباری Store روی هر Request مزیت بی‌نشست بودن را نصف می‌کند و مزیت تازگی وضعیت را می‌دهد. تصمیم را بنویسید: یا Claim کافی است، یا یک بررسی سبک «حساب هنوز فعال است» در نقاط حساس.

---

## ۹.۳ سه مخزن، یک رابط

| پیاده‌سازی | چرخهٔ داده | کجا درست است |
|------------|------------|--------------|
| `InMemoryUserDetailsManager` | فهرست داخل حافظهٔ فرآیند | آزمایش و نمونهٔ محلی |
| `JdbcUserDetailsManager` | جدول کاربران و اختیارات با اسکیمای پیش‌فرض | شروع سریع با JDBC |
| سرویس خودتان روی Repository | مدل دامنهٔ برنامه | محصول |

حافظه با بالا آمدن دوباره خالی می‌شود و بین چند نمونهٔ برنامه مشترک نیست. JDBC پیش‌فرض ستون‌های خودش را می‌خواهد؛ اگر مدل شما سازمان، شعبه و وضعیت دعوت دارد، Repository دامنه تمیزتر از وفق دادن زورکی اسکیما است.

```java
@Bean
UserDetailsService users(PasswordEncoder encoder) {
    UserDetails ada = User.withUsername("ada")
        .password(encoder.encode("change-me"))
        .roles("USER")
        .build();
    return new InMemoryUserDetailsManager(ada);
}
```

`encode` این‌جا فقط هنگام ساخت کاربر آزمایشی است. در محصول، هش را موقع ثبت‌نام می‌سازید و در `loadUserByUsername` همان رشته را برمی‌گردانید. Bean رمز باید وجود داشته باشد وگرنه Provider در Security 6 راهی برای `matches` ندارد (فصل ۱۰).

کاربر تولیدشدهٔ Boot (`user` و رمز تصادفی لاگ) وقتی `UserDetailsService` خودتان را ثبت کنید کنار می‌رود. محیط واقعی نباید به آن رمز راه‌اندازی تکیه کند.

---

## ۹.۴ وضعیت حساب هنوز Authentication است

پرچم‌های `UserDetails` قبل از صدور هویتِ پذیرفته بررسی می‌شوند:

- `isEnabled` برابر false: حساب غیرفعال است.
- `isAccountNonLocked` برابر false: قفل ورود است.
- `isAccountNonExpired` و `isCredentialsNonExpired`: انقضای حساب یا رمز.

این‌ها `AuthenticationException` هستند. کاربر فعال بدون نقش مناسب از این مرحله رد می‌شود و بعد در Authorization می‌افتد. پیام بیرونی هر چهار شکست ورود را یکی کنید تا مهاجم نفهمد حساب وجود دارد یا قفل است (فصل ۵). در لاگ داخلی کد دلیل را با شناسهٔ کاربر نگه دارید، نه در JSON عمومی.

نام کاربری را نرمال کنید (حروف، فاصله) قبل از جست‌وجو، و همان شکل نرمال را یکتا ذخیره کنید. دو بار `load` با `Ada` و `ada` نباید دو حساب بسازد.

---

## ۹.۵ چه چیزی را داخل UserDetails نگذارید؟

Principal بعد از موفقیت ممکن است در Session بماند. هر فیلدی که روی `User` بگذارید در آن نشست هست:

- هش رمز را بعد از موفقیت لازم ندارید؛ Provider نسخهٔ احراز‌شده را بدون Credential حساس می‌سازد، به شرطی که رمز را فقط در ورودی `User` برای همان بررسی گذاشته باشید و بعد در پاسخ REST سریال نکنید.
- دادهٔ سنگین پروفایل (عکس، کل درخت سازمان) جای Session نیست. شناسه و Authority کافی است؛ بقیه را با شناسه از سرویس دامنه بخوانید.
- موجودیت JPA زنده را به‌عنوان Principal برنگردانید. Session وب از Session پایگاه جداست و پروکسی تنبل بیرون از تراکنش می‌شکند.

اگر دامنه Principal غنی می‌خواهد، یک رکورد کوچک (`AccountPrincipal`) بسازید که `UserDetails` باشد: شناسه، نام، هش فقط برای لحظهٔ بررسی، و فهرست Authority. در API عمومی این شیء را مستقیم سریال نکنید.

---

## ۹.۶ دام‌های رایج

- پرتاب `UsernameNotFoundException` با متن «کاربر x نیست» و برگرداندن همان متن به کلاینت.
- `roles` روی مقداری که خودش `ROLE_` دارد و رسیدن به `ROLE_ROLE_ADMIN`.
- کش کردن `UserDetails` در فیلد Singleton بدون انقضا؛ قفل حساب تا Restart دیده نمی‌شود.
- صدا زدن Repository از Controller برای «کاربر جاری» در حالی که نام را از JSON بدنه می‌خوانید. نام معتبر از `SecurityContext` است.
- انتظار فراخوانی `loadUserByUsername` در هر صفحه وقتی فرم و Session روشن است.

---

## ۹.۷ آزمایش فکری

ثبت‌نام، هش را ذخیره می‌کند. سپس سه رویداد:

1. همان کاربر با فرم وارد می‌شود.
2. پنج دقیقه بعد یک GET با همان Cookie می‌زند و شما در دیتابیس نقش را عوض کرده‌اید.
3. همان کاربر با Basic و Chain از نوع STATELESS همان GET را می‌زند.

`loadUserByUsername` چند بار اجرا می‌شود و کدام درخواست نقش تازه را می‌بیند؟

پاسخ نمونه: ورود فرم یک‌بار. GET نشستی بار دیگر Store را نمی‌بیند و نقش قدیمی Session را دارد. Basic بی‌نشست دوباره `load` می‌کند و نقش تازه را می‌گیرد. اگر محصول روی وب هم تازگی می‌خواهد، باید Session را هنگام تغییر نقش باطل کنید یا در نقاط حساس دوباره بار کنید.

---

## ۹.۸ جمع‌بندی

`UserDetailsService` حساب را پیدا می‌کند و وضعیت و اختیار را تحویل Provider می‌دهد. مقایسهٔ رمز مرحلهٔ بعد است. در Session این متد مال لحظهٔ ورود است؛ در Basic بی‌نشست مال هر Request است.

نگاشت موجودیت به مخزن در [java-backend](../java-backend/00-README.md) است و تزریق همین `@Service` مثل بقیهٔ Beanها در [spring-boot](../spring-boot/00-README.md). فصل بعد چرخهٔ `encode` و `matches` را روی همین حساب می‌بندد.

---

[← قبلی](08-http-basic-and-simple-apis.md) | [فهرست](00-README.md) | [بعدی →](10-password-encoder-lifecycle.md)
