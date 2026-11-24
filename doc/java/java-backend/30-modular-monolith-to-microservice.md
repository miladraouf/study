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

# ۳۰. از Monolith ماژولار تا Microservice

**هدف یادگیری:** ببینید شکستن سیستم چطور چرخهٔ Request، Transaction و Deploy را عوض می‌کند؛ بدون افتادن در «Distributed Monolith».

**پیش‌نیاز:** فصل‌های ۲۷–۲۹. عمق → [microservices](../../architecture/microservices/00-README.md).

**خروجی پایان فصل:** برای یک قابلیت می‌گویید داخل Modular Monolith بماند یا سرویس جدا شود و چه چرخه‌هایی عوض می‌شوند.

---

## ۳۰.۱ Monolith ماژولار

یک Deployable؛ چند ماژول دامنه با مرز کد واضح:

```text
Request هنوز داخل یک Process
  → فراخوانی متد بین ماژول‌ها
  → یک Transaction محلی ممکن است کل واحد کار را بپوشاند
```

هزینهٔ شبکه بین ماژول‌ها صفر است؛ انضباط مرز مهم است.

---

## ۳۰.۲ وقتی Microservice چرخه را عوض می‌کند

| موضوع | Monolith | Microservice |
|--------|----------|--------------|
| فراخوانی | متد در همان JVM | HTTP/gRPC/Message |
| Transaction | محلی ACID | معمولاً Saga/Outbox |
| شکست جزئی | کمتر دیده | عادی؛ باید طراحی شود |
| Deploy | یک واحد | مستقل per service |

---

## ۳۰.۳ مسیر یک کار کسب‌وکار توزیع‌شده

```text
API Gateway / BFF
  → سرویس A (Tx محلی + Outbox)
  → پیام
  → سرویس B مصرف می‌کند (Idempotent)
```

چرخهٔ هویت بین سرویس‌ها (توکن، Trust) جداگانه طراحی می‌شود ([spring-security](../spring-security/00-README.md)).

---

## ۳۰.۴ تصمیم

اگر تیم و Observability آماده نیست، Modular Monolith با مرز تمیز اغلب درست‌تر از شکستن زودهنگام است.

---

## ۳۰.۵ جمع‌بندی

معماری توزیع‌شده چرخه‌های فصل‌های قبل را تکثیر و سخت می‌کند. فصل بعد مدل I/O: Reactive در برابر Virtual Thread.

---

[← قبلی](29-capacity-and-critical-path-bottlenecks.md) | [فهرست](00-README.md) | [بعدی →](31-reactive-vs-virtual-threads-io-decision.md)
