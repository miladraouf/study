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

# ۲۲. آزمایشگاه دست‌به‌کیبورد و پروژه‌های Expert

**هدف یادگیری:** مفاهیم دوره را روی یک Repo واقعی یا تمرینی اجرا و تثبیت کنید.

**پیش‌نیاز:** حداقل تا [فصل ۱۳](13-review-apply-merge-and-pr.md)؛ برای Labهای آخر تا فصل ۲۱

**خروجی پایان فصل:** حداقل سه Lab را کامل کرده باشید و یکی از پروژه‌های Expert را تحویل دهید.

---

## Lab A — اولین Worktree دستی (۳۰–۴۵ دقیقه)

1. در یک Repo تمیز `git worktree add` با Branch جدید بزنید
2. در Worktree یک فایل بی‌خطر اضافه و Commit کنید
3. در Main تأیید کنید فایل آنجا نیست
4. `git worktree list` را تفسیر کنید
5. Worktree را `remove` و Branch را پاک کنید

معیار موفقیت: بدون استفاده از Clone دوم، Isolation فایل را ببینید.

## Lab B — دو IDE / دو Window (۴۵ دقیقه)

1. دو Worktree برای دو مأموریت کم‌هم‌پوشان بسازید
2. هر کدام را در یک Window باز کنید
3. در شروع هر Chat سه فرمان `pwd` / Branch / toplevel را بگیرید
4. به هر Agent Scope Forbidden بدهید
5. دو Commit جدا بسازید (Push اختیاری)

معیار موفقیت: هیچ فایلی خارج از Scope تغییر نکند.

## Lab C — Cursor `/worktree` (۴۵ دقیقه)

1. روی یک باگ یا بهبود کوچک `/worktree` بزنید
2. Setup وابستگی را مشاهده/درمان کنید
3. Diff را Review کنید
4. یا PR بسازید یا `/apply-worktree` و بعد تصمیم بگیرید
5. `/delete-worktree` یا معادل Git

معیار موفقیت: Main قبل از تصمیم شما آلوده نشده باشد.

## Lab D — Collision عمدی (۶۰ دقیقه)

هدف آموزشی: درد Merge را یک‌بار عمدی تجربه کنید.

1. دو Worktree بسازید
2. عمداً هر دو را بگویید یک فایل README را در بخش‌های هم‌پوشان ویرایش کنند
3. هر دو را Commit کنید
4. سعی کنید پشت‌سرهم Merge کنید
5. Conflict را Resolve و یادداشت کنید چه Promptی جلوی این درد را می‌گرفت

## Lab E — Runtime Isolation (۶۰ دقیقه)

1. دو Worktree با `PORT` متفاوت
2. هر دو Dev Server را بالا بیاورید
3. تأیید کنید هر کدام کد خودش را سرو می‌کند
4. (اختیاری) دو `DATABASE_URL` جدا با یک Migration ساده

## Lab F — Best-of-N کوچک (۶۰–۹۰ دقیقه)

1. یک تست شکننده یا تابع با دو الگوریتم ممکن انتخاب کنید
2. معیار پذیرش را بنویسید
3. `/best-of-n` یا سه Worktree دستی با Prompt یکسان
4. برنده را انتخاب و بازنده‌ها را حذف کنید

## پروژهٔ Expert 1 — Playbook تیمی

یک سند یک‌صفحه‌ای برای تیم خودتان شامل:

- سقف Worktree
- قرارداد نام‌گذاری
- قالب Prompt Ownership
- سیاست Shared/Lockfile
- مسیر خروج PR/Apply
- Cleanup

## پروژهٔ Expert 2 — `worktrees.json` واقعی

برای Repo اصلی‌تان `.cursor/worktrees.json` + Script ویندوز/یونیکس بسازید طوری که Worktree تازه بعد از Setup بتواند تست واحد را اجرا کند.

## پروژهٔ Expert 3 — روز واقعی شبیه‌سازی‌شده

یک روز کاری فرضی با حداقل:

- یک Hotfix Worktree
- دو فیچر موازی
- یک Cloud یا شبیه‌سازی Job طولانی
- Fan-in مرتب با یادداشت ترتیب Merge

تحویل: لاگ فرمان‌ها + لینک/شناسه Branchها + درس‌آموخته‌ها.

## خودارزیابی

| مهارت | بلدم | نیاز تمرین |
|-------|------|------------|
| توضیح برتری Worktree بر Clone | | |
| ساخت/حذف Worktree | | |
| Partition با Ownership | | |
| `/worktree` و Apply | | |
| پورت/DB جدا | | |
| Best-of-N با معیار | | |
| Fan-in بدون آشوب | | |

## جمع‌بندی

خواندن Isolation را نمی‌سازد؛ Lab D و E معمولاً بیشترین یادگیری را دارند. بعد از Labs به [واژه‌نامه و چک‌لیست](23-glossary-and-checklists.md) بروید.

**قبلی:** [Orchestration](21-orchestration-patterns.md) · **بعدی:** [واژه‌نامه و چک‌لیست](23-glossary-and-checklists.md)
