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

# ۲۷. Idempotency، Retry و Outbox در مرز سرویس

**هدف یادگیری:** بفهمید چرا Retry بدون Idempotency خطرناک است؛ Dual-write را بشناسید؛ و چرخهٔ Outbox را به‌عنوان مسیر امن Publish بعد از Commit ببینید.

**پیش‌نیاز:** فصل‌های ۲۰ و ۲۴. معماری → [microservices](../../architecture/microservices/00-README.md) و [message-brokers](../../network/message-brokers/00-README.md).

**خروجی پایان فصل:** برای `POST /payments` یک کلید Idempotency و مسیر Outbox طراحی ذهنی می‌کنید.

---

## ۲۷.۱ Retry واقعیت شبکه است

Client یا Middleware ممکن است همان درخواست را تکرار کند: Timeout، ۵۰۲، اتصال قطع بعد از Commit خاموش.

اگر پردازش غیرIdempotent باشد → شارژ دوباره، سفارش تکراری.

---

## ۲۷.۲ Idempotency Key Lifecycle

```text
Client کلید یکتا می‌فرستد (Header)
  → سرور کلید را ذخیره می‌کند + نتیجه
  → تکرار همان کلید → همان نتیجه قبلی بدون اثر دوباره
```

عمر کلید، دامنهٔ یکتایی (مستأجر/کاربر)، و پاسخ در حال پردازش (۴۰۹/۲۰۲) باید قرارداد شود.

---

## ۲۷.۳ Dual-write Problem

```text
Commit در DB موفق
  → Publish به Broker شکست / کرش
→ سیستم‌ها ناسازگار
```

یا Publish موفق و DB Rollback — بدتر.

---

## ۲۷.۴ Outbox Lifecycle

```text
همان Transaction:
  تغییر کسب‌وکار + درج ردیف Outbox
Commit
  → Relay/Poller ردیف را می‌خواند
  → Publish به Broker
  → علامت Sent
```

اتمی بودن کسب‌وکار و «قصد انتشار» حفظ می‌شود؛ انتشار نهایی ناهم‌زمان است.

---

## ۲۷.۵ جمع‌بندی

در مرز سرویس، «حداقل یک‌بار» را با Idempotency و Outbox اهلی کنید. فصل بعد همان Request را Observable می‌کنیم.

---

[← قبلی](26-spring-security-filter-chain-and-request-identity.md) | [فهرست](00-README.md) | [بعدی →](28-request-observability-trace-metric-log.md)
