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

# راهنمای جامع Git؛ دستورات، Optionها و جزئیات از صفر تا Expert

این مجموعه، **Git** را از مدل ذهنی Repository (مخزن) تا دستورات روزمره، Undo (خنثی‌سازی)، Branch (شاخه)، Remote (راه دور)، Rebase، امنیت، جزئیات داخلی Object Model و گردش‌کار تیمی آموزش می‌دهد. تمرکز روی **فرمان‌ها، Option (گزینه)ها، معنی خروجی و دامنه‌های رایج اشتباه** است.

> Git یک Distributed Version Control System (سیستم کنترل نسخهٔ توزیع‌شده) است: هر Clone یک کپی کامل از تاریخچه دارد. سه ناحیهٔ اصلی را همیشه در ذهن داشته باشید: Working Tree (درخت کاری)، Index/Staging Area (ناحیهٔ آماده‌سازی)، و Repository (تاریخچهٔ Commitها).

## ۱. Git در یک نگاه

در یک جریان معمولی:

1. فایل‌ها را در Working Tree ویرایش می‌کنید.
2. با `git add` تغییرات را به Index می‌برید (Staging).
3. با `git commit` یک Snapshot (تصویر لحظه‌ای) در تاریخچه ثبت می‌شود.
4. با `git push` تاریخچهٔ محلی به Remote (مثل GitHub) همگام می‌شود.
5. با `git fetch` / `git pull` تغییرات دیگران را می‌گیرید و در صورت نیاز Merge یا Rebase می‌کنید.

سه پرسش اصلی قبل از هر فرمان خطرناک:

- **روی چه چیزی** اثر می‌گذارد: Working Tree، Index، Commit محلی، یا Remote؟
- **آیا تاریخچهٔ منتشرشده** را بازنویسی می‌کند؟ (`--force`، `rebase` روی Branch مشترک، `amend` بعد از Push)
- **چگونه برمی‌گردم** اگر اشتباه شد؟ (`reflog`، `restore`، `revert`، Branch پشتیبان)

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی سه ناحیه، Objectها، Refها؛
- نصب، `git config` در سه سطح، Alias؛
- تقریباً همهٔ فرمان‌های روزمره و میانی با Optionهای پرکاربرد؛
- Branch، Merge، Rebase، Conflict (تعارض)؛
- Remote، Fetch، Pull، Push، Upstream؛
- Undo: `restore`، `reset`، `revert`، `clean`، `reflog`؛
- Stash، Tag، Cherry-pick، Bisect؛
- `.gitignore`، `.gitattributes`، اشاره به Git LFS؛
- Worktree، Submodule، Subtree؛
- Hook، امضای Commit، گردش‌کار تیمی؛
- Plumbing در حد فهم Expert و عیب‌یابی.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش کامل GitHub/GitLab UI، Actions/CI به‌عنوان محصول جدا؛
- مدیریت سرور Git خودمیزبان (Gitea، bare server عمیق)؛
- جایگزین‌های VCS مثل Mercurial یا SVN (فقط مقایسهٔ کوتاه در مبانی).

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [Git چیست و مدل ذهنی سه ناحیه](01-what-is-git-and-mental-model.md)
2. [نصب، `git config` و Alias](02-install-config-and-aliases.md)
3. [`init`، `clone` و ساختار Repository](03-init-clone-and-repository-layout.md)
4. [`status`، `diff` و Staging Area](04-status-diff-and-staging.md)

خروجی این سطح: می‌توانید Repo بسازید/کلون کنید، وضعیت را بخوانید، Diff ببینید و فایل را Stage کنید — و بدانید هر فرمان کدام ناحیه را لمس می‌کند.

### سطح دوم: Daily Use (کاربری روزمره)

5. [`commit`، پیام و Amend](05-commit-message-and-amend.md)
6. [`log`، `show`، `blame` و پیمایش تاریخچه](06-log-show-blame-and-history.md)
7. [Branch، `switch` و `checkout`](07-branch-switch-and-checkout.md)
8. [Merge، Conflict و Strategyها](08-merge-conflicts-and-strategies.md)
9. [Remote، `fetch`، `pull` و `push`](09-remote-fetch-pull-push.md)

خروجی این سطح: چرخهٔ روزانهٔ edit → stage → commit → push/pull را با Branch و Resolve Conflict انجام می‌دهید.

### سطح سوم: Intermediate (میانی)

10. [Rebase، Interactive Rebase و مقایسه با Merge](10-rebase-interactive-and-vs-merge.md)
11. [Undo: `restore`، `reset`، `revert`، `clean`](11-undo-reset-restore-revert-clean.md)
12. [Stash و کار موقت](12-stash-and-temporary-work.md)
13. [Tag، Release و Annotated Tag](13-tags-releases-and-notes.md)
14. [`.gitignore`، Attributes و Git LFS](14-gitignore-attributes-and-lfs.md)
15. [`cherry-pick`، `bisect` و `reflog`](15-cherry-pick-bisect-and-reflog.md)

خروجی این سطح: تاریخچه را تمیز نگه می‌دارید، اشتباهات را ایمن برمی‌گردانید، و با ابزارهای نجات (`reflog`، `bisect`) کار می‌کنید.

### سطح چهارم: Advanced و Expert

16. [Worktree، Submodule و Subtree](16-worktree-submodule-and-subtree.md)
17. [Hook، اتوماسیون و یکپارچگی با CI](17-hooks-ci-and-automation.md)
18. [داخلی‌ها: Object، Ref و Plumbing](18-internals-objects-refs-and-plumbing.md)
19. [امنیت، Signing و گردش‌کار تیمی](19-security-signing-and-team-workflows.md)
20. [عیب‌یابی، Performance و دام‌های رایج](20-troubleshooting-performance-and-pitfalls.md)
21. [آزمایشگاه‌های عملی و پروژه‌های Expert](21-hands-on-labs-and-expert-projects.md)
22. [مرجع فشرده، واژه‌نامه و Cheat Sheet فرمان‌ها](22-reference-glossary-and-command-cheatsheet.md)

خروجی این سطح: معماری داخلی را می‌فهمید، سیاست تیمی طراحی می‌کنید، و در حادثه با `reflog`/Objectها بازیابی می‌کنید.

## ۴. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۲۲ را به‌ترتیب بخوانید. بعد از فصل‌های ۴، ۹، ۱۱ و ۱۵ حتماً روی یک Repo آزمایشی تمرین کنید؛ فصل ۲۱ را بدون کیبورد رد نکنید.

### مسیر سریع «فقط روزانه»

`01 → 02 → 03 → 04 → 05 → 06 → 07 → 09 → 22`

### مسیر «ایمن‌سازی Undo و تاریخچه»

`01 → 04 → 05 → 11 → 10 → 15 → 20 → 22`

### مسیر Team Lead / Reviewer

`01 → 07 → 08 → 09 → 10 → 13 → 17 → 19 → 21`

### مسیر Expert / Internals

`01 → 18 → 15 → 16 → 20 → 21 → 22`

## ۵. پیش‌نیازها

- ترمینال (Bash، PowerShell یا Git Bash روی Windows)؛
- دسترسی به اینترنت برای `clone` از Remote (اختیاری ولی توصیه‌شده)؛
- یک پوشهٔ آزمایشی جدا از پروژه‌های واقعی برای تمرین فرمان‌های مخرب (`reset --hard`، `clean -fd`).

## ۶. قراردادهای این مجموعه

- اصطلاحات فنی انگلیسی می‌مانند و معنی فارسی در پرانتز می‌آید: Commit (تعهد/ثبت)، Branch (شاخه)، Remote (راه دور).
- مسیرها و بلوک‌های کد LTR هستند.
- Optionهای مهم در جدول یا لیست کنار فرمان آمده‌اند؛ برای فهرست کامل همیشه `git help <command>` یا `git <command> -h` را ببینید.
- روی Windows، مسیرها ممکن است با `/` در مثال‌ها نوشته شوند؛ در Git Bash هر دو شکل معمولاً کار می‌کند.

## ۷. مراجع رسمی

- [Git Documentation](https://git-scm.com/doc)
- [Pro Git Book](https://git-scm.com/book/en/v2)
- [`git help`](https://git-scm.com/docs) — هر فرمان یک صفحهٔ man دارد

---

**شروع یادگیری:** [فصل ۱ — مدل ذهنی](01-what-is-git-and-mental-model.md)
