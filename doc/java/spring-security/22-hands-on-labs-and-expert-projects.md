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

# ۲۲. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مسیر هویت Request را با دست از Filter تا Status ببندید. هر آزمایش یک مشاهدهٔ مشخص دارد، نه فقط «بالا آمد».

**پیش‌نیاز:** فصل‌های ۱ تا ۲۱. محیط: JDK 17+، Spring Boot 3، `spring-boot-starter-security`. ستون اجرا در [java-backend](../java-backend/00-README.md) و بالا آوردن وب در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** شش آزمایش کوتاه را انجام داده‌اید و یک API سفارش با URL، متد، تست MockMvc و چک‌لیست انتشار دارید.

---

## ۲۲.۱ آزمایش ۱: Chain پیش‌فرض را ببینید

یک پروژهٔ وب خالی با Starter Security بالا بیاورید و هیچ `SecurityFilterChain` ننویسید.

1. لاگ را برای رمز تولیدشده بخوانید.
2. `GET /` را بدون Cookie بزنید و ببینید ۳۰۲ به `/login` است یا ۴۰۱.
3. یک Bean `SecurityFilterChain` با `permitAll` فقط برای `/actuator/health` و `anyRequest().authenticated()` بگذارید.
4. سلامت باید ۲۰۰ باشد و یک مسیر ساختگی ۴۰۱ یا ریدایرکت ورود.

مشاهده: تا وقتی Bean خودتان را نساخته‌اید، سیاست مال Boot است نه مال شما. رمز لاگ را در هیچ فایل پیکربندی کپی نکنید.

---

## ۲۲.۲ آزمایش ۲: فرم، شناسهٔ نشست، Logout

Chain فرم فصل ۷ را با یک کاربر در حافظه بسازید.

1. `GET /login` و مقدار `JSESSIONID` را یادداشت کنید.
2. POST موفق لاگین. شناسه باید عوض شده باشد (فصل ۱۸).
3. یک URL محافظت‌شده با Cookie جدید باید ۲۰۰ باشد و با شناسهٔ قدیمی نه.
4. POST خروج با توکن CSRF. درخواست بعدی همان کار باید دوباره ورود بخواهد.

اگر شناسه عوض نشد، `sessionFixation().none()` جایی مانده است. اگر خروج ۴۰۳ داد، CSRF را از تست حذف کرده‌اید نه اینکه نقش کم باشد.

---

## ۲۲.۳ آزمایش ۳: Basic بدون Session

Chain جدا با `securityMatcher("/api/**")`، HTTP Basic، و `STATELESS`.

1. بدون Header: ۴۰۱ و `WWW-Authenticate: Basic`.
2. رمز غلط: ۴۰۱ با همان شکل بدنه، بدون جملهٔ «کاربر وجود ندارد».
3. رمز درست: ۲۰۰. در پاسخ `Set-Cookie` نشست امنیتی نباید بیاید.
4. درخواست بعدی بدون Header دوباره ۴۰۱ است، نه ۲۰۰ از Session نیمه‌کاره.

کاربر با Role ناکافی روی `/api/admin` باید ۴۰۳ باشد. اگر ۴۰۱ دیدید، هنوز Anonymous هستید یا Chain اشتباه انتخاب شده (فصل ۳ و ۵).

---

## ۲۲.۴ آزمایش ۴: ترتیب Match و متد

1. عمداً `requestMatchers("/api/**").permitAll()` را قبل از `/api/admin/**` بگذارید و ۲۰۰ بی‌هویت را ببینید.
2. ترتیب را عوض کنید و ۴۰۱/۴۰۳ را پس بگیرید.
3. `@EnableMethodSecurity` و `@PreAuthorize("hasRole('ADMIN')")` روی متد لغو.
4. کاربر USER که از URL رد می‌شود باید روی متد ۴۰۳ بگیرد.
5. متد را از داخل همان کلاس صدا بزنید و ببینید پروکسی دور زده می‌شود (فصل ۱۲). این را به‌عنوان محدودیت بنویسید، نه به‌عنوان ویژگی.

---

## ۲۲.۵ آزمایش ۵: CSRF در برابر Bearer

دو Chain:

- وب با فرم و CSRF روشن؛
- `/api/**` با JWT یا Basic و CSRF خاموش و Stateless.

1. POST فرم بدون `_csrf` باید ۴۰۳ CSRF باشد، نه ۴۰۱ رمز.
2. POST API بدون Cookie و با Basic درست باید از CSRF رد شود.
3. اگر JWT را در Cookie گذاشتید، آزمایش ۱ را دوباره برای آن Cookie انجام دهید؛ انتظار این است که CSRF لازم شود (فصل ۱۳ و ۱۵).

CORS را با مبدأ `https://app.example.test` محدود کنید. Preflight از مبدأ دیگر نباید `Access-Control-Allow-Origin` بازتابی با Credential بدهد (فصل ۱۴).

---

## ۲۲.۶ آزمایش ۶: Resource Server آزمایشی

`spring-boot-starter-oauth2-resource-server` و تست `jwt()` از فصل ۲۰، بدون Issuer واقعی:

1. بدون توکن: ۴۰۱.
2. `jwt()` با `scope=orders.read`: قانون `SCOPE_orders.read` باید ۲۰۰ شود.
3. همان توکن با Scope دیگر: ۴۰۳.
4. یک Decoder آزمایشی با `aud` غلط: ۴۰۱، نه ۴۰۳.

اگر مورد ۴ را با `@WithMockUser` جایگزین کنید، آزمایش مخاطب را انجام نداده‌اید. نام تست را همان چیزی بگذارید که واقعاً اجرا می‌شود.

---

## ۲۲.۷ پروژهٔ Expert: سفارش

یک سرویس سفارش با این قرارداد هویت:

| مسیر | مدرک | نتیجهٔ غلط |
|------|------|------------|
| `GET /actuator/health` | هیچ | — |
| `GET /api/orders` | Bearer یا Basic با `orders.read` | بدون مدرک ۴۰۱، Scope کم ۴۰۳ |
| `POST /api/orders/{id}/cancel` | همان به‌علاوهٔ مالک بودن یا `orders.cancel` | غیرمالک ۴۰۳ داخل متد |
| صفحهٔ `/admin` اگر هست | Chain جدا با فرم و CSRF | API نباید ۳۰۲ به HTML بدهد |

الزام‌ها:

- `UserDetails` سبک، نه Entity با رمز، داخل Context (فصل ۲ و ۹).
- `PasswordEncoder` واگذارنده، رمز خام فقط در تست محلی (فصل ۱۰).
- دو SecurityFilterChain اگر هم صفحه دارید هم API (فصل ۶).
- MockMvc برای هر سه Status (فصل ۲۰).
- چک‌لیست فصل ۲۱ در README همان پروژه، با موردهای واقعاً انجام‌شده.
- هیچ `X-User-Id` به‌عنوان هویت (فصل ۱۹). اگر «سرویس موجودی» را با یک متد جعلی صدا زدید، یا توکن را عبور ندهید یا بگویید `aud` چرا کافی نیست.

خارج از دامنه: ساخت Exploit، دور زدن فیلتر، و پیاده‌سازی کامل IdP. صدور توکن اگر لازم شد فقط یک کلاس آزمایشی با کلید محلی و عمر یک دقیقه، جدا از Chain اعتبارسنجی.

معیار تمام‌شدن: یک نفر دیگر فقط با تست‌ها بفهمد کدام Request به کدام هویت نیاز دارد، بدون خواندن ذهن شما.

---

## ۲۲.۸ جمع‌بندی

هر آزمایش یک ایستگاه Chain است: انتخاب Chain، ساخت Authentication، ماندن یا نماندن Session، مجوز URL و متد، CSRF متناسب با محل هویت، و مخاطب توکن. پروژهٔ سفارش این ایستگاه‌ها را در یک سرویس جمع می‌کند.

اگر جایی گیر کردید، اول بگویید Request کدام Chain را دیده و Context همان Thread چیست؛ بعد Status را تفسیر کنید. مرجع فشرده در فصل ۲۳ است.

---

[← قبلی](21-production-pitfalls-and-hardening.md) | [فهرست](00-README.md) | [بعدی →](23-reference-glossary-and-checklists.md)
