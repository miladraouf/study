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

# ۲۱. Load Test و خواندن نتیجه

**هدف یادگیری:** آزمونی بسازید که برگهٔ سایز را تأیید یا رد کند؛ نمودار سبز را با ظرفیت واقعی اشتباه نگیرید.

**پیش‌نیاز:** [فصل ۲۰](20-capacity-planning-slo-headroom-growth.md) و [فصل ۱۳](13-measure-before-guess-metrics.md)

**خروجی پایان فصل:** یک طرح Test با سناریو، شیب بار، معیار توقف و تفسیر Bottleneck می‌نویسید.

**قبلی:** [فصل ۲۰](20-capacity-planning-slo-headroom-growth.md) | **بعدی:** [فصل ۲۲ — Scale](22-scaling-vertical-horizontal-saturation.md)

---

## ۲۱.۱ هدف Test چیست؟

سه هدف جدا؛ در یک اجرا قاطی نکنید:

1. **Smoke** — سیستم زیر بار کم نمی‌شکند؛
2. **ظرفیت** — تا کجا SLO می‌ماند (RPS شکست)؛
3. **استرس** — بعد از شکست چه می‌شود (Timeout، Kill، پیام‌های زشت).

برای خرید ماشین، هدف ۲ لازم است. هدف ۳ برای Timeout و Pool است.

## ۲۱.۲ سناریو باید کار واقعی باشد

مخلوط Peak:

- درصد Endpointها مطابق Production یا فرض محصول؛
- اندازهٔ Body واقعی؛
- دادهٔ DB در مقیاس (جدول خالی Index را دروغگو می‌کند)؛
- Auth، TLS، Keep-Alive مثل واقعیت؛
- Think time کاربر اگر مدل انسانی است.

یک URL سلامت با Concurrency بالا فقط Load Balancer را می‌سنجد.

ابزار: `k6`، `wrk`، JMeter، Gatling — مهم‌تر از برند، **مولد نباید خودش گلوگاه باشد**. ماشین Generator جدا، CPU آزاد.

## ۲۱.۳ شیب، نه پلهٔ عمودی به هدف

```text
Ramp 2–5 دقیقه تا Peak مدل
Hold 10–20 دقیقه (گرم شدن Cache، GC، Checkpoint)
Ramp تا شکست یا تا 1.5× Peak
Cooldown
```

پلهٔ ناگهانی صف می‌سازد که در Production تدریجی نیست. Hold کوتاه Burst کلود را سبز می‌کند ([فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md))؛ حداقل چند دقیقه پایدار.

Warmup JVM/JIT را قبل از اندازه‌گیری ظرفیت انجام دهید.

## ۲۱.۴ معیار توقف و موفقیت

موفقیت ظرفیت: در Peak مدل + Headroom، p99 و Error داخل SLO، بدون Swap و بدون Kill.

نقطهٔ شکست: اولین جایی که SLO می‌شکند **یا** Saturation منبع (صف explodes). همان RPS را ثبت کنید و منبع را نام ببرید — این خروجی طلایی Test است.

میانگین Latency را به‌عنوان موفقیت نپذیرید ([فصل ۴](04-latency-throughput-utilization.md)).

## ۲۱.۵ خواندن نتیجه: چهار نمودار هم‌زمان

در دقیقهٔ بد:

1. RPS و Error و p99 سمت کلاینت Test؛
2. CPU / RSS / GC برنامه؛
3. Pool wait و QPS / p99 Query؛
4. Disk await، Network، Steal.

تفسیر میانبر:

| کلاینت | برنامه | DB | نتیجه |
|--------|--------|-----|--------|
| p99 بالا، RPS به سقف نمی‌رسد | CPU 90٪ | آرام | CPU یا GC برنامه |
| p99 بالا | CPU پایین، Pool wait | CPU/IO/قفل | دیتابیس یا T_hold |
| Error timeout | Thread بالا | آرام | Downstream یا خود Test |
| RPS خوب، p99 خوب، بعد افت | RSS به Limit | — | RAM |

اگر Generator CPU ۱۰۰٪ است، نتیجه باطل است.

## ۲۱.۶ هماهنگی داده و ایمنی

Test روی Production بدون ایزوله یعنی نوشتن جعلی در حساب واقعی. محیط شبیه یا Tenant جدا. GDPR و دادهٔ تولیدی را کپی بی‌ملاحظه نکنید.

Idempotency و Cleanup بخشی از طرح است وگرنه Disk Test پر می‌شود و IOPS هفتهٔ بعد دروغ می‌گوید.

## ۲۱.۷ تکرارپذیری

همان Commit، همان حجم داده، همان Flavor ماشین، همان مخلوط. نتیجه را با تاریخ در صفحهٔ ظرفیت فصل ۲۰ بگذارید. یک عدد «ما ۲۰۰۰ RPS می‌دهیم» بدون سناریو آرشیو نشود.

---

**جمع‌بندی:** Load Test سناریوی واقعی، شیب، Hold پایدار، و چهار لایهٔ متریک است. خروجی مفید نقطهٔ شکست + نام منبع است. میانگین سبز و Burst کوتاه ظرفیت نیستند. مولد نباید گلوگاه باشد.

**قبلی:** [فصل ۲۰](20-capacity-planning-slo-headroom-growth.md) | **بعدی:** [فصل ۲۲ — Scale](22-scaling-vertical-horizontal-saturation.md)
