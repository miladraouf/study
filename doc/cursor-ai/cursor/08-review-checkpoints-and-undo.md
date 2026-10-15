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

# ۸. بررسی Diff، Checkpoint و بازگشت تغییرات

**هدف یادگیری:** تغییرات Agent را مثل کد همکار Review کنید و بدون وحشت Rollback کنید.

**پیش‌نیاز:** [فصل ۶](06-agent-mode-and-prompting.md) و [فصل ۷](07-ask-plan-debug-modes.md)

**خروجی پایان فصل:** یک Review Loop شخصی داشته باشید که قبل از Commit اجرا می‌شود.

---

## ۸.۱ اصل طلایی

> خروجی Agent پیش‌نویس است تا زمانی که شما آن را بفهمید، بیازمایید و بپذیرید.

Accept کورکورانه = بدهی فنی با سرعت بیشتر.

## ۸.۲ Diff View

همان‌طور که Agent کار می‌کند، ویرایش‌ها اعمال می‌شوند و در Diff دیده می‌شوند:

- خط‌های اضافه‌شده / حذف‌شده را بخوانید
- بخش نامربوط را Reject کنید
- اگر جهت کلی غلط است Stop + اصلاح Prompt

برای Review سطح PR از Bugbot هم می‌توانید استفاده کنید ([فصل ۱۴](14-git-pr-and-bugbot.md)).

## ۸.۳ Checkpoint چیست؟

Checkpoint اسنپ‌شات محلی وضعیت فایل‌های تغییرکرده در جلسهٔ Agent است. Agent معمولاً قبل از تغییرات مهم Checkpoint می‌سازد.

کاربرد:

- کار اکتشافی
- Refactor پیچیده
- وقتی می‌خواهید به نقطهٔ امن قبل از بیراهه برگردید

بازگردانی:

- از Timeline چت روی Checkpoint بزنید و Restore کنید
- یا از `Restore Checkpoint` روی پیام قبلی

منبع: [Agent overview — Checkpoints](https://cursor.com/docs/agent/overview.md).

## ۸.۴ Checkpoint در مقابل Git

| موضوع | Checkpoint | Git |
|-------|------------|-----|
| ماندگاری | محلی، وابسته به جلسه | تاریخچهٔ پایدار ریپو |
| دامنه | تغییرات Agent | هر چیزی که Commit شود |
| همکاری تیمی | خیر | بله |
| مناسب برای | Undo سریع AI | Release، PR، Audit |

قانون: برای کارهای جدی، زود Commitهای کوچک و معنادار بزنید. Checkpoint را جایگزین Branch ندانید.

## ۸.۵ Review Loop پیشنهادی (۵ دقیقه)

1. **خلاصه:** Agent چه گفت انجام داده؟
2. **فهرست فایل‌ها:** آیا فایل غیرمنتظره هست؟
3. **Diff حساس:** Auth، Payment، Migration، Config، Lockfile
4. **تست:** همان فرمان پذیرش را خودتان یا Agent اجرا کنید
5. **تمیزی:** TODO الکی، کد مرده، Secret، Formatter
6. **تصمیم:** Keep / Partial Reject / Restore / ادامه با Prompt اصلاحی

## ۸.۶ استراتژی Partial Accept

گاهی ۸۰٪ خوب است و ۲۰٪ اضافه:

- بخش خوب را نگه دارید
- بخش بد را دستی یا با Prompt جدید اصلاح کنید
- از Agent بخواهید «فقط فایل‌های A و B را به حالت قبلی نزدیک کن و C را نگه دار» — یا از Git checkout انتخابی استفاده کنید

## ۸.۷ وقتی همه چیز خراب شد

ترتیب پیشنهادی:

1. Stop
2. Restore Checkpoint مناسب
3. اگر Checkpoint کافی نیست: `git status` / `git diff` / `git checkout -- <file>` یا `git restore`
4. اگر Commit شده: Revert روی Branch جدا
5. علت را در Prompt/Rules بنویسید تا تکرار نشود

## ۸.۸ چک‌لیست قبل از Commit

- [ ] Diff را خوانده‌ام نه فقط خلاصه را
- [ ] تست مرتبط سبز است
- [ ] هیچ Secret جدیدی commit نمی‌شود
- [ ] Scope همان Issue است
- [ ] پیام Commit علت را می‌گوید نه فقط «ai changes»

## ۸.۹ جمع‌بندی و گام بعد

سرعت بدون Review، فقط باگ را سریع‌تر به main می‌رساند. Checkpoint برای نجات جلسه است؛ Git برای نجات تیم.

**قبلی:** [Ask/Plan/Debug](07-ask-plan-debug-modes.md)  
**بعدی:** [مدل‌ها، Pricing و Usage](09-models-pricing-and-usage.md)
