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

# ۱۰. Network: Bandwidth، اندازهٔ Payload و Connection

**هدف یادگیری:** ترافیک شبکه را از روی RPS و اندازهٔ پیام تخمین بزنید و بفهمید Latency شبکه چطور Concurrency و Pool را بزرگ می‌کند.

**پیش‌نیاز:** [فصل ۵](05-units-rps-qps-iops-and-concurrency.md) و [فصل ۶](06-anatomy-of-a-backend-request.md). مدل Packet: [computers-networks — فصل ۱۲](../../network/computers-networks/12-network-mental-model-packets-and-layers.md).

**خروجی پایان فصل:** برای Peak یک عدد تقریبی Mbps می‌نویسید و اثر RTT روی تعداد Connection دیتابیس را حساب می‌کنید.

**قبلی:** [فصل ۹](09-disk-iops-storage-and-logs.md) | **بعدی:** [فصل ۱۱ — دیتابیس به‌عنوان سخت‌افزار](11-database-as-hardware-consumer.md)

---

## ۱۰.۱ لوله و تأخیر دو محدودیت جدا هستند

**Bandwidth** عرض لوله است: چند بایت در ثانیه. **RTT** تأخیر رفت‌وبرگشت است: هر مکالمه چقدر صبر می‌کند حتی اگر لوله خالی باشد.

یک SELECT کوچک روی لینک ۱Gbps با RTT برابر ۰.۲ms داخل یک AZ تقریباً رایگان است. همان SELECT به دیتابیس شهر دیگر با RTT برابر ۴۰ms، در هر Request ۴۰ms به T_wait اضافه می‌کند و Concurrency را بالا می‌برد.

پهن کردن لوله، چت‌چت سریالی را درست نمی‌کند. باید Round Trip کم شود (Join، Batch، Cache).

## ۱۰.۲ تخمین Bandwidth برنامه

```text
Mbps_out ≈ Peak_RPS × Response_KB × 8 / 1000
Mbps_in  ≈ Peak_RPS × Request_KB × 8 / 1000
```

(تقریب مهندسی؛ Header و TLS کمی اضافه می‌کنند.)

مثال: ۳۰۰ RPS، Response برابر ۵۰KB:

```text
300 × 50 × 8 / 1000 = 120 Mbps
```

لینک ۱Gbps از نظر عرض راحت است. همان ۳۰۰ RPS با Response برابر ۲MB:

```text
300 × 2000 × 8 / 1000 = 4800 Mbps  →  بیش از ۴Gbps
```

اینجا NIC، Load Balancer و هزینهٔ Cloud بیرون می‌آید — قبل از «دیتابیس ضعیف».

TLS و فشرده‌سازی: CPU می‌گیرند و گاهی Bandwidth را کم می‌کنند. مبادله در [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md).

## ۱۰.۳ مسیرهای شبکه در یک بک‌اند معمولی

1. کلاینت ↔ Load Balancer ↔ API؛
2. API ↔ دیتابیس؛
3. API ↔ Redis / صف / سرویس دیگر؛
4. Replica، Backup، متریک.

برگهٔ ظرفیت باید شلوغ‌ترین لینک را نام ببرد. اغلب لینک API به کلاینت یا API به دیتابیس (ResultSet چاق) است نه «اینترنت شرکت».

ResultSet: `SELECT *` با ۱۰٬۰۰۰ Row و ۲۰ ستون متنی می‌تواند ده‌ها MB روی لینک دیتابیس باشد برای یک Request. QPS=1 هم کافی است که لوله پر شود.

## ۱۰.۴ Connection: منبعی روی RAM و فایل

هر TCP Connection:

- بافر در Kernel؛
- در TLS، وضعیت رمز؛
- یک File Descriptor.

صدها هزار Connection (پروکسی، Websocket) RAM را قبل از Bandwidth تمام می‌کند. `ulimit` و جدول Conntrack فایروال سقف ساختگی می‌گذارند.

Keep-Alive از Handshake تکراری جلوگیری می‌کند و CPU/RTT را کم می‌کند؛ تعداد Connection هم‌زمان را بالا می‌برد. Trade-off را با عدد CCU بسنجید نه با حس.

## ۱۰.۵ RTT و Pool دیتابیس

اگر هر Request ۳ Query سریالی به دیتابیس بزند:

```text
T_net ≈ 3 × RTT  (+ زمان اجرای Query)
```

RTT برابر ۱ms → ۳ms شبکه. RTT برابر ۲۰ms → ۶۰ms فقط رفت‌وبرگشت.

Concurrency روی Connection:

```text
C_db ≈ RPS × T_hold
```

`T_hold` مدت اشغال Connection است. RTT بزرگ‌تر → Pool بزرگ‌تر → RAM و CPU بیشتر روی دیتابیس، حتی اگر Query ساده باشد.

نزدیک نگه داشتن API و DB (یک AZ) یک تصمیم ظرفیت است نه فقط «تمیزی معماری».

## ۱۰.۶ Timeout شبکه ظرفیت را جابه‌جا می‌کند

Timeout برابر ۳۰s روی Downstream یعنی در اختلال، Thread و Connection تا ۳۰s گروگان می‌مانند. طبق Little's Law، Concurrency منفجر می‌شود و ماشین سالم از نظر CPU با Pool خالی می‌میرد.

Timeout کوتاه + Retry با سقف + Circuit Breaker سخت‌افزار را از صفِ انتظار بی‌نهایت محافظت می‌کند. این دفاع در [فصل ۱۹](19-everyday-sizing-mistakes.md) و [۲۹](29-architecture-choices-that-change-hardware.md).

## ۱۰.۷ چک سریع قبل از خرید لینک

- اندازهٔ p50 Response و p99 (خروجی چاق پنهان)؛
- آیا فایل از API رد می‌شود یا از Object Storage؛
- RTT به DB و سرویس‌های همکار؛
- سقف NIC ماشین و LB؛
- متریک Retransmit و Err — نشانهٔ اشباع یا کیفیت لینک.

---

**جمع‌بندی:** Mbps را از `RPS × اندازه` بسازید. RTT را در T_wait و اندازهٔ Pool حساب کنید. Connection زیاد RAM می‌خورد. Payload و مکان دیتابیس اغلب از «ارتقا NIC» مهم‌ترند.

**قبلی:** [فصل ۹](09-disk-iops-storage-and-logs.md) | **بعدی:** [فصل ۱۱ — دیتابیس به‌عنوان سخت‌افزار](11-database-as-hardware-consumer.md)
