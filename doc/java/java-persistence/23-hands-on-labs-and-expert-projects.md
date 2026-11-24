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

# ۲۳. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** JDBC، Pool، Tx و JPA را با آزمایش قفل کنید.

**پیش‌نیاز:** فصل‌های ۱–۲۲.

**خروجی پایان فصل:** چهار آزمایش انجام و نتایج ثبت شده است.

---

## ۲۳.۱ آزمایش‌ها

1. JDBC خام با try-with-resources و Commit/Rollback عمدی.
2. Pool size=2 + سه Tx موازی طولانی → Timeout.
3. Lazy association بیرون Tx → Exception؛ سپس اصلاح با DTO.
4. `@Version` با دو Writer موازی → OptimisticLockException.

---

## ۲۳.۲ پروژهٔ Expert

ماژول سفارش با Repository، مرز Tx، Migration Flyway، و تست `@DataJpaTest` + یک Integration با Testcontainers.

---

[← قبلی](22-production-diagnostics-leaks-and-deadlocks.md) | [فهرست](00-README.md) | [بعدی →](24-reference-glossary-and-checklists.md)
