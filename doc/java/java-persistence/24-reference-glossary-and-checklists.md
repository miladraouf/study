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

# ۲۴. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** برگهٔ مرجع لایهٔ داده.

**پیش‌نیاز:** مرور پس از مسیر یا هنگام Incident.

**خروجی پایان فصل:** Review یک PR داده‌ای با این چک‌لیست.

---

## ۲۴.۱ مسیر فشرده

```text
Borrow → BEGIN → SQL/Flush → COMMIT/ROLLBACK → Return
Entity: Transient → Managed → Detached/Removed
```

## ۲۴.۲ واژه‌نامه

| اصطلاح | معنی |
|--------|------|
| DataSource | کارخانهٔ Connection |
| Persistence Context | L1 / واحد کار JPA |
| Flush | همگام‌سازی SQL قبل/هنگام Commit |
| Propagation | سیاست پیوستن به Tx |
| N+1 | یک Query + N برای association |

## ۲۴.۳ چک‌لیست

- [ ] Tx کوتاه در Service
- [ ] Lazy بیرون Context نداریم
- [ ] Pool و Timeout تنظیم است
- [ ] Migration نسخه‌دار به‌جای ddl-auto در Prod

ادامه: [java-backend](../java-backend/00-README.md)

---

[← قبلی](23-hands-on-labs-and-expert-projects.md) | [فهرست](00-README.md)
