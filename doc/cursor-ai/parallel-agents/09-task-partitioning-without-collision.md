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

# ۹. شکستن کار بدون برخورد فایل

**هدف یادگیری:** کارها را طوری Partition کنید که Isolation فیزیکی با Isolation منطقی کامل شود.

**پیش‌نیاز:** [فصل ۸](08-cursor-worktree-and-agents-window.md)

**خروجی پایان فصل:** یک کار بزرگ را به ۲–۳ مأموریت موازی با مرز فایل مشخص بشکنید.

---

## ۹.۱ حقیقت تلخ

Worktree جلوی Overwrite هم‌زمان را می‌گیرد، ولی جلوی Conflict هنگام Merge را نمی‌گیرد. اگر دو Agent هر دو `package.json` و `App.tsx` را عوض کنند، فقط درد را عقب انداخته‌اید.

پس Parallelism واقعی از **طراحی مرز** می‌آید.

## ۹.۲ محورهای Partition

به ترتیب ترجیح:

1. **ماژول / Feature Folder** — بهترین محور (`billing` در برابر `settings`)
2. **لایه** — مثلاً API در برابر UI، فقط وقتی Contract ثابت است
3. **نوع کار** — پیاده‌سازی در برابر Docs/Tests؛ مراقب تست‌های وابسته باشید
4. **زمانی** — یکی Interface را می‌سازد، بعدی بعد از Merge ادامه می‌دهد (موازی واقعی نیست ولی امن است)

## ۹.۳ ماتریس هم‌پوشانی

قبل از موازی کردن، جدول کوچک بکشید:

| مسیر | Agent A | Agent B |
|------|---------|---------|
| `src/features/billing/**` | Write | — |
| `src/features/settings/**` | — | Write |
| `src/shared/ui/Button.tsx` | Read | Read |
| `package.json` | ؟ | ؟ |

اگر در ستون Write دو علامت برای یک مسیر دیدید، یا موازی نکنید یا مالک واحد تعیین کنید.

## ۹.۴ قرارداد مالکیت فایل (Ownership)

در Prompt هر Agent:

```text
You own:
- src/features/billing/**

Read-only OK:
- src/shared/**

Forbidden:
- src/features/settings/**
- package.json
- pnpm-lock.yaml

If you need a shared change, STOP and report instead of editing.
```

عبارت Stop مهم است: بهتر از «یک Import کوچک هم اضافه می‌کنم».

## ۹.۵ فایل‌های داغ (Hot Files) — همیشه خطرناک

این‌ها را عمداً سریالی کنید یا به یک Agent بدهید:

- `package.json` / Lockfile
- Configهای ریشه: `tsconfig`, `eslint`, `ci.yml`
- Router مرکزی، DI Container، Schema کلی DB
- فایل‌های i18n مونولیتیک اگر همه کلیدها یکجاست
- Snapshotهای بزرگ و Generated Code مشترک

الگوی سالم: Agent فیچر فقط کد فیچر را می‌نویسد؛ Integrator انسانی یا یک Agent جدا Lockfile را یک‌بار به‌روز می‌کند.

## ۹.۶ الگوی Contract-First برای وابستگی

وقتی B به خروجی A نیاز دارد:

```text
مرحله ۱ (کوتاه، سریالی): Agent A فقط Interface/DTO/Route را با Fake/ Stub می‌سازد و Merge می‌کند
مرحله ۲ (موازی): Agent A پیاده‌سازی کامل؛ Agent B مصرف‌کننده روی Contract پایدار
```

یا از ابتدا Mock توافقی در Shared بگذارید و هر دو روی آن کار کنند.

## ۹.۷ اندازهٔ مناسب Task موازی

نشانه‌های Task خوب برای موازی‌سازی:

- در کمتر از یک جلسهٔ Agent تمام می‌شود
- معیار پذیرش واضح دارد (تست/رفتار)
- مرز فایل در یک پاراگراف قابل توضیح است
- شکستش بقیه را بلاک نمی‌کند

نشانه‌های Task بد:

- «کل Auth را مدرن کن»
- «Perf را بهتر کن» بدون معیار
- چند دامنهٔ دامنهٔ متقاطع بدون مالک

## ۹.۸ تمرین

این درخواست را بشکنید:

> «صفحهٔ Checkout را سریع‌تر کن، متن دکمه‌ها را عوض کن، و لاگ پرداخت را به سیستم جدید بفرست.»

پیشنهاد شکستن:

1. `fix/checkout-copy` — فقط Copy/i18n دکمه‌ها  
2. `feat/payment-logging` — ارسال لاگ به سیستم جدید (Backend)  
3. `perf/checkout-render` — بعد از Merge دو تای قبلی یا با مرز مشخص کامپوننت‌های Render

۱ و ۲ معمولاً موازی امن‌اند. ۳ را وابسته یا با مالک فایل جدا طراحی کنید.

## ۹.۹ جمع‌بندی

Isolation پوشه بدون Ownership فایل ناقص است. Hot Files را سریالی کنید، Contract را اول ثابت کنید، و هر Agent را با لیست Allowed/Forbidden راه بیندازید.

**قبلی:** [Cursor Worktree](08-cursor-worktree-and-agents-window.md) · **بعدی:** [اشتباهات روزمره](10-everyday-mistakes.md)
