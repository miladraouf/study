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

# ۳. چرخهٔ تحویل نرم‌افزار و دلیل اتوماسیون

ابزار YAML را یاد گرفتن آسان است؛ سخت این است که بفهمید اتوماسیون کدام درد را کم می‌کند و کدام درد را جابه‌جا می‌کند. این فصل CI/CD را داخل Software Development Life Cycle (چرخهٔ عمر توسعهٔ نرم‌افزار) می‌گذارد و متریک‌های تصمیم را معرفی می‌کند.

**هدف یادگیری:** مسیر دستی تحویل را با مسیر خودکار مقایسه کنید، چهار متریک DORA را بشناسید، و بگویید کجا نباید هنوز Deploy را تمام‌خودکار کنید.

**پیش‌نیاز:** [فصل ۲ — مدل ذهنی CI/CD](02-what-is-ci-cd-and-mental-model.md)

**خروجی پایان فصل:** برای یک تیم فرضی می‌نویسید کدام مرحله را اول خودکار کنید و با چه علامتی بفهمید سرمایه‌گذاری جواب داده.

**قبلی:** [فصل ۲ — مدل ذهنی CI/CD](02-what-is-ci-cd-and-mental-model.md) | **بعدی:** [فصل ۴ — آناتومی Pipeline](04-pipeline-anatomy-stages-jobs-runners-artifacts.md)

---

## ۳.۱ SDLC به‌زبان تحویل، نه به‌زبان اسلاید سازمانی

یک چرخهٔ ساده:

```text
ایده → طراحی → کدنویسی → Review → Build/Test → Release → Operate → بازخورد کاربر
```

CI بیشتر روی «کدنویسی تا Build/Test» نشسته. CD روی «Build/Test تا Release» نشسته. Operate (اجرا در Production) به Observability و Incident وصل است — [فصل ۲۰](20-observability-sre-and-incident-runbooks.md).

Waterfall کلاسیک می‌گفت ماه‌ها توسعه، بعد یک QA طولانی، بعد یک Release بزرگ. CI/CD با **تغییر کوچک و مکرر** سازگار است. این به معنای حذف طراحی یا QA نیست؛ یعنی QA به داخل Pipeline و Review می‌آید، نه به یک فاز جدا بعد از انجماد کد.

---

## ۳.۲ درد مسیر دستی — روایت دقیق

یک Release دستی واقعی در خیلی از تیم‌ها شبیه این است:

1. Freeze اعلام می‌شود: «از فردا فقط Bugfix.»
2. یک نفر `main` را روی لپ‌تاپ Pull می‌کند.
3. وابستگی‌ها را با نسخه‌ای که اتفاقاً روی ماشینش است نصب می‌کند.
4. چند تست را دستی کلیک می‌کند.
5. فایل را روی FTP/سرور کپی می‌کند؛ گاهی `scp`، گاهی Remote Desktop.
6. Config را با Notepad روی سرور عوض می‌کند.
7. IIS یا `systemctl` را Restart می‌کند.
8. اگر خراب شد، از Backup دیروز Restore می‌کند — اگر Backup باشد.

هزینه‌های پنهان:

- **Hero culture:** فقط «حسین می‌داند چطور Deploy می‌شود»؛
- **Snowflake server:** سرور با دست تنظیم شده و قابل بازسازی نیست؛
- **Audit ضعیف:** نمی‌دانید دقیقاً کدام Commit ساعت ۲ شب روی Prod رفت؛
- **ترس از Release:** فاصلهٔ Releaseها بیشتر می‌شود و هر کدام خطرناک‌تر.

اتوماسیون این ترس را در دو حالت کم می‌کند:

- اگر Test و Artifact درست باشند: Release کوچک و خسته‌کننده می‌شود (هدف خوب)؛
- اگر Test نباشد: خرابی با سرعت ماشین تکرار می‌شود (هدف بد).

---

## ۳.۳ چه چیزی را اول خودکار کنیم؟

ترتیب پیشنهادی سرمایه‌گذاری (از بیشترین بازگشت برای تیم کوچک):

1. **تکرارپذیر کردن Build محلی** (Lockfile، README، یک فرمان تست)؛
2. **CI روی Pull Request** (جلوگیری از ورود کد قرمز به `main`)؛
3. **ذخیرهٔ Artifact با هویت Commit**؛
4. **Deploy به Staging با همان Artifact**؛
5. **Quality Gate و Protected Environment برای Production**؛
6. تازه بعد از پایداری، Deploy خودکار به Prod یا Canary.

خودکار کردن گام ۶ قبل از ۱ تا ۴، شبیه گذاشتن موتور جت روی دوچرخهٔ بدون ترمز است.

---

## ۳.۴ متریک‌های DORA (چهار نشانهٔ سلامت تحویل)

پژوهش DORA چهار متریک معروف دارد. حفظ کردن اعداد صنعت اجباری نیست؛ فهمیدن جهت آن‌ها اجباری است.

| متریک | معنی | جهت بهتر | ربط به CI/CD |
|--------|------|-----------|----------------|
| Deployment Frequency | چند وقت یک‌بار به Prod می‌روید؟ | بیشتر (تغییر کوچک) | CD اصطکاک انتشار را کم می‌کند |
| Lead Time for Changes | از Commit تا Prod چقدر طول می‌کشد؟ | کوتاه‌تر | CI صف Build/Test را کوتاه می‌کند |
| Change Failure Rate | چند درصد Deployها حادثه می‌سازند؟ | کمتر | Test و Canary و Gate |
| Time to Restore Service | بعد از خرابی چقدر تا برگشت؟ | کوتاه‌تر | Rollback، Artifact قبلی، Feature Flag |

دام: Frequency را بالا ببرید بدون کم کردن Failure Rate. آن وقت «چابک» فقط به معنای «بیشتر خراب می‌کنیم» است.

متریک‌های مکمل مفید:

- **Pipeline duration** (مدت اجرای CI)؛
- **Queue time** (انتظار برای Runner)؛
- **Flake rate** (نسبت تست‌های شکننده)؛
- **MTTR Pipeline** (زمان تا سبز شدن دوبارهٔ `main`).

---

## ۳.۵ هزینه و محدودیت اتوماسیون

اتوماسیون رایگان نیست:

| هزینه | مثال |
|--------|------|
| دقیقهٔ Runner | GitHub-hosted bill یا ماشین Self-hosted |
| نگهداری YAML | Workflow می‌شکند وقتی Node 18 به 20 می‌رود |
| پیچیدگی شناختی | عضو جدید باید Pipeline را هم بفهمد |
| False confidence | Scan سبز ≠ محصول امن |
| قفل Vendor | Actionها و YAML خاص GitHub |

اگر سالی دو بار یک اسکریپت داخلی Deploy می‌شود و تیم دو نفر است، یک Makefile + دو دستور مستند ممکن است بهتر از Platform عظیم باشد. CI/CD باید **اصطکاک را کم کند** نه رزومه بسازد.

کجا عمداً Deployment تمام‌خودکار نکنید (حداقل در شروع):

- تغییر Schema دیتابیس برگشت‌ناپذیر بدون Expand/Contract؛
- الزام قانونی Approval انسانی (تغییر در سیستم پرداخت، سلامت)؛
- نبود Telemetry برای فهمیدن خرابی؛
- نبود Artifact قبلی برای Rollback.

در این حالت Continuous Delivery با دکمهٔ Approve، بالغ‌تر از Deployment کور است.

---

## ۳.۶ انسان کجا در حلقه می‌ماند؟

اتوماسیون کار تکراری را می‌گیرد؛ قضاوت را نه.

نقش‌های انسانی که نباید ناپدید شوند:

- **Code Review:** ماشین قرارداد را تا حد Test می‌سنجد، قصد را نه؛
- **Product Approve:** آیا این Feature الان باید دیده شود؟ (گاهی Feature Flag جایگزین می‌شود)؛
- **Incident Commander:** وقتی Prod قرمز است Pipeline سبزِ بعدی کافی نیست؛
- **Threat modeling:** طراحی امنیت قبل از Scan است.

قانون: انسان را در نقاط **پرریسک و کم‌تکرار** بگذارید؛ ماشین را در نقاط **کم‌ریسک و پرتکرار**.

---

## ۳.۷ Lean و «اتلاف» در تحویل

از نگاه Lean، صف‌های زیر اتلاف‌اند:

- کد Reviewنشده که سه روز در PR می‌ماند؛
- Build که ۴۰ دقیقه در صف Runner است؛
- Artifact که ساخته شده ولی کسی Deploy را بلد نیست؛
- Bug که در Prod پیدا می‌شود در حالی که Unit Test ده خطی می‌توانست بگیرد.

CI/CD اگر فقط «ابزار» باشد این صف‌ها را جابه‌جا می‌کند (مثلاً صف Review به صف Approve Prod). طراحی خوب صف را **مرئی و کوتاه** می‌کند.

---

## ۳.۸ آزمایش فکری: تیم چهار نفرهٔ یک فروشگاه

وضعیت فعلی: Deploy جمعه شب، یک نفر، چک‌لیست Word.

هدف سه‌ماههٔ واقع‌بینانه:

- هفته‌ای چند بار Merge به `main` با CI سبز؛
- Staging همیشه آخرین Artifact موفق `main` را دارد؛
- Prod با Approve در ساعات اداری، کمتر از ۱۵ دقیقه.

آنچه در سه ماه لازم نیست:

- Kubernetes چندکلاستر؛
- Canary خودکار با تحلیل آماری؛
- بازنویسی کامل Jenkins به GitHub Actions فقط برای مد.

---

## ۳.۹ ارتباط با Git Hook

Hook محلی (`pre-commit`) بازخورد را از ۵ دقیقه CI به ۵ ثانیه روی لپ‌تاپ می‌آورد؛ اما **سیاست تیم نیست** چون `--no-verify` دارد. رابطهٔ دقیق Hook و CI در مجموعهٔ Git، [فصل ۱۷ Hook](../git/17-hooks-ci-and-automation.md) آمده است. اینجا فقط به خاطر بسپارید: Hook مکمل CI است، جایگزین Enforce سمت سرور نیست.

---

**جمع‌بندی:** SDLC بدون اتوماسیون کند و شکننده است؛ با اتوماسیون بدون Test فقط سریع‌تر خراب می‌شود. اول Build/Test روی PR، بعد Artifact، بعد Staging، بعد Prod کنترل‌شده. DORA جهت را نشان می‌دهد نه بت اعداد را.

**قبلی:** [فصل ۲ — مدل ذهنی CI/CD](02-what-is-ci-cd-and-mental-model.md) | **بعدی:** [فصل ۴ — آناتومی Pipeline](04-pipeline-anatomy-stages-jobs-runners-artifacts.md)
