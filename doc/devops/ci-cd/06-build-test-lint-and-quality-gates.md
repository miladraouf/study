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

# ۶. Build، Test، Lint و Quality Gate

Pipeline سبز بدون معنای کیفیت، فقط لامپ تزئینی است. این فصل Jobهای کیفیت را لایه‌بندی می‌کند و Quality Gate (دروازهٔ کیفیت) را به Merge وصل می‌کند.

**هدف یادگیری:** Lint، Unit Test، Coverage و Build را در Workflow بچینید؛ بدانید کدام شکست باید Merge را Block کند؛ و گزارش Test را طوری نگه دارید که در UI خوانده شود.

**پیش‌نیاز:** [فصل ۵ — اولین Pipeline](05-yaml-and-first-github-actions-pipeline.md)

**خروجی پایان فصل:** یک Workflow چندشغله دارید که Lint و Test اجباری‌اند، Build بعد از آن‌هاست، و شکست Coverage آستانه را قرمز می‌کند.

**قبلی:** [فصل ۵ — YAML و اولین Pipeline](05-yaml-and-first-github-actions-pipeline.md) | **بعدی:** [فصل ۷ — Secret، Variable و Environment](07-secrets-variables-and-protected-environments.md)

---

## ۶.۱ هرم کیفیت داخل CI

هر لایه را با هزینه و سیگنال بسنجید:

| لایه | باید Block کند؟ | نکته |
|------|-----------------|------|
| Format (`prettier`, `gofmt`) | بله، اگر تیم توافق کرده | سریع؛ اختلاف سلیقه را از Review خارج می‌کند |
| Lint / Typecheck | بله | باگ‌های احمقانه را قبل از Test می‌گیرد |
| Unit Test | بله | هستهٔ CI |
| Coverage آستانه | معمولاً بله، با عدد واقع‌بینانه | عدد را بت نکنید؛ مسیرهای حیاتی را بپوشانید |
| Integration Test | بله برای سرویس‌های وابسته | نیاز به Service Container یا Mock |
| E2E | روی `main` یا nightly؛ روی هر PR فقط دود | Flaky را قرنطینه کنید |
| Security Scan | هشدار روی PR، Gate سخت روی `main` | [فصل ۱۷](17-security-supply-chain-oidc-and-secrets.md) |
| Build | بله | «تست سبز ولی بسته‌بندی می‌شکند» ممنوع |

قانون عملی: چیزی که Developer نمی‌تواند محلی در کمتر از یک فرمان اجرا کند، در CI هم پایدار نمی‌ماند. اسکریپت‌های `package.json` / Makefile را منبع حقیقت کنید:

```json
{
  "scripts": {
    "lint": "eslint .",
    "test": "node --test",
    "build": "echo build-ok"
  }
}
```

CI فقط همان‌ها را صدا می‌زند. دو منبع حقیقت (`npm test` محلی فرق با CI) یعنی Drift.

---

## ۶.۲ الگوی Jobها

```yaml
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm run lint

  unit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm test

  build:
    needs: [lint, unit]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-artifact@v4
        with:
          name: dist-${{ github.sha }}
          path: dist/
```

`build` را به `needs` ببندید تا Artifact از کد قرمز ساخته نشود. اگر Lint جدا از Test بشکند، موازی بودن زمان را ذخیره می‌کند و مقصر در UI جدا دیده می‌شود.

---

## ۶.۳ گزارش Test (JUnit و UI)

خیلی از Runnerها خروجی متنی کافی است. برای PRهای بزرگ، گزارش XML به GitHub/GitLab کمک می‌کند شکست را فایل/خط نشان دهد.

نمونهٔ ایده (بسته به فریم‌ورک فرق می‌کند):

```yaml
- name: Test with JUnit reporter
  run: npm test -- --reporter junit --reporter-options output=junit.xml

- name: Publish test report
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: junit
    path: junit.xml
```

`if: always()` یعنی حتی اگر تست قرمز شد، گزارش آپلود شود — وگرنه دقیقاً وقتی به فایل نیاز دارید، نیست.

GitHub Check Annotation از بعضی Actionهای گزارش می‌آید؛ الزامی نیست برای شروع.

---

## ۶.۴ Coverage به‌عنوان Gate نه به‌عنوان بت

Coverage درصد خطوط اجرا شده است، نه درصد درستی محصول. آستانهٔ معقول برای شروع اغلب پایین‌تر از تبلیغات است (مثلاً ۵۰–۷۰٪ روی پوشهٔ `src` به‌جای ۹۹٪ روی همه چیز از جمله generated code).

الگوی Gate:

```yaml
- name: Coverage threshold
  run: npm test -- --coverage --coverageThreshold='{"global":{"lines":60}}'
```

اگر فریم‌ورک آستانه ندارد، Step جدا با ابزار Coverage همان کار را می‌کند و Exit Code غیرصفر می‌دهد.

دام‌ها:

- بالا بردن درصد با تست بی‌معنی (`expect(true).toBe(true)`)؛
- نادیده گرفتن فایل‌های حیاتی پرداخت/احراز هویت چون «سخت است»؛
- قرمز کردن PR به‌خاطر ۱٪ افت روی فایل Storybook.

بهتر: Coverage روی مسیرهای Critical اجباری؛ گزارش کلی اطلاع‌رسانی.

---

## ۶.۵ Integration Test و Service Container

اگر تست به Postgres نیاز دارد، GitHub Actions سرویس جانبی می‌دهد:

```yaml
unit:
  runs-on: ubuntu-latest
  services:
    postgres:
      image: postgres:16
      env:
        POSTGRES_PASSWORD: postgres
        POSTGRES_DB: app_test
      ports:
        - 5432:5432
      options: >-
        --health-cmd pg_isready
        --health-interval 10s
        --health-timeout 5s
        --health-retries 5
  env:
    DATABASE_URL: postgres://postgres:postgres@localhost:5432/app_test
  steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-node@v4
      with:
        node-version: "20"
        cache: npm
    - run: npm ci
    - run: npm test
```

رمز این Postgres **تست** است نه Production. هرگز Secret واقعی دیتابیس Prod را به Job تست ندهید.

اگر سرویس در Docker Compose محلی شماست، همان Compose را در CI با `docker compose up -d` هم می‌توان آورد — وقتی Docker روی Runner در دسترس است.

---

## ۶.۶ Quality Gate یعنی سیاست Merge

Job سبز در Actions کافی نیست مگر GitHub بداند Merge بدون آن ممنوع است.

مسیر (GitHub):

1. Settings → Branches → Branch protection / Ruleset روی `main`؛
2. Require a pull request before merging؛
3. Require status checks to pass: نام Jobها مثل `lint`، `unit`، `build`.

نام Check معمولاً **نام Job** است (و اگر Matrix باشد ترکیبی). بعد از اولین اجرای موفق، لیست Checkها در UI پر می‌شود.

تفاوت‌ها:

| حالت | نتیجه |
|------|--------|
| Check هست ولی Required نیست | افراد عجله‌ای Merge می‌کنند |
| Required روی Jobی که `if: false` می‌شود | Merge تا ابد قفل |
| Required فقط `lint` | تست شکسته Merge می‌شود |

سیاست پیشنهادی شروع: `lint` + `unit` Required؛ `e2e` روی `main` بعد از Merge یا nightly.

جزئیات Trigger و قوانین Branch در [فصل ۸](08-triggers-branching-and-pull-request-checks.md).

---

## ۶.۷ Fail-fast در برابر دیدن همهٔ شکست‌ها

به‌صورت پیش‌فرض اگر در Matrix یک سلول بشکند ممکن است بقیه Cancel شوند. برای Debug اول، دیدن **همه** سلول‌های قرمز مفید است:

در سطح Jobهای جدا، یک Lint قرمز مانع اجرای Test موازی نمی‌شود مگر `needs` داشته باشند. `build` را وابسته کنید؛ `lint` و `unit` را نه به هم.

گاهی می‌خواهید با اولین شکست کل Workflow را Cancel کنید تا دقیقهٔ Runner نسوزد — برای Matrix بزرگ منطقی است.

---

## ۶.۸ Flaky Test؛ دشمن اعتماد

آزمون شکننده گاهی سبز گاهی قرمز است بدون تغییر کد. علت‌ها: زمان (`sleep`)، ترتیب، شبکه، دادهٔ مشترک، وابستگی به ساعت سیستم.

رفتار غلط: «دوباره Run کن تا سبز شود» به‌عنوان فرآیند رسمی.

رفتار درست:

1. Retry محدود فقط برای لایهٔ شناخته‌شدهٔ شبکه (با احتیاط)؛
2. قرنطینه (`skip` با Issue) بهتر از قرمز تصادفی روی `main`؛
3. ثبت flake rate — [فصل ۱۵](15-debugging-failures-and-common-mistakes.md) و ۲۰.

اگر تیم عادت کند Check را Ignore کند، Quality Gate مرده است.

---

## ۶.۹ Build بعد از Test

حتی اگر Test به Artifact نیاز ندارد، یک `npm run build` / `mvn package` جدا جلوی «روی لپ‌تاپ TypeScript پاس است، در CI `tsc` می‌شکند» را می‌گیرد. خروجی را Upload کنید تا CD همان را Deploy کند — [فصل ۹](09-artifacts-releases-and-status-badges.md).

برای کتابخانه‌ها، `pack` / Publish خشک (`npm pack`) هم یک Gate است: آیا بسته اصلاً ساخته می‌شود؟

---

## ۶.۱۰ چک‌لیست پایان فصل

- [ ] `lint` و `test` اسکریپت محلی دارند و CI همان را صدا می‌زند؛
- [ ] Jobها موازی‌اند مگر وابستگی واقعی باشد؛
- [ ] Build به موفقیت کیفیت `needs` دارد؛
- [ ] Branch protection حداقل یک Check اجباری دارد؛
- [ ] Integration با DB تستی است نه Prod؛
- [ ] Coverage آستانهٔ مستند دارد نه عدد تصادفی ۹۹.

---

**جمع‌بندی:** کیفیت در CI یعنی همان فرمان‌های محلی با Exit Code، لایه‌بندی هزینه، و Gate روی Branch. لامپ سبز باید به سیاست Merge وصل باشد وگرنه تزئینی است.

**قبلی:** [فصل ۵ — YAML و اولین Pipeline](05-yaml-and-first-github-actions-pipeline.md) | **بعدی:** [فصل ۷ — Secret، Variable و Environment](07-secrets-variables-and-protected-environments.md)
