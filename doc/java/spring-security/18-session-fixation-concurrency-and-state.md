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

# ۱۸. Session Fixation (تثبیت نشست)، نشست هم‌زمان و State (حالت)

**هدف یادگیری:** ببینید شناسهٔ Session بعد از لاگین چرا باید عوض شود، محدودیت نشست هم‌زمان به کدام Bean بند است، و STATELESS این مسئله را از کدام مسیر حذف می‌کند.

**پیش‌نیاز:** چرخهٔ فرم و Logout در [فصل ۷](07-form-login-logout-and-session.md) و محل نگهداری Context در [فصل ۴](04-securitycontext-and-holder.md). Cookie در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای یک ورود موفق می‌گویید شناسهٔ قبلی معتبر می‌ماند یا نه، و برای «فقط یک مرورگر» چه چیزی علاوه بر `maximumSessions` لازم است.

---

## ۱۸.۱ State سمت سرور یعنی شناسه

در مدل Session، هویت داخل سرور است و مرورگر فقط `JSESSIONID` را پس می‌دهد. هر کس آن شناسه را داشته باشد، از نظر سرور همان Authentication ذخیره‌شده در Session است. پس سه کار روی شناسه امنیت است، نه جزئیات کانتینر:

- بعد از احراز موفق، شناسه عوض شود؛
- Cookie فقط از کانال درست و بدون دسترسی اسکریپت خوانده شود؛
- Logout همان Session را باطل کند، نه فقط Context روی Thread را.

JWT این شناسه را ندارد؛ هر Request مدرک خودش را می‌آورد (فصل ۱۵). بقیهٔ این فصل مخصوص Chainی است که `SessionCreationPolicy` آن نشست می‌سازد.

---

## ۱۸.۲ Session Fixation

سناریوی مفهومی: پیش از لاگین یک شناسهٔ نشست وجود دارد (بازدید صفحهٔ عمومی کافی است). اگر بعد از لاگین همان شناسه معتبر بماند، کسی که آن را از قبل می‌دانسته وارد حساب قربانی است.

Spring Security به‌صورت پیش‌فرض استراتژی تغییر شناسه را روشن می‌کند: `changeSessionId`. این کار نشست را نگه می‌دارد و فقط شناسه را عوض می‌کند تا ویژگی‌های غیرمرتبط با امنیت (سبد مهمان) نپرد. `migrateSession` ویژگی‌ها را به نشست تازه کپی می‌کند. `newSession` نشست خالی می‌سازد. `none` حفاظت را برمی‌دارد؛ در اینترنت دلیل روزمره ندارد.

```java
http.sessionManagement(session -> session
    .sessionFixation(fix -> fix.changeSessionId())
    .sessionCreationPolicy(SessionCreationPolicy.IF_REQUIRED));
```

این تعویض باید بعد از Authentication موفق و داخل همان Chain باشد، نه یک فیلتر دستی که گاهی فراموش می‌شود. اگر پشت Load Balancer چند گره بدون Session مشترک دارید، چسبندگی نشست یا مخزن مرکزی لازم است؛ وگرنه شناسهٔ تازه به گره‌ای می‌رسد که Session را نمی‌شناسد و کاربر بی‌دلیل بیرون می‌افتد. آن خرابی را با خاموش کردن fixation «حل» نکنید.

---

## ۱۸.۳ Cookie که شناسه را حمل می‌کند

| پرچم | اثر |
|------|-----|
| `HttpOnly` | اسکریپت صفحه مقدار را نمی‌خواند |
| `Secure` | فقط روی HTTPS فرستاده می‌شود |
| `SameSite=Lax` یا `Strict` | ارسال بین سایتی محدود می‌شود؛ مکمل CSRF، نه جایگزین توکن (فصل ۱۳) |

نام و مسیر Cookie را طوری بگذارید که دو برنامه روی یک دامنه، نشست هم را برنگیرند. `Set-Cookie` در پاسخ لاگین باید شناسهٔ **جدید** باشد. تست را با مقایسهٔ مقدار قبل و بعد از POST موفق انجام دهید، نه فقط با دیدن کد ۲۰۰.

مهلت بیکاری (`server.servlet.session.timeout`) را کوتاه‌تر از «برای همیشه» بگذارید. Session رهاشده یعنی Credential سروری که Logout ندیده.

---

## ۱۸.۴ نشست هم‌زمان

`maximumSessions(1)` یعنی برای هر Principal بیش از یک Session معتبر در `SessionRegistry` نماند. دو سیاست:

- ورود تازه، نشست قدیمی را منقضی می‌کند (پیش‌فرض راحت‌تر برای کاربر)؛
- `maxSessionsPreventsLogin(true)` ورود دوم را رد می‌کند.

Registry فقط اگر نابودی Session به اسپرینگ خبر داده شود دقیق است. بدون این Bean، شمارش درجا دروغ می‌شود:

```java
@Bean
HttpSessionEventPublisher httpSessionEventPublisher() {
    return new HttpSessionEventPublisher();
}
```

وقتی نشست قدیمی منقضی شد، Request بعدی همان Cookie باید به صفحهٔ ورود یا ۴۰۱ برود، نه اینکه نیمه‌کاره کار کند. `expiredUrl` یا Entry Point همان Chain این قرارداد را می‌نویسد.

Principal در Registry با `getName()` مقایسه می‌شود. اگر دو نوع Authentication نام متفاوت تولید کنند (ایمیل در فرم، شناسه در یادآوری)، یک انسان دو سهمیه می‌گیرد. نام پایدار را در هر دو مسیر یکی کنید.

این محدودیت روی JWT Stateless اثر ندارد، چون Sessionی ثبت نمی‌شود. برای توکن، سقف نشست یعنی سقف Refresh Token در مخزن صادرکننده.

---

## ۱۸.۵ چه چیزی را در Session بگذارید

`SecurityContext` ذخیره‌شده باید کوچک و قابل‌سریال‌سازی باشد: Principal سبک و Authorityها. Entity با فیلد رمز، اتصال دیتابیس، یا پروکسی Lazy را در Session نگذارید. با کپی Session بین گره‌ها همان شیء یا منفجر می‌شود یا دادهٔ حساس را جابه‌جا می‌کند.

بعد از تعویض نقش کاربر در دیتابیس، Sessionهای قبلی هنوز Authority قدیمی دارند تا دوباره وارد شوند یا شما صریحاً Context را تازه کنید. این تأخیر را در مدل عملیاتی بپذیرید یا هنگام تغییر نقش، Sessionهای همان نام را از Registry باطل کنید.

Logout (فصل ۷) باید `invalidate` کند تا Registry هم آزاد شود. پاک کردن Cookie در مرورگر بدون باطل‌سازی سرور، شناسه را نزد کسی که کپی کرده زنده می‌گذارد.

---

## ۱۸.۶ دام‌های رایج

- `sessionFixation().none()` برای رفع باگ از دست رفتن سبد خرید. سبد را مهاجرت دهید، حفاظت را برندارید.
- `maximumSessions` بدون `HttpSessionEventPublisher` و اعتماد به عدد تنظیم.
- Cookie بدون `Secure` پشت TLS terminator، چون برنامه خودش را HTTP می‌بیند. پرچم را در پیکربندی آگاه از پروکسی روشن کنید.
- مخلوط کردن STATELESS و انتظار fixation. در Chain توکنی نشست امنیتی نسازید تا مجبور نشوید شناسه‌اش را عوض کنید.
- ذخیرهٔ کل `UserDetails` شامل هش رمز داخل Session.

---

## ۱۸.۷ آزمایش فکری

کاربر صفحهٔ لاگین را باز می‌کند و `JSESSIONID=A` می‌گیرد. POST موفق است. هم‌زمان از مرورگر دیگر هم وارد می‌شود و سقف شما ۱ است با سیاست ردِ ورود تازه.

1. شناسهٔ مرورگر اول بعد از لاگین چیست؟
2. ورود دوم چه Status یا صفحه‌ای می‌بیند؟
3. اگر Publisher را فراموش کرده باشید، ورود دوم اغلب چه می‌شود؟

پاسخ نمونه: ۱ شناسه‌ای غیر از A، اگر fixation پیش‌فرض مانده باشد؛ ۲ رد می‌شود چون نشست اول در Registry است؛ ۳ ممکن است هر دو بمانند، چون انقضای نشست اول هرگز به Registry نرسیده و شمارش کهنه است.

---

## ۱۸.۸ جمع‌بندی

State نشست یعنی شناسه به‌اندازهٔ رمز ارزش دارد: بعد از لاگین عوض می‌شود، Cookie محدود است، تعدادش کنترل می‌شود، و Logout آن را می‌کشد. Chain بدون Session این فصل را با نساختن نشست حل می‌کند، نه با غیرفعال کردن حفاظت.

جزئیات Cookie در [java-backend](../java-backend/00-README.md) و مهلت Servlet در [spring-boot](../spring-boot/00-README.md) است. فصل بعد همین هویت را از مرز یک فرایند به سرویس بعدی می‌برد.

---

[← قبلی](17-custom-filters-and-chain-position.md) | [فهرست](00-README.md) | [بعدی →](19-security-in-microservices-identity-propagation.md)
