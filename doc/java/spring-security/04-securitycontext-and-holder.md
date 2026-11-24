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

# ۴. SecurityContext (بافت امنیت) و SecurityContextHolder

**هدف یادگیری:** بدانید هویت پذیرفته‌شده در طول Request کجا می‌ماند، چه کسی آن را روی Thread می‌گذارد، چه کسی برمی‌دارد، و چرا Thread دیگر آن را نمی‌بیند.

**پیش‌نیاز:** [فصل ۲](02-principal-authority-and-identity-model.md) و [فصل ۳](03-securityfilterchain-from-request-view.md). مدل Thread درخواست در [java-backend](../java-backend/00-README.md) و [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** می‌توانید بگویید برای یک Request معمولی Context کی پر و کی خالی می‌شود، و برای `@Async` چرا `getAuthentication()` ناگهان `null` است.

---

## ۴.۱ دو شیء که یکی دیده می‌شوند

| شیء | نقش |
|-----|-----|
| `SecurityContext` | جعبهٔ کوچک؛ معمولاً فقط یک `Authentication` را نگه می‌دارد |
| `SecurityContextHolder` | قفسهٔ Thread-local که جعبه را برای «همین Thread» در دسترس می‌گذارد |
| `SecurityContextRepository` | محل ماندگار بین Requestها؛ پیش‌فرض Session است، در حالت Stateless خالی است |

Filterها و Controller جعبه را از Holder می‌خوانند. Repository تصمیم می‌گیرد جعبه بعد از پایان Request در Session بماند یا نه. خودِ Holder حافظهٔ بلندمدت نیست.

استراتژی پیش‌فرض `MODE_THREADLOCAL` است. `MODE_INHERITABLETHREADLOCAL` به Thread فرزند ارث می‌دهد و برای Thread Pool خطرناک است، چون هویت ممکن است به کار بی‌ربط بعدی نشت کند. `MODE_GLOBAL` مال JVM تک‌کاربرهٔ محلی است، نه سرور.

---

## ۴.۲ چرخه روی یک Request

در Spring Security 6 فیلتر مسئول این کار `SecurityContextHolderFilter` است (جایگزین `SecurityContextPersistenceFilter`):

```text
شروع Request روی Thread استخر
  → Repository بار می‌کند (مثلاً از HttpSession) یا Context خالی می‌ماند
  → Holder.setContext(...)
  → فیلترهای Authentication در صورت نیاز Authentication را عوض می‌کنند
  → Authorization و Controller همان را می‌خوانند
  → Repository در صورت نیاز ذخیره می‌کند
  → Holder.clearContext()  تا Thread بعدی وارث نشود
```

خواندن در کد دامنه:

```java
Authentication current = SecurityContextHolder.getContext().getAuthentication();
if (current == null || !current.isAuthenticated()) {
    // هنوز فیلتر هویت را نگذارشته، یا این Thread همان Thread درخواست نیست
}
```

`getContext()` اگر خالی باشد اغلب یک Context تهی می‌سازد؛ پس null نبودن Context به‌معنی لاگین نیست. ملاک، `Authentication` و معنی authenticated در برابر Anonymous است.

---

## ۴.۳ Session در برابر Stateless

| سیاست | Repository مؤثر | معنای عملی |
|--------|-----------------|------------|
| `IF_REQUIRED` (پیش‌فرض وب) | Session | بعد از لاگین، Request بعدی همان Principal را بدون رمز تازه می‌گیرد |
| `STATELESS` | بدون ذخیره در Session | هر Request باید خودش هویت بسازد (Basic یا Bearer) |
| `NEVER` | Session جدید برای امنیت ساخته نمی‌شود | اگر Session جای دیگری ساخته شده باشد ممکن است هنوز دیده شود |

STATELESS یعنی «هویت را در Session نگذار». در **طول همان Request** هنوز Holder پر است، وگرنه Authorization و Controller کور می‌مانند. پایان Request پاک‌سازی Thread را انجام می‌دهد.

اگر Basic را روشن کنید ولی Stateless نکنید، موفقیت اول ممکن است Session بسازد و Request بعدی بدون Header هم «واردشده» باشد. برای API این غافلگیری امنیتی است (فصل ۸).

---

## ۴.۴ وقتی Thread عوض می‌شود

Holder پیش‌فرض به Thread چسبیده است. این‌ها Context را خودبه‌خود ندارند:

- متد `@Async` روی Executor معمولی؛
- کار زمان‌بندی‌شده؛
- callback بعد از آزاد شدن Thread درخواست؛
- کلاینت واکنشی که ادامهٔ کار را روی Thread دیگر می‌برد.

برای `@Async` باید Executor را با `DelegatingSecurityContextAsyncTaskExecutor` بپیچید تا Context موقع submit کپی شود. کپی، همان شیء زندهٔ قابل‌تغییر سراسری نیست؛ عکسِ لحظهٔ ارسال است.

Virtual Thread (رشتهٔ مجازی) هنوز جای Thread-local را عوض نمی‌کند: هر Task مجازی Holder خودش را دارد. ارث‌بری خودکار از Carrier Thread فرض نکنید.

در بلوک `try/finally` اگر خودتان `setContext` می‌کنید، `clearContext` اجباری است. فراموش کردنش در استخر Thread یعنی Request بعدی ممکن است با هویت نفر قبلی اجرا شود. فیلتر استاندارد این کار را می‌کند؛ فیلتر ناقص شما نه.

---

## ۴.۵ کی Context را خودمان می‌نویسیم؟

داخل فیلتر احراز هویتِ استاندارد، شما مستقیم Holder را دست نمی‌زنید؛ Provider نتیجه را برمی‌گرداند و فیلتر می‌نویسد. نوشتن دستی وقتی است که یک فیلتر سفارشی توکن را قبول کرده و باید بقیهٔ زنجیره کاربر را ببینند:

```java
UsernamePasswordAuthenticationToken authenticated =
    UsernamePasswordAuthenticationToken.authenticated(principal, null, authorities);
SecurityContext context = SecurityContextHolder.createEmptyContext();
context.setAuthentication(authenticated);
SecurityContextHolder.setContext(context);
```

از سازندهٔ authenticated استفاده کنید تا پرچم پذیرش روشن باشد. Tokenی که با `unauthenticated(...)` ساخته شده برای «لطفاً بررسی کن» است؛ اگر همان را در Holder بگذارید، قانون `authenticated()` رفتار پایدار و قابل‌اعتماد ندارد.

بعد از این نوشتن، `AuthorizationFilter` و `@PreAuthorize` همان Thread را می‌بینند. ذخیره در Session فقط اگر Repository و سیاست Session بگویند انجام می‌شود.

---

## ۴.۶ دام‌های رایج

- خواندن Holder در سازندهٔ Bean یا `@PostConstruct`. آنجا Requestی نیست.
- کش کردن `Authentication` در یک فیلد Singleton. هویت نفر اول به همه قرض داده می‌شود.
- فرض اینکه پاک کردن Holder یعنی Logout کامل. Logout باید Session، Cookie و توکن سمت مخزن را هم تمام کند (فصل ۷).
- تست بدون `SecurityContextHolder.clearContext()` در `@AfterEach` و آلودگی تست بعدی.

---

## ۴.۷ آزمایش فکری

لاگین فرم موفق بوده و Session پر است. سپس:

1. Request دوم همان مرورگر به `/api/me` روی Thread استخر می‌آید.
2. Service متد `@Async` را بدون Executor امنیتی صدا می‌زند.
3. سیاست را STATELESS می‌کنید ولی هنوز انتظار دارید Cookie نشست کاربر را نگه دارد.

هر مورد Context را کجا دارد؟

پاسخ نمونه: ۱ فیلتر از Session به Holder همان Thread کپی می‌کند؛ ۲ متد async معمولاً خالی است؛ ۳ با STATELESS امنیت Session جدید نمی‌سازد و هویت قبلی Security از این مسیر برنمی‌گردد. باید Bearer یا سیاست Session را عمدی انتخاب کنید، نه هر دو را نیمه‌کاره.

---

## ۴.۸ جمع‌بندی

`SecurityContext` هویتِ همین کار است، Holder قفسهٔ Thread است، و Repository تصمیم ماندگاری بین Requestها را می‌گیرد. پایان Request باید قفسه را خالی کند.

این Thread همان Thread پردازش در [spring-boot](../spring-boot/00-README.md) است و عمرش در نقشهٔ [java-backend](../java-backend/00-README.md) دیده می‌شود. فصل بعد خروجی شکست همین مسیر را به ۴۰۱ و ۴۰۳ وصل می‌کند.

---

[← قبلی](03-securityfilterchain-from-request-view.md) | [فهرست](00-README.md) | [بعدی →](05-401-vs-403-and-error-contract.md)
