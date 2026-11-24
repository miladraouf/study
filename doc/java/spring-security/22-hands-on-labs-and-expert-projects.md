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

# ۲۲. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مسیر هویت Request را با دست روی پروژهٔ کوچک قفل کنید.

**پیش‌نیاز:** فصل‌های ۱–۲۱.

**خروجی پایان فصل:** سه آزمایش Status و یک مینی‌پروژه Resource Server انجام شده است.

---

## ۲۲.۱ آزمایش‌ها

1. `SecurityFilterChain` با public health و باقی authenticated — تأیید ۴۰۱.
2. Role روی `/admin` — تأیید ۴۰۳/۲۰۰ با `@WithMockUser`.
3. JWT Resource Server نمونه — Token جعلی/منقضی/معتبر.

---

## ۲۲.۲ پروژهٔ Expert

API سفارش با:

- UserDetails از DB
- Method Security روی لغو سفارش
- تست‌های MockMvc امنیتی
- چک‌لیست فصل ۲۱ در README

---

## ۲۲.۳ جمع‌بندی

بدون تست Status، پیکربندی امنیتی حدس است. فصل بعد مرجع.

---

[← قبلی](21-production-pitfalls-and-hardening.md) | [فهرست](00-README.md) | [بعدی →](23-reference-glossary-and-checklists.md)
