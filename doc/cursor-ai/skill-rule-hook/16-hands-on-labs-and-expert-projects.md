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

# ۱۶. آزمایشگاه‌های عملی و پروژه‌های Expert

**هدف یادگیری:** آموخته‌ها را روی یک ریپوی واقعی پیاده و با معیار پذیرش بسنجید.

**پیش‌نیاز:** فصل‌های ۱ تا ۱۵ (حداقل مسیرهای سریع هر سازوکار)

**خروجی پایان فصل:** یک پشتهٔ کوچک Rule+Skill+Hook تست‌شده در پروژهٔ خودتان.

---

## ۱۶.۱ Lab A — اولین Rule (مبنایی)

**هدف:** Always Rule هسته + یک Rule با Glob.

1. بسازید: `.cursor/rules/000-project-core.mdc` با ۳–۵ قید واقعی پروژه.  
2. بسازید: Rule زبانی برای زبان اصلی ریپو با `globs`.  
3. Agent را باز کنید و وظیفه‌ای بدهید که هر دو را درگیر کند.  
4. در Customize تأیید کنید هر دو دیده می‌شوند.

**پذیرش:** Agent بدون یادآوری دوباره، قید هسته را رعایت می‌کند؛ روی فایل غیرمنطبق، Rule زبانی را بی‌جهت تحمیل نمی‌کند.

## ۱۶.۲ Lab B — اولین Skill (میانی)

**هدف:** Skill با Description قوی و یک reference.

1. `.cursor/skills/add-readme-section/SKILL.md`  
2. Description با Triggerهای «README»، «docs section»  
3. بدنه: ۳ گام + لینک به `references/template.md`  
4. یک‌بار با `/add-readme-section` و یک‌بار با زبان طبیعی تست کنید.

**پذیرش:** در هر دو حالت ساختار Template رعایت می‌شود؛ SKILL.md زیر حدود کوتاه می‌ماند.

## ۱۶.۳ Lab C — اولین Hook (میانی)

**هدف:** Gate یک فرمان خطرناک.

1. Project `hooks.json` با `beforeShellExecution`  
2. اسکریپت Node یا Bash/PowerShell سازگار با OS شما  
3. Deny برای الگوی خطرناک انتخابی (مثلاً `rm -rf /` یا force-push)  
4. با یک فرمان آزمایشی Trigger کنید و خروجی Hooks را ببینید

**پذیرش:** فرمان خطرناک مسدود یا Ask می‌شود؛ فرمان بی‌خطر allow است؛ JSON معتبر است.

## ۱۶.۴ Lab D — ترکیب سه لایه (پیشرفته)

سناریو: «افزودن Endpoint امن».

- Rule: قرارداد خطا و تست برای `src/api/**`  
- Skill: مراحل ساخت Endpoint + اجرای تست  
- Hook: Ask برای هر Shell شامل `curl` به production host  

**پذیرش:** ساخت Endpoint بدون کپی دستی قرارداد انجام می‌شود؛ تلاش برای curl پروداکشن متوقف/تأیید می‌شود.

## ۱۶.۵ پروژه Expert ۱ — پک onboarding ریپو

تحویل‌دادنی‌ها:

- `AGENTS.md` یک‌صفحه‌ای  
- ۵ Rule ماژولار با شماره  
- ۲ Skill (یکی `disable-model-invocation: true`)  
- ۱ Hook Format + ۱ Hook امنیتی با `failClosed`  
- سند کوتاه `docs/agent-customization.md` که Owner هر فایل را می‌گوید  

معیار Expert: عضو جدید تیم بدون توضیح شفاهی، در ۳۰ دقیقه همان رفتار Agent را می‌گیرد.

## ۱۶.۶ پروژه Expert ۲ — آماده‌سازی Cloud

- همهٔ Gateهای لازم را Command + Project کنید  
- Prompt hook نداشته باشید یا معادل Command بسازید  
- Personal-only را فهرست و تصمیم‌گیری کنید (Sync یا انتقال به Project)  
- ماتریس «روی Local / روی Cloud» را در جدول یک‌صفحه‌ای بنویسید  

## ۱۶.۷ پروژه Expert ۳ — مهاجرت

- Rules قدیمی Intelligent را با `/migrate-to-skills` بررسی کنید  
- خروجی را Critic و Descriptionها را بازنویسی کنید  
- Always/Globها را دست‌نخورده بگذارید و دلیل را مستند کنید  

## ۱۶.۸ نکات ایمنی تمرین

- روی ریپوی واقعی با Branch جدا تمرین کنید  
- Hook آزمایشی را با Matcher تنگ شروع کنید  
- هرگز Secret واقعی در فایل‌های آزمایشی نگذارید  

## ۱۶.۹ جمع‌بندی و گام بعد

تمرین بدون معیار پذیرش یادگیری را کامل نمی‌کند. فصل آخر مرجع فشرده است.

**قبلی:** [عیب‌یابی](15-debugging-performance-anti-patterns.md)  
**بعدی:** [مرجع و چک‌لیست](17-reference-glossary-and-checklists.md)
