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

# ۸. `volatile`: پرچم، انتشار و چیزهایی که اتمی نیستند

**هدف یادگیری:** `volatile` را دقیق به‌کار ببرید: Visibility و Ordering برای یک فیلد، بدون توهم اتمی بودن `++`.

**پیش‌نیاز:** [فصل ۵](05-atomicity-visibility-and-ordering.md) و [۶](06-synchronized-monitors-and-reentrancy.md)

**خروجی پایان فصل:** سه استفادهٔ درست `volatile` و دو استفادهٔ غلط را مثال می‌زنید؛ پیگ‌بک انتشار را شرح می‌دهید.

---

## ۱. `volatile` چه تضمینی می‌دهد؟

برای یک فیلد `volatile`:

- خواندن، آخرین نوشتن همان فیلد را (طبق JMM) می‌بیند؛ کامپایلر حق ندارد خواندن را در یک Register منجمد کند.
- نوشتن `volatile` با خواندن بعدی همان متغیر Happens-Before می‌سازد.
- Reorder اطراف آن محدود می‌شود (دژ حافظه).

تضمین **نمی‌کند**:

- `flags++` اتمی باشد؛
- دو فیلد وابسته با هم دیده شوند مگر با الگوی انتشار (یک درگاه volatile).

## ۲. استفادهٔ درست: پرچم توقف

```java
private volatile boolean running = true;

void stop() {
    running = false;
}

void loop() {
    while (running) {
        work();
    }
}
```

بدون `volatile`، JIT ممکن است `running` را یک‌بار بخواند و حلقه را ابدی کند. این جایگزین Interrupt کامل نیست ولی برای Shutdown ساده رایج است. لغو غنی‌تر: [فصل ۱۹](19-interruption-cancellation-and-timeouts.md).

## ۳. استفادهٔ درست: انتشار Reference پس از ساخت

```java
volatile Config ready; // ابتدا null

void publish(Config c) {
    // c را کامل بساز، بعد:
    ready = c;
}

void consume() {
    Config c = ready;
    if (c != null) {
        use(c); // فیلدهای نوشته‌شده قبل از ready= برای این خواندن دیده‌ می‌شوند
    }
}
```

نوشته‌های Thread ناشر **قبل از** `ready = c` برای Threadی که `c` را از `ready` خوانده قابل مشاهده‌اند. شرط: شیء بعد از انتشار از همان مسیر بدون قفل **جهش** نکند، یا جهش‌ها هم همگام باشند. الگوی کامل: [فصل ۱۵](15-safe-publication-immutability-and-dcl.md).

## ۴. استفادهٔ درست: `long` / `double` مشترک

خواندن/نوشتن `volatile long` اتمی و با Visibility است. برای شمارنده هنوز `++` اتمی نیست → `AtomicLong`.

## ۵. استفادهٔ غلط: شمارنده

```java
volatile int hits;

void hit() {
    hits++; // خواندن volatile + نوشتن volatile، اما وسطش Race
}
```

دو Thread می‌توانند همان مقدار را بخوانند. از `AtomicInteger` یا قفل استفاده کنید — [فصل ۱۲](12-atomic-classes-for-counters.md).

## ۶. استفادهٔ غلط: Invariant چند فیلدی

```java
volatile int x, y;

void set(int a, int b) {
    x = a;
    y = b;
}
```

خواننده ممکن است `x` جدید و `y` قدیم ببیند. راه‌ها: یک قفل، یا یک شیء Immutable `Point` که volatile منتشر شود.

## ۷. volatile در برابر synchronized

| | `volatile` | `synchronized` |
|--|------------|----------------|
| Mutual Exclusion | خیر | بله |
| Visibility یک فیلد | بله | بله (از مسیر قفل) |
| هزینهٔ معمول | کمتر از قفل در مسیر بدون Contention سنگین | ورود/خروج Monitor |
| مرکب | خیر | بله |

اگر فقط یک نویسنده و چند خواننده روی یک مقدار تکی دارید، `volatile` مناسب است. چند نویسندهٔ Read-Modify-Write خیر.

## ۸. `volatile` روی آرایه

`volatile T[] arr` فقط **Reference آرایه** را volatile می‌کند، نه خانه‌ها را. برای خانه‌ها: `AtomicIntegerArray` / `AtomicReferenceArray` یا قفل.

## ۹. آزمایش فکری

آیا این کافی است؟

```java
volatile boolean initialized;
Data data;

void init() {
    data = new Data();
    initialized = true;
}

void use() {
    if (initialized) {
        data.work();
    }
}
```

اگر `data` غیرvolatile باشد، پیگ‌بک از نوشتن `initialized` معمولاً نوشته‌های *قبل از آن نوشتن* را منتشر می‌کند — پس `data = new Data()` قبل از `initialized = true` برای خواننده‌ای که `initialized` را true دیده باید دیده شود. با این حال الگوی تمیزتر: خود `data` را `volatile` کنید یا Immutable+انتشار. Double-Checked Locking بدون volatile روی Reference خراب است — فصل ۱۵.

## ۱۰. جمع‌بندی

- `volatile` = مشاهده و ترتیب برای یک مکان حافظه، نه قفل مرکب.
- پرچم و درگاه انتشار: بله. شمارنده و دو فیلد وابسته: خیر.

---

**قبلی:** [۷. wait/notify](07-wait-notify-and-monitor-coordination.md) · **بعدی:** [۹. ReentrantLock](09-reentrantlock-trylock-interrupt-fairness.md)
