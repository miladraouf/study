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

# ۲۱. دام‌های Production و سخت‌سازی

**هدف یادگیری:** چک‌لیست سخت‌سازی امنیتی بک‌اند Spring را برای Release داشته باشید.

**پیش‌نیاز:** فصل‌های ۱۳–۱۹.

**خروجی پایان فصل:** قبل از Deploy یک چک‌لیست را روی سرویس اعمال می‌کنید.

---

## ۲۱.۱ دام‌های رایج

- CSRF خاموش روی فرم Session
- `permitAll` زیاد از حد
- Actuator باز روی اینترنت
- JWT بدون بررسی `aud`/`iss`
- لاگ کردن Token یا رمز
- CORS با `*` و Credentials

---

## ۲۱.۲ چک‌لیست سخت‌سازی

- [ ] TLS در لبه
- [ ] Secretها خارج از Image
- [ ] PasswordEncoder مدرن
- [ ] Session/Cookie: HttpOnly، Secure، SameSite مناسب
- [ ] Rate limit روی لاگین
- [ ] Headerهای امنیتی در لبه/اپ
- [ ] حداقل Privilege برای سرویس حساب DB

---

## ۲۱.۳ جمع‌بندی

امنیت چرخهٔ تمام‌نشدنی است. فصل بعد آزمایشگاه.

---

[← قبلی](20-testing-security-mockmvc-withmockuser.md) | [فهرست](00-README.md) | [بعدی →](22-hands-on-labs-and-expert-projects.md)
