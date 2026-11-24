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

# ۳۲. آزمایشگاه‌های دست‌به‌کیبورد و پروژه‌های Expert

**هدف یادگیری:** چرخه‌های این مجموعه را با آزمایش‌های عملی قفل کنید؛ از ردگیری Request تا Outbox و Security.

**پیش‌نیاز:** فصل‌های ۱–۳۱ (حداقل Foundations + Daily + داده + امنیت پایه).

**خروجی پایان فصل:** حداقل سه آزمایش را انجام داده و برای هر کدام مسیر اجرا را روی کاغذ/نوت مستند کرده‌اید.

---

## ۳۲.۱ آزمایش ۱ — ردگیری Request

1. یک Spring Boot Web ساده با یک `POST` بسازید.
2. Breakpoint بگذارید روی: Filter سفارشی، Controller، Service.
3. با HTTP Client صدا بزنید و ترتیب Stack را ثبت کنید.
4. یک Exception عمدی در Service بیندازید و ببینید Advice چه Statusی می‌سازد.

خروجی مورد انتظار: نمودار شخصی شما از فصل ۲ روی پروژهٔ واقعی.

---

## ۳۲.۲ آزمایش ۲ — Transaction و Pool

1. `spring.datasource.hikari.maximum-pool-size=2` بگذارید.
2. سه درخواست موازی با Tx طولانی (مثلاً `Thread.sleep` داخل `@Transactional`) بفرستید.
3. متریک/لاگ Borrow Timeout را ببینید.
4. sleep را بیرون Tx ببرید و مقایسه کنید.

خروجی: درک امانت Connection از فصل ۱۹–۲۰.

---

## ۳۲.۳ آزمایش ۳ — Lazy و Context

1. Entity با `@OneToMany` Lazy.
2. در Service بعد از Return، در Controller به collection دسترسی کنید (با Open-in-View خاموش).
3. `LazyInitializationException` را ببینید.
4. با DTO/Fetch Join درستش کنید.

---

## ۳۲.۴ آزمایش ۴ — Security Context

1. یک Endpoint محافظت‌شده با Role.
2. بدون Token/Session → ۴۰۱.
3. با هویت بدون Role → ۴۰۳.
4. MDC/`SecurityContext` را در Log چاپ و Clear را تأیید کنید.

---

## ۳۲.۵ پروژهٔ Expert پیشنهادی

سرویس سفارش کوچک با:

- API REST + Validation + DTO
- JPA + `@Transactional` مرز درست
- Idempotency Key روی ایجاد پرداخت
- Outbox جدول + Publisher فرضی
- لاگ با Correlation Id
- تست Slice برای MVC و JPA + یک تست Integration

معیار اتمام: README کوتاه که چرخهٔ هر Request حساس را شرح دهد.

---

## ۳۲.۶ جمع‌بندی

تا وقتی مسیر را با Debugger ندیده‌اید، مدل ذهنی کامل نشده است. فصل بعد مرجع فشرده است.

---

[← قبلی](31-reactive-vs-virtual-threads-io-decision.md) | [فهرست](00-README.md) | [بعدی →](33-reference-glossary-and-checklists.md)
