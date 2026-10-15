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

# ۱۹. عملکرد، هزینه، Concurrency و Monorepo

Pipeline کند یا گران، دور زده می‌شود. این فصل سرعت و پول را مثل ویژگی محصول طراحی می‌کند و Monorepo را به‌عنوان ضرب‌کنندهٔ هزینه می‌بیند.

**هدف یادگیری:** زمان را به صف، نصب، تست و Build بشکنید؛ Concurrency را درست تنظیم کنید؛ در Monorepo فقط چیز تغییرکرده را اجرا کنید.

**پیش‌نیاز:** [فصل ۱۰ — Cache و Matrix](10-caching-matrix-reusable-workflows.md)

**خروجی پایان فصل:** برای یک Workflow ۲۰ دقیقه‌ای حدس می‌زنید کدام برش بیشترین بازگشت را دارد؛ و یک استراتژی `paths` / affected packages می‌نویسید.

**قبلی:** [فصل ۱۸ — GitOps و IaC](18-gitops-kubernetes-and-infrastructure-as-code.md) | **بعدی:** [فصل ۲۰ — Observability و Incident](20-observability-sre-and-incident-runbooks.md)

---

## ۱۹.۱ بودجهٔ زمانی

هدف واقع‌بینانهٔ PR (Lint+Unit): حدود ۵–۱۰ دقیقه wall clock. E2E را به `main` یا nightly ببرید اگر PR را خفه می‌کند.

تجزیه:

| بخش | نشانه | اهرم |
|-----|--------|------|
| Queue | `queued` طولانی | Runner بیشتر، کوچک کردن Job، Concurrent کمتر بی‌دلیل |
| Checkout | Repo عظیم | `fetch-depth`، Sparse، نه LFS بی‌نیاز |
| نصب deps | هر Job از صفر | Cache درست، Job کمتر |
| تست | یک Job سریالی | موازی، sharding، جدا کردن کندها |
| Build Image | هر PR | Build فقط وقتی Dockerfile/سورس اپ عوض شد؛ Cache لایه |
| ماتریس | ضرب OS×نسخه | ماتریس کوچک روی PR |

اندازه‌گیری: زمان Job را چند روز ثبت کنید قبل از «بهینه‌سازی حدسی».

---

## ۱۹.۲ هزینه

SaaS: دقیقه × نرخ × تعداد Job. Self-hosted: ماشین بیکار هم پول است.

اتلاف‌های کلاسیک:

- ماتریس ۱۲تایی روی هر Typo README (با `paths` درست کنید)؛
- Re-run کل Workflow برای یک Job؛
- Cache miss دائمی به‌خاطر کلید بد → هم کند هم دانلود خروجی؛
- Workflow تکراری روی `push` و `pull_request` برای همان SHA (دوبار تست).

برای `push` به Branch PR و خود `pull_request`، اغلب یکی کافی است — معمولاً `pull_request`.

---

## ۱۹.۳ Concurrency و عادل بودن

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

روی Deploy Prod، Cancel وسط Apply ممکن است Cluster را نیمه رها کند — `false` و صف.

اولویت: بعضی Platformها Job Prod را جلو می‌اندازند. روی Actions ساده، جدا کردن Runner بزرگ‌تر برای `cd.yml` کمک می‌کند تا PRهای Lint صف Prod را نگیرند — Self-hosted با Label.

---

## ۱۹.۴ Sharding تست

به‌جای یک Job ۴۰ دقیقه‌ای:

```text
test (shard 1/4)
test (shard 2/4)
...
```

ابزار تست باید Split پایدار بدهد (بر اساس فایل). جمع کردن Coverage از Shardها نیاز به Merge گزارش دارد — در شروع اختیاری.

Fail-fast: برای PR مفید است اگر هزینه مهم باشد؛ برای nightly بهتر است همهٔ Shardها تمام شوند.

---

## ۱۹.۵ Monorepo

یک Commit ممکن است فقط `packages/ui` را عوض کند. اجرای تست همهٔ سرویس‌ها اسراف است.

ابزارها: Nx, Turborepo, Bazel, `git diff` دستی + اسکریپت.

اصل:

```text
affected(base...HEAD) → لیست پروژه → فقط Jobهای مربوط
```

`base` برای PR: SHAی `main` Merge-base نه «آخرین Commit خود Branch».

دام Required Check: اگر Job `svc-billing` Skip شود چون unaffected است، Check Required قفل می‌شود. راه‌حل‌ها:

- Job همیشه اجرا شود ولی فوری `echo skip` با موفقیت (هدررفت کم)؛
- یک Check واحد `ci-success` که منطق skip را داخل خود دارد؛
- Ruleset با Check پویا (سخت‌تر).

تغییر Workflow یا کتابخانهٔ مشترک باید دایرهٔ affected را بزرگ کند — از قلم نیفتد.

---

## ۱۹.۶ Remote Cache Build

Turborepo/Nx/Bazel می‌توانند خروجی Task را بین ماشین‌ها به اشتراک بگذارند. امنیت: Cache مسموم = تست سبز دروغین. دسترسی نوشتن به Remote Cache را محدود کنید؛ کلید را به SHA ورودی Task ببندید.

---

## ۱۹.۷ Runner بزرگ‌تر همیشه جواب نیست

۲× CPU اگر تست تک‌نخی باشد زمان را نصف نمی‌کند. اول پروفایل (`npm test` با reporter زمان فایل). سپس موازی داخل فرآیند، سپس Job موازی، سپس ماشین بزرگ‌تر.

Docker Build: Buildx `gha` cache؛ `cache-from` تصویر قبلی همان Branch.

---

## ۱۹.۸ سیاست تیمی سرعت

- بودجهٔ PR را بنویسید؛
- هر Job جدید باید توجیه «چرا روی هر PR» داشته باشد؛
- nightly برای Scan سنگین و E2E کامل؛
- داشبورد مدت زمان هفته‌به‌هفته (فصل ۲۰).

اگر میانگین PR از ۱۵ به ۴۵ دقیقه برود، Merge بدون صبر کردن شروع می‌شود و کیفیت می‌میرد — حتی اگر «تست بیشتر» دلیلش باشد. تست بیشتر را هوشمند کنید نه طولانی‌تر روی مسیر داغ.

---

**جمع‌بندی:** زمان را بشکنید، کار تکراری را Cache/Skip کنید، Monorepo را با affected و Check واحد رام کنید، Deploy را Cancel نکنید. سرعت یک ویژگی اعتماد است.

**قبلی:** [فصل ۱۸ — GitOps و IaC](18-gitops-kubernetes-and-infrastructure-as-code.md) | **بعدی:** [فصل ۲۰ — Observability و Incident](20-observability-sre-and-incident-runbooks.md)
