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

# ۱۵. Serverless و سرویس‌های مدیریت‌شده

**هدف یادگیری:** بفهمید Serverless به معنی «بدون سرور» نیست؛ به معنی «شما سرور را روزمره مدیریت نمی‌کنید».

**پیش‌نیاز:** [فصل ۳](03-service-models-iaas-paas-saas.md) و [فصل ۱۴](14-containers-and-orchestration.md)

**خروجی پایان فصل:** یک جریان رویدادمحور ساده طراحی کنید و محدودیت‌های Serverless را بشناسید.

---

## ۱۵.۱ Serverless یعنی چه؟

ویژگی‌های رایج:

- بدون Provision دائمی سرور توسط شما؛
- Scale خودکار با تقاضا (گاهی تا صفر)؛
- پرداخت بیشتر بر اساس اجرا/درخواست؛
- تمرکز شما روی کد و Eventها.

زیر پوست آن هنوز سرور وجود دارد؛ فقط مالِ عملیات شما نیست.

## ۱۵.۲ Function as a Service (FaaS)

مدل: **رویداد → اجرای یک تابع → پایان**.

رویدادهای رایج:

- درخواست HTTP از API Gateway؛
- Upload فایل به Object Storage؛
- پیام روی Queue/Topic؛
- زمان‌بند (Cron)؛
- تغییر در دیتابیس (در بعضی سرویس‌ها).

مناسب: Webhook، پردازش تصویر کوچک، Automation، چسب یکپارچه‌سازی.

## ۱۵.۳ محدودیت‌هایی که باید از روز اول بدانید

| محدودیت | پیامد |
|---------|--------|
| Timeout | کار خیلی طولانی باید شکسته یا به سرویس دیگر برود |
| Cold Start | تأخیر استارت گاه‌به‌گاه |
| Stateless بودن نسبی | State را در DB/Cache/Object بگذارید |
| Vendor semantics | Triggerها و Limitها Provider-specificاند |
| مشاهده‌پذیری | بدون Trace متمرکز Debug سخت می‌شود |
| Concurrent limits | ممکن است Throttle شوید |

## ۱۵.۴ Serverless فقط Function نیست

اکوسیستم مدیریت‌شدهٔ هم‌خانواده:

- API Gateway
- Queue / Pub-Sub
- Object Storage Trigger
- Serverless Container
- Managed Workflow (Step Functions و مشابه)
- Identity برای کاربران نهایی (Cognito-like)

قدرت واقعی وقتی است که این قطعات را مثل لگو بچینید، نه اینکه یک Lambda غول‌پیکر بنویسید.

## ۱۵.۵ الگوی لگو: پردازش آپلود

```text
کاربر → Upload به Bucket خصوصی
     → Event
     → Function اعتبارسنجی/آنتی‌ویروس سبک
     → Queue
     → Function پردازش
     → ذخیره نتیجه در Bucket/DB
     → نوتیفیکیشن
```

هر مرحله Scale و Retry جدا دارد. این همان فکر Cloud-native است.

## ۱۵.۶ کی Serverless را انتخاب نکنید؟

- پردازش طولانی سنگین با نیاز به کنترل دقیق GPU/شبکه؛
- نیاز به اتصال پایدار خیلی خاص یا Soft real-time داخل یک ماشین؛
- تیم هنوز Observability و طراحی Idempotent ندارد و سیستم پرترافیک است؛
- هزینهٔ اجرای بسیار پایدار ۲۴/۷ روی Function گران‌تر از یک Container/VM کوچک درمی‌آید (حساب کنید).

## ۱۵.۷ Idempotency: واژهٔ نجات‌دهنده

در سیستم‌های رویدادمحور، پیام ممکن است **حداقل یک‌بار** دوباره برسد. تابع شما باید تحمل Replay داشته باشد:

- کلید یکتا برای کار؛
- چک کردن «قبلاً انجام شده؟»؛
- نوشتن نتیجه‌ای که تکرارش بی‌خطر باشد.

بدون این، دوبار شارژ کردن کارت یا دوبار ایمیل فقط یک باگ دور نیست؛ یک بمب ساعتی است.

## ۱۵.۸ جمع‌بندی سطح Intermediate

حالا باید بتوانید یک اپ ساده را با این قطعات بچینید:

- شبکهٔ Private/Public؛
- IAM با Least Privilege؛
- Managed DB؛
- Compute مناسب (VM/Container/Serverless)؛
- Object Storage برای فایل‌ها.

سطح بعد روی معماری، امنیت عمیق، قابلیت اطمینان، هزینه و عملیات تمرکز می‌کند.

---

**قبلی:** [۱۴. Containerها](14-containers-and-orchestration.md) · **بعدی:** [۱۶. الگوهای معماری](16-cloud-architecture-patterns.md)
