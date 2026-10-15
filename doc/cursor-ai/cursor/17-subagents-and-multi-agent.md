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

# ۱۷. Subagents و Multi-Agent Workflow

**هدف یادگیری:** کارهای بزرگ را به نقش‌های موازی بشکنید بدون اینکه Context اصلی فاسد شود.

**پیش‌نیاز:** [فصل ۶](06-agent-mode-and-prompting.md) و [فصل ۱۳](13-skills-hooks-and-plugins.md)

**خروجی پایان فصل:** یک Subagent سفارشی ساده طراحی کنید و سناریوی Multi-Agent مناسب/نامناسب را تشخیص دهید.

---

## ۱۷.۱ مشکل Context واحد

یک Agent واحد برای تحقیق گسترده + ویرایش + تست + مرور امنیتی، Context Window را سریع پر و تمرکز را خراب می‌کند. Subagentها کار را در Context جدا انجام می‌دهند و نتیجه را به Agent اصلی برمی‌گردانند.

منبع: [Subagents](https://cursor.com/docs/subagents.md)، [Multi-agent help](https://cursor.com/help/ai-features/multi-agent.md).

## ۱۷.۲ Subagent چیست؟

Subagent یک Agent تخصصی با دستورالعمل و اغلب ابزار محدودتر است که:

- موازی اجرا می‌شود
- Context جدا دارد
- نتیجهٔ خلاصه‌شده را به والد می‌دهد

نمونه‌های رایج داخلی: تحقیق کدبیس، اجرای شِل، مرور، کارهای مرورگر و غیره (بسته به نسخه).

## ۱۷.۳ ساخت Subagent سفارشی

می‌توانید با فایل‌های Markdown در `.cursor/agents/` نقش تعریف کنید. برای شروع از `/create-subagent` کمک بگیرید.

محتوای مفید یک Subagent:

- مأموریت یک‌جمله‌ای
- ورودی مورد انتظار
- خروجی اجباری (قالب)
- کارهایی که نباید بکند
- ابزارهای مجاز/ممنوع

مثال نقش‌ها:

- `explorer`: فقط کشف مسیر و وابستگی، بدون Edit
- `test-runner`: اجرای تست و خلاصهٔ شکست
- `security-reviewer`: بررسی Diff از زاویهٔ تهدید
- `docs-writer`: به‌روزرسانی Changelog/Docs

## ۱۷.۴ چه وقت Multi-Agent ارزش دارد؟

ارزشمند:

- تحقیق موازی در چند بخش مونوریپو
- یک نفر در حال Plan، دیگری در حال جمع Evidence
- Review مستقل از Implementer
- Cloud + Local هم‌زمان روی کارهای جدا

کم‌ارزش یا مضر:

- Rename ساده
- وقتی هماهنگی بین نقش‌ها بیشتر از خود کار است
- دو Agent که روی یک فایل بدون Isolation می‌نویسند

## ۱۷.۵ الگوی Worktree / Isolation

برای آزمایش موازی بدون خراب کردن Working Tree اصلی، از Worktree یا Branch جدا استفاده کنید. در اکوسیستم Cursor مفاهیمی مثل configuration worktrees و runnerهای ایزوله برای Best-of-N مطرح‌اند.

قانون: **نویسنده‌های موازی بدون Isolation = Conflict و آشوب.**

## ۱۷.۶ الگوی عملی «پیاده‌سازی + منتقد»

1. Agent اصلی Plan را می‌نویسد
2. Subagentexplorer فایل‌های درگیر را فهرست می‌کند
3. Agent اصلی پیاده می‌کند
4. Subagent تست را اجرا و گزارش می‌دهد
5. Subagent امنیتی Diff را می‌خواند
6. شما تصمیم Merge می‌گیرید

این تقلید سبک از تفکیک Duties در تیم‌های واقعی است.

## ۱۷.۷ مدیریت هزینه و پیچیدگی

هر Subagent = Usage اضافه.  
پس:

- فقط برای بخش‌های گرانِ فکری موازی‌سازی کنید
- خروجی را خلاصه بخواهید نه Dump کامل فایل‌ها
- سقف مشخص برای تعداد نقش‌ها بگذارید

## ۱۷.۸ Agents Window و کار موازی در UI

نسخه‌های جدید روی مدیریت چند Agent، Tile Layout و انتقال بین Local/Cloud/SSH تمرکز دارند. از UI برای دیدن وضعیت و جلوگیری از کارهای تکراری استفاده کنید.

## ۱۷.۹ جمع‌بندی و گام بعد

Multi-Agent قدرت مقیاس است، نه دکوراسیون. وقتی نقش، Isolation و قالب خروجی روشن باشد، سرعت واقعی می‌دهد؛ وگرنه فقط هزینه می‌سازد.

**قبلی:** [CLI و SDK](16-cli-headless-and-sdk.md)  
**بعدی:** [امنیت و Enterprise](18-security-privacy-and-enterprise.md)
