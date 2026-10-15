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

# ۱۲. Best-of-N و راه‌حل‌های رقیب

**هدف یادگیری:** برای مسائل سخت چند راه‌حل موازی بسازید، مقایسه کنید و فقط برنده را نگه دارید.

**پیش‌نیاز:** [فصل ۱۱](11-worktrees-json-and-setup.md)؛ [فصل ۸](08-cursor-worktree-and-agents-window.md)

**خروجی پایان فصل:** بدانید `/best-of-n` چه می‌کند، چه نمی‌کند، و چطور برنده را Apply کنید.

---

## ۱۲.۱ دو نوع موازی‌کاری

| نوع | هدف | مثال |
|-----|-----|------|
| Parallel Tasks | چند کار متفاوت | Billing + Settings |
| Competing Solutions | چند جواب برای یک کار | سه مدل برای یک تست Flaky |

Best-of-N مال نوع دوم است. برای نوع اول چند `/worktree` یا چند Agent جدا کافی است.

## ۱۲.۲ `/best-of-n` در Cursor

ایده: یک Prompt، چند مدل/Run، هر کدام Worktree جدا. نتایج ایزوله می‌مانند؛ شما مقایسه می‌کنید و یکی را برنده می‌کنید.

نمونه:

```text
/best-of-n sonnet,gpt,composer fix the flaky logout test
```

طبق مستندات Cursor:

- برای مقایسهٔ مدل‌ها یا چند رویکرد روی تغییر سخت مناسب است
- **به‌صورت خودکار نتیجه را به Main Checkout Merge نمی‌کند**
- بعد از انتخاب برنده: Commit/Push از همان Worktree یا `/apply-worktree`

منبع: [Worktrees – Best of N](https://cursor.com/docs/configuration/worktrees).

## ۱۲.۳ چه وقت ارزش هزینه دارد؟

ارزشمند:

- باگ غیرقطعی / Flaky
- Refactor با چند استراتژی معماری
- وقتی کیفیت یک مدل روی این Repo ثابت نیست
- تصمیم‌های «یا A یا B» که برگشتشان گران است

کم‌ارزش:

- Rename ساده
- Copy Change
- کاری که معیار پذیرش مبهم دارد (هر N جواب را نمی‌توانید قضاوت کنید)
- وقتی بودجهٔ مدل محدود است و یک رویکرد واضح دارید

## ۱۲.۴ معیار مقایسه (قبل از اجرا بنویسید)

بدون معیار، Best-of-N فقط چند تاس است.

```text
موفق اگر:
1) تست‌های auth مربوطه سبز شوند (دوبار پشت‌سرهم)
2) سطح Diff کوچک‌تر از ۳۰ خط ترجیح دارد مگر توجیه معماری
3) Timeoutهای مصنوعی به تست اضافه نشود
4) API عمومی عوض نشود
```

از Agent بخواهید همین معیارها را در خلاصهٔ پایان گزارش کند.

## ۱۲.۵ الگوی انتخاب برنده

1. اول Failهای واضح را حذف کنید (تست قرمز، Scope خارج)
2. بین باقی‌مانده‌ها کوچک‌ترین Diff درست را ترجیح دهید
3. اگر یکی ایدهٔ بهتر و دیگری اجرای تمیزتر دارد، **ادغام دستی انتخابی** کنید — نه Apply کور هر دو روی هم
4. بازنده‌ها را Delete کنید تا دیسک و حواس پرت نشود

## ۱۲.۶ اشتباه رایج: Apply چند کاندید روی هم

کاندید A و B هر دو `logout.test.ts` را عوض کرده‌اند. Apply هر دو:

- Conflict می‌گیرید، یا
- یکی دیگری را Overwrite می‌کند، یا
- هیبرید بی‌معنی می‌ماند

قانون: یک برندهٔ اصلی؛ اگر تکه‌ای از بازنده لازم است، Cherry-pick آگاهانه یا کپی دستی محدود.

## ۱۲.۷ Best-of-N دستی بدون Cursor

```bash
git worktree add ../wt-a -b experiment/logout-a
git worktree add ../wt-b -b experiment/logout-b
git worktree add ../wt-c -b experiment/logout-c
```

در هر کدام یک Agent/مدل با Prompt یکسان + معیار یکسان. مقایسه با `git diff main...HEAD` و تست.

این همان مدل ذهنی زیر پوست `/best-of-n` است.

## ۱۲.۸ هزینه و انضباط

N برابر اجرا ≈ N برابر هزینه و دیسک. عادت خوب:

- N=2 یا ۳ برای شروع؛ ۵ فقط برای مسائل بحرانی
- Prompt را یک‌بار مهندسی کنید، بعد Parallel کنید
- نتیجه را همان روز تعیین تکلیف کنید

## ۱۲.۹ جمع‌بندی

Best-of-N = چند Checkout برای یک سؤال سخت. مقایسه با معیار ازپیش‌نوشته، یک برنده، Apply/PR همان یکی، حذف بقیه. برای کارهای متفاوت از هم، به Parallel Tasks برگردید نه Best-of-N.

**قبلی:** [Setup Worktree](11-worktrees-json-and-setup.md) · **بعدی:** [Review، Apply، Merge و PR](13-review-apply-merge-and-pr.md)
