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

# ۳۱. Reactive در برابر Virtual Thread: تصمیم مسیر I/O

**هدف یادگیری:** سه مدل اجرای I/O را مقایسه کنید — Blocking + Platform Thread، Virtual Thread، Reactive — و بر اساس چرخهٔ منابع تصمیم بگیرید.

**پیش‌نیاز:** فصل ۲۲. عمق → [java-threads](../java-threads/00-README.md) و [java-reactive](../java-reactive/00-README.md).

**خروجی پایان فصل:** برای یک سرویس CRUD با JDBC می‌گویید کدام مدل پیش‌فرض معقول است و چرا.

---

## ۳۱.۱ سه مدل ذهنی

| مدل | چرخهٔ انتظار I/O | سبک کدنویسی |
|-----|------------------|-------------|
| Platform Thread + Blocking | Thread اشغال می‌ماند | ساده؛ Servlet کلاسیک |
| Virtual Thread + Blocking | انتظار ارزان‌تر؛ کد همچنان مسدودنویس | ساده با مقیاس بهتر انتظار |
| Reactive (WebFlux) | Event Loop؛ زنجیرهٔ Publisher | متفاوت؛ Backpressure |

---

## ۳۱.۲ چیزی که هیچ مدلی حذف نمی‌کند

- سقف Connection Pool
- کندی Downstream
- نیاز به Timeout و Idempotency
- پیچیدگی Transaction در برابر R2DBC/واکنشی بودن داده

Virtual Thread جادوی DB نمی‌آورد؛ فقط هزینهٔ Thread انتظار را کم می‌کند.

---

## ۳۱.۳ کی Reactive؟

- جریان‌های طولانی/Streaming با Backpressure
- Fan-out زیاد I/O با ترکیب جریان‌ها
- تیم مسلط به مدل و ابزار Observability آن

کی نه به‌عنوان پیش‌فرض: CRUD JDBC ساده با تیم Servlet — هزینهٔ شناختی بالا برای سود کم.

---

## ۳۱.۴ کی Virtual Thread؟

- بار I/O-bound با کد Blocking موجود
- می‌خواهید مدل Request-per-thread را نگه دارید
- مراقب Pinning و کتابخانه‌های همگام‌سازی قدیمی باشید

---

## ۳۱.۵ جمع‌بندی

مدل اجرا را با چرخهٔ منبع پایین‌دست انتخاب کنید نه مد روز. فصل بعد آزمایشگاه‌های عملی کل مسیر.

---

[← قبلی](30-modular-monolith-to-microservice.md) | [فهرست](00-README.md) | [بعدی →](32-hands-on-labs-and-expert-projects.md)
