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

# ۲۲. عیب‌یابی Production: Connection Leak و Deadlock

**هدف یادگیری:** نشانه‌ها و مسیر تشخیص Leak و Deadlock را بلد شوید.

**پیش‌نیاز:** فصل‌های ۶ و ۱۷. ظرفیت: [backend-capacity](../../architecture/backend-capacity/00-README.md).

**خروجی پایان فصل:** برای Borrow Timeout فرضیهٔ Leak در برابر فشار واقعی می‌سازید.

---

## ۲۲.۱ Connection Leak

Active به سقف می‌چسبد؛ Idle برنمی‌گردد. علت: فراموش close، Exception، نگه داشتن خارج Tx.

ابزار: leakDetectionThreshold در Hikari، متریک Active، Thread Dump.

---

## ۲۲.۲ Deadlock

دو Tx قفل‌های متقابل. DB یکی را قربانی می‌کند → Exception در اپ. ترتیب قفل یکسان و Tx کوتاه دفاع است.

---

## ۲۲.۳ جمع‌بندی

متریک Pool اولین آژیر است. فصل بعد آزمایشگاه.

---

[← قبلی](21-schema-migration-flyway-liquibase.md) | [فهرست](00-README.md) | [بعدی →](23-hands-on-labs-and-expert-projects.md)
