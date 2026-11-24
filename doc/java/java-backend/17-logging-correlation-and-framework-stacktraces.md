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

# ۱۷. لاگ، Correlation و Stack Trace در Framework

**هدف یادگیری:** چرخهٔ یک Log Statement و Correlation Id را در مسیر Request ببینید؛ Stack Trace شلوغ Spring/Tomcat را قابل‌خواندن کنید.

**پیش‌نیاز:** فصل‌های ۸ و ۱۴. عمق Exception → [exceptions](../exceptions/00-README.md).

**خروجی پایان فصل:** برای یک خطای Production می‌توانید Root Cause و Request مرتبط را با Id هم‌بسته پیدا کنید.

---

## ۱۷.۱ لاگ به‌عنوان رویداد مسیر

```text
کد logger.info/error را صدا می‌زند
  → Backend لاگ (Logback/Log4j)
  → Appender (کنسول، فایل، Collector)
```

سطح Log (INFO/WARN/ERROR) قرارداد نویز در برابر سیگنال است. در مسیر داغ Request از Log سنگین با Serialization گران پرهیز کنید.

---

## ۱۷.۲ Correlation Id Lifecycle

```text
ورود Request
  → Filter/Interceptor Id را می‌خواند یا می‌سازد
  → گذاشتن در MDC (Thread-local map)
  → همهٔ لاگ‌های همان درخواست Id را چاپ می‌کنند
  → پاک‌سازی MDC در پایان (حیاتی برای Thread Pool)
```

فراموش کردن Clear روی Thread Pool = نشت Id بین درخواست‌ها.

---

## ۱۷.۳ خواندن Stack Trace شلوغ

ترتیب پیشنهادی:

1. پیام Exception بالای Trace
2. `Caused by` تا Root Cause
3. اولین قاب پکیج خودتان
4. نادیده گرفتن موقت قاب‌های `springframework` / `catalina` مگر مشکوک به Framework Bug

نمونهٔ ذهنی: `DataIntegrityViolationException` ناشی از `ConstraintViolationException` ناشی از SQL — Root در دیتابیس است نه در Controller.

---

## ۱۷.۴ لاگ ساختاریافته

JSON log با فیلدهای ثابت (`service`, `traceId`, `level`, `message`) جستجو در Observability را ممکن می‌کند (فصل ۲۸). متن آزاد تنها، در مقیاس بالا گم می‌شود.

---

## ۱۷.۵ جمع‌بندی سطح Daily Use

تا اینجا مسیر HTTP→Servlet→Boot→Bean→MVC→Validation→Config→Log را دارید. از فصل ۱۸ وارد چرخهٔ داده می‌شویم.

---

[← قبلی](16-externalized-config-and-profiles.md) | [فهرست](00-README.md) | [بعدی →](18-raw-jdbc-connection-statement-resultset.md)
