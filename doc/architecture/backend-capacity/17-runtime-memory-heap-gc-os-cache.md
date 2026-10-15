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

# ۱۷. حافظهٔ Runtime: Heap، GC، Off-Heap و OS Cache

**هدف یادگیری:** لایه‌های حافظهٔ Runtime را طوری بچینید که `-Xmx`، RSS و Page Cache در یک ماشین با هم بجنگند نه اینکه یکی دیگری را بکشد.

**پیش‌نیاز:** [فصل ۳](03-process-virtual-memory-and-what-ram-means.md) و [فصل ۷](07-sizing-ram-first-practical-method.md). عمق JVM: [java-internals](../../java/java-internals/00-README.md).

**خروجی پایان فصل:** برای یک سرویس JVM (و معادل ذهنی غیرجاوا) بودجهٔ Heap / Native / OS می‌نویسید و علامت GC اشتباه‌سایز را می‌شناسید.

**قبلی:** [فصل ۱۶](16-thread-pool-and-connection-pool-sizing.md) | **بعدی:** [فصل ۱۸ — Cache و صف](18-caching-queues-and-hardware-multipliers.md)

---

## ۱۷.۱ سه کیف پول روی یک RAM

```text
RAM ماشین
  ├─ Heap زبان (Objectهای شما)
  ├─ Native / Off-Heap (Thread، Direct Buffer، JNI، Allocator)
  └─ OS (Page Cache، Kernel، sidecar)
```

هرچه Heap را بزرگ‌تر کنید، Cache OS و Headroom را دزدیده‌اید. روی ماشین دیتابیس این دزدی یعنی hit_ratio بدتر — یعنی Disk. روی API یعنی Kill در Spike.

## ۱۷.۲ Heap: سقف، استفاده، تخصیص

برای JVM:

- **Used** — زنده + هنوز جمع‌نشده؛
- **Committed** — از OS گرفته‌شده؛
- **Max (`-Xmx`)** — سقف.

سایز ظرفیت باید Max را در ماشین جا بدهد، چون Spike می‌تواند تا آنجا برود.

نرخ تخصیص (Allocation Rate) CPUی GC را می‌سازد. Requestهایی که بایت[] بزرگ می‌سازند Heap را نه فقط پر، بلکه **داغ** می‌کنند: Core بیشتر برای همان RPS.

علامت سایز غلط:

| مشاهده | معنی محتمل |
|--------|------------|
| GC مکرر، Used بعد از Full پایین | Heap کوچک یا تخصیص زیاد |
| Used نزدیک Max، p99 با Pause می‌پرد | Heap تنگ یا Leak |
| RSS ≫ Max | Native یا Thread یا Leak خارج Heap |
| RSS رشد با RPS ثابت در زمان | Leak |

## ۱۷.۳ Off-Heap و Direct Buffer

Netty، برخی درایورهای DB، Memory-Mapped file، `ByteBuffer.allocateDirect`: خارج از `-Xmx`اند و داخل RSS.

در کانتینر با Limit برابر Heap Max، این‌ها OOM Killer می‌آورند در حالی که Heap «جا دارد». بودجهٔ صریح بگذارید:

```text
Limit ≥ Xmx + Native_estimate + Metaspace + Headroom
```

`Native_estimate` را با `VM.native_memory` یا رشد RSS در Load ببینید نه با صفر.

## ۱۷.۴ Thread Stack

```text
Stack_RAM ≈ thread_count × stack_size
```

۲۰۰ Thread × ۱MB = ۲۰۰MB. Virtual Thread این را برای کار I/O زیاد کم می‌کند؛ Platform Thread Pool بزرگ روی ماشین کوچک RAM را می‌خورد قبل از CPU.

## ۱۷.۵ GC به‌عنوان مالیات CPU و Latency

Heap بزرگ‌تر ≠ همیشه Pause کمتر. در بعضی Collectorها Heap خیلی بزرگ Pause یا CPU را عوض می‌کند. هدف عملی:

- Pause با SLO شما سازگار (مثلاً p99 Pause ≪ بودجهٔ Latency)؛
- CPUی GC مثلاً زیر حدود ۱۰٪ در Peak مگر کار تخصیص‌محور آگاهانه.

Tuning الگوریتم (G1/ZGC) موضوع java-internals است. اینجا فقط: **Heap را برای Working Set Object + Headroom تخصیص بگذارید**، نه «نصف RAM چون در وبلاگ خواندم» بدون دیدن Native و OS.

## ۱۷.۶ OS Page Cache روی ماشین مختلط

اگر API و فایل آپلود و دیتابیس روی یک OS باشند، Page Cache غنی خواندن فایل را سریع می‌کند. وقتی Heap جاوا رشد می‌کند، Kernel Cache را پس می‌گیرد؛ دیتابیس ناگهان IO می‌بیند. این اثر «شب جمعه Heap رشد کرد، دوشنبه Disk داغ شد» است.

جدا کردن ماشین ([فصل ۲۴](24-multi-process-machines-and-shared-resources.md)) این تداخل را کم می‌کند.

## ۱۷.۷ زبان‌های دیگر در همان مدل

| Runtime | Heap مانند | Native |
|---------|------------|--------|
| JVM / .NET | GC Heap | Runtime + Thread + Interop |
| Go | Heap با GC | Goroutine کم‌هزینه‌تر از OS Thread |
| Node | V8 Heap | Buffer و Addons |
| Python | Object روی Heap CPython | کمتر کارآمد؛ RSS درشت |

فرمول فصل ۷ زبان‌آگنوستیک است؛ نام متریک عوض می‌شود.

## ۱۷.۸ بودجهٔ نمونهٔ کانتینر ۴GiB فقط API جاوا

```text
Limit          4GiB
Xmx            2.0–2.5GiB
Metaspace      سقف (مثلاً 256m)
Direct         سقف اگر Netty (io.netty.maxDirectMemory)
Thread Pool    محدود
باقی           OS + Headroom + Agent
```

در Test: RSS نباید به Limit بچسبد؛ اگر می‌چسبد Xmx را کم کنید نه Limit را بدون فهم.

---

**جمع‌بندی:** Heap فقط یک کیف است. Native، Stack و Page Cache هم‌قیمت RAMاند. Limit کانتینر را با Max Heap یکی نکنید. GC مالیات CPU است؛ نرخ تخصیص را در ظرفیت ببینید. روی ماشین مشترک، Heap بزرگ Cache دیتابیس را می‌دزدد.

**قبلی:** [فصل ۱۶](16-thread-pool-and-connection-pool-sizing.md) | **بعدی:** [فصل ۱۸ — Cache و صف](18-caching-queues-and-hardware-multipliers.md)
