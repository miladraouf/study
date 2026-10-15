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

# ۵. قانون یک Agent، یک Checkout، یک Branch

**هدف یادگیری:** یک قرارداد ساده و سخت‌گیرانه برای موازی‌کاری تعریف کنید که تقریباً همیشه جلوی آشوب را می‌گیرد.

**پیش‌نیاز:** [فصل ۴](04-git-worktree-fundamentals.md)

**خروجی پایان فصل:** بتوانید قبل از روشن کردن Agent دوم، چک‌لیست قانون طلایی را اعمال کنید.

---

## ۵.۱ قانون طلایی

> هر Agent که **فایل می‌نویسد** باید دقیقاً یک Working Tree اختصاصی و یک Branch اختصاصی داشته باشد. هیچ دو نویسنده‌ای روی یک Checkout مشترک کار نمی‌کنند.

این قانون عمداً ساده‌سازی است. استثناها وجود دارند، ولی پیش‌فرض تیم‌های سالم همین است.

## ۵.۲ سه ستون قانون

### ۱) یک Writer → یک Checkout

خواندن موازی آزاد است. نوشتن موازی بدون Checkout جدا ممنوع.

### ۲) یک Checkout → یک Branch

Worktree را روی Branch مشترک مبهم رها نکنید. نام Branch باید مأموریت را فاش کند:

```text
feat/invoices-pdf
fix/navbar-a11y
chore/ci-cache
experiment/search-ranking-b
```

### ۳) یک مأموریت → یک Scope نوشتاری

در Prompt مرز فایل/ماژول را بنویسید. Checkout جدا بدون Scope جدا فقط Conflict را به مرحلهٔ Merge پرتاب می‌کند.

## ۵.۳ چه چیزهایی از قانون خارج‌اند؟

این‌ها Writer موازی حساب نمی‌شوند و Worktree جدا برایشان اجباری نیست:

| نقش | چرا استثنا؟ |
|-----|-------------|
| Ask / توضیح کد | فایل نمی‌نویسد |
| Subagent کاوشگر | معمولاً فقط می‌خواند و خلاصه برمی‌گرداند |
| Reviewer روی Diff | اگر فقط نظر بدهد، نه Patch جدا روی همان Checkout |
| شما به‌عنوان Integrator | Merge نهایی را یکی‌یکی انجام می‌دهید |

اگر Reviewer هم فایل فیکس می‌کند، او هم Writer است → Checkout/Branch خودش یا حداقل بعد از اتمام Writer اول.

## ۵.۴ الگوی نام‌گذاری پیشنهادی

هم‌خوانی مسیر و Branch جلوی اشتباه انسانی را می‌گیرد:

```text
Branch:   feat/billing-invoice-pdf
Worktree: D:\dev\worktrees\myapp-feat-billing-invoice-pdf
Chat:     «billing invoice pdf»
PR title: feat: generate invoice PDF
```

روی Windows از نام‌های کوتاه و بدون کاراکتر عجیب استفاده کنید؛ مسیر خیلی طولانی گاهی ابزارها را می‌شکند.

## ۵.۵ چک‌لیست قبل از Agent دوم

- [ ] کار اول روی Branch مشخص Commit یا حداقل در Worktree خودش ایزوله است
- [ ] کار دوم فایل‌های هم‌پوشان بحرانی با کار اول ندارد (یا ترتیب Merge مشخص است)
- [ ] Worktree/Branch دوم ساخته شده
- [ ] پورت/DB در صورت نیاز جداست یا فقط یکی سرور بالا می‌آورد
- [ ] می‌دانید نتیجهٔ نهایی با PR جدا ادغام می‌شود یا Cherry-pick

اگر یکی از این‌ها «نمی‌دانم» است، هنوز موازی نکنید.

## ۵.۶ ضدالگوهای ممنوع

1. دو Chat Agent روی ریشهٔ یکسان پروژه با Edit
2. هر دو روی Branch `main` در Worktreeهای جدا (Git جلوی Checkout تکراری را می‌گیرد؛ اگر با Detach دورش بزنید، خودتان Conflict می‌سازید)
3. «موقت روی همان پوشه؛ بعداً جدا می‌کنیم»
4. یک Worktree برای سه مأموریت پشت‌سرهم بدون Branch جدید بینشان
5. Apply کردن هم‌زمان چند Worktree روی فایل‌های مشترک بدون Review

## ۵.۷ نسخهٔ تیمی قانون (یک پاراگراف آماده)

می‌توانید در `AGENTS.md` یا Rules پروژه بگذارید:

```text
Parallel writers must use separate git worktrees and branches.
Do not edit the main checkout unless the user explicitly asks.
State your allowed paths at the start of the task.
Prefer one PR per worktree.
```

## ۵.۸ جمع‌بندی

قانون طلایی: Writer موازی = Checkout جدا + Branch جدا + Scope جدا. بقیهٔ این دوره فقط پیاده‌سازی و لوازم جانبی همین قانون است.

**قبلی:** [مبانی Git Worktree](04-git-worktree-fundamentals.md) · **بعدی:** [گردش کار دستی با Worktree](06-manual-worktree-workflow.md)
