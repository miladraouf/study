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

# ۲۳. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مسیر هویت یک Request را در یک برگه بازیابی کنید و واژهٔ انگلیسی را به همان معنی‌ای برگردانید که در فصل‌ها به کار رفته، نه به ترجمهٔ لغوی.

**پیش‌نیاز:** استفاده کنار کار، بعد از فصل‌های ۱ تا ۲۲. جزئیات هر ردیف در فصل خودش است؛ این صفحه جایگزین توضیح نیست.

**خروجی پایان فصل:** در بازبینی یک PR امنیتی، Chain، Status، محل State، و تست را با چک‌لیست پایین علامت می‌زنید.

---

## ۲۳.۱ مسیر فشرده

```text
HTTP Request
  → DelegatingFilterProxy (springSecurityFilterChain)
  → FilterChainProxy یک SecurityFilterChain را انتخاب می‌کند
  → SecurityContextHolderFilter  (بارگذاری و در پایان پاک‌سازی)
  → CorsFilter / CsrfFilter / LogoutFilter
  → فیلتر Authentication (فرم، Basic، Bearer، یا سفارشی)
  → AnonymousAuthenticationFilter اگر هنوز هویتی نیست
  → ExceptionTranslationFilter
  → AuthorizationFilter (URL)
  → DispatcherServlet و @PreAuthorize روی متد
  → clear SecurityContext روی همین Thread
```

اگر هیچ Chain با `securityMatcher` جور نشود، این مسیر اجرا نمی‌شود و Request «باز» است نه «ردشده». اولین Chain منطبق برنده است. داخل Authorization هم اولین `requestMatchers` برنده است.

ستون همین مسیر: [java-backend](../java-backend/00-README.md). نسبت Filter به MVC: [spring-boot](../spring-boot/00-README.md).

---

## ۲۳.۲ تصمیم سریع

| مشاهده | اول نگاه کنید به | فصل |
|--------|-------------------|-----|
| ۵۰۰ به‌جای ۴۰۱ در فیلتر خودتان | جای فیلتر نسبت به `ExceptionTranslationFilter` | ۱۷ و ۵ |
| ۳۰۲ به HTML برای کلاینت API | قاطی بودن Chain فرم و API | ۶ و ۸ |
| ۲۰۰ بدون هیچ Header | ترتیب `permitAll` یا Chain نامنطبق | ۱۱ و ۳ |
| ۲۰۰ با نقش اشتباه در تست | `@WithMockUser` با Authority غیر از تولید، یا نبود `@Import` | ۲۰ |
| کاربر اخراج‌شده هنوز مجاز است | Session کهنه یا JWT تا `exp` | ۴ و ۱۵ و ۱۸ |
| POST فرم ۴۰۳ با رمز درست | CSRF، نه Role | ۱۳ |
| مرورگر خطا دارد و `curl` نه | CORS؛ احراز هویت را عوض نمی‌کند | ۱۴ |
| سرویس داخلی هر `X-User-Id` را قبول می‌کند | نبود اعتبارسنجی روی خود سرویس | ۱۹ |
| Annotation متد هیچ اثری ندارد | `@EnableMethodSecurity` یا صدای داخلی کلاس | ۱۲ |

۴۰۱ یعنی هویت Request قبول نیست (`AuthenticationEntryPoint`). ۴۰۳ یعنی هویت هست و عمل نه (`AccessDeniedHandler`). مهمان روی مسیر بسته معمولاً ۴۰۱ است.

---

## ۲۳.۳ واژه‌نامه

| اصطلاح | معنی در این مجموعه |
|--------|---------------------|
| Authentication | ثابت شدن کیستی؛ خروجی‌اش `Authentication` پذیرفته‌شده |
| Authorization | اجازهٔ عمل بعد از کیستی؛ URL یا متد |
| Principal | «که»؛ نام، `UserDetails` سبک، یا `Jwt` |
| Credentials | گواهی خام؛ بعد از موفقیت نباید در Session بماند |
| GrantedAuthority | رشتهٔ اختیار؛ Role و Scope هر دو از این جنس‌اند |
| `hasRole("ADMIN")` | جست‌وجوی `ROLE_ADMIN` |
| `SCOPE_…` | اختیار آمده از Claim توکن، نه نقش حساب |
| SecurityContext | جعبهٔ `Authentication` برای کار جاری |
| SecurityContextHolder | قفسهٔ Thread-local همان جعبه |
| SecurityFilterChain | فهرست مرتب Filter برای یک الگوی URL |
| FilterChainProxy | انتخاب‌کنندهٔ یک Chain |
| UserDetailsService | خواندن حساب هنگام بررسی رمز، نه لزوماً هر Request |
| PasswordEncoder | `encode` و `matches`؛ مقایسهٔ رشته‌ای رمز ممنوع |
| Session fixation | عوض کردن شناسهٔ نشست بعد از لاگین موفق |
| CSRF | توکن روی متد ناامن وقتی مرورگر Cookie هویت را خودش می‌فرستد |
| CORS | اجازهٔ مرورگر برای مبدأ دیگر؛ مکانیزم احراز هویت نیست |
| JWT | ادعاهای خواندنی با امضا؛ محرمانگی پیش‌فرض ندارد |
| Resource Server | API که Bearer را می‌سنجد و خودش صادرکننده نیست |
| `issuer-uri` | قفل `iss` به‌علاوهٔ محل کشف JWKS |
| `aud` | مخاطب توکن؛ نبودنش یعنی توکن سرویس دیگر هم ممکن است کار کند |
| STATELESS | نساختن Session امنیتی؛ Context فقط تا پایان همان Request |
| `@WithMockUser` | هویت مصنوعی تست؛ رمز و امضا را اثبات نمی‌کند |

---

## ۲۳.۴ انتخاب State

| نیاز | انتخاب | CSRF |
|------|--------|------|
| صفحهٔ مرورگر همان دامنه | Session + فرم | روشن |
| API ماشین‌به‌ماشین ساده | Basic + STATELESS فقط با TLS | خاموش، چون Cookie هویت نیست |
| API با صادرکنندهٔ جدا | Resource Server + JWT کوتاه‌عمر | خاموش اگر توکن در Header است |
| JWT داخل Cookie | مثل نشست، State سمت مرورگر خودکار است | روشن |
| سرویس به سرویس از طرف کاربر | تعویض توکن با `aud` باریک، یا عبور فقط اگر مخاطب درست است | همان قانون محل توکن |

Refresh Token مدرک API روزمره نیست. mTLS هویت فرایند است نه `sub` کاربر.

---

## ۲۳.۵ چک‌لیست بازبینی PR

- [ ] هر URL حساس یا در Chain هست یا عمداً `permitAll` با مسیر دقیق است
- [ ] `anyRequest` آخرین قانون است
- [ ] Chain فرم و API اگر هر دو هست جدا هستند
- [ ] ۴۰۱ و ۴۰۳ در تست MockMvc جدا شده‌اند
- [ ] CSRF با محل واقعی هویت جور است
- [ ] CORS فهرست مبدأ دارد
- [ ] Principal بدون رمز و بدون Entity تنبل است
- [ ] `hasRole` با پیشوند ذخیره‌شده یکی است
- [ ] برای JWT، `iss` و `aud` و الگوریتم تحمیلی روشن است
- [ ] فیلتر سفارشی داخل Chain است و شکستش ۴۰۱ مشخص است نه ۵۰۰
- [ ] `@EnableMethodSecurity` اگر Annotation هست وارد Context شده
- [ ] لاگ و Query بدون توکن و رمز است
- [ ] Cookie نشست `HttpOnly` و `Secure` است و fixation خاموش نشده
- [ ] Actuator فراتر از سلامت عمومی نیست

---

## ۲۳.۶ چک‌لیست حادثه

1. Request کدام Chain را دیده؟ اگر هیچ‌کدام، مسئله مجوز نیست.
2. روی همان Thread، `Authentication` تهی است، Anonymous است، یا پذیرفته‌شده؟
3. شکست از `AuthenticationException` است یا `AccessDeniedException`؟
4. State کجاست: Session، Bearer این Request، یا Header جعل‌شدنی؟
5. آخرین تغییر `requestMatchers` یا `@EnableMethodSecurity` چه بود؟
6. آیا توکن در لاگ این حادثه تکرار شده و باید ابطال شود؟

تا گام ۲ را ننوشته‌اید، Role را در دیتابیس عوض نکنید؛ ممکن است Context اصلاً به آن نقش نرسیده باشد.

---

## ۲۳.۷ مرز مجموعه

داخل این راهنما: چرخهٔ هویت تا Context و مجوز URL/متد.

عمداً جای دیگر:

- ریاضیات امضا و هش: [cryptography](../../security/cryptography/00-README.md)
- بالا آوردن MVC و Actuator: [spring-boot](../spring-boot/00-README.md)
- لایهٔ شبکه و سرویس: [java-backend](../java-backend/00-README.md) و [microservices](../../architecture/microservices/00-README.md)
- ساخت محصول IdP، دور زدن کنترل، و Exploit: خارج از دامنه

---

## ۲۳.۸ جمع‌بندی

هویت Request یک شیء روی یک Thread است که یک Chain، قبل از Controller، از روی مدرک می‌سازد و بعد از مجوز یا رد، همان Thread را خالی می‌کند. هر حادثه را با «کدام Chain، کدام Authentication، کدام Status» شروع کنید.

[← قبلی](22-hands-on-labs-and-expert-projects.md) | [فهرست](00-README.md)
