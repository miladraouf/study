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

# ۱۰. اشتباهات روزمرهٔ موازی‌کاری

**هدف یادگیری:** دامنه‌ای را بشناسید که حتی بعد از فهم Worktree هنوز پروژه‌ها را خراب می‌کنند.

**پیش‌نیاز:** [فصل ۹](09-task-partitioning-without-collision.md)

**خروجی پایان فصل:** چک‌لیست ضددام برای شروع هر جلسهٔ موازی.

---

## ۱۰.۱ دو Chat روی یک Root

علامت: تغییرات «غیب» می‌شوند یا روی هم می‌افتند.  
درمان: قانون فصل ۵ — Writer دوم فقط بعد از Worktree جدا.

## ۱۰.۲ ساخت Worktree از روی Branch کثیف

اگر Main پر از تغییرات نامرتبط باشد، بعضی جریان‌ها همان WIP را به Worktree جدید هم می‌کشند یا مبنای نامشخص می‌سازند.

عادت:

```bash
git status
# یا Commit، یا Stash آگاهانه، یا همان WIP را عمدی نگه دارید
```

## ۱۰.۳ فراموش کردن نصب وابستگی

Worktree فایل‌ها را دارد؛ `node_modules` را نه. Agent صد خط «پیدا نشدن ماژول» می‌سازد و بعد راه‌حل‌های عجیب پیشنهاد می‌دهد.

درمان: `worktrees.json` یا چک‌لیست دستی `npm ci` / معادل.

## ۱۰.۴ پورت و دیتابیس مشترک

هر دو `npm run dev` → یکی می‌میرد. هر دو Migration → Schema جنگ.

درمان: یک Agent بدون سرور (فقط تست واحد) یا پورت/DB جدا ([فصل ۱۴](14-runtime-isolation-ports-dbs-env.md)).

## ۱۰.۵ هر دو Lockfile را عوض می‌کنند

Merge Lockfile از دردناک‌ترین Conflictهاست.

درمان: مالک واحد برای وابستگی؛ بقیه Forbidden.

## ۱۰.۶ Apply کردن همهٔ Worktreeها با عجله

در Best-of-N یا چند فیچر، Apply پیاپی روی فایل مشترک = آشوب.  
درمان: یکی را برنده کنید؛ بقیه را حذف یا Cherry-pick انتخابی.

## ۱۰.۷ نام‌گذاری مبهم

`../myapp-temp` و `../myapp-temp2` بعد از ۴۸ ساعت بی‌معنی‌اند.  
درمان: نام هم‌تراز Branch/مأموریت.

## ۱۰.۸ حذف پوشه با File Explorer

متادیتای Git می‌ماند؛ `worktree list` شبح نشان می‌دهد.  
درمان: `git worktree remove` و در صورت نیاز `prune`.

## ۱۰.۹ موازی کردن کار وابسته به‌صورت ساختگی

«هم API را بنویس هم UI را» بدون Contract ثابت. هر دو سبز محلی، قرمز Integration.

درمان: Contract-First یا سریالی کردن.

## ۱۰.۱۰ اعتماد کور به Agent برای Merge نهایی

Agent می‌تواند کمک کند؛ مسئولیت Integrator با شماست. تست، Diff و PR Description را خودتان یا با Review آگاهانه ببندید.

## ۱۰.۱۱ چک‌لیست ضددام (کپی برای روزانه)

- [ ] هر Writer یک Root/Branch دارد
- [ ] Allowed/Forbidden paths در Prompt هست
- [ ] Dependencies در Worktree نصب شده
- [ ] پورت/DB تداخل ندارد
- [ ] Lockfile مالک واحد دارد
- [ ] می‌دانم ترتیب Merge چیست
- [ ] نام Worktree معنادار است
- [ ] بعد از اتمام، remove/prune در تقویم ذهنی‌ام هست

## ۱۰.۱۲ جمع‌بندی

بیشتر شکست‌ها از نادیده گرفتن جزئیات عملی است نه از خود Git. این فصل را وقتی چیزی «عجیب» شد دوباره بخوانید.

**قبلی:** [شکستن کار](09-task-partitioning-without-collision.md) · **بعدی:** [`worktrees.json` و Setup](11-worktrees-json-and-setup.md)
