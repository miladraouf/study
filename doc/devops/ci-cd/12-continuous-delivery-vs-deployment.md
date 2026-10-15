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

# ۱۲. Continuous Delivery در برابر Continuous Deployment

فصل ۲ تعریف کوتاه داد. این فصل تصمیم محصول و طراحی Pipeline جدا شدن Staging از Production است؛ جایی که خیلی از تیم‌ها یا می‌ترسند یا بی‌محابا Merge را به Prod وصل می‌کنند.

**هدف یادگیری:** برای یک سرویس واقعی انتخاب Delivery یا Deployment را مستند کنید؛ Promote Artifact را طراحی کنید؛ نقش Approval، Feature Flag و پنجرهٔ تغییر را بگویید.

**پیش‌نیاز:** [فصل ۱۱ — Docker در CI](11-docker-in-ci-images-and-registries.md)؛ [فصل ۷ — Environment](07-secrets-variables-and-protected-environments.md)

**خروجی پایان فصل:** یک `cd.yml` ذهنی با دو Job Staging و Production دارید که Prod به Environment protection وابسته است؛ و لیست شرایطی که Deployment پیوسته مجاز است.

**قبلی:** [فصل ۱۱ — Docker در CI](11-docker-in-ci-images-and-registries.md) | **بعدی:** [فصل ۱۳ — مقایسهٔ Platformها](13-gitlab-ci-jenkins-and-platform-comparison.md)

---

## ۱۲.۱ تعریف عملی، نه شعاری

**Continuous Delivery:** هر تغییر سبز روی `main` *می‌تواند* با یک تصمیم کم‌اصطکاک به Prod برود. تصمیم ممکن است دکمه، Approve در GitHub Environment، یا «اگر تا ساعت ۱۶ کسی Block نکرد» باشد. زیرساخت، اسکریپت و Artifact از قبل آماده‌اند. انسان **اجازه** می‌دهد نه **دستورالعمل فراموش‌شده** را از ویکی کپی کند.

**Continuous Deployment:** همان مسیر بدون ایستگاه انسانی برای هر Commit سبز. کنترل ریسک با Test، Canary، Flag و Rollback خودکار است نه با صف Approve.

هر دو نیاز به CI قوی دارند. بدون CI، هیچ‌کدام CD نیستند؛ فقط FTP با YAML هستند.

---

## ۱۲.۲ معیار انتخاب

Deployment پیوسته را وقتی روشن کنید که **همه** این‌ها برقرار باشد:

1. Unit + حداقل Smoke روی Artifact واقعی؛
2. Rollback در چند دقیقه (نسخهٔ قبلی Artifact/Image)؛
3. Telemetry که خرابی را قبل از کاربر خشمگین نشان بدهد؛
4. تغییر دیتابیس سازگار رو به جلو (Expand/Contract) یا جدا از Deploy اپ؛
5. مالک آمادهٔ On-call.

اگر یکی نیست، Delivery با Approve روی Prod صادقانه‌تر است.

مواردی که Delivery تقریباً همیشه بهتر است (حداقل روی همان سرویس):

- پرداخت، سلامت، سیستم‌های ایمنی؛
- الزام ممیزی که «شخص X تأیید کرد»؛
- Release همراه کمپین بازاریابی با ساعت ثابت.

می‌توانید **سرویس‌های داخلی** را Deployment پیوسته کنید و **لبهٔ پرداخت** را Delivery نگه دارید. CD یک دکمهٔ سازمانی واحد نیست.

---

## ۱۲.۳ Promote، نه Rebuild

```text
CI روی PR  →  Merge  →  Build Artifact/Image یک‌بار
        →  Deploy Staging (خودکار)
        →  Verify (Smoke / دستی کوتاه)
        →  Promote همان Artifact به Production (Approve یا خودکار)
```

Verify چیست؟

- `GET /health` و یک مسیر طلایی؛
- مقایسهٔ متریک خطا قبل/بعد در Staging (اگر ترافیک مصنوعی دارید)؛
- برای UI: چند کلیک یا Playwright دود.

Verify را «QA دو هفته» نکنید وگرنه Delivery می‌میرد. اگر تست دستی طولانی لازم است، یا تست خودکار کم است یا محیط Staging دروغ می‌گوید.

---

## ۱۲.۴ الگوی GitHub: دو Environment

```yaml
name: CD

on:
  push:
    branches: [main]

concurrency:
  group: cd-main
  cancel-in-progress: false

jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    environment:
      name: staging
      url: https://staging.example.com
    steps:
      - uses: actions/download-artifact@v4
        # یا pull image by sha
      - run: ./scripts/deploy.sh staging ${{ github.sha }}

  deploy-prod:
    needs: deploy-staging
    runs-on: ubuntu-latest
    environment:
      name: production
      url: https://example.com
    steps:
      - run: ./scripts/deploy.sh production ${{ github.sha }}
```

برای Delivery: روی `production` Required reviewers بگذارید. برای Deployment: Reviewer را بردارید و به‌جای آن Job `smoke-staging` با `needs` سخت بگذارید.

مشکل نمونهٔ بالا: Artifact باید در همین Workflow ساخته یا از Workflow CI با `workflow_run` / Package Registry بیاید. `workflow_run` شکننده است (رویداد جدا، SHA را دقیق چک کنید). ساده‌تر برای شروع: یک Workflow که هم Build هم Deploy دارد، با `needs`.

---

## ۱۲.۵ Feature Flag به‌جای نگه داشتن Branch

Deployment پیوسته با Feature ناتمام سازگار است اگر Flag خاموش باشد:

- کد در Prod هست ولی مسیر کاربر بسته است؛
- روشن کردن Flag یک Deploy نیست (تصمیم محصول جدا)؛
- Rollback Flag سریع‌تر از Rollback باینری است — ولی Flag مرده را پاک کنید.

بدون Flag، Trunk-based + Deployment یعنی هر Merge برای کاربر دیده می‌شود. این برای خیلی از تیم‌ها زود است.

---

## ۱۲.۶ Change Window و انجماد

Delivery به معنای «جمعه ۲۲:۰۰ Deploy ممنوع» نیست مگر سیاست داشته باشید. بعضی تیم‌ها:

- پنجرهٔ تغییر ساعات اداری برای Prod؛
- Freeze قبل از رویداد بزرگ.

این را در Environment یا در `if` زمان (شکننده) یا در تقویم تیم enforce کنید. ماشین می‌تواند Deploy را صف کند تا دوشنبه.

---

## ۱۲.۷ پایگاه‌داده و CD

Deploy اپ و Migration را یکی فرض نکنید.

الگوی Expand/Contract:

1. Migration افزودنی (ستون جدید Nullable) — Deploy سازگار با کد قدیم؛
2. Deploy کد جدید؛
3. حذف ستون قدیم در Release بعدی.

اگر Migration ویرانگر و کد همزمان بروند، Rollback اپ بدون Rollback DB ناممکن است. خیلی از تیم‌های بالغ Migration را دستی/نیمه‌خودکار با Backup می‌گذارند حتی وقتی اپ Deployment پیوسته دارد.

---

## ۱۲.۸ چند سرویس، یک «لحظه‌ای که همه با هم»

CD میکروسرویس یعنی هر سرویس جدا Promote شود با قرارداد API نسخه‌دار. اگر باید پنج سرویس همزمان بروند، یا طراحی Coupling دارد یا Release Train (قطار انتشار) می‌خواهید — که با Deployment پیوستهٔ خالص فرق دارد.

---

## ۱۲.۹ نشانه‌های بلوغ

| نشانه | Delivery ضعیف | Delivery سالم | Deployment سالم |
|--------|----------------|----------------|-----------------|
| زمان تا Prod | روز/هفته + ویکی | دقیقه + Approve | دقیقه بدون صف انسان |
| ترس جمعه | شدید | کم در ساعات اداری | کم اگر On-call و Flag باشد |
| Rollback | «حسین هست؟» | یک Job | خودکار یا یک کلیک |
| تعداد تغییر در Prod | کم و درشت | متوسط | زیاد و کوچک |

---

## ۱۲.۱۰ تصمیم‌نامهٔ یک صفحه‌ای (قالب)

برای هر سرویس بنویسید:

- Delivery یا Deployment؟
- Artifact چیست (Image Digest / فایل)؟
- چه Checkهایی قبل از Staging؟
- چه Verify قبل از Prod؟
- Rollback چطور؟
- مالک Approve کیست (اگر هست)؟

بدون این صفحه، YAML سیاست نیست؛ حدس است.

---

**جمع‌بندی:** Delivery آماده بودن همیشگی با کنترل ورود به Prod است. Deployment ورود خودکار با کنترل مهندسی ریسک است. هر دو Promote همان Artifactاند. انتخاب را سرویس‌به‌سرویس مستند کنید.

**قبلی:** [فصل ۱۱ — Docker در CI](11-docker-in-ci-images-and-registries.md) | **بعدی:** [فصل ۱۳ — مقایسهٔ Platformها](13-gitlab-ci-jenkins-and-platform-comparison.md)
