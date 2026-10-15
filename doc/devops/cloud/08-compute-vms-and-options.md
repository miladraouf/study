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

# ۸. Compute: ماشین مجازی و گزینه‌های اجرا

**هدف یادگیری:** بفهمید «اجرا شدن کد در Cloud» چند شکل دارد و VM کجای طیف است.

**پیش‌نیاز:** [فصل ۷](07-console-and-cli-first-steps.md) و [فصل ۳](03-service-models-iaas-paas-saas.md)

**خروجی پایان فصل:** برای یک Workload بگویید VM، Container، PaaS یا Serverless کدام مناسب‌تر است.

---

## ۸.۱ Compute یعنی کجا CPU/RAM اجاره می‌کنید

Compute فقط VM نیست. طیف رایج:

```text
VM  →  Container روی VM/سرویس  →  PaaS  →  Function/Serverless
کنترل بیشتر                              مدیریت کمتر
```

## ۸.۲ ماشین مجازی (VM)

VM یعنی یک کامپیوتر مجازی با vCPU، RAM، دیسک، سیستم‌عامل و شبکه.

اجزای تصمیم هنگام ساخت:

| تصمیم | سؤال |
|-------|------|
| Image / AMI | کدام OS و نسخه؟ |
| Size / SKU | چند CPU/RAM؟ |
| Disk | چقدر و چه نوع (SSD و …)؟ |
| Network | کدام VPC/Subnet و IP عمومی؟ |
| Access | SSH/RDP چطور و از کجا؟ |
| Identity | با کلید یا Role به سرویس‌های دیگر وصل شود؟ |

## ۸.۳ چرخهٔ عمر VM

1. Launch / Create
2. Running (پول Compute معمولاً اینجاست)
3. Stop / Deallocate (در بعضی Providerها هزینهٔ Compute قطع می‌شود؛ دیسک ممکن است بماند)
4. Terminate / Delete (VM می‌رود؛ دیسک‌ها را جدا چک کنید)
5. Snapshot / Image برای تکرارپذیری

اشتباه رایج: Stop را با Delete یکی فرض کردن و دیسک/Snapshot را رها کردن.

## ۸.۴ دسترسی امن به VM

حداقل‌ها برای یادگیری:

- پورت SSH/RDP را به کل اینترنت (`0.0.0.0/0`) باز نگذارید اگر راه بهتر دارید؛
- کلید SSH را محافظت کنید؛
- به‌جای Password ضعیف، Key-based Auth؛
- وقتی کار تمام شد IP عمومی را بردارید یا VM را خاموش/پاک کنید؛
- Patch سیستم‌عامل را فراموش نکنید — در IaaS مال شماست.

در محیط واقعی‌تر از Bastion، VPN، یا Session Managerهای بدون پورت باز استفاده می‌شود (جزئیات در فصل امنیت).

## ۸.۵ گزینه‌های دیگر اجرا (نگاه مقایسه‌ای)

| گزینه | ایده | خوب برای |
|-------|------|----------|
| VM | کنترل کامل OS | Legacy، Agent خاص، یادگیری شبکه |
| Container Service | Image را اجرا کن | میکروسرویس‌ها، یکسان‌سازی Dev/Prod |
| PaaS | کد/Image را Deploy کن | APIهای استاندارد تیم کوچک |
| Serverless Function | رویداد → اجرای کوتاه | Webhook، پردازش رویداد، Job کوتاه |
| Batch / Spot | کار دسته‌ای ارزان | پردازش شبانه، Render، آموزش مدل |

## ۸.۶ مقیاس‌پذیری Compute

- **Scale Up:** VM بزرگ‌تر (عمودی)
- **Scale Out:** تعداد Instance بیشتر پشت Load Balancer (افقی)
- **Auto Scaling:** بر اساس CPU/Request تعداد را خودکار عوض کن

برای Production معمولاً Scale Out + Multi-AZ از «یک VM خیلی بزرگ» مقاوم‌تر است.

## ۸.۷ تمرین ذهنی انتخاب

1. نرم‌افزار قدیمی ویندوزی با نصب سنگین → VM
2. API Node با تیم ۲ نفره → PaaS یا Container مدیریت‌شده
3. تغییر اندازهٔ تصویر بعد از Upload → Function + Object Storage
4. آموزش مدل GPU برای ۸ ساعت → VM/Spot GPU با خاموشی بعد از کار

---

**قبلی:** [۷. Console و CLI](07-console-and-cli-first-steps.md) · **بعدی:** [۹. Storage](09-storage-object-block-file.md)
