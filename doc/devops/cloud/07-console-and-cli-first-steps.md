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

# ۷. اولین مسیر عملی: Console و CLI

**هدف یادگیری:** دو رابط اصلی کار با Cloud را بشناسید و جریان «ساختن → دیدن → پاک کردن» را تمرین ذهنی کنید.

**پیش‌نیاز:** [فصل ۶](06-accounts-billing-and-cost-mindset.md)

**خروجی پایان فصل:** بدانید Console برای کشف و CLI/API برای تکرار و اتوماسیون است؛ و جریان ایمن اولین دسترسی را بلد باشید.

---

## ۷.۱ دو درگاه ورود

| رابط | مناسب برای | ضعف |
|------|------------|-----|
| Console / Portal وب | یادگیری، مشاهده، کار موردی | سخت تکرارپذیر؛ مستعد کلیک اشتباه |
| CLI | اسکریپت، CI، کار تکراری | منحنی یادگیری فرمان‌ها |
| SDK / API | اپلیکیشن‌ها و IaC | نیاز به برنامه‌نویسی/ابزار |
| IaC (Terraform و مشابه) | محیط‌های پایدار تیمی | بعداً در فصل ۲۱ |

قانون طلایی:

> با Console یاد بگیرید؛ با CLI/IaC تکرار کنید؛ Production را تا حد ممکن از کلیک دستی دور کنید.

## ۷.۲ جریان اولین روز (Provider-agnostic)

1. وارد Console شوید (با MFA).
2. Region پیش‌فرض را آگاهانه انتخاب کنید.
3. یک Resource خیلی ساده بسازید (مثلاً Bucket/Object Storage یا VM کوچک).
4. در لیست منابع آن را ببینید؛ Tag بزنید.
5. هزینه/وضعیت را در Dashboard مربوطه چک کنید.
6. همان Resource را Delete کنید و تأیید کنید واقعاً رفته است.

اگر همین حلقه را بلدید، ترس Cloud می‌ریزد.

## ۷.۳ CLI یعنی همان API با کیبورد

تقریباً هر کلیک Console یک API Call است. CLI همان Callها را از ترمینال می‌زند.

الگوی مشترک همهٔ Providerها:

```text
نصب CLI
  → Login / Configure Credential
  → تعیین Region/Subscription پیش‌فرض
  → فرمان list / create / delete
```

مثال‌های شکلی (نام فرمان‌ها بین Providerها فرق دارد):

```bash
# شکل کلی — فرمان دقیق به Provider بستگی دارد
cloud-cli login
cloud-cli storage buckets list
cloud-cli compute instances list --region ...
```

نکتهٔ امنیتی: کلید دسترسی را در Chat، Screenshot عمومی یا Git نگذارید. ترجیح با Login موقتی، SSO یا Role است نه Access Key بلندعمر روی لپ‌تاپ همه.

## ۷.۴ Credentialها را بفهمید

انواع رایج:

- **Username/Password + MFA** برای انسان در Console؛
- **Access Key / Secret** برای برنامه (خطرناک اگر لو برود)؛
- **OIDC / Federation** از CI به Cloud بدون کلید ثابت؛
- **Instance Role / Managed Identity** روی خود VM/سرویس.

برای شروع شخصی: کاربر IAM با دسترسی محدود + MFA کافی است. کلید را فقط اگر لازم است بسازید و بچرخانید.

## ۷.۵ خواندن مستندات را تمرین کنید

هر Provider مستند رسمی دارد. مهارت Cloud تا حد زیادی یعنی:

- پیدا کردن صفحهٔ سرویس؛
- فهمیدن Parameterهای Create؛
- خواندن Quota و Limit؛
- فهمیدن کدام عمل پول می‌گیرد.

وقتی گیر می‌کنید، اول Error Message و Doc همان سرویس، بعد Blog و انجمن.

## ۷.۶ تمرین پیشنهادی ۳۰ دقیقه‌ای

1. Console: یک Object Storage بسازید، یک فایل متنی Upload کنید، لینک/دسترسی را خصوصی نگه دارید.
2. CLI: همان Bucket را List کنید.
3. فایل را پاک کنید، Bucket را پاک کنید.
4. صورت‌حساب/Budgets را باز کنید و ببینید چیزی ثبت شده یا نه.

---

**قبلی:** [۶. حساب و Billing](06-accounts-billing-and-cost-mindset.md) · **بعدی:** [۸. Compute](08-compute-vms-and-options.md)
