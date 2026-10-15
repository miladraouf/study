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

# ۲۱. داخلی Monitor: Mark Word، Inflation و Contention

**هدف یادگیری:** بفهمید `synchronized` در HotSpot چرا گاهی تقریباً رایگان و گاهی صف سنگین است؛ Dump را به ObjectMonitor وصل کنید.

**پیش‌نیاز:** [فصل ۶](06-synchronized-monitors-and-reentrancy.md). جزئیات Header شیء: [java-internals — فصل ۵ و ۱۶](../java-internals/05-object-layout-references-and-identity.md).

**خروجی پایان فصل:** مسیر سریع قفل بدون Contention را از Inflated Monitor جدا می‌کنید و می‌دانید Biased Locking در JDK جدید حذف شده است.

---

## ۱. Intrinsic Lock کجا ذخیره می‌شود؟

هر Object یک **Header** دارد. بخشی از آن **Mark Word** است: هویت hash، GC bits، و **وضعیت قفل**. JVM سعی می‌کند قفل را بدون ساختار جدا روی همان Word نگه دارد.

Bytecode همچنان `monitorenter`/`monitorexit` است؛ مسیر بومی بسته به Contention عوض می‌شود.

## ۲. مسیرهای تاریخی (و وضعیت امروز)

HotSpot طی سال‌ها چند حالت داشته:

| ایده | معنی |
|------|------|
| Unlocked | قفلی در کار نیست |
| Thin / Lightweight | مالک در Mark Word با CAS؛ بدون ObjectMonitor |
| Inflated / Fat | `ObjectMonitor` جدا با صف Waiter و Entry List |
| Biased Locking | قفل به یک Thread «مایل» می‌شد تا CAS تکراری حذف شود |

**JEP 374** (JDK 15): Biased Locking پیش‌فرض خاموش و در مسیر حذف. در JDK 18+ عملاً رفته است. مستند قدیمی «biased خیلی سریع است» را روی ۲۱ تکرار نکنید.

Lock Elision / Coarsening توسط JIT وقتی Escape Analysis بگوید قفل به Thread دیگر نمی‌رسد — [java-internals — فصل ۱۸](../java-internals/18-hidden-optimizations-escape-analysis-intrinsics.md). در Debug یا با شیء منتشرشده انتظار Elision نداشته باشید.

## ۳. Inflation یعنی چه؟

وقتی Contention واقعی شود (Thread دوم در ورود شکست بخورد) یا `wait` لازم شود، قفل **Inflate** می‌شود به ObjectMonitor:

- صف ورود (Entry List / cxq بسته به نسخه)؛
- مجموعه Wait Set برای `wait`؛
- مالک و شمارندهٔ Recursion.

Thread منتظر ورود در Dump: `BLOCKED (on object monitor)` و `waiting to lock <0x...>`. مالک: `locked <0x...>`.

`wait` می‌رود به Wait Set: `WAITING (on object monitor)` و `in Object.wait()`.

## ۴. Spin سپس Block

در Contention کوتاه، JVM ممکن است کمی **Spin** کند (CPU بسوزاند) امید که مالک زود رها کند؛ بعد park. به همین دلیل قفل خیلی کوتاه گاهی از `ReentrantLock` هم بهتر است — اندازه‌گیری کنید، حدس نزنید.

قفل بلند + Spin = هدر CPU. Critical Section را کوتاه نگه دارید.

## ۵. هویت Monitor در Dump

آدرس `<0x...>` هویت Object قفل‌شده است نه «شماره قفل جهانی». دو Dump با GC ممکن است آدرس عوض شود. نام کلاس (`Account`) و Frame مهم‌تر از hex است.

اگر همه روی یک `Integer` یا `".intern()"` قفل شده‌اند، همان دام فصل ۶ است.

## ۶. synchronized در برابر ReentrantLock از دید Runtime

- synchronized: JVM intrinsify می‌کند؛ مسیر بدون Contention بسیار بهینه؛ Dump با `BLOCKED` خوانا؛ Deadlock Detector برای Monitor.
- ReentrantLock: Java کد + `park`؛ API غنی؛ Dump کمتر خودکار برای Deadlock؛ انعطاف Fairness/Condition.

هیچ‌کدام «همیشه سریع‌تر» نیستند. Contention و طول بخش مهم است.

## ۷. چند نکتهٔ نسخه

پرچم‌های `-XX:+UseBiasedLocking` را روی JDK 21 دنبال نکنید. برای دیدن inflations از JFR رویدادهای Java Monitor Wait/Enter استفاده کنید — [فصل ۲۷](27-diagnostics-thread-dump-jfr-hot-locks.md).

## ۸. جمع‌بندی

- بدون Contention، Monitor ارزان است؛ با Contention، صف OS-level گران.
- Inflation و `wait` را در Dump تشخیص دهید.
- بهینه‌سازی قفل را با کوتاه کردن بخش و کاهش اشتراک طراحی کنید، نه با پرچم جادویی.

---

**قبلی:** [۲۰. CompletableFuture](20-completablefuture-for-coordination.md) · **بعدی:** [۲۲. AQS](22-aqs-state-queue-park-unpark.md)
