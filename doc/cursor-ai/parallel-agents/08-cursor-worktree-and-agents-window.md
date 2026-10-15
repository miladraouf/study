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

# ۸. Cursor: `/worktree` و Agents Window

**هدف یادگیری:** قابلیت‌های بومی Cursor برای Parallel Agents را جایگزین Clone دستی کنید.

**پیش‌نیاز:** [فصل ۷](07-open-worktrees-in-ide.md)؛ آشنایی با Agent Mode در Cursor

**خروجی پایان فصل:** یک Task را با `/worktree` ایزوله اجرا کنید و نتیجه را Apply یا به‌صورت PR خارج کنید.

---

## ۸.۱ چرا Cursor این را توکار کرده؟

موازی‌کاری Agent بدون Isolation فایل، یکی از رایج‌ترین منابع آشوب است. Cursor با Worktree به Agent یک Checkout جدا می‌دهد: فایل‌ها، وابستگی‌ها و تغییرات از Main Checkout شما جدا می‌مانند.

منبع رسمی: [Worktrees](https://cursor.com/docs/configuration/worktrees) و [Agents Window](https://cursor.com/docs/agent/agents-window).

## ۸.۲ دو سطح رابط

### الف) Editor کلاسیک (IDE)

برای کار عمیق روی فایل‌ها، Extensionها و Split Editor. در IDE از فرمان‌های Skill مثل:

```text
/worktree fix the failing auth tests and update the login copy
```

استفاده کنید تا بقیهٔ همان Chat در Checkout جدا ادامه یابد.

فرمان‌های مکمل رایج:

- `/apply-worktree` — آوردن تغییرات به Checkout اصلی برای تست محلی
- `/delete-worktree` — حذف Checkout ایزوله وقتی کار تمام است

بررسی دستی:

```bash
git worktree list
```

### ب) Agents Window

رابط Agent-first برای مدیریت هم‌زمان چند Agent روی Local، Cloud، SSH و چند Workspace. Worktree اینجا UI-native است: می‌توانید Agent را در Worktree شروع یا به Worktree منتقل کنید.

باز کردن (از Editor):

```text
Cmd/Ctrl+Shift+P → Open Agents Window
```

برگشت به IDE:

```text
Cmd/Ctrl+Shift+P → Open IDE
```

انتخاب رابط:

| ترجیح شما | رابط |
|-----------|------|
| مدیریت چند Agent موازی به‌عنوان کار اصلی | Agents Window |
| ویرایش دستی زیاد + Extensionهای VS Code | Editor |
| هر دو | هم‌زمان ممکن است؛ بر اساس لحظه جابه‌جا شوید |

## ۸.۳ جریان روزمره با `/worktree`

1. در Repo اصلی، وضعیت را نسبتاً تمیز کنید (یا آگاهانه WIP نگه دارید)
2. Chat جدید → `/worktree` + شرح Task
3. Cursor Checkout جدا می‌سازد؛ Agent آنجا کار می‌کند
4. Diff را در همان فضای ایزوله Review کنید
5. یکی از این‌ها:
   - از داخل Worktree Commit/Push/PR
   - یا `/apply-worktree` به Main Checkout برای تست یکپارچه
6. `/delete-worktree` وقتی دیگر لازم نیست

نمونه Prompt کامل‌تر:

```text
/worktree

هدف: رفع تست‌های شکنندهٔ logout
محدوده: src/auth/** و tests/auth/**
به main دست نزن؛ روی Branch همین worktree بمان
در پایان: خلاصه تغییرات + نتیجهٔ تست
```

## ۸.۴ چند Agent موازی در عمل

الگوی پیشنهادی:

1. Taskها را Partition کنید ([فصل ۹](09-task-partitioning-without-collision.md))
2. برای هر Task یک Agent در Worktree جدا (از Agents Window یا چند `/worktree`)
3. Main Checkout را برای خودتان به‌عنوان Integrator نگه دارید
4. نتایج را یکی‌یکی Merge/Apply کنید — نه همه با هم روی فایل مشترک

برای مقایسهٔ چند مدل روی **یک** Task سخت به [فصل ۱۲](12-best-of-n-and-competing-solutions.md) بروید (`/best-of-n`).

## ۸.۵ Setup خودکار با `.cursor/worktrees.json`

وقتی Worktree ساخته می‌شود، Cursor می‌تواند فرمان‌های Setup را اجرا کند: نصب وابستگی، کپی `.env`، Migration و غیره.

جزئیات و مثال Node/Python/Windows در [فصل ۱۱](11-worktrees-json-and-setup.md). حداقل ذهنیت:

```json
{
  "setup-worktree": [
    "npm ci",
    "cp $ROOT_WORKTREE_PATH/.env .env"
  ]
}
```

روی Windows ترجیحاً `setup-worktree-windows` بگذارید.

Debug: پنل Output → `Worktrees Setup`.

## ۸.۶ Cleanup در Cursor

از Cursor 3.5 به بعد، Cleanup دوره‌ای Worktreeهای قدیمی برای محدود کردن دیسک وجود دارد (تنظیماتی مثل `cursor.worktreeMaxCount` و فاصلهٔ زمانی Cleanup). معنایش:

- Worktreeهای دستی/`git worktree add` هم ممکن است در چرخهٔ Cleanup دیده شوند
- نتیجهٔ مهم را Commit/Push کنید؛ به پوشهٔ موقت به‌عنوان آرشیو تکیه نکنید

## ۸.۷ ارتباط با ایدهٔ «چند IDE»

با Agents Window و `/worktree` اغلب **نیازی به چند IDE نیست**. یک Integrator در Main + چند Agent ایزوله کافی است.

هنوز هم می‌توانید یک Worktree را در Window جدا باز کنید اگر بخواهید دستی عمیق ویرایش کنید — ولی دیگر به چند Clone کامل وابسته نیستید.

## ۸.۸ دام‌های مخصوص Cursor

1. ندیدن اینکه Chat داخل Worktree است → همیشه Branch و Root را چک کنید
2. Apply کردن چند نتیجهٔ هم‌پوشان پشت‌سرهم → Conflict یا Overwrite
3. فراموش کردن Setup وابستگی → Agent در Worktree بدون `node_modules` خطا می‌دهد
4. تکیه به Worktree به‌عنوان Backup → Cleanup یا حذف تصادفی

## ۸.۹ جمع‌بندی

در Cursor، بهترین جایگزین چند Clone برای Parallel Agents همان Worktree توکار است: `/worktree` در IDE، مدیریت گسترده‌تر در Agents Window، و Apply/Delete آگاهانه. جزئیات Setup و Best-of-N در فصل‌های بعد.

**قبلی:** [باز کردن در IDE](07-open-worktrees-in-ide.md) · **بعدی:** [شکستن کار بدون برخورد](09-task-partitioning-without-collision.md)
