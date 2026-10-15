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

# ۴. نواحی حافظهٔ Runtime: Heap، Stack، Metaspace و Code Cache

**هدف یادگیری:** نقشهٔ حافظهٔ یک فرایند JVM را بکشید و بدانید هر نوع داده کجا زندگی می‌کند.

**پیش‌نیاز:** [فصل ۳](03-from-source-to-execution-javac-classfile-interpreter.md)

**خروجی پایان فصل:** برای Object، متغیر محلی، Metadata کلاس، کد JIT و ByteBuffer مستقیم بگویید کدام ناحیه درگیر است و کدام پرچم تقریبی کنترلش می‌کند.

---

## ۴.۱ تصویر کلی

```text
┌─────────────────────────────────────────────┐
│                 JVM Process                 │
│  ┌──────────────┐  ┌─────────────────────┐  │
│  │ Thread Stack │  │        Heap         │  │
│  │ (per thread) │  │  Eden / Survivor /  │  │
│  │ frames,      │  │  Old (بسته به GC)   │  │
│  │ locals       │  └─────────────────────┘  │
│  └──────────────┘                           │
│  ┌──────────────┐  ┌─────────────────────┐  │
│  │  Metaspace   │  │     Code Cache      │  │
│  │ class meta   │  │   JIT native code   │  │
│  └──────────────┘  └─────────────────────┘  │
│  ┌──────────────────────────────────────┐   │
│  │ Native: Direct buffers, JNI, …       │   │
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

این تفکیک مفهومی است؛ Allocatorهای واقعی و نام نسل‌ها به Collector بستگی دارد ([فصل ۹](09-gc-for-practitioners-generations-pauses-metrics.md) و [۱۴](14-gc-algorithms-serial-to-g1-zgc-shenandoah.md)).

## ۴.۲ Heap

محل زندگی Instanceهای Object و Arrayها (از دید برنامه‌نویس جاوا).

- **`-Xms` / `-Xmx`:** اندازهٔ اولیه و سقف Heap
- پر شدن Heap با Objectهای زنده → فشار GC؛ اگر قابل جمع نباشد → `OutOfMemoryError: Java heap space`

چیزهایی که روی Heap نیستند (یا نه فقط روی Heap):

- متغیرهای محلی Primitive روی Stack Frame
- Metadata کلاس (از جاوا ۸ به بعد) در Metaspace
- محتوای برخی Direct `ByteBuffer`ها در Native

## ۴.۳ Stack (Java Stack / Frame)

هر Thread یک Stack دارد. هر فراخوانی متد یک **Frame** می‌سازد شامل:

- Local Variables
- Operand Stack برای Bytecode
- ارجاع به Constant Pool کلاس جاری

ویژگی‌ها:

- تخصیص/آزادسازی LIFO — سریع و بدون GC
- اندازه محدود → `StackOverflowError`
- `-Xss` اندازهٔ Stack هر Thread

Objectهای ساخته‌شده داخل متد روی Heap می‌روند (مگر Escape Analysis تصمیم دیگری بگیرد — [فصل ۱۸](18-hidden-optimizations-escape-analysis-intrinsics.md))؛ روی Stack معمولاً **Reference** نگه داشته می‌شود نه خود Object.

## ۴.۴ Metaspace

جایگزین PermGen (قبل از جاوا ۸). نگهداری:

- Metadata کلاس‌ها (نه خود Bytecode به‌عنوان «برنامه»، بلکه ساختارهای VM برای کلاس)
- مرتبط با ClassLoader: اگر Loader زنده بماند و کلاس‌های زیاد Load کند، Metaspace رشد می‌کند

پرچم‌های مهم:

- `-XX:MetaspaceSize` / `-XX:MaxMetaspaceSize`
- OOM مربوط: `OutOfMemoryError: Metaspace`

نشت ClassLoader در Application Server / Hot Reload یک الگوی کلاسیک است ([فصل ۱۳](13-memory-leaks-heap-dumps-and-common-patterns.md)).

## ۴.۵ Code Cache

محل ذخیرهٔ کد Native تولیدشده توسط JIT.

- پر شدن Code Cache می‌تواند مانع Compile بیشتر شود و Performance را خراب کند.
- `-XX:ReservedCodeCacheSize` (و در نسخه‌های جدیدتر بخش‌بندی Tiered)

اگر سرویس بعد از Warm-up ناگهان کند می‌ماند، گاهی Code Cache یا Deoptimization مقصر است نه فقط GC.

## ۴.۶ Direct Memory و Native

- `ByteBuffer.allocateDirect` حافظه را خارج از Heap مدیریت‌شده می‌گیرد (سقف تقریباً با `-XX:MaxDirectMemorySize`).
- JNI و برخی Libraryهای فشرده‌سازی/شبکه Native Allocate می‌کنند.
- این بخش در `jmap` Heap دیده نمی‌شود؛ باید RSS و ابزار Native را ببینید.

## ۴.۷ جدول تصمیم سریع

| چه چیزی؟ | کجا؟ | خطای رایج |
|----------|------|-----------|
| `new User()` | Heap | Java heap space |
| `int x` محلی | Stack Frame | — |
| کلاس‌های Load‌شده بی‌حد | Metaspace | Metaspace |
| متد داغ کامپایل‌شده | Code Cache | افت perf / Compile disabled |
| Direct ByteBuffer | Native / Direct | Direct buffer memory |
| هزاران Thread | Stack × N + Native | OOM سیستم یا نمی‌توان Thread ساخت |

## ۴.۸ تمرین

یک برنامهٔ ساده بنویسید که حلقهٔ `new byte[1024*1024]` بسازد و با `-Xmx64m` اجرا کنید تا `OutOfMemoryError` ببینید. سپس همان را با Threadهای زیاد و `-Xss` بزرگ امتحان کنید و تفاوت علائم را حس کنید.

---

**قبلی:** [۳. از Source تا اجرا](03-from-source-to-execution-javac-classfile-interpreter.md)  
**بعدی:** [۵. چیدمان Object و Reference](05-object-layout-references-and-identity.md)
