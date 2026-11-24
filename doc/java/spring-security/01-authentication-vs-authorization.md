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

# ۱. Authentication (احراز هویت) در برابر Authorization (مجوزدهی)

**هدف یادگیری:** روی یک Request (درخواست) دو تصمیم جدا را نام ببرید: «این فراخواننده کیست؟» و «به این کار اجازه دارد؟». بدانید هر تصمیم در کجای SecurityFilterChain (زنجیرهٔ فیلتر امنیتی) می‌نشیند.

**پیش‌نیاز:** مسیر HTTP تا DispatcherServlet در [spring-boot](../spring-boot/00-README.md) و چرخهٔ Request در [java-backend](../java-backend/00-README.md). دانستن Status Code (کد وضعیت) ۴۰۱ و ۴۰۳ در حد نام.

**خروجی پایان فصل:** برای یک تماس API می‌گویید شکست از Authentication (احراز هویت) است یا از Authorization (مجوزدهی)، و نتیجه را به فیلتر درست نسبت می‌دهید.

---

## ۱.۱ دو سؤال، دو شیء، دو استثنا

هر Request محافظت‌شده قبل از Controller دو سؤال می‌بیند:

| سؤال | نام | خروجی موفق | استثنای شکست |
|------|-----|------------|----------------|
| کیست؟ | Authentication | شیء `Authentication` با `authenticated=true` | `AuthenticationException` |
| اجازه دارد؟ | Authorization | ادامهٔ زنجیره | `AccessDeniedException` |

این دو را یکی نکنید. رمز اشتباه یعنی هویت ثابت نشد. رمز درست با Role (نقش) ناکافی یعنی هویت هست و مجوز نیست. قرارداد HTTP این تفاوت را در فصل ۵ باز می‌کند؛ اینجا فقط مرز مفهومی است.

> Annotationهایی مثل `@PreAuthorize` Authorization هستند. تا وقتی هویت داخل `SecurityContext` ننشسته باشد، آن عبارت چیزی برای ارزیابی ندارد.

---

## ۱.۲ جایگاه در چرخهٔ Request

```text
HTTP Request
  → FilterChainProxy (انتخاب یک SecurityFilterChain)
  → فیلترهای Authentication (ساخت یا رد هویت)
  → SecurityContextHolder (نگهداری روی Thread)
  → AuthorizationFilter (تصمیم اجازه)
  → DispatcherServlet / Controller
  → پاک شدن Context در پایان Request
```

Authentication زودتر از Authorization اجرا می‌شود. اگر فیلتر احراز هویت شکست را همان‌جا به پاسخ تبدیل کند، Authorization اصلاً اجرا نمی‌شود. اگر هویت پذیرفته شود و قانون URL یا متد رد کند، پاسخ از مسیر Authorization می‌آید.

جزئیات ترتیب Filter (فیلتر) در [فصل ۳](03-securityfilterchain-from-request-view.md) است. اینجا کافی است بدانید Controller نقطهٔ شروع امنیت نیست؛ نقطهٔ بعد از آن است.

---

## ۱.۳ چهار نمونه روی `GET /api/orders`

فرض: این URL فقط برای `ROLE_USER` است و رمز در User Store (مخزن کاربر) چک می‌شود.

| فراخواننده | Authentication | Authorization | نتیجهٔ مفهومی |
|------------|----------------|---------------|----------------|
| بدون Credential (گواهی) | هویت کامل نیست؛ اغلب Anonymous | قانون «باید کاربر باشد» رد می‌شود | ورود لازم است |
| رمز اشتباه | `AuthenticationException` | اجرا نمی‌شود | هویت رد شد |
| کاربر معتبر بدون Role | هویت پذیرفته | `AccessDeniedException` | اجازه نیست |
| کاربر با `ROLE_USER` | هویت پذیرفته | اجازه | Controller اجرا می‌شود |

AnonymousAuthenticationToken هنوز یک `Authentication` است، ولی «کاربر واردشده» نیست. Spring Security با این تمایز تصمیم می‌گیرد به جای ردِ خام، نقطهٔ ورود (Login یا `WWW-Authenticate`) را نشان بدهد. این رفتار در فصل ۵ دقیق می‌شود.

---

## ۱.۴ چه کسی تصمیم را می‌گیرد؟

در Spring Security 6 (همراه Spring Boot 3) دو قرارداد اصلی دارید:

- `AuthenticationManager` و `AuthenticationProvider`: Credential را می‌گیرند و `Authentication` احراز‌شده برمی‌گردانند. نمونهٔ روزمره `DaoAuthenticationProvider` است که `UserDetailsService` و `PasswordEncoder` را صدا می‌زند (فصل ۹ و ۱۰).
- `AuthorizationManager`: بعد از وجود هویت، برای یک Request یا یک فراخوانی متد `AuthorizationDecision` می‌سازد. `AuthorizationFilter` برای URL از همین قرارداد استفاده می‌کند. Method Security (امنیت متد) در فصل ۱۲ همان خانواده است، ولی داخل Proxy متد، نه داخل Filter.

```java
Authentication request = UsernamePasswordAuthenticationToken.unauthenticated(username, rawPassword);
Authentication result = authenticationManager.authenticate(request);
// result.isAuthenticated() == true و authorities پر شده است
```

`unauthenticated` یعنی «لطفاً بررسی کن». نسخهٔ احراز‌شده را Provider می‌سازد؛ شما با `new UsernamePasswordAuthenticationToken(principal, null, authorities)` فقط وقتی هویت را از یک منبع معتبر خواندید می‌سازید، نه از روی ورودی خام Client (کلاینت).

---

## ۱.۵ کجا کدام تصمیم را بگذارید؟

| محل | مناسب برای | نامناسب برای |
|-----|------------|----------------|
| قانون URL در `SecurityFilterChain` | مرز درشت: عمومی، لاگین، ادمین | مالکیت یک رکورد خاص |
| `@PreAuthorize` روی متد | نقش، Scope (محدوده)، یا مقایسه با آرگومان | جایگزین کل قفل URL |
| کد داخل Service | قاعدهٔ دامنه که به دادهٔ تراکنش نیاز دارد | تکرار `hasRole` که فریم‌ورک بلد است |

URL زود رد می‌کند و ارزان است. متد نزدیک دامنه است. هر دو Authorization هستند و هر دو به Authentication قبلی وابسته‌اند. قفل فقط داخل `if` در Controller، بدون Filter، یعنی مسیرهای دیگر (Actuator، فایل استاتیک، Mapping دوم) فراموش می‌شوند.

---

## ۱.۶ دام‌های رایج

- گفتن «Unauthorized» برای هر دو شکست. در HTTP، ۴۰۱ یعنی هویت قابل قبول نیست و ۴۰۳ یعنی هویت هست ولی عمل ممنوع است.
- انتظار اینکه `@PreAuthorize` بدون `@EnableMethodSecurity` کاری بکند. Annotation تنها، بدون فعال‌سازی AOP، بی‌اثر است (فصل ۱۲).
- ساختن `Authentication` احراز‌شده از Header دلخواه `X-User` بدون امضا یا Token (توکن) معتبر. این دور زدن Authentication است، نه پیکربندی.
- مخلوط کردن Role و Scope در یک واژه. هر دو `GrantedAuthority` هستند، ولی پیشوند و صادرکننده فرق دارد (فصل ۲ و ۱۱).

---

## ۱.۷ آزمایش فکری

یک `POST /api/invoices` با JSON معتبر می‌رسد.

1. Header `Authorization` خالی است.
2. Basic درست است، کاربر `ROLE_AUDITOR` دارد، قانون URL می‌گوید `ROLE_ACCOUNTANT`.
3. Basic درست است، Role درست است، ولی Service می‌بیند شعبهٔ فاکتور مال این کاربر نیست.

برای هر مورد بگویید Authentication است یا Authorization، و آیا Controller باید منطق شعبه را تکرار کند یا قانون مالکیت جای دیگری است.

پاسخ نمونه: ۱ Authentication ناکامل؛ ۲ Authorization در URL؛ ۳ Authorization دامنه بعد از عبور URL. Controller فقط وقتی اجرا می‌شود که ۱ و ۲ رد نشده باشند. قاعدهٔ شعبه یا Method Security است یا کد دامنه، نه یک Filter عمومی.

---

## ۱.۸ جمع‌بندی

Authentication هویت را می‌سازد و در Context می‌گذارد. Authorization با همان هویت اجازه می‌دهد یا رد می‌کند. SecurityFilterChain صحنهٔ هر دو است؛ Controller بعد از این صحنه است.

ستون فقرات همین مسیر در [java-backend](../java-backend/00-README.md) خلاصه شده و Filter نسبت به MVC در [spring-boot](../spring-boot/00-README.md) قرار دارد.

---

[فهرست](00-README.md) | [بعدی →](02-principal-authority-and-identity-model.md)
