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

# ۱۹. مرز Native: JNI، FFM/Panama و Direct Memory

**هدف یادگیری:** هزینه و ریسک عبور از مرز جاوا به کد/حافظهٔ Native را بشناسید و جایگزین مدرن JNI را در حد معماری بدانید.

**پیش‌نیاز:** [فصل ۱۸](18-hidden-optimizations-escape-analysis-intrinsics.md) و حافظه در [فصل ۴](04-runtime-data-areas-heap-stack-metaspace.md)

**خروجی پایان فصل:** بگویید چه چیزی روی Heap نیست، JNI چه هزینه‌هایی دارد، و FFM برای چه سناریویی آمده است.

---

## ۱۹.۱ چرا از مرز Native عبور می‌کنیم؟

- کتابخانهٔ C/C++ موجود (رمزنگاری، تصویر، فشرده‌سازی)
- دسترسی به syscall یا سخت‌افزار
- بافر صفر-کپی برای شبکه/فایل (Direct Buffer)
- عملکردی که با Intrinsic هم پوشش داده نشده

هر عبور مرز: هزینهٔ Marshalling، ریسک Crash فرایند کامل، و سختی Debug.

## ۱۹.۲ JNI (Java Native Interface)

مدل کلاسیک:

1. متد `native` در جاوا
2. Library با `System.loadLibrary`
3. تابع C با Naming مشخص و `JNIEnv*`

هزینه‌ها و دام‌ها:

- فراخوانی مکرر ریز از جاوا به Native در حلقهٔ داغ → کند
- فراموش کردن `Release*` / حذف GlobalRef → نشت Native
- Exception در Native بدون چک → رفتار نامشخص
- باگ حافظه در C → SIGSEGV کل JVM نه فقط یک Thread

برای بیشتر اپ‌های کسب‌وکاری: از Bindingهای بالغ استفاده کنید نه JNI دست‌نویس، مگر مجبورید.

## ۱۹.۳ Direct ByteBuffer

```java
ByteBuffer buf = ByteBuffer.allocateDirect(size);
```

حافظه خارج از Heap مدیریت‌شده؛ GC فشار کمتر روی کپی بزرگ، ولی:

- تخصیص/آزادسازی گران‌تر از Heap معمولی
- سقف تقریباً `-XX:MaxDirectMemorySize`
- OOM: `Direct buffer memory`
- نشت اگر Reference جاوا بماند و Cleaner دیر اجرا شود

Netty و بسیاری از Stackهای شبکه روی این مدل سوارند؛ متریک Direct را جدا پایش کنید.

## ۱۹.۴ Foreign Function & Memory API (Project Panama)

از جاوا ۲۲ به‌صورت نهایی‌تر در مسیر استاندارد (در ۱۷/۲۱ به‌صورت Preview/Incubator در نسخه‌هایی بوده — نسخهٔ خودتان را چک کنید):

- **MemorySegment / Arena:** مدل امن‌تر برای حافظهٔ خارج Heap با Lifetime مشخص
- **Linker / FunctionDescriptor:** فراخوانی توابع C بدون boilerplate سنگین JNI
- هدف: جایگزین مدرن و نگهداری‌پذیرتر برای بسیاری از موارد JNI

هنوز: اشتباه در Lifetime یا Alignment می‌تواند خطرناک باشد؛ فقط «API قشنگ‌تر» مساوی ایمنی مطلق نیست.

## ۱۹.۵ `sun.misc.Unsafe` و VarHandle

`Unsafe` تاریخی برای عملیات سطح پایین بود؛ مسیر رسمی‌تر:

- `VarHandle`
- `MethodHandles`
- FFM برای حافظه

کد جدید Production را به `Unsafe` قفل نکنید.

## ۱۹.۶ تشخیص مشکل Native

علائم:

- RSS بالا، Heap خلوت
- Crash با hs_err_pid log
- رشد بدون بازگشت Direct memory

ابزار: native memory tracking (`-XX:NativeMemoryTracking=summary` + `jcmd VM.native_memory`)، crash log، پروفایلر با قاب‌های Native.

## ۱۹.۷ قاعدهٔ سرانگشتی

اگر Library جاوا/Intrinsic کار را می‌کند → همان.  
اگر باید Native → Binding بالغ یا FFM با Arena مشخص.  
JNI خام → آخرین گزینه با تست و مالکیت واضح.

---

**قبلی:** [۱۸. بهینه‌سازی‌های پنهان](18-hidden-optimizations-escape-analysis-intrinsics.md)  
**بعدی:** [۲۰. Observability پیشرفته](20-observability-jfr-async-profiler-safepoints.md)
