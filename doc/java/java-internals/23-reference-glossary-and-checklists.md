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

# ۲۳. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرور سریع مفاهیم و فرمان‌ها هنگام کار روزمره یا Incident.

**پیش‌نیاز:** هیچ — به‌عنوان برگهٔ مرجع؛ برای یادگیری عمیق به فصل‌های مرتبط برگردید.

**خروجی پایان فصل:** بتوانید با این صفحه یک Incident را ساخت‌یافته شروع کنید.

---

## ۲۳.۱ نقشهٔ یک‌نگاهه لایه‌ها

| لایه | سؤال | فصل |
|------|------|-----|
| OS / Container | Limit، RSS، OOM Killer | [۱](01-prerequisites-process-thread-and-virtual-memory.md)، [۲۱](21-production-ops-containers-cds-aot-native-image.md) |
| اجرای Bytecode / JIT | کندی بعد از استارت، Deopt | [۳](03-from-source-to-execution-javac-classfile-interpreter.md)، [۱۷](17-jit-tiered-compilation-inlining-deopt.md) |
| حافظهٔ مدیریت‌شده | Heap، نشت | [۴](04-runtime-data-areas-heap-stack-metaspace.md)، [۱۳](13-memory-leaks-heap-dumps-and-common-patterns.md) |
| GC | Pause، Throughput | [۹](09-gc-for-practitioners-generations-pauses-metrics.md)، [۱۴](14-gc-algorithms-serial-to-g1-zgc-shenandoah.md) |
| کلاس‌ها | ClassNotFound، JPMS | [۷](07-finding-classes-classpath-modules-and-load-errors.md)، [۱۲](12-classloaders-deep-dive-and-jpms.md) |
| همزمانی | Race، Deadlock | [۱۵](15-java-memory-model-and-happens-before.md)، [۱۶](16-locks-internals-monitors-synchronized-aqs.md) |
| Native | RSS بالا، Crash | [۱۹](19-native-boundary-jni-ffm-and-direct-memory.md) |
| پروفایل | CPU داغ | [۲۰](20-observability-jfr-async-profiler-safepoints.md) |

## ۲۳.۲ واژه‌نامهٔ فشرده

| اصطلاح | معنی کوتاه |
|--------|------------|
| JVM | ماشین مجازی اجرای Bytecode |
| HotSpot | پیاده‌سازی غالب OpenJDK |
| Bytecode | دستورات میانی داخل Class File |
| JIT | کامپایل Bytecode داغ به Native |
| Heap | محل Objectهای مدیریت‌شده |
| Metaspace | Metadata کلاس‌ها |
| TLAB | بافر تخصیص محلی Thread |
| GC Root | مبدأ رسیدن به Objectهای زنده |
| STW | توقف همهٔ Threadهای اپ |
| Safepoint | نقطهٔ امن همگام‌سازی با VM |
| Happens-Before | قرارداد ترتیب و دیده‌شدن حافظه در JMM |
| Monitor | قفل intrinsic مربوط به Object |
| AQS | اسکلت صف و State برای قفل‌های j.u.c |
| CDS | اشتراک/آرشیو دادهٔ کلاس برای استارت سریع‌تر |
| JFR | ضبط رویدادهای کم‌سربار Runtime |
| FFM | API توابع و حافظهٔ خارجی (Panama) |
| OOM | OutOfMemory — جاوا یا Killer سیستم |

## ۲۳.۳ برگهٔ فرمان

```bash
java -version
jps -lvm
jcmd <pid> help
jcmd <pid> Thread.print
jcmd <pid> GC.heap_info
jcmd <pid> GC.class_histogram
jcmd <pid> GC.heap_dump /tmp/heap.hprof
jcmd <pid> VM.flags
jcmd <pid> VM.native_memory summary
jstat -gc <pid> 1000
javap -c -p -v com.example.Main
```

لاگ GC:

```bash
-Xlog:gc*:file=gc.log:time,uptime,level,tags
```

OOM Dump:

```bash
-XX:+HeapDumpOnOutOfMemoryError
-XX:HeapDumpPath=/var/log/app
```

## ۲۳.۴ چک‌لیست Incident پانزده‌دقیقه‌ای

1. آیا فرایند زنده است؟ CPU چند درصد است؟
2. Thread Dump × ۲ با فاصله — Deadlock یا Wait مشترک؟
3. `GC.heap_info` / لاگ GC — آیا در GC غرقیم؟
4. اگر Heap پر و بعد از GC برنمی‌گردد → مسیر نشت / Dump
5. اگر Heap خلوت و RSS بالا → Native / Direct / Metaspace
6. نسخه و فلگ‌ها را ثبت کن؛ تغییر کور فلگ روی Production نکن مگر Rollback دارید

## ۲۳.۵ چک‌لیست طراحی/کد با آگاهی Runtime

- [ ] Cache سقف دارد
- [ ] ThreadLocal در Pool پاک می‌شود
- [ ] قفل‌ها ترتیب ثابت و Critical Section کوتاه دارند
- [ ] Exception برای کنترل جریان عادی نیست
- [ ] `-Xmx` با Limit Container هم‌خوان است
- [ ] وابستگی‌ها یک نسخهٔ مشخص دارند (جلوگیری از `NoSuchMethodError`)

## ۲۳.۶ چه چیزی را عمداً عمیق‌تر نکردیم؟

- نوشتن GC از صفر یا پچ کردن HotSpot
- اسمبلی تولیدشدهٔ C2 خط‌به‌خط
- امنیت کامل Sandbox / Agent بدخواه
- Framework-specific tuning (فقط Hibernate/Spring)

مسیر ادامه: سورس OpenJDK، کتاب‌های Performance عمیق، و تمرین روی سرویس واقعی با JFR.

## ۲۳.۷ بازگشت به فهرست

برای مسیر کامل یادگیری: [00-README.md](00-README.md)

---

**قبلی:** [۲۲. آزمایشگاه عملی](22-hands-on-labs-and-expert-projects.md)  
**بعدی:** — پایان مجموعه
