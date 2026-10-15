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

# ۱. مدل ذهنی Exception: چرا وجود دارد و چه زمانی پرتاب می‌شود

**هدف یادگیری:** بفهمید Exception چیست، چه مشکلی را حل می‌کند، و چه زمانی باید انتظارش را داشته باشید — نه اینکه فقط `try/catch` حفظ کنید.

**پیش‌نیاز:** آشنایی با متد، کلاس، و اجرای یک برنامهٔ جاوا.

**خروجی پایان فصل:** می‌توانید برای یک سناریوی روزمره بگویید «اینجا Failure عادی است یا Exception غیرمنتظره»، و مسیر Propagation (انتشار) خطا را روی کاغذ بکشید.

---

## ۱. Exception یعنی چه؟

Exception (استثنا) یک شیء جاوا است که نشان می‌دهد **جریان عادی برنامه در یک نقطه شکست خورده** و کنترل باید از مسیر معمول خارج شود.

وقتی متدی `throw` می‌کند:

1. ساخت شیء Exception (معمولاً با پیام و Stack Trace)؛
2. توقف اجرای همان متد از همان خط؛
3. جست‌وجوی نزدیک‌ترین `catch` مناسب در پشتهٔ فراخوانی (Call Stack)؛
4. اگر پیدا نشود → Uncaught Exception → معمولاً Thread می‌میرد و Trace چاپ می‌شود.

> مدل ذهنی کوتاه: Exception مثل «گزارش حادثه + نقشهٔ مسیر تا محل حادثه» است. پیام می‌گوید چه شد؛ Stack Trace می‌گوید از کدام مسیر به آنجا رسیدید.

## ۲. Failure در برابر Bug در برابر Exception

این سه را قاطی نکنید:

| مفهوم | معنی | مثال |
|--------|------|------|
| **Expected Failure** (شکست قابل‌انتظار) | ورودی/وضعیت بیرونی نامعتبر؛ برنامه باید تحمل کند | فایل پیدا نشد، کاربر Token نداشت |
| **Bug** (اشکال منطقی) | فرض برنامه‌نویس غلط است | `null` جایی که نباید باشد، Index غلط |
| **Exception به‌عنوان سیگنال** | مکانیزم زبان برای گزارش Failure یا Bug | `IOException`، `NullPointerException` |

هر Exception لزوماً Bug نیست؛ هر Bug هم لزوماً با Exception دیده نمی‌شود (مثلاً نتیجهٔ اشتباه بدون پرتاب).

## ۳. مسیر عادی در برابر مسیر Exception

```text
مسیر عادی:   A → B → C → نتیجه

مسیر Exception:
  A → B → (throw در B) → پرش به catch در A (یا بالاتر)
                        → اگر catch نباشد: Uncaught
```

بدون Exception، باید هر متد کد خطا برگرداند و همهٔ لایه‌ها آن را چک کنند. Exception این قرارداد را متمرکز می‌کند، اما هزینه دارد: خوانایی Trace، احتمال بلعیدن خطا، و پیچیدگی Cause.

## ۴. چه کسی Exception را می‌سازد؟

سه منبع رایج:

1. **کد شما** — `throw new IllegalArgumentException("amount must be > 0")`
2. **JDK / Library** — مثلاً `Integer.parseInt("x")` → `NumberFormatException`
3. **زیرساخت** — JDBC، شبکه، فایل‌سیستم؛ اغلب به‌صورت Checked یا Wrap شده می‌آید

در لاگ Production معمولاً مخلوط هر سه را می‌بینید؛ هنر Debug این است که بفهمید **اولین پرتاب meaningfully کجا بوده**.

## ۵. Propagation: چرا Trace طولانی می‌شود؟

فرض کنید:

```text
Controller.handle()
  → OrderService.place()
    → InventoryClient.reserve()
      → HttpClient.send()   ← اینجا TimeoutException پرتاب می‌شود
```

اگر هیچ‌کس تا Controller نگیرد، Stack Trace همهٔ این فریم‌ها را نشان می‌دهد. طول Trace یعنی «عمق فراخوانی»، نه لزوماً «شدت خطا».

اگر لایه‌ای Exception را بگیرد و با نوع دیگری Wrap کند، یک بلوک `Caused by:` اضافه می‌شود (فصل ۶).

## ۶. دام‌های مدل ذهنی غلط

- **«هر Exception را باید بگیرم»** — نه؛ خیلی وقت‌ها باید بگذارید بالا برود تا لایهٔ درست ترجمه/لاگ کند.
- **«پیام Exception همیشه کافی است»** — نه؛ بدون Stack Trace محل واقعی را گم می‌کنید.
- **«اولین خط Trace همیشه مقصر است»** — نقطهٔ پرتاب است، نه همیشه محل باگ منطقی (مثلاً NPE به‌خاطر null از سه متد قبل).
- **«Error و Exception یکی‌اند»** — خیر؛ فصل بعد.

## ۷. آزمایش فکری

سناریو: کاربر با `id=0` درخواست می‌دهد؛ سرویس `findById(0)` را صدا می‌زند و `Optional` خالی برمی‌گرداند؛ Controller بدون چک `get()` می‌کند و NPE می‌خورد.

بپرسید:

1. Exception کجا پرتاب شد؟ (`Optional.get`)
2. Bug کجا بود؟ (Controller که فرض کرد همیشه مقدار هست)
3. در Trace کدام فریم «مال شما» است که باید اول باز شود؟

پاسخ درست معمولاً فریم Controller است، نه لزوماً خط داخل JDK.

## ۸. جمع‌بندی

Exception ابزار گزارش Failure در Call Stack است. برای مسلط شدن، اول Propagation و تفاوت Failure/Bug را بفهمید؛ بعد سراغ خواندن Trace بروید.

---

**قبلی:** [فهرست مجموعه](00-README.md) · **بعدی:** [۲. سلسله‌مراتب Throwable](02-throwable-hierarchy-checked-unchecked-error.md)
