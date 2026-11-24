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

# ۲۰. Batch، Bulk و Performance Writing

**هدف یادگیری:** چرخهٔ نوشتن دسته‌ای را بفهمید؛ تفاوت persist حلقه‌ای با bulk را بدانید.

**پیش‌نیاز:** فصل‌های ۳ و ۱۳.

**خروجی پایان فصل:** برای درج ۱۰هزار ردیف بین JDBC Batch، `persist`+flush دوره‌ای و bulk JPQL انتخاب می‌کنید.

---

## ۲۰.۱ مشکل N درج

هر `persist` بدون Batch ممکن است رفت‌وبرگشت زیاد بسازد. با `hibernate.jdbc.batch_size` و ترتیب یکسان Statementها، Driver چند ردیف را با هم می‌فرستد.

```text
persist × N در حافظه
  → flush دوره‌ای
  → batch SQL
  → commit
```

---

## ۲۰.۲ Bulk JPQL/SQL

`update/delete` انبوه Context را دور می‌زند — Entityهای Managed ممکن است کهنه شوند؛ بعد از bulk، Context را clear کنید.

---

## ۲۰.۳ جمع‌بندی

عملکرد نوشتن به چرخهٔ Flush و Roundtrip گره است. فصل بعد Migration.

---

[← قبلی](19-first-and-second-level-cache.md) | [فهرست](00-README.md) | [بعدی →](21-schema-migration-flyway-liquibase.md)
