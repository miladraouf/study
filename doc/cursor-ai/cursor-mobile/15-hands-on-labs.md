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

# ۱۵. آزمایشگاه‌های عملی

**هدف یادگیری:** مسیرها را روی حساب واقعی‌تان دست‌به‌کیبورد تجربه کنید.

**پیش‌نیاز:** فصل‌های ۱ تا ۱۱؛ برای Lab D دسترسی Remote Control

**خروجی پایان فصل:** حداقل سه Lab را کامل کرده باشید.

---

## Lab A — PWA و اولین Cloud Agent از گوشی

هدف: اثبات مسیر Android/هر گوشی.

1. روی گوشی `cursor.com/agents` را باز و در صورت امکان PWA نصب کنید.
2. وارد شوید و یک Repo کم‌ریسک انتخاب کنید.
3. وظیفهٔ کوچک README/docs بدهید و Draft PR بخواهید.
4. گوشی را ۵ دقیقه قفل کنید؛ برگردید و پیشرفت را ببینید.
5. Diff را Review کنید؛ عمداً Merge نکنید مگر Repo آزمایشی است.

موفقیت: Agent بدون لپ‌تاپ روشن جلو رفته و PR/شاخه ساخته است.

## Lab B — ادامه روی دسکتاپ

هدف: Handoff.

1. همان Agent Lab A را روی لپ‌تاپ در Agents باز کنید.
2. یک Follow-up بدهید (مثلاً بهبود عنوان PR).
3. نتیجه را با موبایل هم ببینید.

موفقیت: یک Session واحد روی دو دستگاه دیده می‌شود.

## Lab C — Review سخت‌گیرانه روی موبایل

هدف: جلوگیری از Merge عجله‌ای.

1. یک PR با حداقل ۲ فایل منطقی پیدا کنید (یا بسازید).
2. روی موبایل چک‌لیست فصل ۷ را اجرا کنید.
3. یک Follow-up اصلاحی بفرستید.
4. تصمیم بگیرید: Merge / صبر / انتقال به دسکتاپ.

موفقیت: تصمیم مستند با دلیل، نه حسّی.

## Lab D — Remote Control (اختیاری)

هدف: هدایت ماشین روشن.

1. روی PC، Cursor ≥ ۳.۹.۸ و Remote Control را آماده کنید.
2. یک Agent محلی کوچک شروع کنید.
3. `/remote-control` بزنید.
4. از موبایل Follow-up بفرستید که یک فایل تستی را تغییر دهد.
5. روی PC ببینید فایل واقعاً عوض شده است.
6. PC را Sleep کنید و مشاهده کنید Tool call می‌ایستد (یادگیری محدودیت).

موفقیت: درک عملی وابستگی به بیدار بودن ماشین.

## Lab E — شکست عمدی Environment

هدف: عیب‌یابی.

1. در یک Environment آزمایشی، دستور تست را عمداً غلط بگذارید.
2. از موبایل Agent بزنید.
3. خطا را بخوانید.
4. Environment را درست کنید و Agent جدید بزنید.

موفقیت: تشخیص اینکه مشکل از موبایل نبوده است.

---

**قبلی:** [Playbook](14-scenario-decision-playbook.md)  
**بعدی:** [واژه‌نامه و چک‌لیست](16-glossary-and-checklists.md)
