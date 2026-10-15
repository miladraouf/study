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

# ۱۳. Review، Apply، Merge و PR

**هدف یادگیری:** نتیجهٔ Agentهای ایزوله را بدون خراب کردن خط اصلی به محصول برگردانید.

**پیش‌نیاز:** [فصل ۱۲](12-best-of-n-and-competing-solutions.md)

**خروجی پایان فصل:** برای هر Worktree یکی از سه مسیر خروج را انتخاب و اجرا کنید: PR مستقیم، Apply به Main، یا دور انداختن.

---

## ۱۳.۱ سه مسیر خروج

```text
Worktree تمام شد
  ├─ A) Commit + Push + PR از خود Worktree     ← پیشنهادی برای فیچر/فیکس واقعی
  ├─ B) /apply-worktree به Main Checkout       ← برای تست یکپارچهٔ محلی سریع
  └─ C) Delete بدون Apply                      ← آزمایش شکست‌خورده / بازندهٔ Best-of-N
```

بیشتر تیم‌ها باید A را پیش‌فرض کنند. B وقتی مفید است که بخواهید چند دقیقه روی Main تست کنید، نه اینکه تاریخچه را دور بزنید.

## ۱۳.۲ Review قبل از هر خروج

چک حداقل:

1. `git diff` علیه Base (معمولاً `main`)
2. آیا خارج از Scope فایلی هست؟
3. آیا Lockfile/CI ناگهانی عوض شده؟
4. تست‌های مرتبط اجرا شده‌اند؟
5. Secret یا `.env` Commit نشده؟

از Agent بخواهید «خلاصهٔ ریسک» بدهد، ولی خودتان Diff را ببینید.

## ۱۳.۳ مسیر A — PR از Worktree

```bash
cd ../worktrees/myapp-feat-invoice-pdf
git status
git log --oneline main..HEAD
# تست‌ها
git push -u origin HEAD
gh pr create --title "feat(billing): invoice PDF" --body "..."
```

مزیت: Main محلی شما تمیز می‌ماند؛ CI روی Branch اجرا می‌شود؛ Review تیمی ممکن است.

## ۱۳.۴ مسیر B — Apply به Main

در Cursor: `/apply-worktree` پس از Review.

نکات عملی:

- اول Main را تا حد ممکن تمیز کنید
- بعد از Apply، تست Integration را روی Main اجرا کنید
- اگر خواستید نگه دارید، از Main یک Branch/Commit بسازید یا تغییرات را به Branch Worktree برگردانید — بسته به وضعیت
- Apply دوم از Worktree دیگر را فقط بعد از تثبیت اولی انجام دهید

اگر Conflict دیدید: فایل‌به‌فایل تصمیم بگیرید؛ Full Overwrite تکراری روی همان فایل از چند کارت ممنوع.

## ۱۳.۵ ترتیب Merge چند کار موازی

فرض: سه PR آماده است.

ترتیب پیشنهادی:

1. کم‌ریسک و کم‌هم‌پوشان (مثلاً Copy)
2. زیرساخت/Contract مشترک
3. فیچر بزرگ وابسته

بعد از هر Merge:

```bash
git switch main
git pull --ff-only
# در Worktreeهای باقی‌مانده:
git merge main
# یا rebase اگر قرارداد تیم اجازه می‌دهد
```

نگه داشتن Worktreeهای زنده روی Base قدیمی = Conflict دیرهنگام بیشتر.

## ۱۳.۶ وقتی Conflict اجتناب‌ناپذیر است

1. مالک دامنه تصمیم می‌گیرد نه «آخرین Apply»
2. تست‌های مرزی را دوباره اجرا کنید
3. Lockfile را با نصب مجدد یک‌باره بسازید نه Merge دستی کور
4. اگر Conflict مفهومی است (دو طراحی)، یکی را برگردانید نه اینکه هر دو را بقچه کنید

جزئیات بیشتر: [فصل ۱۸](18-reintegration-and-conflict-strategy.md).

## ۱۳.۷ پیام Commit و PR در کار موازی

در Body PR بنویسید:

- Worktree/Agent مأموریت چه بود
- چه مسیرهایی عمداً Forbidden بودند
- چه تست‌هایی سبز شد
- وابستگی به PRهای دیگر (اگر هست)

این برای آیندهٔ Debug طلاست.

## ۱۳.۸ پاکسازی بعد از Merge

```bash
git worktree remove ../worktrees/myapp-feat-invoice-pdf
git branch -d feat/invoice-pdf
```

در Cursor: `/delete-worktree` وقتی دیگر لازم نیست.

## ۱۳.۹ جمع‌بندی

خروج بدون مسیر مشخص همان‌قدر خطرناک است که ورود بدون Isolation. پیش‌فرض: PR از Worktree، Apply فقط برای تست آگاهانه، Delete برای بازنده‌ها، Merge یکی‌یکی با Rebase/Merge از `main`.

**قبلی:** [Best-of-N](12-best-of-n-and-competing-solutions.md) · **بعدی:** [Isolation زمان اجرا](14-runtime-isolation-ports-dbs-env.md)
