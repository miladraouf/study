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

# ۱۶. Subagent در برابر Parallel Writer

**هدف یادگیری:** دو مفهوم «Context جدا» و «Checkout جدا» را قاطی نکنید و ابزار درست را انتخاب کنید.

**پیش‌نیاز:** [فصل ۱۵](15-cloud-agents-and-local-parallel.md)؛ آشنایی با ایدهٔ Subagent در Cursor

**خروجی پایان فصل:** برای پنج سناریو بگویید Subagent کافی است یا Worktree لازم است.

---

## ۱۶.۱ تعریف کوتاه

| مفهوم | چه چیزی جدا می‌شود؟ | هدف اصلی |
|-------|----------------------|----------|
| Subagent | Context، نقش، اغلب ابزارها | تمرکز، سرعت، عدم آلودگی Chat والد |
| Parallel Writer | Working Tree + Branch (+ Runtime) | جلوگیری از تداخل نوشتن فایل |

Subagent می‌تواند داخل همان Checkout والد کار کند. اگر دو Subagent هر دو Edit کنند، همان خطر تداخل فایل برمی‌گردد.

## ۱۶.۲ چه وقت فقط Subagent؟

- کاوش کدبیس و برگرداندن نقشهٔ فایل‌ها
- اجرای تست و خلاصه کردن شکست
- Review امنیتی/کیفی روی Diff بدون Patch موازی
- جستجوی Docs / وب و فشرده‌سازی نتیجه
- نقش «منتقد» بعد از پیاده‌سازی Agent اصلی

الگوی کلاسیک: Implementer در والد، Reviewer/Tester به‌صورت Subagent.

## ۱۶.۳ چه وقت Worktree / Parallel Writer؟

- دو فیچر هم‌زمان که هر دو کد می‌نویسند
- Best-of-N روی یک مسئله
- آزمایش مخرب که نباید Main را کثیف کند
- نیاز به نصب/Build جدا بدون بهم‌زدن محیط جاری

## ۱۶.۴ ترکیب قدرتمند

```text
Worktree A
  └─ Agent پیاده‌ساز
       ├─ Subagent کاوشگر (read-only)
       └─ Subagent تست‌رانر

Worktree B
  └─ Agent پیاده‌ساز دیگر
```

اینجا Isolation فایل بین A و B است؛ Isolation Context داخل هر کدام با Subagent.

## ۱۶.۵ اشتباه رایج: «Multi-Agent» گفتن بدون مشخص کردن لایه

عبارت Multi-Agent مبهم است. در درخواست‌ها بنویسید:

- «دو Subagent بخوانند و یکی بنویسد» یا
- «دو Writer در دو Worktree»

وگرنه ابزار ممکن است همان Checkout را شلوغ کند.

## ۱۶.۶ جدول تصمیم پنج‌سناریویی

| سناریو | انتخاب |
|--------|--------|
| پیدا کردن همهٔ Call Siteهای یک تابع | Subagent |
| همزمان فیکس UI و افزودن Endpoint | دو Worktree |
| نقد Diff همان PR | Subagent Reviewer |
| سه رویکرد برای الگوریتم جستجو | `/best-of-n` |
| اجرای Suite طولانی هنگام کدنویسی شما | Cloud یا Subagent تست روی Checkout جدا/CI |

## ۱۶.۷ ارجاع

جزئیات ساخت Subagent سفارشی و نقش‌ها: [Cursor فصل ۱۷](../cursor/17-subagents-and-multi-agent.md).

## ۱۶.۸ جمع‌بندی

Subagent مغزها را موازی می‌کند؛ Worktree قلم‌ها را. برای نوشتن موازی بدون تداخل، Worktree اجباری است؛ برای خواندن/نقد/تست کمکی، Subagent ارزان‌تر است.

**قبلی:** [Cloud و Local](15-cloud-agents-and-local-parallel.md) · **بعدی:** [مونوریپو و منابع مشترک](17-monorepo-shared-resources.md)
