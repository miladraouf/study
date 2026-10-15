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

# ۱۴. طراحی استراتژی Exception در لایه‌های Application

**هدف یادگیری:** تصمیم بگیرید هر لایه چه چیزی پرتاب کند، چه چیزی بگیرد، و چه چیزی به کلاینت برگردانَد — طوری که لاگ‌ها قابل‌شکار بمانند.

**پیش‌نیاز:** [فصل ۱۰](10-wrapping-rethrow-and-preserving-cause.md) تا [فصل ۱۳](13-flood-retry-and-cascading-exceptions.md)

**خروجی پایان فصل:** برای یک سرویس سه لایه، جدول «throw / catch / log / translate» می‌نویسید.

---

## ۱. اصل‌ها

1. **Fail fast** برای پیش‌شرط‌های نقض‌شده (ورودی داخلی غلط).
2. **ترجمة مرز** برای جزئیات زیرساخت (SQL خام به کلاینت نرود).
3. **یک مالک لاگ** برای Trace کامل (معمولاً مرز API).
4. **Exception ≠ کنترل جریان عادی.**
5. **Cause را در مرزهای داخلی حفظ کن.**

## ۲. نقش هر لایه

| لایه | پرتاب می‌کند | می‌گیرد | لاگ کامل؟ |
|------|--------------|---------|-----------|
| Domain | نقض قاعدهٔ دامنه (Unchecked واضح) | به‌ندرت | خیر |
| Application / Service | Exception کاربرد (`OrderNotFound`, `PaymentFailed`) | زیرساخت را Wrap می‌کند | گاهی |
| Infrastructure | جزئیات فنی با Cause | — | خیر |
| API (Controller / Advice) | به HTTP/DTO خطا ترجمه | انواع دامنه | **بله** |

## ۳. انواع پیشنهادی (نمونه)

```text
AppException (unchecked)
├── NotFoundException        → 404
├── ConflictException        → 409
├── ValidationException      → 400
├── DependencyFailureException → 502/503  (با Cause فنی)
└── UnexpectedAppException   → 500
```

کلاینت پیام امن و کد می‌بیند؛ لاگ سرور Cause کامل دارد.

## ۴. چه چیزهایی را به کلاینت برنگردانید

- Stack Trace خام در پاسخ Production؛
- SQL و نام جدول داخلی؛
- مسیر فایل سرور؛
- جزئیات نسخهٔ Library.

این‌ها در لاگ سرور بمانند.

## ۵. جدول تصمیم throw در برابر return

| موقعیت | ترجیح |
|--------|--------|
| پیدا نشدن منبع در API عمومی | Exception دامنه یا `Optional` + ترجمه در مرز (یک سیاست تیمی) |
| Validation ورودی کاربر | پیام ساختاریافته؛ Exception یا Binding Result |
| Bug داخلی (null غیرمنتظره) | بگذار Unchecked بالا برود → 500 + لاگ |
| miss کش | مقدار خالی / Optional — نه Exception |

## ۶. اثر روی خواندن ترمینال

اگر استراتژی تمیز باشد:

- لایهٔ بیرونی لاگ یک نام دامنه دارد؛
- آخرین Cause فنی را نگه می‌دارد؛
- شما با فصل ۷ در ۳۰ ثانیه می‌رسید.

اگر هر لایه همه‌چیز را بلعد یا بدون Cause Wrap کند، هیچ الگوریتم شکاری جبران نمی‌کند.

## ۷. جمع‌بندی

استراتژی خوب Debug را ارزان می‌کند: ترجمه در مرز، Cause در داخل، لاگ یک‌بار، Exception برای استثنا.

---

**قبلی:** [۱۳. Flood](13-flood-retry-and-cascading-exceptions.md) · **بعدی:** [۱۵. Thread و Async](15-exceptions-in-threads-async-completablefuture.md)
