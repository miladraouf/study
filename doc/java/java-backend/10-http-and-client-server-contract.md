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

# ۱۰. HTTP و قرارداد Client–Server

**هدف یادگیری:** قرارداد HTTP را از دید بک‌اند به‌صورت چرخهٔ یک تبادل ببینید: Request Line، Header، Body، Status و معنای Idempotency — تا Mapping اسپرینگ دیگر جعبهٔ سیاه نباشد.

**پیش‌نیاز:** فصل ۲. عمق پروتکل → [communication-protocols](../../network/communication-protocols/00-README.md).

**خروجی پایان فصل:** برای یک API می‌گویید کدام متد، کدام Status، و Body کجا معنی دارد؛ و تفاوت Header با Body را در مسیر اجرا توضیح می‌دهید.

---

## ۱۰.۱ یک تبادل HTTP

```text
Client می‌فرستد:
  METHOD path HTTP/1.1
  Host: ...
  Headerها
  (خط خالی)
  Body اختیاری

Server برمی‌گرداند:
  HTTP/1.1 Status Reason
  Headerها
  (خط خالی)
  Body اختیاری
```

چرخه: اتصال (یا Keep-Alive) → نوشتن Request → خواندن Response → در صورت نیاز بستن/بازاستفادهٔ اتصال.

---

## ۱۰.۲ متد و معنا در بک‌اند

| متد | بدن معنایی رایج | Idempotent؟ |
|-----|-----------------|-------------|
| GET | خواندن | بله |
| PUT | جایگزینی کامل منبع | بله |
| DELETE | حذف | بله |
| POST | ایجاد / اقدام | معمولاً خیر |
| PATCH | به‌روزرسانی جزئی | بستگی به طراحی |

Idempotent بودن قرارداد است نه جادوی سرور — سرور باید طوری پیاده کند که تکرار همان Request اثر تکراری مخرب نسازد (فصل ۲۷).

---

## ۱۰.۳ Header در برابر Body

- **Header:** فرادادهٔ حمل (Content-Type، Authorization، Correlation Id)
- **Body:** بار مفید (JSON، فایل، …)

مسیر اجرا در Spring:

```text
Content-Type → انتخاب MessageConverter
Authorization → Security Filter
Body → @RequestBody / Multipart Resolver
```

---

## ۱۰.۴ Status به‌عنوان قرارداد

| خانواده | معنی برای Client |
|---------|------------------|
| 2xx | موفق |
| 4xx | خطای Client (قابل اصلاح درخواست) |
| 5xx | خطای Server / وابستگی |

۴۰۱/۴۰۳ را در امنیت قاطی نکنید (فصل ۲۶). ۴۰۹ برای تعارض نسخه/Idempotency مفید است.

---

## ۱۰.۵ Content-Type و Negotiation

Client با `Accept` می‌گوید چه می‌خواهد؛ Server با `Content-Type` می‌گوید چه فرستاده. عدم تطبیق → ۴۱۵/۴۰۶. جزئیات Converter در فصل ۱۵ و [spring-boot](../spring-boot/00-README.md).

---

## ۱۰.۶ جمع‌بندی

HTTP قرارداد بایت‌هاست؛ Framework فقط آن را به اشیاء جاوا نگاشت می‌کند. فصل بعد همان بایت‌ها را داخل Servlet Container دنبال می‌کند.

---

[← قبلی](09-from-source-to-runnable-artifact.md) | [فهرست](00-README.md) | [بعدی →](11-servlet-container-and-filter-lifecycle.md)
