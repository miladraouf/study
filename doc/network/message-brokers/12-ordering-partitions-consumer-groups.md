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

# ۱۲. ترتیب، Partition و مقیاس مصرف

**هدف یادگیری:** بفهمید Ordering چه هزینه‌ای دارد و چطور با Partition/Consumer مقیاس می‌گیرید.

**پیش‌نیاز:** [فصل ۱۱ — Persistence، Retry و DLQ](11-persistence-retries-dlq.md)، آشنایی با [فصل ۷](07-kafka-basics.md)

**خروجی پایان فصل:** بتوانید برای یک موجودیت، کلید Ordering و درجهٔ موازی‌سازی را طراحی کنید.

**قبلی:** [Persistence، Retry و DLQ](11-persistence-retries-dlq.md) | **بعدی:** [Serialization، Schema و Idempotency](13-serialization-schema-idempotency.md)

---

## ۱۲.۱ چرا ترتیب سخت است؟

در یک سیستم توزیع‌شده با چند Producer و چند Consumer، ترتیب سراسری همهٔ پیام‌های دنیا معمولاً:

- گران است؛
- مقیاس‌پذیری را می‌کشد؛
- و اغلب لازم نیست.

آنچه معمولاً لازم است: **ترتیب برای یک موجودیت** — مثلاً همهٔ رویدادهای یک `orderId` یا یک `accountId`.

## ۱۲.۲ سطوح Ordering

| سطح | معنی | هزینه |
|-----|------|-------|
| بدون ترتیب | هر ترتیب مصرف مجاز | ارزان‌ترین موازی‌سازی |
| Per-key / Per-entity | رویدادهای یک کلید مرتب | رایج و متعادل |
| Global | همه چیز در کل سیستم مرتب | گران؛ اغلب تک‌صف/تک‌Partition |

قبل از طراحی بپرسید: اگر دو سفارش مختلف جابه‌جا مصرف شوند، کسب‌وکار می‌شکند؟ معمولاً خیر. اگر `paid` قبل از `created` برای همان سفارش بیاید؟ اغلب بله.

## ۱۲.۳ Kafka: Partition = واحد ترتیب و مقیاس

- پیام‌های یک Partition به‌ترتیب Append و معمولاً به‌ترتیب خوانده می‌شوند؛
- تعداد Partition ≈ سقف موازی‌سازی یک Consumer Group؛
- Key یکسان → Partition یکسان (با Partitioner پیش‌فرض) → ترتیب per-key.

```text
key=order-9  → Partition 2  → events مرتب برای order-9
key=order-3  → Partition 0  → مستقل از order-9
```

اگر Key نگذارید، توزیع دوره‌ای/تصادفی‌تر می‌شود و ترتیب موجودیت از دست می‌رود.

## ۱۲.۴ قانون Consumer ≤ Partition (در یک Group)

داخل یک Consumer Group:

- هر Partition در هر لحظه معمولاً به حداکثر یک Consumer فعال Assign می‌شود؛
- اگر Consumerها بیشتر از Partition باشند، بیکار می‌مانند؛
- برای مقیاس بیشتر: Partition بیشتر (با برنامه‌ریزی؛ زیاد کردن بعداً کلیدها را جابه‌جا می‌کند).

## ۱۲.۵ در صف‌های کلاسیک (RabbitMQ و مشابه)

- یک Queue با چند Competing Consumer ترتیب سراسری را نگه نمی‌دارد (مگر prefetch=1 و یک Consumer).
- برای ترتیب per-entity می‌توان:
  - صف جدا برای هر موجودیت (غیرعملی در مقیاس بزرگ)؛
  - یا Consistent Hashing Exchange / شاردینگ منطقی؛
  - یا قبول کنید فقط یک Consumer با prefetch پایین داشته باشید.

Kafka این مسئله را با Partition مدل کرده؛ در Rabbit باید آگاهانه‌تر بسازید.

## ۱۲.۶ Head-of-Line Blocking

اگر در یک Partition/صف، یک پیام کند یا خراب گیر کند، پیام‌های بعدی همان مسیر معطل می‌شوند.

کاهش آسیب:

- جدا کردن کارهای کند به صف دیگر؛
- Timeout و DLQ؛
- موازی‌سازی روی کلیدهای مختلف؛
- اجتناب از «یک Partition برای همه چیز».

## ۱۲.۷ Rebalance و توقف کوتاه

وقتی Consumer به Group اضافه/حذف می‌شود، Assignment عوض می‌شود (Rebalance). ممکن است موقتاً مصرف متوقف یا تکراری شود.

عملی:

- Group پایدار نگه دارید؛
- Shutdown آرام؛
- روی Duplicate آمادگی داشته باشید؛
- Cooperative rebalance در نسخه‌های جدید کمک می‌کند ولی صفر نمی‌کند.

## ۱۲.۸ الگوی طراحی پیشنهادی

1. موجودیت مرتب‌شونده را مشخص کنید (`accountId`، `orderId`).
2. همان را Key کنید.
3. تعداد Partition را بر اساس Throughput هدف و تعداد Instanceهای Consumer انتخاب کنید.
4. کارهای بدون نیاز به ترتیب را به جریان جدا بفرستید تا Parallelism آزاد بماند.
5. با تست، «جابه‌جایی بین موجودیت‌ها» و «حفظ ترتیب داخل موجودیت» را تأیید کنید.

## ۱۲.۹ جمع‌بندی

- ترتیب سراسری نادر است؛ ترتیب per-key رایج و کافی است.
- Partition هم‌زمان مقیاس و مرز Ordering را می‌سازد.
- Consumer بیشتر از Partition در یک Group فایده ندارد.
- پیام کند می‌تواند صف/Partition را قفل کند — طراحی جداسازی مهم است.

**بعدی:** [فصل ۱۳ — Serialization، Schema و Idempotency](13-serialization-schema-idempotency.md)
