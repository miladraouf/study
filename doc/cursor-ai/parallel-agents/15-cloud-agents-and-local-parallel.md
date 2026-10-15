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

# ۱۵. Cloud Agent در کنار کار Local

**هدف یادگیری:** بفهمید چه وقت کار را به Cloud بدهید تا لپ‌تاپ و Main Checkout آزاد بماند.

**پیش‌نیاز:** [فصل ۱۴](14-runtime-isolation-ports-dbs-env.md)؛ آشنایی کلی با Cursor Agent

**خروجی پایان فصل:** یک نقشهٔ ترکیبی Local Worktree + Cloud Agent برای یک روز کاری واقعی بکشید.

---

## ۱۵.۱ Cloud چه لایه‌ای اضافه می‌کند؟

Cloud Agent معمولاً روی VM/محیط جدا با Branch خودش کار می‌کند. یعنی علاوه بر جدا بودن فایل‌ها، CPU، شبکه و وابستگی‌های نصب‌شده هم از لپ‌تاپ شما جدا می‌شوند.

در Agents Window، Parallel Agents ابری و handoff بین Local و Cloud از قابلیت‌های کلیدی‌اند. جزئیات محصول در [Agents Window](https://cursor.com/docs/agent/agents-window) و دورهٔ [Cursor — Cloud Agents](../cursor/15-cloud-agents-automations-mobile.md).

## ۱۵.۲ چه وقت Cloud بهتر از Worktree محلی است؟

| نشانه | ترجیح |
|-------|--------|
| Build/Test سنگین لپ‌تاپ را قفل می‌کند | Cloud |
| کار طولانی «بگذار برود» | Cloud |
| نیاز به محیط لینوکس نزدیک CI | Cloud |
| ویرایش تعاملی سریع با فایل‌باز زیاد | Local |
| دیباگ UI با Browser محلی | Local |
| دو فیچر سبک موازی | Local Worktrees |
| یک Job شبانه + کار روزمره شما | Cloud + Local با هم |

## ۱۵.۳ الگوی روز ترکیبی

```text
شما روی main/local:
  - Review PRها
  - کار تعاملی کوچک

Cloud Agent:
  - Migration بزرگ / Suite تست طولانی
  - Refactor وسیع با CI

Local Worktree:
  - فیچر UI که باید ببینید
  - آزمایش سریع Prompt
```

قانون همان است: هر Writer یک Branch. فرقی نمی‌کند Writer روی لپ‌تاپ باشد یا VM.

## ۱۵.۴ Handoff (تحویل بین محیط‌ها)

الگوی سالم:

1. Cloud کار را تا PR یا تا نقطهٔ پایدار پیش می‌برد
2. شما PR را Review می‌کنید یا Agent را به Local می‌آورید برای لمس نهایی
3. برعکس: ایده را Local جرقه بزنید، کار طولانی را `/in-cloud` یا معادل UI به Cloud بدهید

از کپی دستی پچ بین محیط‌ها بدون Branch/PR اجتناب کنید مگر تغییرات خیلی کوچک.

## ۱۵.۵ چیزهایی که در Cloud هم باید رعایت شوند

- Scope و Forbidden paths در Prompt
- Secretها از طریق مکانیزم امن محصول/CI، نه Paste در Chat
- یک PR واضح با توضیح محیط اجرا
- عدم فرض روی دیتابیس محلی شما

## ۱۵.۶ هزینه و کنترل

Cloud موازی = هزینهٔ بیشتر. انضباط:

- کارهای مشخص با معیار پذیرش بفرستید نه «ببین چه می‌شود»
- تعداد Jobهای همزمان را محدود کنید
- نتیجهٔ ناموفق را سریع ببندید

## ۱۵.۷ جمع‌بندی

Worktree محلی برای موازی‌کاری روزمره بهترین پیش‌فرض است؛ Cloud وقتی Isolation ماشین و زمان طولانی می‌خواهید وارد می‌شود. ترکیبشان قدرتمند است اگر Integrator واحد (شما) ترتیب Merge را نگه دارد.

**قبلی:** [Isolation زمان اجرا](14-runtime-isolation-ports-dbs-env.md) · **بعدی:** [Subagent در برابر Parallel Writer](16-subagents-vs-parallel-writers.md)
