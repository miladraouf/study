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

# ۲۸. Observability یک Request: Trace، Metric، Log

**هدف یادگیری:** سه ستون Observability را روی چرخهٔ یک Request سوار کنید؛ تفاوت Trace و Log و Metric را برای عیب‌یابی بدانید.

**پیش‌نیاز:** فصل ۱۷. ابزار JVM → [java-internals](../java-internals/00-README.md)؛ Micrometer در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک کندی، از Metric به Trace و بعد به Log با Correlation می‌رسید.

---

## ۲۸.۱ سه سیگنال

| سیگنال | سؤال | مثال |
|--------|------|------|
| Metric | چند/چقدر؟ | نرخ ۴xx، Latency p99 |
| Trace | مسیر این یک درخواست؟ | Spanهای MVC→Service→JDBC |
| Log | جزئیات رخداد؟ | پیام خطا + Context |

---

## ۲۸.۲ Trace Lifecycle

```text
ورود Request → Span ریشه
  → Span فرزند برای DB / HTTP خروجی
  → تزریق Context به Header خروجی
  → پایان Spanها با Status/Error
```

بدون Propagation، در Microservice زنجیره می‌شکند.

---

## ۲۸.۳ Metric Lifecycle

ثبت‌کننده‌ها (Counter/Timer/Gauge) در Process جمع می‌شوند و توسط Scrape/Push خارج می‌شوند. Cardinality بالا روی Label (مثلاً userId) سیستم متریک را می‌ترکاند.

---

## ۲۸.۴ اتصال به Correlation

`traceId` را در MDC و Response Header بگذارید تا پشتیبانی همان را در Log جستجو کند (فصل ۱۷).

---

## ۲۸.۵ جمع‌بندی

Observability چرخهٔ Request را قابل‌دیدن می‌کند. فصل بعد تنگناهای ظرفیت روی همان مسیر.

---

[← قبلی](27-idempotency-retry-and-outbox.md) | [فهرست](00-README.md) | [بعدی →](29-capacity-and-critical-path-bottlenecks.md)
