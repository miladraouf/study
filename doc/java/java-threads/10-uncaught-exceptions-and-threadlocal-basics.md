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

# ۱۰. Uncaught Exception و ThreadLocal پایه

**هدف یادگیری:** خطای Worker را گم نکنید، Handler سراسری بگذارید، و ThreadLocal را به‌عنوان حافظهٔ محدود به Thread بفهمید — با هشدار نشت که در فصل ۲۲ کامل می‌شود.

**پیش‌نیاز:** [فصل ۴](04-lifecycle-states-daemon-priority-naming.md) و [فصل ۶](06-sleep-join-interrupt-and-yield.md)؛ خواندن Trace: [exceptions](../exceptions/00-README.md)

**خروجی پایان فصل:** برای یک Pool می‌گویید Exception کجا می‌رود؛ یک `UncaughtExceptionHandler` می‌نویسید؛ و یک `ThreadLocal` ساده با `remove` در `finally` استفاده می‌کنید.

---

## ۱۰.۱ Exception گرفته‌نشده Thread را می‌کشد، فرایند را نه

اگر `run` با RuntimeException بدون catch تمام شود:

- آن Thread `TERMINATED` است؛
- پیش‌فرض: چاپ Stack Trace روی stderr؛
- Threadهای دیگر ادامه می‌دهند؛
- در Executor، Worker ممکن است جایگزین شود اما **نتیجهٔ Task گم می‌شود** مگر `Future` را چک کنید (فصل ۱۳).

`main` اگر Uncaught بخورد، معمولاً فرایند با کد غیرصفر تمام می‌شود چون آخرین User Thread مرده. در سرور با Threadهای زنده، باگ Worker فقط یک خط stderr است — اگر لاگ Redirect نشده باشد، هیچ.

## ۱۰.۲ `UncaughtExceptionHandler`

```java
Thread.setDefaultUncaughtExceptionHandler((t, e) ->
        log.error("uncaught in {}", t.getName(), e));

worker.setUncaughtExceptionHandler((t, e) ->
        metrics.increment("worker.crash"));
```

ترتیب: Handler همان Thread، وگرنه Handler گروه (میراث)، وگرنه Default.

این **جایگزین** `Future.get()` نیست. برای Taskهای Executor، Exception داخل Future ذخیره می‌شود و Handler لزوماً صدا زده نمی‌شود (بسته به `afterExecute`). هر دو لایه را بشناسید.

`Runnable` نمی‌تواند Checked پرتاب کند؛ Wrap کنید. جزئیات Async: [exceptions — فصل ۱۵](../exceptions/15-exceptions-in-threads-async-completablefuture.md).

## ۱۰.۳ چرا `try/catch` داخل `run` اغلب لازم است؟

Handler برای «فاجعهٔ گرفته‌نشده» است. برای خطای قابل‌انتظار (یک آیتم خراب در Batch):

```java
public void run() {
    while (!Thread.currentThread().isInterrupted()) {
        Item item = queue.take();
        try {
            process(item);
        } catch (RuntimeException ex) {
            log.warn("item {} failed", item.id(), ex);
            // حلقه ادامه؛ Worker زنده می‌ماند
        }
    }
}
```

بدون این، یک آیتم بد کل Worker را می‌کشد.

## ۱۰.۴ ThreadLocal چیست؟

`ThreadLocal<T>` جعبه‌ای است که هر Thread مقدار **جدا** می‌بیند. مناسب Context: کاربر فعلی، Locale، Connection آگاهانه (با احتیاط)، Correlation Id.

```java
private static final ThreadLocal<String> USER = new ThreadLocal<>();

public void handle(Request req) {
    USER.set(req.userId());
    try {
        service.work(); // لایه‌های پایین USER.get()
    } finally {
        USER.remove(); // حیاتی در Thread Pool
    }
}
```

`initialValue()` / `ThreadLocal.withInitial(...)` برای مقدار پیش‌فرض.

این Synchronization نیست. اگر مقدار را در Heap مشترک بگذارید و چند Thread همان Object را mutate کنند، Race سر جایش است. ThreadLocal فقط **نقشهٔ Thread → مقدار** است.

## ۱۰.۵ نشت در Pool (پیش‌نمایش)

Platform Thread در Executor **بازاستفاده** می‌شود. اگر `remove` نکنید، Request بعدی همان Thread مقدار کاربر قبلی را می‌بیند — Bug امنیتی و منطقی.

در Virtual Thread که معمولاً per-task هستند، نشت بین Request کمتر است؛ نشت حافظه اگر ThreadLocal به منبع سنگین اشاره کند هنوز مطرح است. فصل ۲۲: InheritableThreadLocal، MDC، و الگوی اشتباه.

## ۱۰.۶ `InheritableThreadLocal` (فقط نام)

مقدار هنگام `new Thread` از والد کپی می‌شود — نه به‌صورت جادویی برای Virtual Thread و Executorهای مدرن. برای Context عبور به فرزند خام گاهی به کار می‌رود؛ در Pool غافلگیرکننده است. پیش‌فرض: استفاده نکنید مگر دلیل روشن.

## ۱۰.۷ آزمایش فکری

Spring MVC یک Thread از Tomcat Pool برای Request می‌گیرد. Filter، `USER.set` می‌کند و `remove` را فراموش می‌کند. چه می‌شود؟ Request بعدی همان Worker ممکن است Authorization غلط ببیند. دامنهٔ ThreadLocal باید دقیقاً طول Request باشد، مثل یک Stack.

## ۱۰.۸ جمع‌بندی

Exception در Worker پیش‌فرض «مرگ خاموش Thread + stderr» است. Handler و catch داخل حلقه و Future سه لایهٔ متفاوت‌اند. ThreadLocal حافظهٔ per-thread است؛ بدون `remove` در Pool سم است.

---

**قبلی:** [۹. volatile و Publication](09-volatile-publication-and-immutability.md) · **بعدی:** [۱۱. دام‌های روزمره و Deadlock](11-everyday-pitfalls-and-first-deadlocks.md)
