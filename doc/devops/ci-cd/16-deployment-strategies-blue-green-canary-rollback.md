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

# ۱۶. استراتژی Deploy: Blue-Green، Canary و Rollback

CD بدون استراتژی انتشار، یعنی «همهٔ ترافیک را یک‌جا روی نسخهٔ جدید بریز». این فصل الگوهای کنترل ریسک هنگام تعویض نسخه در Production است.

**هدف یادگیری:** Recreate، Rolling، Blue-Green، Canary و Recreate را مقایسه کنید؛ Rollback را به‌عنوان مسیر درجهٔ یک طراحی کنید؛ پیش‌نیاز هر الگو را بگویید.

**پیش‌نیاز:** [فصل ۱۲ — Delivery در برابر Deployment](12-continuous-delivery-vs-deployment.md)

**خروجی پایان فصل:** برای یک API با Session و یک سایت استاتیک، استراتژی مناسب و معیار Rollback را انتخاب می‌کنید.

**قبلی:** [فصل ۱۵ — عیب‌یابی Pipeline](15-debugging-failures-and-common-mistakes.md) | **بعدی:** [فصل ۱۷ — امنیت و Supply Chain](17-security-supply-chain-oidc-and-secrets.md)

---

## ۱۶.۱ Deploy یعنی تعویض چه چیزی؟

انتشار یعنی جایگزینی **فرآیند در حال اجرا** (یا فایل استاتیک، یا Function) با Artifact جدید، در حالی که:

- ترافیک کاربر قطع نشود یا قطعی در SLA بگنجد؛
- نسخه‌های مختلط موقتی (N و N+1) اگر همزمان زنده باشند، قرارداد API را نشکنند؛
- راه برگشت بدون Build دوباره وجود داشته باشد.

اگر فقط یک VM دارید و `scp` + Restart، شما الگوی **Recreate** دارید: توقف نسخهٔ قدیم، شروع جدید، Downtime کوتاه. برای خیلی از سیستم‌های داخلی کافی است. شرم ندارد؛ شفاف بودن بهتر از Canary تقلبی است.

---

## ۱۶.۲ جدول الگوها

| الگو | چگونه | Downtime | پیچیدگی | پیش‌نیاز |
|------|--------|----------|----------|----------|
| Recreate | خاموش، روشن | معمولاً بله | کم | یک Instance |
| Rolling | یکی‌یکی Instanceها عوض | نزدیک صفر | متوسط | چند Replica + Load Balancer |
| Blue-Green | دو محیط کامل؛ سوئیچ Router | نزدیک صفر | متوسط تا زیاد | دو برابر ظرفیت لحظه‌ای |
| Canary | درصد کمی ترافیک به نسخهٔ جدید | نزدیک صفر | زیاد | متریک، Routing وزنی |
| Shadow / Traffic mirroring | کپی ترافیک به نسخهٔ جدید بدون پاسخ به کاربر | صفر برای کاربر | زیاد | هزینهٔ دوگانه، دقت داده |

Feature Flag مکمل همهٔ این‌هاست: کد در Prod هست، رفتار تدریجی روشن می‌شود. Flag جایگزین Blue-Green برای تغییر Infra نیست.

---

## ۱۶.۳ Rolling Update

در Kubernetes معادل `RollingUpdate` روی Deployment: Pod جدید بالا می‌آید، سلامت می‌شود، Pod قدیم می‌رود.

ریسک: در لحظه هم نسخهٔ N هم N+1 ترافیک می‌گیرند. API باید **دو نسخه سازگار** باشد (Backward/Forward). مثال: فیلد JSON جدید اختیاری؛ کلاینت قدیم نشکند.

`maxUnavailable` / `maxSurge` تعادل ظرفیت و سرعت را می‌سازند. Readiness Probe غلط یعنی ترافیک به Pod هنوز سرد.

Rollback Rolling: همان Artifact قبلی را دوباره Apply کنید — نه «فیکس سریع روی Prod با SSH».

---

## ۱۶.۴ Blue-Green

دو محیط:

- Blue: نسخهٔ فعلی Prod؛
- Green: نسخهٔ جدید با Smoke Test؛
- Load Balancer هدف را عوض می‌کند.

مزیت: تست روی Green با ترافیک واقعی صفر؛ برگشت = سوئیچ دوباره به Blue.

هزینه: دو مجموعه Infra. Session روی دیسک Instance می‌میرد مگر Session در Redis مشترک باشد. DB هنوز یکیست — Blue-Green اپ را حل می‌کند نه Schema ویرانگر را.

دام: Green را «تقریباً شبیه» Prod بسازید (اندازهٔ کوچکتر). بار واقعی اولین بار روی سوئیچ ظاهر می‌شود.

---

## ۱۶.۵ Canary

۵٪ ترافیک → نسخهٔ جدید. متریک خطا، Latency، Business (نرخ پرداخت) را با Control مقایسه کنید. اگر بد است، درصد را صفر کنید؛ اگر خوب است ۱۰٪، ۵۰٪، ۱۰۰٪.

Canary بدون متریک فقط Rolling ترسو است. حداقل:

- نرخ 5xx؛
- Latency p95؛
- یک متریک محصول (ثبت‌نام موفق، Checkout).

مقایسه باید همزمان باشد (همان ساعت، همان نوع کاربر) وگرنه شبانه‌روز را با ظهر اشتباه می‌گیرید.

ابزار: Ingress وزنی، Service Mesh، Flag با درصد کاربر، DNS وزن‌دار (کند و cacheدار — برای اپ فوری ضعیف).

---

## ۱۶.۶ Rollback به‌عنوان مسیر درجهٔ یک

Rollback یعنی **Promote معکوس همان Artifact قبلی**، در Pipeline، با همان اسکریپت Deploy.

چک‌لیست طراحی:

- Artifact قبلی هنوز در Registry هست (Retention)؛
- دستور `./scripts/deploy.sh prod <previous-sha>` مستند و تست‌شده است؛
- Migration DB مانع برگشت نیست یا قرارداد Expand/Contract رعایت شده؛
- Cache CDN بعد از Rollback پاک یا نسخه‌دار است؛
- تمرین Rollback در Staging حداقل هر چند Release یک‌بار.

Rollback ≠ `git revert` روی ماشین Prod. Revert یک Commit جدید برای بعد است؛ برای خونریزی الان، Artifact قبلی را برگردانید.

زمان هدف: دقیقه، نه جلسهٔ جنگ.

---

## ۱۶.۷ Health، Ready، Smoke

| Probe | سؤال |
|--------|------|
| Liveness | فرآیند زنده است یا باید Restart شود؟ |
| Readiness | ترافیک بفرستم؟ |
| Startup | هنوز گرم می‌شود؛ liveness را عجله نکن |
| Smoke بعد از Deploy | مسیر طلایی از بیرون Cluster |

Smoke در Job CD:

```yaml
- name: Smoke
  run: |
    curl -fsS "https://staging.example.com/health"
    curl -fsS "https://staging.example.com/api/v1/ready"
```

اگر Smoke فقط `GET /` صفحهٔ نگهداری را ۲۰۰ بدهد، بی‌فایده است.

---

## ۱۶.۸ داده، Session، فایل آپلود

استراتژی اپ بدون استراتژی **حالت** ناقص است:

- فایل آپلود روی دیسک Pod با Rolling می‌پرد → Object Storage؛
- WebSocket sticky لازم است یا نه؛
- Job پس‌زمینه نسخهٔ N در صف، Worker نسخهٔ N+1 — قرارداد پیام باید هر دو را بفهمد.

---

## ۱۶.۹ سایت استاتیک در برابر API

| نوع | استراتژی سادهٔ خوب |
|-----|---------------------|
| استاتیک / CDN | آپلود پوشهٔ نسخه‌دار + سوئیچ alias؛ Rollback = alias قبلی |
| Function as a Service | نسخه‌های Cloud + alias live؛ ترافیک درصد اگر Platform بدهد |
| API Stateful | Rolling با سازگاری دو نسخه یا Blue-Green + DB Expand |
| موبایل | CD سرور ≠ انتشار Store؛ نسخهٔ API باید کلاینت قدیم را نگه دارد |

---

## ۱۶.۱۰ اتصال به Pipeline

Jobها پیشنهادی:

1. Build Image SHA؛
2. Deploy Canary / Green؛
3. Evaluate (دستی یا خودکار روی متریک — خودکار بالغ است)؛
4. Promote 100٪ یا Rollback.

Evaluate خودکار غلط (آستانهٔ بد) می‌تواند نسخهٔ سالم را Rollback کند یا نسخهٔ خراب را نگه دارد. در شروع، Evaluate دستی کوتاه بعد از Canary ۵٪ صادقانه‌تر است.

---

## ۱۶.۱۱ انتخاب سریع

- یک VM، تیم سه نفره: Recreate + Backup + ساعت اداری.
- Kubernetes چند Replica، API بی‌حالت: Rolling + Smoke + Rollback یک‌فرمانی.
- ریسک بالا، ظرفیت اضافه دارید: Blue-Green.
- ترافیک زیاد و متریک بالغ: Canary.
- «Canary» بدون متریک: نکنید.

---

**جمع‌بندی:** استراتژی Deploy کنترل هم‌زیستی نسخه‌ها و برگشت است. Artifact قبلی باید همیشه قابل نصب باشد. Probe دروغین و DB ویرانگر هر الگوی زیبایی را می‌شکنند.

**قبلی:** [فصل ۱۵ — عیب‌یابی Pipeline](15-debugging-failures-and-common-mistakes.md) | **بعدی:** [فصل ۱۷ — امنیت و Supply Chain](17-security-supply-chain-oidc-and-secrets.md)
