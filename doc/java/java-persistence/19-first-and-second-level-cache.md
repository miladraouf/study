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

# ۱۹. Cache سطح ۱ و ۲ و Invalidation

**هدف یادگیری:** L1 (Persistence Context) را از L2 اشتراکی جدا کنید؛ ریسک کهنگی را ببینید.

**پیش‌نیاز:** فصل ۱۳. Cache عمومی: [java-backend فصل ۲۳](../java-backend/23-caching-and-invalidation-on-read-path.md).

**خروجی پایان فصل:** می‌گویید چرا دو `find` در یک Tx یک SQL می‌زند و L2 کی خطرناک است.

---

## ۱۹.۱ سطح ۱

همیشه روشن داخل Context: Identity Map. عمر ≈ Transaction.

## ۱۹.۲ سطح ۲

اشتراکی بین Sessionها — باید Provider پیکربندی شود. Invalidation بین نودها پیچیده است.

---

## ۱۹.۳ جمع‌بندی

L1 واحد کار است؛ L2 تصمیم معماری. فصل بعد Batch نوشتن.

---

[← قبلی](18-spring-transaction-manager-and-proxy-internals.md) | [فهرست](00-README.md) | [بعدی →](20-batch-bulk-and-write-performance.md)
