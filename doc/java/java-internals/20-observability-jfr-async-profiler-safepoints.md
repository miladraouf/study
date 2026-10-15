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

# ۲۰. Observability پیشرفته: JFR، async-profiler و Safepoint

**هدف یادگیری:** پروفایل و رویدادهای Runtime را بدون کور کردن سرویس بخوانید و Safepoint Bias را بشناسید.

**پیش‌نیاز:** [فصل ۱۹](19-native-boundary-jni-ffm-and-direct-memory.md) و ابزار روزمره در [فصل ۶](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md)

**خروجی پایان فصل:** یک Recording جفر کوتاه بگیرید، تفاوت Sampling با Instrumentation را بگویید، و اثر Safepoint روی اندازه‌گیری را توضیح دهید.

---

## ۲۰.۱ سه لایه مشاهده

1. **متریک:** Heap، GC Pause، CPU، Thread Count
2. **Dump لحظه‌ای:** Thread / Heap
3. **Profile زمانی:** کجا CPU می‌سوزد؟ کجا Allocation؟ کجا Lock؟

بدون لایهٔ ۳، بهینه‌سازی حدسی است.

## ۲۰.۲ Safepoint چیست؟

نقطه‌ای که VM می‌تواند Threadهای جاوا را به وضعیت امن برای عملیات Stop-The-World برساند (GC، Deopt، بعضی تشخیص‌ها).

اگر Thread دیر به Safepoint برسد (مثلاً حلقهٔ شمارنده بدون poll)، **Time-To-Safepoint** طولانی → Pauseهای عجیب.

پروفایلرهایی که فقط در Safepoint نمونه می‌گیرند ممکن است تصویر اریب بدهند (**Safepoint Bias**).

## ۲۰.۳ Java Flight Recorder (JFR)

داخل HotSpot؛ سربار پایین وقتی درست پیکربندی شود.

```bash
jcmd <pid> JFR.start name=demo settings=profile duration=60s filename=/tmp/demo.jfr
jcmd <pid> JFR.check
```

یا از استارت:

```bash
java -XX:StartFlightRecording=duration=120s,filename=app.jfr ...
```

تحلیل با **JDK Mission Control (JMC)**: رویدادهای GC، Allocation، Method Sample، Socket، File، Exception.

برای Production: تنظیمات `profile` در برابر `default` را بشناسید؛ مدت و حجم دیسک را محدود کنید؛ Recording می‌تواند دادهٔ حساس داشته باشد.

## ۲۰.۴ async-profiler

پروفایلر نمونه‌برداری مبتنی بر سیستم‌عامل / AsyncGetCallTrace و حالت‌های Allocation/Lock — معمولاً کمتر از Instrumentation سنگین دروغ می‌گوید.

خروجی Flame Graph برای CPU یا Allocation طلای تشخیص است: کدام متد در پشته پرتکرار است؟

توجه مجوز و توزیع باینری Native روی سرور.

## ۲۰.۵ Instrumentation در برابر Sampling

| روش | مزیت | ریسک |
|-----|------|------|
| Sampling | سربار کم | ممکن است متدهای خیلی کوتاه را از دست بدهد |
| Instrumentation | دقیق برای شمارش | سربار و تغییر Timing |

برای پیدا کردن «داغ‌ترین مسیر» معمولاً Sampling کافی و امن‌تر است.

## ۲۰.۶ اتصال علائم به لایه

| علامت | جهت بررسی |
|-------|-----------|
| CPU بالا، GC کم | منطق/JIT/قفل spin → Profiler CPU |
| CPU متوسط، Latency بد | Lock، I/O → Thread Dump + JFR Lock/Socket |
| CPU بالا در GC threads | Allocation یا Heap کوچک → GC log + Allocation profile |
| RSS بالا، Heap خلوت | Direct/Native → NMT |

## ۲۰.۷ تمرین

1. یک برنامهٔ عمداً کند (حلقه یا قفل) بنویسید.
2. ۶۰ ثانیه JFR بگیرید.
3. همان را با Flame Graph ببینید.
4. با Thread Dump مقایسه کنید.

---

**قبلی:** [۱۹. مرز Native](19-native-boundary-jni-ffm-and-direct-memory.md)  
**بعدی:** [۲۱. عملیات Production](21-production-ops-containers-cds-aot-native-image.md)
