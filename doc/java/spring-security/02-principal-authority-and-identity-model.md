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

# ۲. Principal (هویت اصلی)، Authority (اختیار) و مدل ذهنی هویت

**هدف یادگیری:** اجزای یک `Authentication` را از هم جدا کنید: Principal، Credential، Authority، و پرچم authenticated. بدانید Role و Scope هر دو Authority هستند ولی قرارداد نام‌شان یکی نیست.

**پیش‌نیاز:** [فصل ۱](01-authentication-vs-authorization.md). آشنایی با اینکه هویت قبل از Controller در Filter ساخته می‌شود؛ مرور کلی Request در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** با دیدن یک `Authentication` می‌گویید «که هست»، «با چه چیزی ثابت شد»، و «چه اختیارهایی برای Authorization مانده است».

---

## ۲.۱ چهار بخش شیء هویت

`Authentication` ارث‌بر `java.security.Principal` است، ولی مدل عملی چهار تکه دارد:

| بخش | پرسش | بعد از موفقیت معمولاً |
|-----|------|------------------------|
| Principal | که هست؟ | نام کاربری، `UserDetails`، یا `Jwt` |
| Credentials | با چه چیزی ثابت شد؟ | پاک می‌شود (`null`) تا در Session نماند |
| Authorities | چه اختیارهایی دارد؟ | مجموعهٔ `GrantedAuthority` |
| authenticated | آیا Provider این شیء را پذیرفته؟ | `true` |

Principal «نام شخص داخل سیستم» است، نه لزوماً Entity جدول کاربر. اگر Entity را مستقیم Principal کنید، رمز، ارتباط Lazy و فیلدهای داخلی وارد Session یا JSON می‌شوند. یک شیء کوچک و پایدار (شناسه، نام، اختیارها) Principal بهتری است.

```java
Authentication auth = SecurityContextHolder.getContext().getAuthentication();
String name = auth.getName();                 // از Principal
Object who = auth.getPrincipal();             // UserDetails یا Jwt یا String
Collection<? extends GrantedAuthority> rights = auth.getAuthorities();
```

`getName()` قرارداد `Principal.getName()` است. برای JWT اغلب `sub` (subject) است، نه حتماً ایمیل.

---

## ۲.۲ UserDetails در برابر Authentication

`UserDetails` رکورد کاربر در لحظهٔ بررسی رمز است: نام، رمزِ کدشده، اختیارها، و وضعیت حساب (فعال، قفل، انقضای حساب، انقضای رمز). `UserDetailsService` همین را از Store می‌خواند (فصل ۹).

`Authentication` شیء چرخهٔ Request است. قبل از بررسی، Credential خام دارد و authenticated نیست. بعد از `DaoAuthenticationProvider`:

1. `UserDetails` بار می‌شود.
2. وضعیت حساب چک می‌شود.
3. `PasswordEncoder.matches` رمز خام را با هش مقایسه می‌کند (فصل ۱۰).
4. یک Token جدید با Principal و Authorities و بدون رمز خام ساخته می‌شود.

پس `UserDetails` ورودیِ بررسی است؛ `Authentication` خروجیِ قابل‌نگهداری در `SecurityContext` است. در حالت Session، همین خروجی در Session می‌ماند و هر Request بعدی دوباره رمز را چک نمی‌کند، مگر استراتژی شما چیز دیگری بگوید.

---

## ۲.۳ Authority، Role و Scope

`GrantedAuthority` یک رشتهٔ اختیار است. معنی را پیشوند و صادرکننده می‌سازند، نه کلاس جدا برای هر نوع.

| قرارداد | نمونه در Authority | بررسی روزمره |
|---------|---------------------|--------------|
| Role داخلی برنامه | `ROLE_ADMIN` | `hasRole("ADMIN")` پیشوند را خودش اضافه می‌کند |
| Scope در OAuth2 / JWT | `SCOPE_orders.read` | `hasAuthority("SCOPE_orders.read")` |
| اختیار ریز دامنه | `invoice:approve` | `hasAuthority("invoice:approve")` |

`hasRole("ADMIN")` به‌دنبال `ROLE_ADMIN` می‌گردد. اگر در Store فقط `ADMIN` ذخیره کنید، قانون URL رد می‌کند در حالی که «نقش را داده‌اید». `User.builder().roles("ADMIN")` پیشوند را می‌گذارد؛ `.authorities("ADMIN")` نمی‌گذارد.

Scope (محدوده) قولِ یک Token است: این دسترسی برای همین صدور مجاز است. Role (نقش) اغلب عضویت پایدار کاربر در برنامه است. یک کاربر `ROLE_ADMIN` می‌تواند توکنی با Scope محدود `orders.read` بگیرد. Authorization باید همان چیزی را ببیند که برای این Request صادر شده، نه فقط نقش حساب در دیتابیس.

---

## ۲.۴ از کجا روی Request می‌آید؟

مسیر هویت تا Principal:

```text
Credential روی Request (فرم، Basic، Bearer)
  → Authentication Filter
  → AuthenticationManager
  → Principal + Authorities
  → SecurityContext روی Thread همین Request
  → AuthorizationFilter و بعد Controller
```

Principal را از Body کسب‌وکار نخوانید. فیلد JSON به نام `userId` که Client فرستاده، ادعا است نه هویت. هویت از Filter و Context می‌آید. در متد، شناسه را با `authentication.getName()` یا یک Principal خودتان مقایسه کنید.

برای JWT، Principal اغلب خود `Jwt` است و Authorities از Claim (ادعا)هایی مثل `scope` یا `roles` ساخته می‌شوند (فصل ۱۵ و ۱۶). در آن حالت `UserDetailsService` روی هر Request لازم نیست، مگر بخواهید هر بار وضعیت حساب را از دیتابیس تازه کنید.

---

## ۲.۵ وضعیت حساب بخشی از هویت است

پرچم‌های `UserDetails` هنوز Authentication هستند، نه Authorization:

- حساب غیرفعال یا قفل: ورود رد می‌شود.
- رمز منقضی: Credential دیگر معتبر نیست.
- حساب منقضی: هویت قابل قبول نیست.

این‌ها `AuthenticationException` می‌سازند. کاربرِ فعالِ بدون Role مناسب، Authentication موفق و Authorization ناموفق است. اگر این دو را در یک پیام «دسترسی ندارید» قاطی کنید، هم عیب‌یابی و هم قرارداد Client خراب می‌شود.

---

## ۲.۶ دام‌های رایج

- برگرداندن Principal در REST طوری که `password` هنوز داخل `User` باشد. حتی هش، دادهٔ حساس است.
- تکیه بر `getAuthorities()` بعد از اینکه یک Filter دیگر Context را عوض یا پاک کرده باشد. فقط همان Thread و همان بازهٔ Request معتبر است (فصل ۴).
- اختراع Role داخل Controller از روی پارامتر. Authority باید از Provider، JWT Converter، یا ذخیرهٔ معتبر بیاید.
- فرض اینکه Anonymous یعنی `authentication == null`. فیلتر Anonymous یک Principal با نام `anonymousUser` و Authority به شکل `ROLE_ANONYMOUS` می‌گذارد.

---

## ۲.۷ آزمایش فکری

خروجی Provider این است: Principal یک رکورد با `id=42`، Credentials برابر `null`، Authorities شامل `ROLE_USER` و `invoice:read`، authenticated برابر true.

1. آیا رمز هنوز در Session خواهد ماند؟
2. `hasRole("USER")` قبول است؟
3. `hasRole("invoice:read")` قبول است؟
4. اگر Controller همان Entity دیتابیس را به‌عنوان Principal در JSON برگرداند چه می‌شود؟

پاسخ نمونه: ۱ خیر، اگر پاک‌سازی Credential انجام شده باشد؛ ۲ بله؛ ۳ خیر، چون `hasRole` پیشوند `ROLE_` می‌خواهد و این یکی Authority خام است؛ ۴ ریسک نشت فیلد داخلی. DTO جدا برگردانید.

---

## ۲.۸ جمع‌بندی

هویت Request یک شیء است نه یک رشتهٔ جادویی: که، با چه گواهی‌ای، با چه اختیارهایی، و آیا پذیرفته شده است. Authorization فقط بخش اختیار و پرچم پذیرش را مصرف می‌کند.

ادامهٔ مسیر Filter در [spring-boot](../spring-boot/00-README.md) و تصویر کامل Request در [java-backend](../java-backend/00-README.md) است. فصل بعد خودِ زنجیره را از دید ورود Request باز می‌کند.

---

[← قبلی](01-authentication-vs-authorization.md) | [فهرست](00-README.md) | [بعدی →](03-securityfilterchain-from-request-view.md)
