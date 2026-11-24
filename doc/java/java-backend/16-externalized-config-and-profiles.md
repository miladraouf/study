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

# ۱۶. پیکربندی خارجی و Profile

**هدف یادگیری:** بفهمید Property از کجا می‌آید، ترتیب اولویت چیست، Profile چطور محیط را جدا می‌کند، و چرا Secret داخل Image پخته نمی‌شود.

**پیش‌نیاز:** فصل ۱۲. عمق کانتینر → [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md).

**خروجی پایان فصل:** مسیر Env `SPRING_DATASOURCE_URL` تا `spring.datasource.url` را توضیح می‌دهید.

---

## ۱۶.۱ Externalized Configuration

پیکربندی باید بیرون از کدِ Compileشده قابل تغییر باشد:

```text
application.yml داخل JAR
  + application-{profile}.yml
  + متغیر محیطی / سیستم پراپرتی
  + فایل بیرونی / ConfigMap
  → Environment اسپرینگ
  → @Value / @ConfigurationProperties
```

---

## ۱۶.۲ ترتیب اولویت (ایدهٔ ذهنی)

مقادیر «نزدیک‌تر به Runtime محیط» معمولاً بر فایل داخل JAR می‌چربند: خط فرمان و Env بر `application.yml` داخلی اولویت دارند. جزئیات نسخه را در سند Boot ببینید؛ مدل ذهنی: **محیط اجرا بر بستهٔ ثابت غلبه می‌کند**.

Relaxed Binding:

```text
SPRING_DATASOURCE_URL  ↔  spring.datasource.url
```

---

## ۱۶.۳ Profile Lifecycle

```text
فعال‌سازی Profile در Startup (مثلاً SPRING_PROFILES_ACTIVE=prod)
  → بارگذاری Propertyهای همان Profile
  → @Profile روی Bean → ایجاد شرطی
```

Profile برای جدا کردن رفتار dev/stage/prod است؛ برای Feature Flag پیچیده ابزار مناسب‌تری لازم است.

---

## ۱۶.۴ Secret و چرخهٔ امن

- پسورد DB را در Git و Image نگذارید
- Inject در Deploy از Secret Store / Env
- چرخش Secret = تغییر Env + Restart Process (معمولاً)

---

## ۱۶.۵ جمع‌بندی

Config چرخهٔ Startup دارد نه per-request (مگر Refreshهای پیشرفته). فصل بعد مشاهده‌پذیری همان Request را با Log و Stack Trace کامل می‌کند.

---

[← قبلی](15-validation-serialization-and-response.md) | [فهرست](00-README.md) | [بعدی →](17-logging-correlation-and-framework-stacktraces.md)
