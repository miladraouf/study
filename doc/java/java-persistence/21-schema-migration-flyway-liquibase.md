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

# ۲۱. Schema Migration: Flyway و Liquibase در چرخهٔ Deploy

**هدف یادگیری:** چرخهٔ Migration را از Artifact تا اعمال روی DB ببینید؛ چرا `ddl-auto=update` در Production خطرناک است.

**پیش‌نیاز:** فصل ۹. Deploy: [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md).

**خروجی پایان فصل:** می‌گویید جدول تاریخچهٔ Migration کجا اثر می‌گذارد و شکست وسط Deploy چه معنایی دارد.

---

## ۲۱.۱ چرخه

```text
فایل نسخه در Artifact (V1__....sql)
  → Startup / Job مهاجرت
  → قفل و اعمال روی DB
  → ثبت در schema_history
  → اپلیکیشن با Schema هم‌تراز بالا می‌آید
```

---

## ۲۱.۲ اصول

- Migrationها immutable بعد از اعمال روی محیط مشترک
- جدا کردن تغییر ناسازگار به Expand/Contract
- `ddl-auto` برای Production معمولاً validate/none + ابزار مهاجرت

---

## ۲۱.۳ جمع‌بندی

Schema هم نسخه دارد مثل کد. فصل بعد عیب‌یابی Production.

---

[← قبلی](20-batch-bulk-and-write-performance.md) | [فهرست](00-README.md) | [بعدی →](22-production-diagnostics-leaks-and-deadlocks.md)
