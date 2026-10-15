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

# ۱۳. `Callable`، `Future`، Timeout و Cancellation

**هدف یادگیری:** نتیجه و خطای Task را از طریق Future بگیرید، Timeout را اجباری کنید، و Cancel را تا Interrupt Worker دنبال کنید.

**پیش‌نیاز:** [فصل ۱۲](12-executors-thread-pools-and-rejection-policies.md) و Interrupt در [فصل ۶](06-sleep-join-interrupt-and-yield.md)

**خروجی پایان فصل:** `invokeAll` با Deadline می‌نویسید؛ `get(timeout)` را درست Handle می‌کنید؛ و می‌دانید `cancel(true)` چه زمانی واقعاً کار را متوقف می‌کند.

---

## ۱۳.۱ `Runnable` در برابر `Callable`

```java
public interface Callable<V> {
    V call() throws Exception; // نتیجه + Checked مجاز
}
```

`ExecutorService.submit(Callable)` یک `Future<V>` می‌دهد. `submit(Runnable)` هم Future می‌دهد با `get()` → `null` مگر `submit(runnable, result)`.

خطای داخل `call` در لحظه پرتاب در Caller دیده نمی‌شود؛ داخل Future ذخیره می‌شود.

## ۱۳.۲ `Future.get` و Exceptionها

```java
Future<Integer> f = pool.submit(() -> parse(input));
try {
    Integer n = f.get(2, TimeUnit.SECONDS);
} catch (TimeoutException e) {
    f.cancel(true);
    throw e;
} catch (InterruptedException e) {
    Thread.currentThread().interrupt();
    f.cancel(true);
    throw new IllegalStateException("interrupted", e);
} catch (ExecutionException e) {
    Throwable cause = e.getCause(); // خطای واقعی Task
    throw new IllegalStateException(cause);
}
```

| Exception | معنی |
|-----------|------|
| `ExecutionException` | Task با Throwable تمام شده؛ `getCause()` |
| `TimeoutException` | مهلت `get`؛ Task ممکن است هنوز در حال اجرا باشد |
| `CancellationException` | Cancel شده |
| `InterruptedException` | Threadی که `get` کرده Interrupt شده |

بدون Timeout، `get()` می‌تواند برای همیشه بلوکه شود — در Request Thread یعنی Thread Pool وب می‌میرد.

## ۱۳.۳ Cancel

`cancel(false)`: اگر هنوز اجرا نشده از صف بردار؛ اگر در حال اجرا است، فقط Future را cancelled علامت بزن (Task ممکن است ادامه دهد).

`cancel(true)`: علاوه بر آن، `interrupt` به Thread اجراکننده.

موفقیت Cancel تضمین نیست:

- Task شروع نشده → معمولاً موفق؛
- Task در حلقه بدون چک Interrupt → ادامه می‌دهد؛
- Task در I/O غیر Interruptپذیر → باید منبع را ببندید.

بعد از Timeout همیشه `cancel(true)` را در نظر بگیرید وگرنه کار یتیم CPU/اتصال می‌خورد.

## ۱۳.۴ `invokeAll`، `invokeAny`

```java
List<Callable<Result>> tasks = ids.stream()
        .map(id -> (Callable<Result>) () -> fetch(id))
        .toList();

List<Future<Result>> futures = pool.invokeAll(tasks, 3, TimeUnit.SECONDS);
for (Future<Result> f : futures) {
    if (f.isCancelled()) { /* timeout سراسری */ }
    else { results.add(f.get()); } // اینجا دیگر نباید طول بکشد
}
```

`invokeAny`: اول کسی که موفق شود؛ بقیه Cancel. مناسب Race چند Replica، نه Aggregating همهٔ نتایج.

## ۱۳.۵ `Future` در برابر تکمیل واکنشی

`Future` مدل Pull است: کسی باید `get` کند. برای زنجیرهٔ «وقتی A تمام شد B را بفرست» بدون بلوکه کردن Worker، `CompletableFuture` (فصل ۱۸) مناسب‌تر است.

`FutureTask` را می‌توانید خودتان `run` کنید؛ Executor همین را داخلی استفاده می‌کند.

## ۱۳.۶ دام: `get` داخل Task دیگر روی همان Pool کوچک

Worker-1 منتظر `f.get()` روی Taskای که فقط Worker-1 می‌تواند اجرا کند (Pool تک‌نخی یا همه مشغول و صف پر). Deadlock سطح Pool. درمان: Pool جدا، یا Async بدون بلوکه، یا `Semaphore`/اندازهٔ درست، یا Virtual Thread.

## ۱۳.۷ `ScheduledFuture`

`scheduleAtFixedRate` اگر اجرای قبلی طول بکشد، ممکن است پشت‌سرهم فشرده شود (بسته به نوع). `scheduleWithFixedDelay` فاصله را بعد از پایان می‌گذارد. Exception در periodic معمولاً **زمان‌بندی بعدی را لغو می‌کند** — لاگ و Supervisor لازم است.

## ۱۳.۸ آزمایش عملی

Task با `Thread.sleep(5000)` به Pool بدهید؛ `get(200, MILLISECONDS)` بگیرید؛ `cancel(true)`؛ در Task بعد از sleep پرچم Interrupt را چاپ کنید. اگر sleep با InterruptedException تمام شد، مسیر درست است.

## ۱۳.۹ جمع‌بندی

نتیجه و خطا در Future زندگی می‌کنند تا `get`. همیشه Deadline داشته باشید. Cancel یعنی Interrupt تعاونی. `get` روی همان Pool که باید کار را اجرا کند، تلهٔ Deadlock است.

---

**قبلی:** [۱۲. Executor](12-executors-thread-pools-and-rejection-policies.md) · **بعدی:** [۱۴. قفل صریح](14-explicit-locks-reentrantlock-rwlock-condition.md)
