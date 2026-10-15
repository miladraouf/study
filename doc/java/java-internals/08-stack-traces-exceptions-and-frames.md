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

# ۸. Stack Trace عمیق و Exception از دید Frame

**هدف یادگیری:** Stack Trace را به‌عنوان عکس فوری از Java Stack بخوانید، نه فقط «خطای لایهٔ بالا».

**پیش‌نیاز:** [فصل ۷](07-finding-classes-classpath-modules-and-load-errors.md)

**خروجی پایان فصل:** Cause Chain را دنبال کنید، Frameهای اپ/کتابخانه/JVM را جدا کنید، و هزینهٔ Exception را در مسیر داغ درک کنید.

---

## ۸.۱ Exception از دید Runtime

وقتی Exception پرتاب می‌شود، تقریباً:

1. یک Object Exception (روی Heap) ساخته می‌شود.
2. VM **Stack Trace** را از Frameهای Thread جاری پر می‌کند (هزینه‌دار).
3. Exception Table متدها برای پیدا کردن Handler (`catch` / `finally`) جستجو می‌شود.
4. اگر Handler نباشد، Frame باز می‌شود (Unwind) تا پیدا شود یا Thread بمیرد.

پس Exception هم «کنترل جریان» است هم «عکس فوری تشخیصی».

## ۸.۲ خواندن یک Trace نمونه

```text
java.lang.NullPointerException: Cannot invoke "User.getId()" because "user" is null
    at com.example.Service.pay(Service.java:42)
    at com.example.ApiHandler.handle(ApiHandler.java:18)
    at org.eclipse.jetty.server.Server.handle(...)
    ...
Caused by: ...
    ...
    Suppressed: ...
```

ترتیب: بالا = محل پرتاب (نزدیک‌ترین Frame). پایین‌تر = فراخوان‌های بیرونی تا `main` یا Thread Pool.

- **Caused by:** علت ریشه‌ای پیچیده‌شده با `initCause` / constructor
- **Suppressed:** مثلاً Exception ثانویه در `try-with-resources` هنگام Close

همیشه **عمیق‌ترین Cause** را اول بخوانید.

## ۸.۳ Frame و شماره خط

شماره خط از Attributeی به نام `LineNumberTable` می‌آید که `javac` معمولاً می‌گذارد. اگر با Obfuscation یا بدون Debug Info بیلد شود، خط‌ها گم یا گمراه‌کننده می‌شوند.

JIT و Inlining می‌توانند Trace را با یادداشت‌هایی مثل `Compiled Code` یا خطوط کمی عجیب نشان دهند؛ اصل مسیر هنوز معتبر است.

## ۸.۴ انواع Error در برابر Exception

- **Exception:** اغلب قابل بازیابی در منطق اپ
- **Error** (مثل `OutOfMemoryError`، `StackOverflowError`، `NoClassDefFoundError`): معمولاً نشانهٔ مشکل زیرساختی؛ catch کور خطرناک است

`catch (Throwable t)` همه‌چیز را می‌بلعد — برای Frameworkهای مرزی گاهی لازم است، برای منطق کسب‌وکار معمولاً نه.

## ۸.۵ هزینه در مسیر داغ

ساخت Stack Trace ارزان نیست. الگوهای بد:

- استفاده از Exception برای کنترل جریان عادی (مثلاً «پایان حلقه»)
- پرتاب مکرر در Parser پرحجم

الگوهای بهتر: مقدار برگشتی، `Optional`، یا Exception بدون پر کردن Stack فقط در موارد خاص (`WritableStackTrace`) — با احتیاط و مستندسازی.

## ۸.۶ StackOverflowError

معمولاً Recursion بی‌پایان یا عمق زیاد + `-Xss` کوچک. Trace ممکن است تکراری باشد؛ الگوریتم را درست کنید نه فقط `-Xss` را بزرگ کنید (مگر Stack فریم‌های مشروع خیلی عمیق دارید، مثل Parser بازگشتی).

## ۸.۷ اتصال به Thread Dump

Exception Trace = یک لحظه از **یک** پرتاب.  
Thread Dump = عکس همهٔ Threadها بدون لزوماً Exception.

برای هنگ کردن سیستم، Dump مهم‌تر از log یک NPE است ([فصل ۱۰](10-threads-from-jvm-view-states-dumps-deadlocks.md)).

---

**قبلی:** [۷. یافتن کلاس](07-finding-classes-classpath-modules-and-load-errors.md)  
**بعدی:** [۹. GC برای برنامه‌نویس روزمره](09-gc-for-practitioners-generations-pauses-metrics.md)
