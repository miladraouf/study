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

# ۲۳. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** برگهٔ مرجع سریع برای واژگان و مسیر هویت Request.

**پیش‌نیاز:** استفاده پس از مطالعه یا هنگام Incident.

**خروجی پایان فصل:** می‌توانید با این صفحه یک Review امنیتی کوتاه انجام دهید.

---

## ۲۳.۱ مسیر فشرده

```text
Request → SecurityFilterChain → Authentication → SecurityContext
  → Authorization (URL/Method) → 200 یا 401/403
  → Clear Context در پایان
```

---

## ۲۳.۲ واژه‌نامه

| اصطلاح | معنی |
|--------|------|
| Principal | هویت احرازشده |
| Authority | مجوز اتمی |
| SecurityContext | جایگاه هویت فعلی |
| Resource Server | API اعتبارسنج توکن |
| CSRF Token | ضد جعل درخواست Cookie-based |
| Session Fixation | سوءاستفاده از Session Id از‌پیش‌داده |

---

## ۲۳.۳ چک‌لیست PR

- [ ] ۴۰۱/۴۰۳ درست
- [ ] CSRF/CORS آگاهانه
- [ ] Secret در لاگ نیست
- [ ] تست امنیتی برای مسیرهای حساس
- [ ] Actuator قفل است

---

## ۲۳.۴ ادامه

ستون فقرات: [java-backend](../java-backend/00-README.md) — Boot: [spring-boot](../spring-boot/00-README.md)

---

[← قبلی](22-hands-on-labs-and-expert-projects.md) | [فهرست](00-README.md)
