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

# ۲۴. Messaging در بک‌اند: Publish و Consume

**هدف یادگیری:** چرخهٔ Publish/Consume پیام را در کنار Request/Response ببینید؛ Dual-write و Ack را بفهمید؛ برای عمق Broker به مجموعهٔ تخصصی بروید.

**پیش‌نیاز:** فصل ۲۰. عمق → [message-brokers](../../network/message-brokers/00-README.md).

**خروجی پایان فصل:** تفاوت Ack موفق با Publish داخل Transaction را توضیح می‌دهید و می‌گویید چرا Outbox مطرح می‌شود.

---

## ۲۴.۱ دو چرخهٔ جدا

| | HTTP Request | Message |
|--|--------------|---------|
| آغاز | Client صدا می‌زند | Publisher می‌فرستد / Broker تحویل می‌دهد |
| پایان موفق | Response | Ack/Commit Offset |
| شکست | Status خطا | Retry / DLQ |

مصرف‌کننده معمولاً روی Threadهای Listener Pool اجرا می‌شود نه Worker همان HTTP.

---

## ۲۴.۲ Publish Lifecycle

```text
ساخت پیام (Payload + Header)
  → ارسال به Broker
  → Confirm/Ack از Broker (بسته به API)
```

اگر بعد از Commit DB و قبل از Publish کرش کنید — یا برعکس — ناسازگاری Dual-write رخ می‌دهد → الگوی Outbox (فصل ۲۷).

---

## ۲۴.۳ Consume Lifecycle

```text
Broker پیام را تحویل می‌دهد
  → Listener پردازش می‌کند
  → موفق: Ack
  → شکست: Nack/Retry/DLQ
```

پردازش باید Idempotent باشد چون حداقل-یک‌بار تحویل رایج است.

---

## ۲۴.۴ Serialization و قرارداد

مثل HTTP، Schema و Content-Type مهم‌اند. تغییر ناسازگار Payload مصرف‌کننده‌های قدیمی را می‌شکند.

---

## ۲۴.۵ جمع‌بندی

Messaging مسیر دوم سیستم است با چرخهٔ Ack جدا. فصل بعد تست را روی همین لایه‌ها می‌چیند.

---

[← قبلی](23-caching-and-invalidation-on-read-path.md) | [فهرست](00-README.md) | [بعدی →](25-testing-unit-to-e2e-and-testcontext.md)
