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

# ۳۰. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرور سریع هنگام طراحی یا حادثه، بدون ورق زدن همهٔ فصل‌ها.

**پیش‌نیاز:** هیچ؛ لینک‌ها به فصل کامل برمی‌گردند.

**خروجی پایان فصل:** جدول انتخاب ابزار، واژه‌نامه، و چک‌لیست Dump را کنار دست دارید.

---

## ۱. واژه‌نامه

| اصطلاح | معنی کوتاه | فصل |
|--------|------------|-----|
| Concurrency | چند کار در هم پیش می‌روند | [۱](01-concurrency-mental-model.md) |
| Parallelism | چند کار در یک لحظه روی چند Core | [۱](01-concurrency-mental-model.md) |
| Race Condition | نتیجه وابسته به Timing | [۳](03-shared-mutable-state-races-and-critical-section.md) |
| Data Race | دسترسی هم‌زمان بدون HB به مکان غیرvolatile با Write | [۱۴](14-java-memory-model-and-happens-before.md) |
| Critical Section | کدی که باید با Exclusion محافظت شود | [۳](03-shared-mutable-state-races-and-critical-section.md) |
| Monitor / Intrinsic Lock | قفل هر Object با `synchronized` | [۶](06-synchronized-monitors-and-reentrancy.md) |
| Reentrancy | همان Thread همان قفل را دوباره می‌گیرد | [۶](06-synchronized-monitors-and-reentrancy.md) |
| Visibility | دیده شدن نوشته توسط Thread دیگر | [۵](05-atomicity-visibility-and-ordering.md) |
| Happens-Before | رابطهٔ JMM برای مشاهده و ترتیب | [۱۴](14-java-memory-model-and-happens-before.md) |
| Safe Publication | انتشار Reference طوری که داخل شیء هم دیده شود | [۱۵](15-safe-publication-immutability-and-dcl.md) |
| CAS | Compare-And-Set اتمی | [۲۳](23-cas-varhandle-aba-and-lock-free.md) |
| AQS | چارچوب صف + state برای قفل‌های j.u.c | [۲۲](22-aqs-state-queue-park-unpark.md) |
| park / unpark | مسدود/بیدار سطح `LockSupport` | [۲۲](22-aqs-state-queue-park-unpark.md) |
| Contention | رقابت بر سر قفل یا خط کش | [۲۶](26-performance-contention-false-sharing.md) |
| False Sharing | دو متغیر روی یک Cache Line | [۲۶](26-performance-contention-false-sharing.md) |
| Deadlock | چرخهٔ انتظار بدون پیشرفت | [۱۸](18-deadlock-livelock-starvation.md) |
| Livelock | فعالیت بدون پیشرفت | [۱۸](18-deadlock-livelock-starvation.md) |
| Starvation | محروم ماندن طولانی از منبع | [۱۸](18-deadlock-livelock-starvation.md) |
| Pinning | Virtual Thread چسبیده به Carrier | [۲۵](25-virtual-threads-pinning-structured-concurrency.md) |

## ۲. چک‌لیست انتخاب ابزار

1. Shared Mutable نیست؟ → قفل نگذار.
2. یک فیلد شمارنده/پرچم؟ → Atomic / volatile.
3. Map/صف استاندارد؟ → CHM / BlockingQueue کران‌دار.
4. چند فیلد یک Invariant؟ → یک قفل خصوصی + `synchronized` یا `ReentrantLock`.
5. نیاز tryLock / Condition / Interruptible acquire؟ → `ReentrantLock`.
6. خواندن غالب روی ساختار سفارشی؟ → RWLock (یا StampedLock با احتیاط).
7. هماهنگی گروهی؟ → Latch / Barrier / Semaphore.
8. I/O انبوه روی ۲۱؟ → VT + محدودیت منبع با Semaphore.

## ۳. چک‌لیست کد قفل

- [ ] قفل روی `this` عمومی / String intern / Integer cache نیست.
- [ ] `unlock` در `finally` (اگر `Lock`).
- [ ] Critical Section بدون I/O شبکه/دیسک.
- [ ] خواندن همان فیلدها با همان قفل (یا معادل HB).
- [ ] `wait`/`await` داخل `while`.
- [ ] ترتیب قفل تو در تو مستند و یکسان.
- [ ] Callback بیرون قفل.
- [ ] Interrupt خالی بلعیده نشده.

## ۴. چک‌لیست Dump (حادثه)

1. سه Dump با فاصله.
2. Deadlock رسمی JVM؟
3. نام Pool / Thread اپ.
4. BLOCKED → Owner Monitor چه می‌کند؟
5. parking → کدام `Lock`/`take`/`await`؟
6. `Future.get` روی همان Pool؟
7. اگر CPU پایین و همه RUNNABLE روی socket — قفل نیست.

فرمان: `jcmd <pid> Thread.print`

## ۵. چک‌لیست Pool

- [ ] صف کران‌دار یا VT per task.
- [ ] Rejection غیر `Discard` بی‌صدا برای کار مهم.
- [ ] `shutdown` + `awaitTermination`.
- [ ] نام Thread.
- [ ] I/O Blocking روی `commonPool` نیست.

## ۶. نقشهٔ سریع API قفل

| API | Exclusion | چند شرط | Interrupt در ورود | Dump تیپیک |
|-----|-----------|---------|-------------------|------------|
| `synchronized` | بله | یک Wait Set | خیر | BLOCKED / Object.wait |
| `ReentrantLock` | بله | چند Condition | `lockInterruptibly` | parking |
| `ReadWriteLock` | خواننده مشترک | از طریق Lockها | بله روی Lock | parking |
| `StampedLock` | + optimistic | محدود | بله در مسیر قفل | stamp را گم نکن |
| `Semaphore` | N مجوز | — | `acquire` | parking |

## ۷. آنچه این مجموعه عمداً نیست

جزئیات GC/JIT، قفل دیتابیس، Reactive کامل. مسیر JVM: [java-internals](../java-internals/00-README.md).

## ۸. جمع‌بندی مسیر

مبانی (۱–۵) مسئله را سه‌شقه کردند. روزمره (۶–۱۳) ابزار دست شماست. میانی (۱۴–۲۰) قرارداد حافظه و هماهنگی. Expert (۲۱–۲۹) داخل JVM، Loom، اندازه و Dump. اگر یک عادت بماند: **Invariant را نام ببرید، بعد ابزار را انتخاب کنید.**

---

**قبلی:** [۲۹. آزمایشگاه](29-hands-on-labs-and-expert-projects.md) · **بعدی:** [فهرست مجموعه](00-README.md)
