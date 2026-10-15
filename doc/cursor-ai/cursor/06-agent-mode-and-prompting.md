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

# ۶. Agent Mode و هنر Prompting

**هدف یادگیری:** به Agent وظایفی بدهید که قابل‌اجرا، محدود و قابل‌سنجش باشند.

**پیش‌نیاز:** [فصل ۵](05-tab-inline-edit-and-chat.md)

**خروجی پایان فصل:** یک قالب Prompt استاندارد داشته باشید و بدانید چه وقت Stop یا تغییر رویکرد لازم است.

---

## ۶.۱ Agent چه می‌کند؟

Agent می‌تواند فیچر بسازد، Refactor کند، باگ را فیکس کند، تست بنویسد و Shell اجرا کند. خودش تصمیم می‌گیرد کدام فایل را بخواند و چه ابزاری بزند.

شروع:

1. `Ctrl+I` / `Cmd+I`
2. Mode = Agent
3. درخواست مشخص بنویسید و Enter

منبع: [Agent help](https://cursor.com/help/ai-features/agent.md)، [Agent overview](https://cursor.com/docs/agent/overview.md).

## ۶.۲ ابزارهای رایج Agent

- جستجوی فایل/پوشه و محتوا
- خواندن فایل (از جمله تصویر)
- ویرایش فایل
- اجرای Terminal و پایش خروجی
- Web Search / Fetch
- Browser (تست UI)
- Image Generation (در صورت نیاز صریح)
- پرسش شفاف‌ساز از کاربر
- فراخوانی MCP Tools
- جستجوی Conversationهای قبلی

محدودیت تعداد Tool Call در یک وظیفه معمولاً عملاً خیلی بالاست؛ محدودیت واقعی معمولاً کیفیت Prompt و Context است.

## ۶.۳ قالب Prompt هفت‌بخشی

```text
هدف:
[یک جمله؛ چه چیزی باید درست شود یا ساخته شود]

زمینه:
[مسیرها، ماژول‌ها، لینک Issue]

محدودیت‌ها:
- فقط این مسیرها را تغییر بده: ...
- این کارها را نکن: ...
- از الگوی موجود X پیروی کن

معیار پذیرش:
- [ ] تست Y سبز شود
- [ ] Endpoint Z رفتار A را داشته باشد
- [ ] بدون تغییر Public API مگر ...

روش تأیید:
[فرمان تست / سناریوی دستی]

خروجی نهایی از تو:
خلاصه Diff + فرمان‌های اجراشده + ریسک‌های باقی‌مانده
```

## ۶.۴ مثال خوب در مقابل بد

### بد

```text
لاگین را بهتر کن
```

### خوب

```text
در src/auth جریان Login را طوری اصلاح کن که:
1) نرخ Limit روی /login اعمال شود (مطابق middleware موجود)
2) پیام خطای کاربر generic بماند ولی لاگ سمت سرور کد خطا داشته باشد
3) تست‌های tests/auth/login.* به‌روز و سبز شوند
فایل‌های Unrelated را لمس نکن. در پایان تست را اجرا کن.
```

## ۶.۵ تکنیک‌های Prompting موثر

1. **دامنه را ببندید:** «فقط `packages/api`»
2. **مرجع بدهید:** «مثل الگوی `src/billing/refund.ts`»
3. **ضدالگو را بگویید:** «از `any` استفاده نکن / Secret هاردکد نکن»
4. **ترتیب را مشخص کنید:** «اول Reproduce، بعد Fix، بعد Test»
5. **از Agent بخواهید قبل از تغییر بزرگ Plan کوتاه بدهد** یا از Plan Mode استفاده کنید
6. **یک وظیفه در هر Chat** برای کارهای نامرتبط

## ۶.۶ مدیریت حین اجرا

- Tool Callها را بخوانید؛ اگر مسیر اشتباه رفت Stop کنید.
- پیام را Queue کنید برای گام بعدی.
- اگر Agent سؤال پرسید، جواب کوتاه و قطعی بدهید.
- برای تغییر مسیر فوری از Send فوری (`Ctrl/Cmd+Enter`) استفاده کنید.

## ۶.۷ Subagents (اشاره)

Agent می‌تواند Subagent موازی برای تحقیق، شِل یا مرور بسازد. طراحی سفارشی در [فصل ۱۷](17-subagents-and-multi-agent.md).

## ۶.۸ چه وقت Agent را متوقف کنیم؟

- دارد فایل‌های خارج از دامنه را انبوه ویرایش می‌کند
- در حلقهٔ Fix ناموفق گیر کرده
- می‌خواهد Secret یا Migration خطرناک تولید کند بدون تأیید
- معیار پذیرش را فراموش کرده و فقط «کد بیشتر» می‌نویسد

در این حالت: Stop → محدودیت را صریح‌تر بنویسید → از Checkpoint برگردید اگر لازم است → دوباره شروع کنید.

## ۶.۹ تمرین

یک Issue واقعی کوچک انتخاب کنید و با قالب هفت‌بخشی به Agent بدهید. بعد از اتمام، بدون نگاه به خلاصهٔ Agent، Diff را خودتان Review کنید و ببینید آیا معیار پذیرش پوشش داده شده است.

## ۶.۱۰ جمع‌بندی و گام بعد

Agent قوی است وقتی هدف، مرز و معیار پذیرش روشن باشد. Prompt مبهم = کار مبهم، حتی با مدل قوی.

**قبلی:** [Tab و Inline Edit](05-tab-inline-edit-and-chat.md)  
**بعدی:** [Ask، Plan و Debug](07-ask-plan-debug-modes.md)
