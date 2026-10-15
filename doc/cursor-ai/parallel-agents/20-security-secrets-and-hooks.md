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

# ۲۰. امنیت، Secretها و Hookها در Worktree

**هدف یادگیری:** موازی‌کاری Agent را بدون پخش Secret و بدون دور زدن کنترل‌های Git انجام دهید.

**پیش‌نیاز:** [فصل ۱۹](19-automation-cleanup-disk.md)

**خروجی پایان فصل:** چک‌لیست امنیتی مخصوص Worktree/Agent موازی داشته باشید.

---

## ۲۰.۱ سطح حملهٔ جدید نیست؛ سطح پخش بیشتر است

هر Worktree یک کپی دیگر از `.env` و یک فرصت دیگر برای Commit تصادفی است. Cloud Agent هم یعنی Secret ممکن است به محیط دیگر برسد.

هدف: حداقل Secret لازم، عمر کوتاه، هیچ Commitی شامل راز.

## ۲۰.۲ قواعد Env

1. `.env` در `.gitignore` بماند
2. در Setup فقط از Root توسعه کپی شود، نه از Password Manager به‌صورت Plain در Prompt
3. برای Worktreeهای آزمایشی در صورت امکان Secretهای Fake/Test
4. Production Credential را به Best-of-N و Agentهای پرتعداد ندهید

نمونهٔ بد: چسباندن API Key داخل Prompt برای «راحتی هر سه Agent».

## ۲۰.۳ Hooks مشترک

Linked Worktreeها معمولاً از Hooks موجود در Git مشترک استفاده می‌کنند. یعنی:

- `pre-commit` روی همهٔ Worktreeها اعمال می‌شود (مگر Setup خاص)
- اگر Hookها را تضعیف کنید تا Agent راحت‌تر Commit کند، برای همه تضعیف شده

بهتر: Hookها را نگه دارید؛ به Agent بگویید مشکل Hook را درست کند نه اینکه `--no-verify` بزند. (و در کل از دور زدن Hook بدون دلیل صریح کاربر پرهیز شود.)

## ۲۰.۴ فایل‌های حساس و Ignore

مطمئن شوید این‌ها Ignore هستند و در Worktree جدید هم تولید/کپی امن دارند:

- `.env`, `.env.local`
- کلیدهای `*.pem`, credential JSON
- Dumpهای دیتابیس

`git status` را قبل از Commit در هر Worktree عادت کنید.

## ۲۰.۵ Cloud و حداقل دسترسی

- Tokenهای CI/Cloud را Scope کنید
- به Agent ابری فقط Repo/دسترسی لازم را بدهید
- لاگ خروجی Agent را برای نشت Secret سریع Scan چشمی کنید

## ۲۰.۶ قوانین پروژه برای Agent

در Rules / `AGENTS.md`:

```text
Never commit .env or secrets.
Never disable git hooks unless the user explicitly asks.
Prefer test credentials in worktrees.
If a secret might have leaked, stop and tell the user.
```

## ۲۰.۷ چک‌لیست امنیتی موازی

- [ ] `.env` کپی شده Commit نمی‌شود
- [ ] Production Secret در Worktree آزمایشی نیست
- [ ] Hookها عمداً دور زده نشده‌اند
- [ ] PRها از نظر فایل حساس Review شده‌اند
- [ ] Worktreeهای حاوی Secret وقتی تمام شدند حذف شده‌اند
- [ ] Tokenهای موقت Revoke شده‌اند (در صورت صدور)

## ۲۰.۸ جمع‌بندی

Isolation فایل جایگزین Hygiene امنیتی نمی‌شود. هر Checkout اضافه‌ای یعنی سطح پخش بیشتر برای Secret و فرصت بیشتر برای Commit اشتباه — با Env تست، Hook سالم و Review صریح مهارش کنید.

**قبلی:** [Cleanup و دیسک](19-automation-cleanup-disk.md) · **بعدی:** [الگوهای Orchestration](21-orchestration-patterns.md)
