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

# ۶. حساب، Billing و ذهنیت هزینه

**هدف یادگیری:** قبل از ساخت اولین Resource، ذهنیت صورتحساب و محدودیت هزینه را درست بچینید.

**پیش‌نیاز:** سطح Foundations (فصل‌های ۱ تا ۵)

**خروجی پایان فصل:** بدانید قبل از بازی با Cloud چه هشدارها و عادت‌های Billing لازم است.

---

## ۶.۱ حساب Cloud مثل کارت اعتباری متصل به API است

هر `Create` می‌تواند پول مصرف کند. بعضی منابع تا وقتی پاک نشوند ساعتی/ماهانه می‌گیرند — حتی اگر استفاده نکنید (مثلاً دیسک رهاشده، IP ثابت، VM خاموش‌نشده).

ذهنیت درست:

> هر آزمایش یک «محیط موقت» است مگر خلافش را تصمیم بگیرید. پایان کار = پاک‌سازی یا Tag مشخص برای نگهداشت.

## ۶.۲ مفاهیم Billing پایه

| مفهوم | معنی |
|-------|------|
| Free Tier / Credits | سهمیهٔ رایگان یا اعتبار اولیه (موقت و محدود) |
| On-Demand Pricing | قیمت پیش‌فرض بدون تعهد بلندمدت |
| Reserved / Savings Plan | تخفیف در ازای تعهد ظرفیت/مصرف |
| Spot / Preemptible | ارزان‌تر، با احتمال قطع شدن |
| Egress | هزینهٔ خروج داده از Cloud؛ غافلگیرکنندهٔ رایج |
| Support Plan | سطح پشتیبانی؛ جدا از هزینهٔ منابع |

قیمت‌ها بین Region و سرویس فرق می‌کنند. همیشه Calculator رسمی Provider را برای تخمین ببینید.

## ۶.۳ عادت‌های اجباری روز اول

1. **Budget Alert:** سقف هزینه تعریف کنید و ایمیل/پیام هشدار بگیرید.
2. **MFA روی حساب ریشه:** حساب Owner بدون MFA مثل گاوصندوق باز است.
3. **کاربر روزمره جدا از Root:** با Root کار روزمره نکنید.
4. **Tagگذاری:** حداقل `owner`، `env` (dev/prod)، `project`.
5. **تقویم پاک‌سازی:** هر آزمایش را زمان‌دار کنید («تا جمعه پاک شود»).

## ۶.۴ چرا صورتحساب منفجر می‌شود؟

- VM بزرگ که فراموش شده روشن بماند؛
- دیتابیس مدیریت‌شدهٔ گران برای تست؛
- Snapshot و دیسک‌های یتیم؛
- Data Transfer بین Region یا به اینترنت؛
- لاگ و Monitoring با Retention خیلی بلند روی حجم بالا؛
- Kubernetes/Cluster که Nodeها شب‌ها خاموش نمی‌شوند؛
- Credential لو‌رفته که برای Mining سوءاستفاده می‌شود (واقعی و رایج).

## ۶.۵ مدل ذهنی هزینه برای تازه‌وارد

برای هفتهٔ اول یادگیری:

- Region یکسان انتخاب کنید؛
- کوچک‌ترین VM کافی را بگیرید؛
- Object Storage برای فایل آزمایشی عالی است (ارزان)؛
- پایان هر Session منابع را لیست و پاک کنید؛
- اسکرین شات Billing Dashboard را عادت کنید.

## ۶.۶ سازمان‌دهی حساب در مقیاس کوچک

حتی برای یادگیری شخصی:

- یک حساب/Subscription جدا برای Playground؛
- اگر شرکتی کار می‌کنید، حساب شخصی را با کار قاطی نکنید؛
- بعداً در سطح Expert با Landing Zone چند حساب جدا (Prod/Non-Prod) می‌آید.

## ۶.۷ چک‌لیست قبل از ساخت اولین Resource

- [ ] MFA فعال است
- [ ] Budget Alert گذاشته‌اید
- [ ] می‌دانید Region پیش‌فرض چیست
- [ ] Tag حداقلی دارید
- [ ] می‌دانید چطور Resource را Delete کنید
- [ ] Root را برای کار روزمره کنار گذاشته‌اید

---

**قبلی:** [۵. Region و AZ](05-regions-azs-edge-datacenters.md) · **بعدی:** [۷. Console و CLI](07-console-and-cli-first-steps.md)
