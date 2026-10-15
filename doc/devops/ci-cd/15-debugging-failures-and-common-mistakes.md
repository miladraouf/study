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

# ۱۵. عیب‌یابی شکست Pipeline و اشتباهات رایج

Pipeline قرمز یک فرصت است نه توهین. این فصل یک روش خواندن Log می‌دهد و کاتالوگ دامنه‌هایی که ۹۰٪ وقت تیم‌ها را می‌گیرند.

**هدف یادگیری:** شکست را از روی Job، Step و Exit Code طبقه‌بندی کنید؛ محلی Reproduce کنید؛ بین باگ محصول، باگ CI، flake و infa تفاوت بگذارید.

**پیش‌نیاز:** فصل‌های ۵ تا ۱۱ (بتوانید Workflow بخوانید)

**خروجی پایان فصل:** برای پنج پیام خطای نمونه، علت محتمل و اقدام اول را می‌گویید؛ و یک چک‌لیست «قبل از زدن Re-run» دارید.

**قبلی:** [فصل ۱۴ — Versioning و Changelog](14-versioning-semver-and-changelog.md) | **بعدی:** [فصل ۱۶ — استراتژی Deploy](16-deployment-strategies-blue-green-canary-rollback.md)

---

## ۱۵.۱ الگوریتم خواندن شکست

ترتیب را عوض نکنید:

1. **کدام Workflow و کدام SHA؟** نکند Run کهنه را می‌خوانید.
2. **کدام Job اول قرمز شد؟** `needs` یعنی بقیه Skip شده‌اند و مقصر نیستند.
3. **کدام Step؟** خط `##[error]` یا آخرین فرمان قبل از Exit.
4. **Exit Code و پیام ابزار** — نه فقط «Process completed with exit code 1».
5. **آیا محلی همان فرمان روی همان SHA شکست می‌خورد؟**

```bash
git fetch
git checkout <sha>
# همان نسخهٔ Runtime که setup-node قفل کرده
npm ci
npm test
```

اگر محلی سبز و CI قرمز است، تفاوت محیط است نه «GitHub خراب است» (گاهی GitHub هم خراب است؛ وضعیت Statuspage را ببینید، ولی اول تفاوت محیط).

---

## ۱۵.۲ طبقه‌بندی چهار سطل

| سطل | نشانه | اقدام |
|-----|--------|--------|
| باگ محصول | تست مشخص fail؛ محلی هم fail | Fix کد یا تست |
| باگ Pipeline | YAML، مسیر فایل، نسخهٔ Node، Secret خالی | Fix Workflow |
| Flake | همان SHA گاهی سبز | قرنطینه، لاگ بیشتر، حذف sleep |
| Infra | Runner پر، Registry 500، Rate limit | Retry محدود، آینه، Self-hosted ظرفیت |

«Re-run همهٔ Jobها» فقط برای سطل Infra یا Flake شناخته‌شده مجاز است؛ برای باگ محصول، Re-run وقت می‌سوزاند.

---

## ۱۵.۳ کاتالوگ دامنه‌های رایج

### YAML و پیکربندی

- تورفتگی، Tab، نقل‌قول `on: push:` اشتباه؛
- نام Job Required با نام واقعی فرق دارد (فاصله، ماتریس)؛
- `if:` غلط → Job Skip → Required Check قفل.

### وابستگی و Runtime

- `npm install` بدون Lockfile در CI ≠ محلی؛
- نسخهٔ Node محلی ۱۸، CI `node-version: 20`؛
- `EOL` ویندوز در اسکریپت Bash (`$?`).

### Checkout و مسیر

- فراموش `checkout`؛
- `working-directory` غلط؛
- Windows path در `ubuntu-latest`.

### Secret و مجوز

- Secret ست نشده (رشتهٔ خالی)؛ Login 401؛
- `permissions: contents: read` ولی Job می‌خواهد Release بسازد؛
- Environment protection: Job در waiting و شما فکر می‌کنید hang کرده.

### شبکه و سرویس خارجی

- npm Registry قطع؛ نیاز به Retry یا Cache؛
- Integration Test به API واقعی با Rate limit؛
- ساعت و DNS در Self-hosted.

### Docker

- Daemon روی Runner نیست؛
- Buildx cache مسموم؛
- Tag Push بدون Login.

### تست

- وابستگی به ترتیب فایل؛
- زمان مطلق (`new Date()` بدون freeze)؛
- پورت اشغال روی Self-hosted؛
- Snapshot UI با فونت متفاوت Linux.

### Git

- `fetch-depth: 1` وقتی Changelog به تاریخچهٔ کامل نیاز دارد؛
- PR از Fork و Secret.

---

## ۱۵.۴ تکنیک Reproduce محلی Actions

ابزارهایی مثل `act` Workflow را تقریبی اجرا می‌کنند؛ کامل نیستند (Secret، Service، تصویر GitHub). مفید برای YAML و Stepهای ساده. منبع حقیقت همچنان Run روی GitHub به‌اضافهٔ همان فرمان‌ها محلی است.

لاگ بیشتر:

```yaml
- name: Debug env
  run: |
    node -v
    pwd
    ls -la
```

`ACTIONS_STEP_DEBUG` Secret برای لاگ درونی Actions (حجیم؛ فقط موقت).

---

## ۱۵.۵ شکست‌های «سبز دروغین»

خطرناک‌تر از قرمز:

- فرمان تست پیدا نشد و Shell صفر برگرداند چون شرط بد؛
- `continue-on-error: true` روی Job اصلی؛
- Lint فقط Warning بدون `--max-warnings=0`؛
- `npm test` اسکریپت خالی `echo skip`.

Gate را با یک PR عمداً خراب (تست `expect(false)`) آزمایش کنید؛ باید Merge بسته شود.

---

## ۱۵.۶ وقتی `main` قرمز شد

1. Revert سریع Merge خراب اگر Fix طولانی است — `main` سبز اولویت دارد (فصل ۲).
2. Fix-forward اگر یک خط است و CI در چند دقیقه برمی‌گردد.
3. Slack/کانال تیم: «`main` red, SHA …, owner …».

قرمز ماندن یک روز یعنی همه PRها روی شن روان Merge می‌شوند.

---

## ۱۵.۷ Timeout، Cancel، OOM

- Job Timeout پیش‌فرض ممکن است E2E را بکشد — صریح `timeout-minutes` بگذارید.
- Concurrency Cancel یعنی لاگ «cancelled» نه fail محصول.
- OOM روی Runner کوچک: ماتریس را بشکنید، حافظهٔ Node (`NODE_OPTIONS`) را نسنجیده بالا نبرید.

---

## ۱۵.۸ چک‌لیست قبل از Re-run

- [ ] SHA و Branch را با PR تطبیق دادم؛
- [ ] Step دقیق را خواندم نه فقط وضعیت Job؛
- [ ] محلی روی همان SHA همان فرمان را زدم؛
- [ ] Secret/Environment waiting نیست؛
- [ ] Statuspage GitHub/GitLab/npm را اگر مشکوک به Infra است دیدم؛
- [ ] اگر flake است Issue زدم نه اینکه بی‌صدا Re-run کنم.

---

## ۱۵.۹ آزمایش فکری

پیام: `npm ci` → `peer dependency conflict`. محلی Developer قبلاً `npm install` کرده و `node_modules` کهنه دارد. CI درست می‌گوید. رفع: Lockfile را با همان نسخهٔ npm CI بازتولید و Commit کنید.

پیام: `Error: No such file dist/`. Build روی Windows محلی `dist\\` ساخته، CI Ubuntu `out/` از `tsc` config. رفع: `outDir` یکسان.

---

**جمع‌بندی:** اول SHA و Step، بعد Reproduce محلی، بعد سطل باگ/CI/flake/infra. Re-run ابزار تشخیص نیست. سبز دروغین از قرمز بدتر است.

**قبلی:** [فصل ۱۴ — Versioning و Changelog](14-versioning-semver-and-changelog.md) | **بعدی:** [فصل ۱۶ — استراتژی Deploy](16-deployment-strategies-blue-green-canary-rollback.md)
