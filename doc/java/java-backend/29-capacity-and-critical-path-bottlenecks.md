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

# ۲۹. Capacity و تنگناها روی مسیر بحرانی

**هدف یادگیری:** مسیر بحرانی یک Request را از دید ظرفیت ببینید؛ تنگنای CPU، Thread، Connection و Downstream را از هم جدا کنید.

**پیش‌نیاز:** فصل ۲۲. عمق → [backend-capacity](../../architecture/backend-capacity/00-README.md).

**خروجی پایان فصل:** برای Latency بالا فرضیهٔ لایه‌ای می‌سازید و می‌گویید کدام متریک فرضیه را رد/تأیید می‌کند.

---

## ۲۹.۱ مسیر بحرانی

مجموع زمان‌هایی که روی زنجیرهٔ اجباری صرف می‌شود:

```text
صف Worker + فیلترها + منطق + DB + فراخوانی بیرونی + Serialization
```

بهینه‌سازی غیرمسیر بحرانی p99 را عوض نمی‌کند.

---

## ۲۹.۲ جدول تنگنا → نشانه

| تنگنا | نشانه |
|--------|--------|
| Thread Pool پر | صف درخواست، Timeout ورودی |
| DB Pool پر | Borrow Timeout |
| CPU اشباع | Latency همه بالا، GC؟ |
| Downstream کند | Span بیرونی طولانی |
| Lock Contention | Threadهای BLOCKED |

---

## ۲۹.۳ ظرفیت به‌عنوان چرخه

```text
اندازه‌گیری بار فعلی
  → یافتن سقف منبع محدود
  → تنظیم Pool/Replica/Cache
  → بار مجدد و مقایسه p99
```

بدون اندازه‌گیری، بزرگ‌کردن همه‌چیز فقط هزینه است.

---

## ۲۹.۴ جمع‌بندی

Capacity روی همان چرخه‌های فصل‌های قبل سوار است. فصل بعد مرز سرویس را در معماری بالا می‌برد.

---

[← قبلی](28-request-observability-trace-metric-log.md) | [فهرست](00-README.md) | [بعدی →](30-modular-monolith-to-microservice.md)
