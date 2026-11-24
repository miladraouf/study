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

# ۱۷. Locking خوش‌بینانه و بدبینانه

**هدف یادگیری:** تعارض همزمانی روی یک ردیف را با Optimistic و Pessimistic Lock ببینید؛ چرخهٔ نسخه و قفل DB را بدانید.

**پیش‌نیاز:** فصل‌های ۱۲–۱۴. ستون فقرات: [java-backend فصل ۲۱](../java-backend/21-jpa-entity-lifecycle-and-persistence-context.md).

**خروجی پایان فصل:** برای موجودی انبار می‌گویید کدام قفل مناسب‌تر است و شکست به چه Exceptionی می‌انجامد.

---

## ۱۷.۱ Optimistic Locking

```text
خواندن Entity با @Version
  → تغییر در حافظه
  → UPDATE ... WHERE id=? AND version=?
  → اگر ۰ ردیف: کسی زودتر نوشته → OptimisticLockException
```

چرخهٔ نسخه: هر Commit موفق version را بالا می‌برد. تداخل دیر کشف می‌شود — مناسب خواندن زیاد/نوشتن کم متعارض.

---

## ۱۷.۲ Pessimistic Locking

```text
SELECT ... FOR UPDATE
  → قفل ردیف تا پایان Transaction
  → دیگران منتظر می‌مانند یا Timeout
```

تعارض زودتر جلوگیری می‌شود؛ هزینهٔ قفل و احتمال Deadlock بالاتر است.

---

## ۱۷.۳ انتخاب

| سناریو | گرایش |
|--------|--------|
| پروفایل کاربر با ویرایش نادر همزمان | Optimistic |
| رزرو صندلی/موجودی بحرانی کوتاه | Pessimistic یا مدل اتمی DB |
| تعارض زیاد با Retry | Optimistic + Retry آگاهانه |

---

## ۱۷.۴ جمع‌بندی

قفل بخشی از چرخهٔ Transaction است نه جادوی JPA. فصل بعد Transaction Manager داخلی Spring.

---

[← قبلی](16-nplusone-join-fetch-and-pagination.md) | [فهرست](00-README.md) | [بعدی →](18-spring-transaction-manager-and-proxy-internals.md)
