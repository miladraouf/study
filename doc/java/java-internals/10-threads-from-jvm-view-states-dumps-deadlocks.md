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

# ۱۰. Thread از دید JVM: حالت‌ها، Dump و Deadlock

**هدف یادگیری:** Thread Dump را ابزار اصلی تشخیص هنگ و قفل کنید و حالت‌های Thread را درست تفسیر کنید.

**پیش‌نیاز:** [فصل ۹](09-gc-for-practitioners-generations-pauses-metrics.md)

**خروجی پایان فصل:** یک Dump واقعی بخوانید، Deadlock را تشخیص دهید، و تفاوت BLOCKED با WAITING را بگویید.

---

## ۱۰.۱ Thread در HotSpot

علاوه بر Threadهای اپلیکیشن:

- **GC threads**
- **JIT compiler threads**
- **Signal dispatcher / VM thread**
- **Finalizer / Cleaner** (در نسخه‌های مختلف نام‌ها فرق دارد)

هنگ سیستم گاهی از اشباع Thread Pool اپ است، گاهی از Safepoint طولانی، گاهی از قفل.

## ۱۰.۲ حالت‌های `java.lang.Thread.State`

| State | معنی عملی |
|-------|-----------|
| `RUNNABLE` | در حال اجرا یا آمادۀ CPU / برخی I/O بسته به نمایش |
| `BLOCKED` | منتظر ورود به `synchronized` Monitor |
| `WAITING` | `wait()`، `join()`، `LockSupport.park` بدون timeout |
| `TIMED_WAITING` | sleep، wait با timeout، poll |
| `TERMINATED` | تمام شده |
| `NEW` | هنوز start نشده |

در Dump، برای ReentrantLock اغلب `WAITING` روی `park` می‌بینید نه `BLOCKED` (چون `BLOCKED` مخصوص Monitorهای `synchronized` است).

## ۱۰.۳ گرفتن Dump

```bash
jcmd <pid> Thread.print
jstack <pid>
kill -3 <pid>   # در برخی محیط‌های Unix روی stdout فرایند
```

برای مشکل متناوب: چند Dump با فاصلهٔ ۵–۱۰ ثانیه بگیرید و ببینید همان Frameها تکرار می‌شوند.

## ۱۰.۴ الگوی خواندن

1. آیا بخش **Found one Java-level deadlock** هست؟
2. Threadهای اپ (نام Thread Pool) را فیلتر کنید.
3. ببینید اکثرشان در چه Frameای گیر کرده‌اند: Lock، Socket read، DB، …
4. Owner قفل را پیدا کنید (`locked <0x...>` / `waiting to lock`).

نمونهٔ ذهنی Deadlock:

- Thread-A قفل L1 را دارد، منتظر L2
- Thread-B قفل L2 را دارد، منتظر L1

## ۱۰.۵ Virtual Threads (جاوا ۲۱+)

Virtual Threadها در Dump ممکن است زیاد دیده شوند؛ Carrierها محدودند. اگر Pin شدن روی `synchronized` یا Native رخ دهد، مقیاس‌پذیری Virtual Thread آسیب می‌بیند. برای سرویس‌های جدید، مستندات Loom را در کنار این مدل کلاسیک بخوانید.

## ۱۰.۶ اتصال به JMM و قفل‌ها

دیدن `BLOCKED` فقط علامت است؛ Sematics درست بودن قفل به [فصل ۱۵](15-java-memory-model-and-happens-before.md) و [۱۶](16-locks-internals-monitors-synchronized-aqs.md) مربوط است.

## ۱۰.۷ چک‌لیست هنگ Production

- [ ] CPU بالا است یا نزدیک صفر؟ (Spin در برابر Wait)
- [ ] GC دیوانه نیست؟
- [ ] Deadlock در Dump؟
- [ ] Thread Pool پر و صف در حال رشد؟
- [ ] یک Lock سراسری در مسیر داغ؟

---

**قبلی:** [۹. GC روزمره](09-gc-for-practitioners-generations-pauses-metrics.md)  
**بعدی:** [۱۱. Bytecode و javap](11-bytecode-and-reading-methods-with-javap.md)
