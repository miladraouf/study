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

# ۲۳. Caching و Invalidation در مسیر خواندن

**هدف یادگیری:** Cache را به‌عنوان لایهٔ چرخهٔ حیات دادهٔ خواندنی ببینید؛ بفهمید Hit/Miss کجا رخ می‌دهد و Invalidation چرا سخت‌تر از Put است.

**پیش‌نیاز:** فصل‌های ۲۱–۲۲.

**خروجی پایان فصل:** برای یک کلید Cache می‌گویید کی پر می‌شود، کی منقضی/باطل می‌شود، و چه ریسک Consistency دارد.

---

## ۲۳.۱ جای Cache در مسیر

```text
Request خواندن
  → نگاه به Cache
  → Hit: برگرداندن مقدار
  → Miss: بارگذاری از DB → Put → بازگشت
```

لایه‌های رایج: in-process (Caffeine)، توزیع‌شده (Redis)، HTTP Cache-Control، L2 Hibernate.

---

## ۲۳.۲ چرخهٔ یک Entry

| رویداد | اثر |
|--------|-----|
| Put / Load | ایجاد Entry |
| Get Hit | تمدید آمار؛ گاهی TTL لغزشی |
| Eviction | حذف به‌خاطر ظرفیت |
| TTL Expire | حذف به‌خاطر زمان |
| Explicit Invalidate | حذف به‌خاطر نوشتن منبع |

مشکل اصلی: نوشتن DB بدون Invalidation → دادهٔ کهنه.

---

## ۲۳.۳ الگوهای Invalidation

- Cache-aside: اپلیکیشن مسئول Read/Put/Invalidate
- Write-through: نوشتن هم‌زمان به Cache و DB (پیچیده‌تر)
- TTL کوتاه: ساده اما کهنگی کنترل‌شده

برای دادهٔ مالی حساس، گاهی Cache نکردن درست‌تر از Cache بد است.

---

## ۲۳.۴ کلید و ارزش

کلید باید هویت منطقی را کامل کند (مثلاً `order:{id}` نه فقط id در چند مستأجر). ارزش بهتر است DTO غیرقابل‌تغییر باشد نه Entity Managed.

---

## ۲۳.۵ جمع‌بندی

Cache عمر داده را از عمر DB جدا می‌کند؛ بدون سیاست Invalidation، فقط باگ تأخیری می‌خرید. فصل بعد Messaging را به‌عنوان مسیر ناهم‌زمان می‌بینیم.

---

[← قبلی](22-request-thread-blocking-io-and-pools.md) | [فهرست](00-README.md) | [بعدی →](24-messaging-publish-and-consume.md)
