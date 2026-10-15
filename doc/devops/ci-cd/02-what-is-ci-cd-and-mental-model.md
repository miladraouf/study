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

# ۲. CI/CD چیست و مدل ذهنی Pipeline

عبارت CI/CD روی اسلایدها یک جعبه است؛ در عمل سه تعهد جداست که اغلب با هم قاطی می‌شوند. این فصل واژه‌ها را از هم جدا می‌کند و یک مدل ذهنی می‌سازد که تا فصل ۲۱ همان را گسترش می‌دهید.

**هدف یادگیری:** Continuous Integration، Continuous Delivery و Continuous Deployment را با مثال مرزی تعریف کنید و Pipeline را به‌صورت «رویداد → اجرا روی Runner → دروازهٔ کیفیت → Artifact → انتشار» ببینید.

**پیش‌نیاز:** [فصل ۱ — پیش‌نیازها](01-prerequisites-git-tests-and-environments.md)

**خروجی پایان فصل:** برای یک تغییر فرضی می‌گویید کدام قسمت CI است، کدام Delivery، و آیا Deployment خودکار باید روشن باشد یا نه.

**قبلی:** [فصل ۱ — پیش‌نیازها](01-prerequisites-git-tests-and-environments.md) | **بعدی:** [فصل ۳ — چرخهٔ تحویل و دلیل اتوماسیون](03-sdlc-manual-delivery-and-why-automation.md)

---

## ۲.۱ Continuous Integration (یکپارچه‌سازی پیوسته)

**CI** یعنی اعضای تیم تغییرات کوچک را زود به یک Branch مشترک (معمولاً `main`) نزدیک کنند، و هر ادغام **به‌صورت خودکار** Build و Test شود.

تعهدهای عملی CI:

1. **ادغام مکرر:** ساعت‌ها و روزها Branch جدا نگه نداشته باشید تا Merge جهنمی نشود.
2. **Build خودکار روی هر تغییر:** انسان «یادم باشد تست بگیرم» را جایگزین نکنید.
3. **بازخورد سریع:** اگر قرمز شد، همان Developer در همان روز Fix کند؛ صف قرمز روی هم تلنبار نشود.
4. **main همیشه سبز:** Branch اصلی باید قابل Build باشد؛ در غیر این صورت CI ارزش خود را از دست می‌دهد.

CI **Deploy نمی‌کند**. اگر Pipeline فقط `lint` و `test` اجرا کند و هرگز به سرور دست نزند، باز هم CI است.

نشانهٔ نبود CI:

- هفته‌ای یک‌بار Branchها Merge می‌شوند و یک نفر «Build را روی سیستم خودش» سبز می‌کند؛
- بعد از Merge تازه می‌فهمید API قرارداد را شکسته؛
- جملهٔ «صبر کن تا فلانی Push کند بعد تست می‌کنیم» عادی شده.

---

## ۲.۲ Continuous Delivery در برابر Continuous Deployment

هر دو زیر چتر **CD** گفته می‌شوند؛ معنایشان یکی نیست.

| | Continuous Delivery (تحویل پیوسته) | Continuous Deployment (استقرار پیوسته) |
|--|--------------------------------------|------------------------------------------|
| هدف | هر Commit سبز، **آمادهٔ انتشار** باشد | هر Commit سبز **واقعاً منتشر** شود |
| گام آخر به Production | انسان تأیید می‌کند (دکمه، CAB سبک، Change Calendar) | خودکار است |
| Artifact | ساخته و نسخه شده | ساخته، نسخه شده و نصب شده |
| مناسب وقتی | ریسک کسب‌وکار/قانونی بالاست، یا Deploy نیاز به هماهنگی دارد | محصول دیجیتال با Rollback قوی و Test کافی |

جملهٔ دقیق:

> Delivery می‌گوید: «می‌توانیم الان منتشر کنیم.» Deployment می‌گوید: «منتشر کردیم.»

خیلی از تیم‌ها Delivery می‌خواهند ولی اسمش را Deployment می‌گذارند. نتیجه: یا از Deploy می‌ترسند و Pipeline را دور می‌زنند، یا بدون Approval روی Prod می‌ریزند.

نمودار ذهنی:

```text
Commit ──► CI (build + test) ──► Artifact نسخه‌دار
                                      │
                    Continuous Delivery │
                                      ▼
                              آماده روی Staging
                                      │
                         Approval اختیاری │
                                      ▼
                              Production
                                      ▲
                    Continuous Deployment این فلش را هم خودکار می‌کند
```

انتخاب Delivery یا Deployment یک تصمیم محصول است نه افتخار مهندسی. جزئیات تصمیم در [فصل ۱۲](12-continuous-delivery-vs-deployment.md) است.

---

## ۲.۳ Pipeline به‌عنوان گراف کارها

**Pipeline** (خط لوله) مجموعه‌ای از Jobهاست که روی یک Event اجرا می‌شوند. در GitHub Actions به آن **Workflow** هم می‌گویند؛ در GitLab همان Pipeline؛ در Jenkins اغلب Pipeline/Job.

مدل چهارلایه (از درشت به ریز):

| لایه | سؤال | مثال GitHub Actions |
|------|------|---------------------|
| Workflow / Pipeline | به کدام رویداد واکنش نشان دهم؟ | فایل `.github/workflows/ci.yml` |
| Stage (اختیاری) | ترتیب درشت چیست؟ | `build` سپس `test` سپس `deploy` |
| Job | کدام واحد روی یک Runner جدا اجرا شود؟ | `unit-tests`، `lint` |
| Step | کدام فرمان داخل Job؟ | `npm ci` سپس `npm test` |

Jobهای یک Stage معمولاً **موازی**اند؛ Stageها اغلب **ترتیبی**. بعضی Platformها DAG (گراف وابستگی) می‌دهند: Job C بعد از A و B.

هر Job معمولاً روی Runner تمیز شروع می‌شود: یعنی فایل‌های Job قبلی را ندارد مگر Artifact یا Cache را صریح Pass کنید. این نکته در [فصل ۴](04-pipeline-anatomy-stages-jobs-runners-artifacts.md) و [فصل ۹](09-artifacts-releases-and-status-badges.md) حیاتی می‌شود.

---

## ۲.۴ رویداد، نه «دکمهٔ جادویی»

Pipeline بی‌دلیل اجرا نمی‌شود. یک **Trigger** لازم است:

- Push به Branch؛
- باز/به‌روزرسانی Pull Request؛
- ساخت Tag / Release؛
- زمان‌بندی (Cron) مثل تست شبانه؛
- فراخوانی دستی (`workflow_dispatch`)؛
- پایان Workflow دیگر.

ذهنیت درست: **کد + رویداد = اجرای نسخه‌پذیر**. اگر کسی روی سرور SSH کند و `git pull` بزند، آن مسیر خارج از مدل CI/CD است — حتی اگر همان اسکریپت را اجرا کند — چون Audit، SHA و Gate مشخص نیست.

---

## ۲.۵ Feedback Loop (حلقهٔ بازخورد)

ارزش CI سرعت ماشین نیست؛ **کوتاه کردن فاصلهٔ اشتباه تا آگاهی** است.

```text
ویرایش → Commit → Push → Pipeline قرمز در ۵ دقیقه → اصلاح
```

در برابر:

```text
ویرایش → دو هفته Branch → Merge → Production خراب → دو ساعت جست‌وجو که کدام Commit مقصر است
```

هرچه Pipeline کندتر باشد، Developer بیشتر کار را بدون صبر کردن Merge می‌کند و حلقه می‌شکند. بهینه‌سازی سرعت در [فصل ۱۹](19-performance-cost-concurrency-and-monorepos.md) می‌آید؛ فعلاً این قانون را نگه دارید:

> بازخورد زیر حدود ۱۰ دقیقه برای Lint+Unit، تیم را با CI همراه می‌کند. بازخورد ۴۵ دقیقه‌ای برای هر PR، دور زدن را تشویق می‌کند.

---

## ۲.۶ Pipeline as Code (خط لوله به‌عنوان کد)

تعریف Pipeline داخل Repository (معمولاً YAML) یعنی:

- همان Review که روی کد محصول است، روی مسیر Build هم اعمال می‌شود؛
- تاریخچهٔ تغییر Pipeline در Git است؛
- Runner در CI همان فایل را می‌خواند، نه یک Job که فقط روی UI جنکینز کسی «Save» کرده.

معایب: YAML شکننده است و گاهی منطق پیچیده به Scriptهای کمکی نیاز دارد. بااین‌حال، برای تقریباً همهٔ تیم‌ها بهتر از Job کلیکی بدون نسخه است.

در Jenkins این ایده با Jenkinsfile آمد؛ در GitHub Actions با `.github/workflows/`؛ در GitLab با `.gitlab-ci.yml`.

---

## ۲.۷ «سبز» یعنی چه؟

سبز بودن Pipeline یعنی **همهٔ Jobهای الزامی این Workflow برای این SHA موفق شده‌اند** — نه اینکه محصول کامل و بی‌نقص است.

سبز بودن تضمین نمی‌کند:

- Performance در Production خوب باشد (مگر Load Test داشته باشید)؛
- امنیت کامل باشد (مگر Scan و Policy داشته باشید)؛
- محصول از نظر کسب‌وکار درست باشد؛
- Staging شبیه Production باشد.

سبز بودن تضمین می‌کند (اگر درست طراحی شده باشد):

- پروژه Build می‌شود؛
- Testهای انتخاب‌شده پاس شده‌اند؛
- حداقل قراردادهای Lint/Format رعایت شده؛
- Artifact با هویت این Commit موجود است.

Required Check روی Pull Request یعنی GitHub/GitLab اجازهٔ Merge نمی‌دهد تا Jobهای مشخص سبز شوند. این پل بین CI و سیاست تیم است — [فصل ۸](08-triggers-branching-and-pull-request-checks.md).

---

## ۲.۸ تشبیه غلط و درست

| تشبیه | چرا خطرناک یا مفید است |
|--------|-------------------------|
| «CI/CD یعنی Jenkins» | ابزار است نه مفهوم؛ مفاهیم بین Platformها می‌مانند |
| «CI یعنی Deploy خودکار» | آن Deployment است؛ CI می‌تواند بدون Deploy باشد |
| «Pipeline یعنی تست» | تست یک Job است؛ Build، Scan، Publish هم Pipelineاند |
| «کارخانهٔ بسته‌بندی» | مفید: ورودی مشخص (Commit)، خروجی مشخص (Artifact)، بازرسی (Test) |
| «گیتار برقی: همان آهنگ، تقویت‌شده» | ضعیف: CI کار غلط را هم تقویت می‌کند اگر Test نباشد |

---

## ۲.۹ یک داستان از صفر تا اولین مدل

تیم سه نفره یک API دارند:

1. هر PR، Workflow `ci` را اجرا می‌کند: Lint، Unit Test، Build.
2. اگر سبز باشد و Review تأیید شود، Merge به `main` می‌شود.
3. روی `main`، Workflow `release` یک Artifact می‌سازد و به Staging Deploy می‌کند.
4. مسئول محصول Staging را می‌بیند و روی Environment Production دکمهٔ Approve می‌زند.
5. همان Artifact روی Prod می‌رود.

این تیم Continuous Delivery دارد، Continuous Deployment ندارد، و CI روی هر PR دارد. اگر گام ۴ و ۵ خودکار شود، Deployment پیوسته است.

---

## ۲.۱۰ ارتباط با فصل‌های بعدی

- چرا اصلاً این حلقه ارزش دارد و با متریک چه چیزی را می‌سنجیم: [فصل ۳](03-sdlc-manual-delivery-and-why-automation.md)
- نام دقیق اجزای داخل Pipeline: [فصل ۴](04-pipeline-anatomy-stages-jobs-runners-artifacts.md)
- پیاده‌سازی: از [فصل ۵](05-yaml-and-first-github-actions-pipeline.md)

---

**جمع‌بندی:** CI ادغام و بازخورد سریع است. Delivery آماده نگه‌داشتن انتشار است. Deployment فشار دادن انتشار تا Production است. Pipeline واکنش نسخه‌پذیر به یک رویداد روی یک Commit است، نه جادوی ابر.

**قبلی:** [فصل ۱ — پیش‌نیازها](01-prerequisites-git-tests-and-environments.md) | **بعدی:** [فصل ۳ — چرخهٔ تحویل و دلیل اتوماسیون](03-sdlc-manual-delivery-and-why-automation.md)
