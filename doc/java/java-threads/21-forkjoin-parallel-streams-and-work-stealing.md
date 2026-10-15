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

# ۲۱. ForkJoin، Parallel Stream و Work-Stealing

**هدف یادگیری:** بفهمید ForkJoinPool برای کار CPU تجزیهپذیر ساخته شده، Parallel Stream از کدام Pool می‌خورد، و چرا Blocking داخل آن کل سرور را کند می‌کند.

**پیش‌نیاز:** [فصل ۱۲](12-executors-thread-pools-and-rejection-policies.md) و [فصل ۱۸](18-completablefuture-everyday-async.md)

**خروجی پایان فصل:** یک `RecursiveTask` کوچک می‌نویسید؛ Parallel Stream را فقط برای CPU-bound روی دادهٔ محلی توجیه می‌کنید؛ و `commonPool` را در Production برای I/O ممنوع می‌کنید.

---

## ۲۱.۱ ایدهٔ Work-Stealing

کار به تکه‌های کوچک (Task) شکسته می‌شود. هر Worker یک Deque دارد: کار جدید را Fork می‌کند؛ اگر بیکار شد از **دیگران می‌دزدد**. هدف: همهٔ Coreها پر بمانند بدون صف مرکزی داغ.

مناسب: الگوریتم Divide-and-Conquer، مرتب‌سازی، کاهش روی آرایه/درخت، محاسبهٔ خالص.

نامناسب: هر Task که Thread را park کند (قفل، DB، HTTP) — Worker دزدیده نمی‌شود در حالی که «مشغول انتظار» است؛ موازی‌سازی خفه می‌شود.

## ۲۱.۲ `RecursiveTask` / `RecursiveAction`

```java
public final class SumTask extends RecursiveTask<Long> {
    private static final int THRESHOLD = 10_000;
    private final int[] arr;
    private final int lo, hi;

    public SumTask(int[] arr, int lo, int hi) {
        this.arr = arr;
        this.lo = lo;
        this.hi = hi;
    }

    @Override
    protected Long compute() {
        if (hi - lo <= THRESHOLD) {
            long s = 0;
            for (int i = lo; i < hi; i++) s += arr[i];
            return s;
        }
        int mid = (lo + hi) >>> 1;
        SumTask left = new SumTask(arr, lo, mid);
        SumTask right = new SumTask(arr, mid, hi);
        left.fork();                 // ناهمگام
        long r = right.compute();    // جاری همین را انجام می‌دهد
        long l = left.join();
        return l + r;
    }
}

long sum = new ForkJoinPool().invoke(new SumTask(arr, 0, arr.length));
```

الگوی `fork` چپ + `compute` راست از اشباع صف با Forkهای بی‌مصرف می‌کاهد. آستانه خیلی کوچک = Overhead غالب؛ خیلی بزرگ = Core بیکار.

`RecursiveAction` برای وقتی مقدار برنمی‌گردانید.

## ۲۱.۳ `ForkJoinPool.commonPool()`

Pool پیش‌فرض مشترک JVM. اندازه تقریباً `Runtime.availableProcessors() - 1` (جزئیات نسخه فرق دارد).

مصرف‌کنندگان:

- `CompletableFuture.supplyAsync` بدون Executor؛
- `Arrays.parallelSort` و Parallel Stream؛
- بعضی کتابخانه‌ها.

اگر در یک Request وب، Parallel Stream روی commonPool بزنید و جای دیگر CF بدون Executor با I/O، همه سر یک میز کوچک دعوا می‌کنند.

`ForkJoinPool.commonPool().getParallelism()` را بشناسید. در Container، تعداد Processor دیده‌شده ممکن است غلط باشد مگر JVM پرچم Container aware (فصل‌های java-internals عملیات).

## ۲۱.۴ Parallel Stream

```java
list.parallelStream().map(this::cpuHeavy).toList();
```

این فقط یک `stream()` با Flag موازی است؛ ForkJoin زیر آن است. شرایط استفادهٔ معقول:

- داده در حافظه، عملیات CPU-bound، بدون ترتیب اجباری گران؛
- هزینهٔ هر عنصر از Overhead تقسیم بیشتر؛
- هیچ حالت مشترک mutable بدون ساختار Concurrent؛
- داخل سرور: ترجیحاً روی **Pool اختصاصی** نه commonPool.

ساخت Pool اختصاصی:

```java
ForkJoinPool custom = new ForkJoinPool(4);
List<R> out = custom.submit(() -> data.parallelStream().map(...).toList()).join();
```

(رفتار «parallelStream از کدام Pool» به Thread جاری ForkJoin بستگی دارد؛ این الگو رایج است. آن را تست کنید و در نسخهٔ JDK خودتان تأیید کنید.)

ترتیب `forEach` روی parallel نامشخص است؛ `forEachOrdered` گران است. `findFirst` با parallel ممکن است بیشتر کار کند.

## ۲۱.۵ `ManagedBlocker`

اگر مجبورید داخل FJP مسدود شوید، `ForkJoinPool.managedBlock` می‌تواند Worker جبرانی بسازد تا Parallelism حفظ شود — پیچیده و برای I/O انبوه مسیر غلط. مسیر درست: I/O روی Executor/VT جدا.

## ۲۱.۶ دام‌ها

- Parallel Stream روی لیست ۱۰ عنصری: کندتر از Sequential.
- Lambda با `ArrayList.add` مشترک: فساد.
- `parallel()` وسط Pipeline که از DB می‌خواند: N اتصال غافلگیرکننده.
- قفل گرفتن در Task FJP + Task دیگر همان قفل: Deadlock با Work-Stealing سخت‌تر Debug می‌شود.

## ۲۱.۷ جمع‌بندی

ForkJoin برای CPU تجزیهپذیر است نه برای Servlet. Parallel Stream جادوی سرعت نیست؛ همان Pool و همان Race. commonPool را با Blocking شریک نشوید. آستانه و اختصاص Pool را اندازه بگیرید.

---

**قبلی:** [۲۰. Dump](20-deadlock-livelock-starvation-and-dumps.md) · **بعدی:** [۲۲. ThreadLocal و MDC](22-threadlocal-mdc-and-context-leaks.md)
