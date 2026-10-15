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

# ۱۸. Deadlock، Livelock، Starvation و ترتیب قفل

**هدف یادگیری:** بن‌بست را پیشگیری، تشخیص و در Dump بخوانید؛ با Livelock و گرسنگی قاطی نکنید.

**پیش‌نیاز:** [فصل ۶](06-synchronized-monitors-and-reentrancy.md) و [۹](09-reentrantlock-trylock-interrupt-fairness.md)

**خروجی پایان فصل:** چهار شرط Coffman را می‌گویید، ترتیب قفل جهانی می‌نویسید، و تفاوت BLOCKED دوطرفه با Spin بی‌پایان را بلدید.

---

## ۱. Deadlock چیست؟

مجموعه‌ای از Threadها طوری منتظر هم می‌مانند که **هیچ‌کدام پیش نمی‌روند**. کلاسیک: A قفل ۱ را دارد و ۲ را می‌خواهد؛ B قفل ۲ را دارد و ۱ را می‌خواهد.

در `jstack` برای Monitor اغلب بخش `Found one Java-level deadlock` ظاهر می‌شود. برای `ReentrantLock` تشخیص JVM همیشگی نیست؛ باید `WAITING` روی `park` و Owner را خودتان دنبال کنید — [فصل ۲۷](27-diagnostics-thread-dump-jfr-hot-locks.md).

## ۲. چهار شرط Coffman (همه لازم)

1. **Mutual Exclusion:** منبع غیرقابل اشتراک (قفل).
2. **Hold and Wait:** چیزی را نگه دار و منتظر چیز دیگر بمان.
3. **No Preemption:** قفل را نمی‌شود به‌زور گرفت (جز Interrupt در قفل Interruptپذیر — آن هم اگر مالک unlock کند).
4. **Circular Wait:** چرخهٔ انتظار.

شکستن هر شرط کافی است. در عمل قوی‌ترین ابزار: **شکستن چرخه با ترتیب جهانی قفل**.

## ۳. ترتیب قفل

```java
void transfer(Account a, Account b, int amount) {
    Account first = a.id < b.id ? a : b;
    Account second = a.id < b.id ? b : a;
    synchronized (first.lock) {
        synchronized (second.lock) {
            a.balance -= amount;
            b.balance += amount;
        }
    }
}
```

همهٔ مسیرها باید **همان** ترتیب را رعایت کنند. یک متد که برعکس بگیرد کافی است برای بن‌بست.

اگر id ندارید: `System.identityHashCode` با برخورد نادر و قفل سوم tie-break (الگوی Goetz).

## ۴. قفل تک، یا نگه‌نداشتن و Wait

- همهٔ Invariant را زیر **یک** قفل درشت بگذارید (ساده، ممکن است Contention).
- قفل اول را رها کنید، بعد دومی را بگیرید، بعد دوباره Invariant را چک کنید.
- `tryLock` با Timeout: اگر دومی نشد، اولی را unlock و Retry با Backoff تصادفی — خطر Livelock اگر همه همزمان Retry کنند.

## ۵. Livelock

Threadها **فعال‌اند** (CPU می‌خورند، Retry می‌کنند) ولی پیشرفت کسب‌وکار صفر است. مثال: دو Thread مودب که هر دو قفل را رها می‌کنند و دوباره همزمان می‌گیرند.

نشانه: CPU بالا، Throughput صفر، Dump بدون چرخهٔ ثابت BLOCKED. راه‌حل: Backoff تصادفی، ترتیب قفل، یا یک داور.

## ۶. Starvation

یک Thread تا ابد (یا خیلی طولانی) به قفل/CPU نمی‌رسد. Fair lock کمک می‌کند با هزینهٔ Throughput. Writer پشت Readerهای بی‌پایان در RWLock غیرعادلانه.

اولویت Thread را راه‌حل Starvation نکنید.

## ۷. بن‌بست‌های غیرقفل

- Thread Pool پر + `Future.get` روی همان Pool ([فصل ۱۳](13-executorservice-submitting-tasks.md)).
- دو Thread هر کدام منتظر `join` یکدیگر.
- Latch که `countDown`اش در Task همان Poolی است که همه در `await` نشسته‌اند.
- قفل دیتابیس + قفل جاوا با ترتیب متفاوت (خارج از دامنهٔ کامل، ولی در سرویس واقعی رایج است).

## ۸. پیشگیری عملی

1. تعداد قفل‌های تو در تو را کم کنید.
2. ترتیب مستند و واحد.
3. Timeout روی `tryLock` و `await`.
4. هرگز I/O خارجی داخل قفل تو در تو.
5. در CI گاهی تست stress با timeout برای تشخیص hang.

## ۹. جمع‌بندی

- Deadlock = چرخهٔ انتظار؛ با ترتیب قفل بشکنید.
- Livelock = حرکت بدون پیشرفت؛ Starvation = یکی محروم.
- Dump را بخوانید؛ حدس نزنید.

---

**قبلی:** [۱۷. Concurrent Collection](17-concurrent-collections-and-blocking-queues.md) · **بعدی:** [۱۹. Interrupt و Cancellation](19-interruption-cancellation-and-timeouts.md)
