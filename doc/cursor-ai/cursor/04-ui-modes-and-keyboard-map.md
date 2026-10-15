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

# ۴. رابط کاربری، Modeها و میان‌برهای کلیدی

**هدف یادگیری:** پنل‌ها، Modeها و میان‌برهای اصلی را طوری بلد باشید که بدون گشتن در منو کار کنید.

**پیش‌نیاز:** [فصل‌های ۱ تا ۳](00-README.md)

**خروجی پایان فصل:** بتوانید در کمتر از ۳۰ ثانیه Mode درست را انتخاب و وظیفه را شروع کنید.

---

## ۴.۱ نقشهٔ رابط

اجزای مهم:

- **Editor:** ویرایش فایل‌ها مثل VS Code
- **Sidepanel / Agent Panel:** گفتگو با Agent و مشاهدهٔ Tool Callها
- **Terminal:** اجرای فرمان‌ها (توسط شما یا Agent)
- **Diff View:** بررسی تغییرات
- **Status Bar:** Tab، Indexing، مدل و وضعیت‌ها
- **Customize:** Rules، Skills، MCP، Plugins

در نسخه‌های جدید، Agents Window برای مدیریت چند Agent موازی و انتقال کار بین Local/Cloud/SSH هم مطرح است.

## ۴.۲ Modeهای اصلی

| Mode | بهترین کاربرد | ویرایش فایل؟ |
|------|----------------|--------------|
| **Agent** | ساخت فیچر، Refactor، باگ‌فیکس اجرایی | بله |
| **Ask** | فهم معماری، توضیح کد، اکتشاف | خیر (فقط‌خواندنی) |
| **Plan** | فیچر پیچیده؛ اول طرح، بعد تأیید | پس از تأیید Plan |
| **Debug** | باگ سخت با نیاز به شواهد Runtime | بله |

منبع: [Agent mode help](https://cursor.com/help/ai-features/agent.md).

تعویض Mode:

- `Shift+Tab` برای چرخش بین Modeها
- یا از Mode Picker در پنل Agent

نکته: تعویض Mode معمولاً Context جدا می‌سازد؛ برای وظیفهٔ جدید، Chat تازه ترجیح دارد.

## ۴.۳ میان‌برهای حیاتی

| عمل | Windows/Linux | Mac |
|-----|---------------|-----|
| Toggle Sidepanel / Agent | `Ctrl+I` یا `Ctrl+L` | `Cmd+I` یا `Cmd+L` |
| Inline Edit | `Ctrl+K` | `Cmd+K` |
| منوی Mode | `Ctrl+.` | `Cmd+.` |
| چرخش Modeهای Agent | `Shift+Tab` | `Shift+Tab` |
| تعویض مدل | `Ctrl+/` | `Cmd+/` |
| قبول پیشنهاد Tab | `Tab` | `Tab` |
| Command Palette | `Ctrl+Shift+P` | `Cmd+Shift+P` |

منبع: [Keyboard shortcuts](https://cursor.com/help/customization/keyboard-shortcuts.md).

سفارشی‌سازی: در Keyboard Shortcuts دنبال نام فرمان بگردید و Remap کنید.

## ۴.۴ جریان‌های روزمرهٔ UI

### جریان A — سؤال بدون تغییر

1. `Ctrl+I`
2. Mode = Ask
3. سؤال را بپرسید؛ فایل مرتبط را `@` کنید

### جریان B — ویرایش محلی سریع

1. کد را Select کنید
2. `Ctrl+K`
3. دستور کوتاه بدهید و Diff همان محدوده را ببینید

### جریان C — پیاده‌سازی

1. Mode = Agent (یا اول Plan)
2. هدف، محدودیت‌ها، معیار پذیرش را بنویسید
3. Tool Callها را تماشا کنید
4. Diff را Review کنید

### جریان D — باگ سمج

1. Mode = Debug
2. نحوهٔ Reproduce، لاگ، و انتظار را بدهید
3. اجازه دهید Agent شواهد Runtime جمع کند

## ۴.۵ صف پیام (Queue)

وقتی Agent مشغول است می‌توانید پیام بعدی را Queue کنید:

- `Enter`: پیام در صف می‌ماند
- `Cmd/Ctrl+Enter`: ارسال فوری برای تغییر مسیر

جزئیات در [Agent overview](https://cursor.com/docs/agent/overview.md).

## ۴.۶ Stop، Review، Restore

- **Stop:** توقف وسط کار برای تغییر رویکرد
- **Diff Review:** Accept/Reject بخش‌ها یا کل تغییر
- **Restore Checkpoint:** بازگشت به وضعیت قبلی جلسهٔ Agent

گسترش در [فصل ۸](08-review-checkpoints-and-undo.md).

## ۴.۷ Side Chat و چند گفتگو

برای موضوعات موازی، Chat جدا باز کنید تا Context قاطی نشود. از یک Chat غول‌پیکر برای ده وظیفهٔ بی‌ربط پرهیز کنید.

## ۴.۸ چک‌لیست ۳۰ ثانیه‌ای قبل از هر وظیفه

1. Mode درست است؟
2. مدل مناسب است؟
3. ریشهٔ پروژه درست باز است؟
4. آیا باید فایل/پوشه را `@` کنم؟
5. آیا این کار واقعاً نیاز به Shell/MCP دارد؟

## ۴.۹ جمع‌بندی و گام بعد

UI Cursor ساده است اگر Mode و میان‌بر را درونی کرده باشید. بیشتر اتلاف وقت از انتخاب Mode اشتباه یا Chat شلوغ می‌آید، نه از نبود قابلیت.

**قبلی:** [Context و Privacy](03-context-indexing-and-privacy.md)  
**بعدی:** [Tab، Inline Edit و Chat پایه](05-tab-inline-edit-and-chat.md)
