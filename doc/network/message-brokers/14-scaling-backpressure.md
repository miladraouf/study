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

# ۱۴. مقیاس، Competing Consumers و Backpressure

**هدف یادگیری:** بفهمید چطور Throughput را بالا ببرید و وقتی Producer از Consumer جلو می‌زند چه کنید.

**پیش‌نیاز:** [فصل ۱۳ — Serialization، Schema و Idempotency](13-serialization-schema-idempotency.md)

**خروجی پایان فصل:** بتوانید برای صف پرشده، چند اهرم مقیاس و فشار معکوس پیشنهاد دهید.

**قبلی:** [Serialization، Schema و Idempotency](13-serialization-schema-idempotency.md) | **بعدی:** [Transaction، Outbox و Saga](15-transactions-outbox-saga.md)

---

## ۱۴.۱ مقیاس در Messaging یعنی چه؟

سه محور جدا:

| محور | اهرم |
|------|------|
| Produce بیشتر | Partition/Shard بیشتر، Batch، فشرده‌سازی |
| Consume بیشتر | Worker بیشتر، Prefetch درست، پردازش موازی امن |
| Broker تحمل بیشتر | دیسک/شبکه/Replica، محدودیت عمق صف |

بالا بردن فقط یک محور بدون بقیه، مشکل را جابه‌جا می‌کند.

## ۱۴.۲ Competing Consumers درست

اضافه کردن Worker کمک می‌کند اگر:

- کارها مستقل باشند؛
- منبع پایین‌دستی (DB، API) ظرفیت دارد؛
- Prefetch آن‌قدر بزرگ نباشد که یک Consumer همه پیام‌ها را ببلعد و بقیه گرسنه بمانند.

در Kafka: تعداد Partition کافی باشد. در RabbitMQ: Prefetch و تعداد Consumer را با هم تنظیم کنید.

## ۱۴.۳ Backpressure (فشار معکوس)

Backpressure یعنی سیستم به بالادست سیگنال بدهد: «آرام‌تر بفرست».

علائم نیاز به آن:

- Queue Depth مدام صعودی؛
- Consumer Lag بالا؛
- Latency end-to-end زیاد؛
- OOM یا دیسک پر روی Broker/Worker.

ابزارها:

- محدود کردن نرخ Publish (Rate limit)؛
- رد کردن بار غیرضروری در لبه؛
- Circuit Breaker روی وابستگی‌های کند؛
- مقیاس افقی Consumer؛
- جدا کردن مسیرهای Critical و Best-effort؛
- در بعضی پروتکل‌ها کنترل جریان طبیعی‌تر است (مثلاً Pull در Kafka ذاتاً Consumer-driven است).

## ۱۴.۴ Batch در برابر تک‌پیام

| رویکرد | مزیت | هزینه |
|--------|------|-------|
| پیام تکی | سادگی، Latency پایین‌تر | Overhead بیشتر |
| Batch | Throughput بالاتر | Latency و پیچیدگی شکست جزئی |

اگر یکی از پیام‌های Batch خراب باشد، سیاست مشخص می‌خواهد: کل Batch به DLQ؟ فقط همان عضو؟

## ۱۴.۵ Prefetch / Max poll: تیغ دو لبه

Prefetch خیلی کم → Throughput پایین و چت‌وچت شبکه.  
Prefetch خیلی زیاد → Worker شلوغ، Rebalance/Restart دردناک، عدم توازن.

با اندازه‌گیری تنظیم کنید، نه با عدد شانسی کپی‌شده از بلاگ.

## ۱۴.۶ جداسازی صف‌ها برای جلوگیری از قحطی

اگر گزارش سنگین و SMS فوری در یک صف باشند، SMS پشت گزارش گیر می‌کند (Head-of-line).

جدا کنید:

- `critical.notifications`
- `bulk.reports`

منابع Worker را هم جدا یا اولویت‌بندی کنید.

## ۱۴.۷ Autoscale بر اساس چه سیگنالی؟

سیگنال‌های خوب:

- Lag / Queue depth؛
- سن قدیمی‌ترین پیام؛
- CPU Worker اگر کار CPU-bound است.

سیگنال‌های گمراه‌کننده به‌تنهایی:

- فقط QPS ورودی بدون Lag؛
- CPU Broker وقتی گلوگاه DB است.

Autoscale بدون Idempotency و بدون سقف برای وابستگی پایین‌دستی می‌تواند طوفان Retry بسازد.

## ۱۴.۸ ظرفیت‌سنجی ذهنی

قبل از Black Friday:

1. اوج Publish چند msg/s است؟
2. میانگین و p99 زمان پردازش؟
3. چند Worker لازم است roughly: `rate × latency`؟
4. DB پایین‌دستی چند می‌کشد؟
5. اگر Consumer یک ساعت خوابید، عمق صف چه می‌شود و Retention کافیست؟

## ۱۴.۹ جمع‌بندی

- مقیاس = Produce + Consume + Broker با هم.
- Backpressure وقتی لازم است که صف فقط «انبار اضطراب» شده باشد.
- Prefetch، Batch و جداسازی صف‌ها اهرم‌های روزمره‌اند.
- Autoscale روی Lag مفید است؛ روی نادیده‌گرفتن گلوگاه پایین‌دستی خطرناک.

**بعدی:** [فصل ۱۵ — Transaction، Outbox و Saga](15-transactions-outbox-saga.md)
