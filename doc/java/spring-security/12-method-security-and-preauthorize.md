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

# ۱۲. Method Security (امنیت متد) و `@PreAuthorize`

**هدف یادگیری:** بعد از عبور قانون URL، اجازه را روی خود متد سرویس اعمال کنید، Expression را به Principal و آرگومان وصل کنید، و بدانید فراخوانی داخلیِ همان کلاس این لایه را دور می‌زند.

**پیش‌نیاز:** تفاوت URL و متد در [فصل ۱](01-authentication-vs-authorization.md) و رشتهٔ Role/Authority در [فصل ۱۱](11-url-authorization-roles-authorities.md). پروکسی Bean در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** `@EnableMethodSecurity` را روشن می‌کنید، یک `@PreAuthorize` با نقش و یک Expression با مالکیت آرگومان می‌نویسید، و موردی که پروکسی در آن اجرا نمی‌شود را نام می‌برید.

---

## ۱۲.۱ چرخه: Filter تمام شده، پروکسی متد تازه شروع می‌شود

`AuthorizationFilter` فقط Request را دیده است. وقتی Controller سرویس را صدا می‌زند، اگر Method Security روشن باشد، یک پروکسی (یا اینترسپتور) قبل از بدنهٔ متد Expression را ارزیابی می‌کند.

```text
AuthorizationFilter  اجازهٔ درشت URL
  → Controller
  → پروکسی سرویس
      @PreAuthorize   قبل از بدنه؛ شکست = AccessDeniedException
      بدنهٔ متد
      @PostAuthorize  بعد از بازگشت؛ می‌تواند نتیجه را رد کند
  → اگر رد شود و پاسخ هنوز نوشته نشده باشد: ۴۰۳
```

این هنوز Authorization است. بدون Authentication داخل `SecurityContext`، Expression چیزی برای `hasRole` ندارد. فعال‌سازی سراسری:

```java
@Configuration
@EnableMethodSecurity
public class MethodSecurityConfig {
}
```

در Spring Security 6، `@EnableMethodSecurity` پیش‌فرض `@PreAuthorize` و `@PostAuthorize` را روشن می‌کند. `@EnableGlobalMethodSecurity` مدل قدیمی است؛ در کد تازه همان Annotation جدید را بگذارید. `@Secured` و `@RolesAllowed` را فقط با پرچم صریح (`securedEnabled`، `jsr250Enabled`) روشن کنید تا دو سبک موازی تصادفی نداشته باشید.

---

## ۱۲.۲ Expression چه چیزهایی را می‌بیند؟

| عبارت | معنی |
|--------|------|
| `hasRole('ADMIN')` | `ROLE_ADMIN` در Context همین Thread |
| `hasAuthority('invoice:approve')` | همان رشته، بدون پیشوند اضافه |
| `authentication.name` | نام Principal |
| `#orderId == authentication.principal.accountId` | آرگومان متد در برابر هویت |
| `permitAll` / `denyAll` | باز یا بستهٔ صریح روی این متد |

نام آرگومان باید در bytecode بماند (پارامتر کامپایلر). اگر `#orderId` خالی است، یا نام را با `@P("orderId")` ثابت کنید یا Expression را به فیلد شیء آرگومان وصل کنید.

```java
@PreAuthorize("hasAuthority('invoice:approve') and #command.branchId == principal.branchId")
public Invoice approve(ApproveCommand command) {
    return invoices.approve(command);
}
```

`principal` در این Expression همان شیء Principal است. اگر Principal شما `User` استاندارد باشد، `branchId` ندارد و Expression در زمان اجرا خطا می‌شود. Principal را در فصل ۹ کوچک و پایدار طراحی کنید تا متد امنیتی به موجودیت تنبل JPA وصل نباشد.

شکست Expression یعنی `AccessDeniedException`، نه `AuthenticationException`. کلاینت واردشده ۴۰۳ می‌گیرد. Expression شکسته به‌خاطر نام اشتباه آرگومان هم اغلب به رد دسترسی یا خطای سرور تبدیل می‌شود؛ آن را با آزمون هر دو حالت (مجاز و غیرمجاز) ثابت کنید.

---

## ۱۲.۳ `@PostAuthorize` و فیلتر مجموعه

`@PreAuthorize` قبل از بار کردن کار سنگین بهتر است: اگر نقش کافی نیست، به پایگاه نروید. `@PostAuthorize` وقتی لازم است که مالک فقط بعد از خواندن رکورد معلوم شود.

```java
@PostAuthorize("returnObject.owner == authentication.name")
public Order get(long id) {
    return orders.findById(id).orElseThrow();
}
```

بدنه اجرا شده است. اثر جانبی، نامه، یا کسر موجودی را داخل متدی نگذارید که ممکن است بعد از اجرا رد شود. خواندنِ بدون اثر، کاندیدای Post است؛ فرمانِ تغییر، کاندیدای Pre یا قاعدهٔ صریح داخل همان تراکنش است.

`@PreFilter` و `@PostFilter` روی مجموعه، عنصرها را با `filterObject` نگه می‌دارند یا حذف می‌کنند. فیلتر کردن لیست بزرگ بعد از بار کامل، هزینهٔ پنهان است. اگر قاعده را می‌توان به پرس‌وجو داد، همان‌جا محدود کنید و Method Security را برای نقطهٔ ورود نگه دارید.

---

## ۱۲.۴ پروکسی فقط تماس از بیرون را می‌بیند

Spring Security متد را با AOP (برنامه‌نویسی جنبه‌گرا) می‌پیچد. شرط‌ها:

- شیء باید Bean باشد، نه `new` دستی.
- متد عمومی باشد.
- تماس از Bean دیگر بیاید.

`this.approve(...)` داخل همان کلاس پروکسی را رد می‌کند و Expression اجرا نمی‌شود. این شایع‌ترین «چرا روی تست دستی کار می‌کند و از متد همسایه نه» است. یا متد حساس را فقط از بیرون صدا بزنید، یا منطق حساس را در Bean جدا بگذارید.

`final` بودن کلاس یا متد در حالت پروکسی JDK/CGLIB مانع بافتن می‌شود. اگر امنیت متد «گاهی» کار می‌کند، اول خود-فراخوانی و `final` را نگاه کنید، بعد Expression را.

ترتیب با `@Transactional`: رد دسترسی باید قبل از کار دامنه باشد. هر دو Annotation اگر روی یک متد Bean باشند، از بیرون هر دو اینترسپتور دیده می‌شوند. خود-فراخوانی هر دو را با هم دور می‌زند. آزمون را از لایهٔ HTTP یا از Bean دیگر بنویسید، نه با صدا زدن متد خصوصی.

---

## ۱۲.۵ URL و متد دو در هستند

| در | سوال | مثال |
|----|------|------|
| URL | آیا این نوع فراخواننده به این خانواده مسیر می‌رسد؟ | `POST /api/invoices/**` با `invoice:create` |
| متد | آیا این Principal روی این آرگومان حق این عمل را دارد؟ | شعبهٔ فرمان برابر شعبهٔ کاربر |

بستن فقط متد، یک Mapping دوم یا یک Job داخلی را که همان Bean را از مسیر دیگر صدا بزند بی‌حفاظ می‌گذارد اگر آن مسیر URL باز باشد و از بیرون پروکسی را نزند. بستن فقط URL، شناسهٔ رکورد دیگران را جدا نمی‌کند. هر دو را برای عمل حساس بگذارید: URL جمع را محدود کند، متد نمونه را.

Method Security جایگزین Filter احراز هویت نیست. `@PreAuthorize` توکن را اعتبارسنجی نمی‌کند؛ فرض می‌کند Filter قبلاً Context را پر کرده است.

---

## ۱۲.۶ دام‌های رایج

- نوشتن `@PreAuthorize` بدون `@EnableMethodSecurity` و فرض فعال بودن.
- Expression با `hasRole('ROLE_ADMIN')` که در عمل به‌دنبال `ROLE_ROLE_ADMIN` می‌گردد.
- برگرداندن موجودیت دارای فیلد حساس از متدی که فقط با `@PostFilter` روی یک لیست دیگر محافظت شده است.
- تکیه بر امنیت متد در Controllerی که Mappingهای کمکی بدون Annotation دارد.
- انتظار دیدن `AccessDeniedException` داخل خود متد. استثنا قبل از ورود به بدنه پرتاب می‌شود.

---

## ۱۲.۷ آزمایش فکری

`GET /api/orders/**` برای هر کاربر واردشده باز است. متد `OrderService.get` با `@PostAuthorize` مالک را چک می‌کند. سه تماس:

1. Controller متد سرویس را از Bean تزریق‌شده صدا می‌زند و مالک یکی نیست.
2. متد دیگری در `OrderService` با `this.get(id)` همان کار را می‌کند.
3. نقش URL را به `ORDER_READER` عوض می‌کنید ولی Expression هنوز `hasRole('ADMIN')` روی متد نوشتن است و کاربر فقط خواننده است.

کدام در ۴۰۳ متد است و کدام هرگز Expression را اجرا نمی‌کند؟

پاسخ نمونه: ۱ رد Post و ۴۰۳. ۲ پروکسی حذف شده و مالک چک نمی‌شود؛ این نقص طراحی است. ۳ اگر URL نوشتن را جدا بسته باشید ۴۰۳ از Filter می‌آید و متد اجرا نمی‌شود؛ اگر URL هنوز باز باشد، Expression متد کاربر خواننده را رد می‌کند. مورد ۲ را با Bean جدا ببندید.

---

## ۱۲.۸ جمع‌بندی

`@PreAuthorize` قبل از بدنه و `@PostAuthorize` بعد از بازگشت، روی پروکسی Bean تصمیم می‌گیرند. آرگومان و Principal در Expression هست؛ تماس داخلی `this` نیست. URL خانواده را می‌بندد و متد نمونه را.

جای این پروکسی در چرخهٔ Bean در [spring-boot](../spring-boot/00-README.md) است و نسبت آن به بقیهٔ Request در [java-backend](../java-backend/00-README.md). فصل بعد توکن CSRF را برای وقتی که هویت در Cookie است توضیح می‌دهد.

---

[← قبلی](11-url-authorization-roles-authorities.md) | [فهرست](00-README.md) | [بعدی →](13-csrf-when-and-token-lifecycle.md)
