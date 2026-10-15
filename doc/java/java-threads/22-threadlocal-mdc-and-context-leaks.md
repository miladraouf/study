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

# ۲۲. ThreadLocal، MDC و نشت Context

**هدف یادگیری:** Context per-thread را بدون نشت بین Requestها و بدون دروغ در Thread Pool / Virtual Thread / `@Async` مدیریت کنید.

**پیش‌نیاز:** [فصل ۱۰](10-uncaught-exceptions-and-threadlocal-basics.md) و [فصل ۱۲](12-executors-thread-pools-and-rejection-policies.md)

**خروجی پایان فصل:** الگوی `set`/`remove` در مرز Request می‌نویسید؛ می‌گویید چرا MDC در `CompletableFuture` گم می‌شود؛ و InheritableThreadLocal را تقریباً رد می‌کنید.

---

## ۲۲.۱ کاربرد درست

مقادیری که «در این اجرای جاری معنا دارند» و نمی‌خواهید به همهٔ متدها پاس دهید:

- Correlation / Trace Id
- کاربر احرازشده (با آگاهی امنیتی)
- Locale، Tenant
- اتصال به منبع **فقط اگر** مالکیت واضح و `remove`/close تضمین باشد

این جایگزین Dependency Injection برای سرویس‌ها نیست. پنهان کردن وابستگی زیاد، تست را سخت می‌کند. برای Trace Id در لاگ، عرف صنعت است (MDC).

## ۲۲.۲ نشت در Thread Pool — مکانیزم

```text
Request A روی worker-3 → USER.set("alice")
Request A تمام، بدون remove
Request B روی worker-3 → USER.get() == "alice"
```

نشانه‌ها: کاربر غلط در لاگ، Cache به‌نام نفر قبلی، مجوز بیش‌ازحد.

قانون: در مرز (Filter، Interceptor، Decorator Executor) همیشه:

```java
public void wrap(Runnable r) {
    return () -> {
        String prev = USER.get();
        USER.set(extract());
        try {
            r.run();
        } finally {
            if (prev == null) USER.remove();
            else USER.set(prev);
        }
    };
}
```

بازیابی `prev` مهم است اگر تودرتو باشد (مثلاً همان Thread کار داخلی بزند).

## ۲۲.۳ MDC (Mapped Diagnostic Context)

SLF4J/Logback: Map ThreadLocal برای کلیدهایی که در الگوی لاگ چاپ می‌شوند (`%X{traceId}`).

```java
MDC.put("traceId", id);
try {
    chain.doFilter(req, res);
} finally {
    MDC.clear(); // یا remove همان کلید
}
```

`MDC.clear()` در Pool حیاتی است. کتابخانه‌های Tracing (OpenTelemetry) معمولاً Context خودشان را دارند؛ دو سیستم را بدون پل دوبل نکنید.

## ۲۲.۴ عبور به Thread دیگر

ThreadLocal **خودش کپی نمی‌شود**. `new Thread(task)` مقدار را نمی‌برد مگر `InheritableThreadLocal`.

Executor و CF و `@Async` Thread جدید/دیگر می‌گیرند → MDC خالی.

درمان‌ها:

1. مقدار را به‌صورت آرگومان به Task بدهید (بهترین).
2. Decorator روی Executor: قبل از `run`، MDC را از Caller کپی، بعد clear.
3. کتابخانهٔ context-propagation (مثلاً در Micrometer/Reactor) — بفهمید چه می‌کند.

```java
Map<String, String> ctx = MDC.getCopyOfContextMap();
pool.execute(() -> {
    if (ctx != null) MDC.setContextMap(ctx);
    try {
        job.run();
    } finally {
        MDC.clear();
    }
});
```

## ۲۲.۵ `InheritableThreadLocal` چرا معمولاً بد است؟

موقع ساخت Thread از والد کپی می‌شود. در Pool، Worker یک‌بار ساخته می‌شود — کپی از Thread سازندهٔ Pool، نه از Request جاری. پس مشکل MDC را حل نمی‌کند و مقدار کهنهٔ زمان Start Pool را نگه می‌دارد.

برای Virtual Thread per task گاهی وسوسه‌انگیز است؛ باز هم Decorator صریح خواناتر و قابل‌تست‌تر است. Java 21+ به سمت **ScopedValue** (فصل ۲۳) می‌رود: تغییرناپذیر، محدود به Scope، مناسب VT.

## ۲۲.۶ نشت حافظه

`ThreadLocal` مقدار را به Thread می‌چسباند. اگر مقدار یک Classloader وب‌اپ یا بافر بزرگ باشد و Thread (Worker Tomcat) زنده بماند، Redeploy → نشت Perm/Metaspace/Heap.

`remove` در finally هم برای حافظه هم برای صحت.

`FastThreadLocal` نتتی و مشابه در فریم‌ورک‌ها همان ایده با بهینه‌سازی؛ قوانین نشت یکی است.

## ۲۲.۷ امنیت

ThreadLocal برای Auth اگر یک Filter `remove` را در مسیر Exception جا بگذارد، Request بعدی ممکن است Authenticated دیده شود. تست کنید: Exception عمدی در Controller، Request بعدی بدون Cookie.

هرگز راز (پسورد خام) را در ThreadLocal نگذارید اگر لاگ تصادفی `toString` می‌کند.

## ۲۲.۸ جمع‌بندی

ThreadLocal جعبهٔ Request است نه دیتابیس. در Pool بدون `remove`، Bug امنیتی است. به Async که می‌روید Context را صریح propagate کنید. Inheritable در Pool دروغ می‌گوید. آینده: ScopedValue + VT.

---

**قبلی:** [۲۱. ForkJoin](21-forkjoin-parallel-streams-and-work-stealing.md) · **بعدی:** [۲۳. Virtual Thread](23-virtual-threads-and-structured-concurrency.md)
