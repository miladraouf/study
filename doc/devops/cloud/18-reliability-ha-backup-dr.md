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

# ۱۸. قابلیت اطمینان: HA، Backup، DR

**هدف یادگیری:** تفاوت High Availability، Backup و Disaster Recovery را بفهمید و با RTO/RPO طراحی کنید.

**پیش‌نیاز:** [فصل ۵](05-regions-azs-edge-datacenters.md)، [فصل ۱۳](13-managed-databases.md)، [فصل ۱۶](16-cloud-architecture-patterns.md)

**خروجی پایان فصل:** برای یک سرویس، هدف RTO/RPO بنویسید و بگویید Multi-AZ کافی است یا DR جدا لازم است.

---

## ۱۸.۱ سه مفهوم که قاطی می‌شوند

| مفهوم | سؤال اصلی | مثال |
|-------|-----------|------|
| High Availability (HA) | چقدر در برابر خرابی جزئی مقاومیم؟ | Multi-AZ، Load Balancer |
| Backup | اگر داده خراب/پاک شد برمی‌گردیم؟ | Snapshot روزانه |
| Disaster Recovery (DR) | اگر یک Region/سایت از دست رفت چه؟ | Failover به Region دیگر |

Backup به‌تنهایی HA نمی‌سازد. HA به‌تنهایی از حذف منطقی داده توسط باگ اپ محافظت نمی‌کند.

## ۱۸.۲ RTO و RPO

- **RPO (Recovery Point Objective):** چقدر از دست دادن داده قابل‌قبول است؟ (مثلاً ۱۵ دقیقه)
- **RTO (Recovery Time Objective):** چقدر طول بکشد سرویس برگردد؟ (مثلاً ۱ ساعت)

این دو عدد معماری و هزینه را تعیین می‌کنند. «هیچ داده‌ای نباید از دست برود و فوراً برگردد» یعنی پول و پیچیدگی جدی.

## ۱۸.۳ بلوک‌های HA در یک Region

1. حداقل دو Instance در دو AZ پشت Load Balancer
2. Health Check واقعی (نه فقط باز بودن پورت)
3. دیتابیس Multi-AZ یا Replica با Failover
4. Stateless بودن App تا حد ممکن (Session در Redis/DB)
5. وابستگی‌های خارجی با Timeout و Retry معقول

## ۱۸.۴ استراتژی‌های Backup

- خودکار + نگه‌داشت نسخه‌های متعدد؛
- Backup در حساب/محلی که باج‌افزار همان دسترسی را نداشته باشد (جداسازی)؛
- Versioning روی Object Storage برای فایل‌های مهم؛
- آزمایش Restore زمان‌بندی‌شده؛
- توجه به Consistency (به‌خصوص سیستم‌های چند‌ذخیره‌ای).

## ۱۸.۵ استراتژی‌های DR

از ارزان/کند تا گران/سریع:

| الگو | ایده | RTO/RPO تقریبی |
|------|------|----------------|
| Backup & Restore | فقط Backup در جای دیگر | ساعت تا روز |
| Pilot Light | هستهٔ حداقل همیشه روشن در Region دوم | دهها دقیقه تا ساعت |
| Warm Standby | نسخهٔ کوچک‌تر همیشه آماده | دقیقه‌ها تا کمتر از ساعت |
| Active-Active | هر دو طرف ترافیک می‌گیرند | خیلی پایین؛ پیچیده |

انتخاب بدون عدد RTO/RPO از کسب‌وکار، حدس مهندسی است نه طراحی.

## ۱۸.۶ خرابی‌هایی که AZ نجات نمی‌دهد

- باگ Deploy که هر دو AZ را خراب کند؛
- حذف اشتباه جدول؛
- Policy IAM مخرب؛
- Certificate منقضی سراسری؛
- وابستگی به یک API شخص ثالث Down.

برای این‌ها نیاز به: Canary/Blue-Green، Backup، تغییر تدریجی، Chaos ملایم و Runbook دارید.

## ۱۸.۷ Runbook و بازی بازیابی

سند کوتاه:

1. چه چیزی خراب شده را چطور تشخیص می‌دهیم؟
2. چه کسی تصمیم Failover می‌گیرد؟
3. فرمان‌ها/کلیک‌های دقیق چیست؟
4. چطور صحت داده را بعد از بازگشت چک می‌کنیم؟
5. چطور به حالت عادی برمی‌گردیم؟

سالی/فصلی یک Game Day سبک اجرا کنید؛ سند بدون تمرین زود می‌پوسد.

---

**قبلی:** [۱۷. امنیت](17-security-and-shared-responsibility.md) · **بعدی:** [۱۹. هزینه و FinOps](19-cost-finops-and-optimization.md)
