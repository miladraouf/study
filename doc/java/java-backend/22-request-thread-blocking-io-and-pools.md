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

# ۲۲. Thread درخواست، Blocking I/O و Pool

**هدف یادگیری:** ببینید کدام Thread کار Request را انجام می‌دهد؛ Blocking I/O چه بلایی سر Pool می‌آورد؛ و رابطهٔ Tomcat Thread Pool با Connection Pool چیست.

**پیش‌نیاز:** فصل‌های ۱۱ و ۱۹. عمق → [java-threads](../java-threads/00-README.md) و [backend-capacity](../../architecture/backend-capacity/00-README.md).

**خروجی پایان فصل:** برای یک سرویس I/O-bound می‌گویید تنگنا اول Thread است یا Connection، و چرا.

---

## ۲۲.۱ مدل کلاسیک Thread-per-request

```text
Connector درخواست را می‌پذیرد
  → Worker از Tomcat Pool
  → تمام Filter/Controller/Service/DB روی همان Thread (مگر @Async جدا)
  → بازگشت Worker به Pool
```

اگر Worker روی HTTP خروجی یا DB Block کند، همان Slot اشغال می‌ماند.

---

## ۲۲.۲ انواع انتظار

| انتظار | مثال | اثر |
|--------|------|-----|
| DB Borrow | Pool خالی | Thread منتظر Connection |
| SQL | Query کند | Connection+Thread اشغال |
| HTTP Client | سرویس بیرونی | Thread اشغال |
| Lock | قفل همزمانی | Thread منتظر |

---

## ۲۲.۳ دو Pool حیاتی

```text
Tomcat max threads ≉  باید ≤ ظرفیت منطقی پایین‌دست
DB pool size باید با تعداد Workerهایی که هم‌زمان Tx دارند هم‌خوان باشد
```

Worker زیاد + DB Pool کوچک = صف Borrow. DB Pool بزرگ + DB ضعیف = صف روی دیتابیس. جزئیات Sizing در backend-capacity.

---

## ۲۲.۴ `@Async` و جدا شدن Thread

کار پس‌زمینه روی Executor دیگر می‌رود؛ SecurityContext/MDC به‌طور خودکار منتقل نمی‌شوند مگر پیکربندی کنید. Tx روی Thread دیگر هم Context جدا دارد.

---

## ۲۲.۵ Virtual Thread (پیش‌نمایش تصمیم)

Virtual Thread انتظار I/O را ارزان‌تر می‌کند اما:

- هنوز Connection Pool سقف دارد
- Pinning و کتابخانه‌های قدیمی محدودیت دارند

تصمیم کامل: فصل ۳۱ و [java-reactive](../java-reactive/00-README.md).

---

## ۲۲.۶ جمع‌بندی

هر Block روی مسیر Request یک Slot از منبع محدود می‌خورد. فصل بعد Caching را به‌عنوان راه کاهش فشار مسیر خواندن می‌بینیم.

---

[← قبلی](21-jpa-entity-lifecycle-and-persistence-context.md) | [فهرست](00-README.md) | [بعدی →](23-caching-and-invalidation-on-read-path.md)
