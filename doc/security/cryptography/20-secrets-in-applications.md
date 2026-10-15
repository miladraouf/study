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

# ۲۰. Secretها در اپلیکیشن

**هدف یادگیری:** Secret را از Config معمولی جدا کنید؛ بین Env Var، Vault و الگوهای Twelve-Factor انتخاب کنید؛ از Git و لاگ دور نگه دارید؛ و از Secret Scanning و Sealed Secrets در حد مفهومی آگاه باشید.

**پیش‌نیاز:** [فصل ۱۴ — اشتباهات روزمره](14-everyday-crypto-mistakes.md)، [فصل ۱۹ — مدیریت کلید و KMS](19-key-management-rotation-kms.md).

**خروجی پایان فصل:** برای یک سرویس می‌گویید هر Secret کجا تزریق می‌شود، کجا ممنوع است، و اگر نشت کرد چه می‌کنید؛ چک‌لیست Code Review برای Secret دارید.

**قبلی:** [فصل ۱۹ — مدیریت کلید و KMS](19-key-management-rotation-kms.md) | **بعدی:** [فصل ۲۱ — برگهٔ انتخاب الگوریتم](21-algorithm-selection-cheat-sheet.md)

---

## ۲۰.۱ Secret چیست؟

Secret هر مقداری است که افشایش به مهاجم قدرت می‌دهد: رمز پایگاه‌داده، API Key، Private Key، Client Secret، توکن وب‌هوک، کلید HMAC، و مشابه. Config غیرحساس (Timeout، Feature Flag عمومی) Secret نیست — قاطی کردنشان یا همه را بی‌خیاال می‌کند یا عملیات را فلج.

قانون انگشتی: اگر با داشتن آن می‌توان به‌جای سیستم شما عمل کرد یا دادهٔ محافظت‌شده را خواند، Secret است.

## ۲۰.۲ هرگز در Git

مخزن — حتی Private — تاریخچه دارد، Clone می‌شود، به لپ‌تاپ‌ها می‌رود، و گاهی بعداً Public می‌شود. Hardcode در سورس، Fixture تست، و `.env` Commit‌شده منابع کلاسیک نشت‌اند.

کار درست:

- Secret را از روز اول خارج از Tree نگه دارید؛
- `.env` را در `.gitignore` بگذارید و فقط `.env.example` بدون مقدار واقعی Commit کنید؛
- اگر اشتباهاً Commit شد: Rotate فوری؛ پاک کردن تاریخچه alone کافی نیست چون Cloneهای قدیمی می‌مانند.

## ۲۰.۳ Twelve-Factor و Env Vars

Twelve-Factor توصیه می‌کند Config (از جمله Secret) از Code جدا و در Environment تزریق شود. Env Var مزایا دارد:

- ساده برای Twelve-Factor Apps و Container؛
- جدا از Image Build؛
- با Orchestrator قابل تزریق.

محدودیت‌ها:

- هر Process فرزند ممکن است Env را ببیند؛
- روی برخی سیستم‌ها در `/proc` یا ابزار Debug نمایان است؛
- Backup از تعریف Deployment ممکن است Secret را در سیستم Config پخش کند؛
- برای سازمان بزرگ، چرخش و Audit ضعیف‌تر از Vault مرکزی است.

Env برای شروع و سرویس‌های کوچک/متوسط رایج و قابل قبول است — اگر تزریق امن، دسترسی محدود، و Rotate ممکن باشد. وقتی تعداد سرویس، نفرات و الزام Compliance بالا رفت، به سمت Secret Manager بروید.

## ۲۰.۴ Vault و Secret Manager

ابزارهایی مثل HashiCorp Vault، AWS Secrets Manager، GCP Secret Manager، Azure Key Vault (برای Secretهای عمومی اپ):

- ذخیرهٔ مرکزی با Encryption at Rest؛
- ACL و Policy؛
- Versioning و Rotation؛
- Audit؛
- گاهی Dynamic Secret (مثلاً اعتبار DB موقتی).

الگوی اپ: در Startup یا درست قبل از استفاده، Secret را Fetch کند، در Memory نگه دارد، و به دیسک اپ ننویسد. کش طولانی روی دیسک مشترک، فایده را کم می‌کند.

مقایسهٔ ذهنی با KMS ([فصل ۱۹](19-key-management-rotation-kms.md)): KMS بیشتر برای عملیات رمزنگاری و کلیدهای کلیدی است؛ Secret Manager برای نگه‌داشتن رشته‌های محرمانهٔ Config. در عمل هر دو مکمل‌اند.

## ۲۰.۵ نه در لاگ، نه در متریک، نه در خطا به Client

نشت‌های Operational از نشت Git کمتر «دراماتیک» ولی بسیار رایج‌اند:

- لاگ کردن Headerِ `Authorization` یا Body شامل Password؛
- انداختن Exception با Connection String کامل؛
- APM که Query String را ذخیره می‌کند (`?token=`);
- Screenshot از Dashboard Debug در Ticket عمومی.

دفاع:

- Redaction در Logger (فیلتر فیلدهای حساس)؛
- هرگز Secret را در URL نگذارید؛ Header یا Body امن روی TLS؛
- پیام خطای کاربر عمومی ≠ جزئیات داخلی؛
- نمونهٔ داده در Staging با Secretهای غیرتولیدی.

JWT و Session Token را هم Secret جلسه بدانید ([فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md)).

## ۲۰.۶ CI/CD و Build

Pipeline اغلب بیشترین Privilege را دارد:

- Secret را در متغیرهای محافظت‌شدهٔ CI بگذارید، نه در لاگ Step؛
- Masking را روشن کنید ولی به آن به‌عنوان کنترل کامل تکیه نکنید؛
- Image را با Secret Bake نکنید؛ در Runtime تزریق کنید؛
- Branchهای Fork از Secretهای Prod جدا باشند؛
- دسترسی انسان به Secret Prod را محدود و Auditپذیر کنید.

Build که «برای راحتی» `.env` Prod را Clone می‌کند، بمب ساعتی است.

## ۲۰.۷ آگاهی از Secret Scanning

ابزارهای Secret Scanning در Git Host، Pre-commit، و CI الگوهایی مثل کلید AWS، Private Key PEM، و Tokenهای رایج را پیدا می‌کنند. فایده:

- Detection زودهنگام قبل از Abuse؛
- فشار فرهنگی علیه Commit تصادفی.

محدودیت: الگوی ناشناخته یا Secret کوتاه سفارشی ممکن است رد شود. Scanning مکمل است نه جایگزین طراحی. اگر Scan خورد: فرض را بر Compromise بگذارید و Rotate کنید، نه فقط Commit را revert.

## ۲۰.۸ Sealed Secrets در سطح مفهومی

در Kubernetes گاهی می‌خواهید تعریف Secret را در GitOps نگه دارید بدون Plaintext. ایدهٔ Sealed Secrets / مشابه:

- Secret با کلید عمومی Controller رمز می‌شود؛
- فقط Controller داخل Cluster با کلید خصوصی باز می‌کند؛
- فایل Seal‌شده در Git نسبتاً بی‌خطر است (با آگاهی از Metadata و سیاست).

این جایگزینی برای مدل تهدید کامل نیست: کسی با دسترسی به Cluster و RBAC ضعیف ممکن است Secret بازشده را بخواند. High-level: ابزار مفید GitOps است؛ باز هم RBAC، Encryption etcd، و Least Privilege لازم است.

## ۲۰.۹ محیط‌ها را جدا کنید

| محیط | انتظار |
|------|--------|
| Local | Secret جعلی یا User-specific؛ نه Prod |
| Staging | جدا از Prod؛ در صورت امکان دادهٔ غیرواقعی |
| Prod | محدودترین دسترسی؛ Audit |

کپی کردن Secret Prod روی لپ‌تاپ Developer برای «دیباگ سریع» یعنی لپ‌تاپ شد HSM شما — معمولاً معاملهٔ بدی است.

## ۲۰.۱۰ Runbook نشت

1. نوع Secret و شعاع (کدام سیستم‌ها).
2. Rotate / Invalidate فوری.
3. بررسی Audit برای استفادهٔ مشکوک در پنجرهٔ نشت.
4. حذف از تاریخچه/تیکت تا حد ممکن؛ اطلاع به ذی‌نفعان.
5. بستن مسیر نشت (لاگ، Repo، CI).
6. پس از پایدار شدن، Postmortem بدون شرمساری فردی — بهبود سیستم.

## ۲۰.۱۱ چک‌لیست Code Review

- [ ] هیچ کلید/رمز در Diff نیست.
- [ ] `.example` بدون مقدار واقعی.
- [ ] لاگ‌ها Redact دارند.
- [ ] Secret از Env یا Clientِ Vault می‌آید.
- [ ] تست‌ها به Secret Prod وابسته نیستند.
- [ ] در صورت نیاز جدید به Secret، Owner و Rotate مشخص است.

## ۲۰.۱۲ جمع‌بندی

Secret را Commit نکنید، لاگ نکنید، و بی‌دلیل روی دیسک اپ ننویسید. Env برای جداسازی ساده؛ Vault برای مقیاس و Audit؛ Scanning برای تور ایمنی. Sealed Secrets برای GitOps مفید است ولی Cluster را Trust Anchor می‌کند. با برگهٔ فصل بعد، انتخاب Primitive را به همین Hygiene وصل می‌کنید.

---

**قبلی:** [فصل ۱۹ — مدیریت کلید و KMS](19-key-management-rotation-kms.md) | **بعدی:** [فصل ۲۱ — برگهٔ انتخاب الگوریتم](21-algorithm-selection-cheat-sheet.md)
