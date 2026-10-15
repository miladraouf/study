<!-- <style>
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
</style> -->

# ۲. لایه‌های Isolation

**هدف یادگیری:** Isolation را مثل لایه‌های پیاز ببینید و برای هر کار، حداقل لایهٔ لازم را انتخاب کنید.

**پیش‌نیاز:** [فصل ۱](01-mental-model-interference.md)

**خروجی پایان فصل:** برای یک سناریو بگویید کدام لایه‌ها ضروری‌اند و کدام‌ها Overkill هستند.

---

## ۲.۱ چرا لایه؟

اگر برای هر کار یک VM کامل بسازید، تداخل صفر می‌شود ولی هزینه و اصطکاک بالاست. حرفه‌ای‌ها **حداقل Isolation کافی** را برمی‌گزینند.

از داخل به بیرون:

```text
1) Scope / Prompt          ← قرارداد «چه چیزی را لمس نکن»
2) Context / Chat Session  ← حافظه و دستور جدا
3) Branch                  ← تاریخچهٔ Commit جدا
4) Working Tree / Worktree ← فایل و Index جدا
5) Runtime Env             ← پورت، Process، DB، .env
6) Machine / Cloud VM      ← سخت‌افزار و شبکهٔ جدا
```

هر لایهٔ پایین‌تر، لایهٔ بالاتر را تقویت می‌کند؛ جایگزین کامل آن نیست.

## ۲.۲ لایه ۱ — Scope Isolation

ارزان‌ترین و ضروری‌ترین لایه.

در Prompt بنویسید:

```text
فقط این مسیرها را تغییر بده:
- src/features/billing/**

این مسیرها را لمس نکن:
- src/features/auth/**
- package.json (مگر وابستگی جدید واقعاً لازم باشد)
```

بدون این لایه، حتی دو Worktree هم ممکن است بعداً روی یک فایل همگرا شوند.

## ۲.۳ لایه ۲ — Context / Session Isolation

دو Chat یا دو Subagent یعنی Context Window جدا. مفید برای:

- تحقیق موازی بدون آلوده کردن Chat پیاده‌سازی؛
- Review مستقل از Implementer.

کافی نیست برای دو نویسندهٔ فایل، مگر اینکه فقط یکی Edit کند.

جزئیات نقش‌ها: [فصل ۱۶](16-subagents-vs-parallel-writers.md) و دورهٔ Cursor فصل ۱۷.

## ۲.۴ لایه ۳ — Branch Isolation

هر کار یک Branch:

```text
feat/billing-invoice-pdf
fix/settings-copy
experiment/search-v2-a
```

مزیت: تاریخچهٔ تمیز، PR جدا، امکان Rollback. محدودیت: روی یک Working Tree واحد هم‌زمان فقط یک Branch Checkout است.

## ۲.۵ لایه ۴ — Working Tree Isolation

این همان چیزی است که چند Clone یا Worktree می‌دهد: دو پوشه با دو مجموعه فایل.

| ابزار | Working Tree جدا؟ | Object Database مشترک؟ |
|-------|-------------------|-------------------------|
| `git checkout` روی همان پوشه | خیر | بله |
| `git worktree add` | بله | بله |
| `git clone` دوباره | بله | خیر (کپی جدا) |
| Cloud Agent روی VM | بله (روی ماشین دیگر) | معمولاً از Remote |

برای موازی‌کاری محلی روزمره، لایهٔ ۴ با Worktree معمولاً نقطهٔ شیرین است.

## ۲.۶ لایه ۵ — Runtime Isolation

حتی با دو پوشه، این‌ها ممکن است مشترک بمانند:

- پورت `3000` / `8080`
- Docker Compose یکسان با نام Container ثابت
- دیتابیس محلی `localhost:5432`
- Redis، LocalStack، فایل قفل، Socket

راه‌حل‌ها در [فصل ۱۴](14-runtime-isolation-ports-dbs-env.md): پورت متفاوت، Schema/DB جدا، Compose Profile، یا اصلاً یکی را بدون سرور نگه دارید.

## ۲.۷ لایه ۶ — Machine / Cloud Isolation

وقتی لازم است:

- Build سنگین CPU/RAM را اشغال می‌کند؛
- نیاز به OS یا وابستگی متفاوت دارید؛
- می‌خواهید Agent ساعت‌ها بدون لپ‌تاپ شما کار کند.

Cursor Cloud Agents و VMهای ابری اینجا می‌نشینند. هزینه و تأخیر بیشتر از Worktree محلی است؛ Isolation قوی‌تر است.

## ۲.۸ ماتریس انتخاب سریع

| هدف | Scope | Session | Branch | Worktree | Runtime | Cloud |
|-----|-------|---------|--------|----------|---------|-------|
| یک فیچر کوچک، یک Agent | ✓ | یک Chat | ✓ | اختیاری | معمولاً نه | نه |
| دو فیچر موازی روی لپ‌تاپ | ✓ | دو Chat | ✓ | ✓ | در صورت نیاز | نه |
| چند مدل روی یک باگ سخت | ✓ | چند Run | ✓ | ✓ (`/best-of-n`) | در صورت نیاز | اختیاری |
| Job طولانی شبانه | ✓ | Cloud Session | ✓ | روی VM | روی VM | ✓ |
| آزمایش مخرب روی Toolchain | ✓ | جدا | ✓ | Clone یا VM | کامل | ترجیحاً |

## ۲.۹ جمع‌بندی

اول Scope، بعد Branch، برای نویسنده‌های موازی Working Tree، و فقط در صورت نیاز Runtime و Cloud. لایه‌های اضافه را بدون دلیل هزینه نکنید.

**قبلی:** [مدل ذهنی تداخل](01-mental-model-interference.md) · **بعدی:** [Clone در برابر Worktree](03-clone-vs-worktree-vs-branch.md)
