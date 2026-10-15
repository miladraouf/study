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

# ۵. دادهٔ مشترک: Race و Visibility مقدماتی

**هدف یادگیری:** ببینید چرا دو Thread روی یک فیلد معمولی غلط می‌شوند — هم به‌خاطر Lost Update هم به‌خاطر ندیدن آخرین مقدار — و سه راه خروج اولیه را بشناسید.

**پیش‌نیاز:** [فصل ۴](04-lifecycle-states-daemon-priority-naming.md)

**خروجی پایان فصل:** Data Race را از Race Condition منطقی جدا می‌کنید، یک `++` ناامن را شرح می‌دهید، و می‌گویید Confinement / Immutability / Synchronization کدام‌اند.

---

## ۵.۱ اشتراک از کجا می‌آید؟

اشتراک یعنی دو Thread به **یک Location حافظه** دسترسی دارند (فیلد شیء، عنصر آرایه، محتوای یک List). متغیر محلی Primitive روی Stack مشترک نیست. Reference محلی اگر به شیء Heap مشترک اشاره کند، شیء مشترک است.

ساده‌ترین بمب:

```java
public class Counter {
    int value; // بدون هماهنگی

    void increment() {
        value++;
    }
}
```

ده Thread، هر کدام ۱۰۰۰ بار `increment`؛ انتظار `10000`. اغلب کمتر می‌گیرید. این تصادفی نیست.

## ۵.۲ Lost Update: `++` اتمی نیست

`value++` منطقاً:

1. خواندن `value`
2. افزودن ۱
3. نوشتن نتیجه

دو Thread می‌توانند هر دو `7` بخوانند و هر دو `8` بنویسند — یک افزایش گم می‌شود.

این **Race Condition** روی به‌روزرسانی است. حتی روی CPU تک‌هسته‌ای با Switch بین گام‌ها رخ می‌دهد.

## ۵.۳ Visibility: ممکن است اصلاً «آخرین» را نبینید

حتی بدون `++`، این کد ممکن است **هرگز** تمام نشود:

```java
boolean ready = false;

// Thread A
ready = true;

// Thread B
while (!ready) { /* spin */ }
```

کامپایلر یا CPU می‌تواند مقدار `ready` را در Register/Cache Thread B نگه دارد. بدون قرارداد حافظه، B موظف نیست نوشتهٔ A را ببیند.

به این می‌گویند مشکل **Visibility**. درمان‌های درست: `volatile`، قفل، یا اتمی‌ها — نه «یک `System.out` بگذار تا درست شود» (چاپ گاهی تصادفاً Barrier ایجاد می‌کند و Bug را پنهان می‌کند).

جزئیات قرارداد: [فصل ۱۹](19-java-memory-model-and-happens-before.md). اینجا فقط این را در استخوان بگذارید: **بدون Synchronization، هیچ تضمینی برای دیدن نوشتهٔ Thread دیگر نیست.**

## ۵.۴ Data Race در برابر Race Condition

| اصطلاح | معنی در این مجموعه |
|--------|---------------------|
| **Data Race** | دو Thread به یک مکان غیراتمی دسترسی، حداقل یکی Write، بدون Happens-Before |
| **Race Condition** | درستی به Timing بستگی دارد (حتی اگر Data Race نباشد؛ مثلاً check-then-act با قفل جدا) |

هر Data Race در جاوا یک Bug است (رفتار تعریف‌نشده از دید JMM). هر Race Condition لزوماً Data Race نیست.

مثال check-then-act بدون اتمی بودن کل عملیات:

```java
if (!map.containsKey(k)) {   // Thread دیگر همین حالا put می‌کند
    map.put(k, create());    // دو بار create
}
```

`ConcurrentHashMap.computeIfAbsent` همین الگو را درست می‌کند (فصل ۱۵).

## ۵.۵ پنج راه خروج (نقشهٔ بقیهٔ مجموعه)

1. **Thread Confinement:** داده فقط دست یک Thread باشد (مثلاً فقط روی Stack، یا محدود به یک Worker).
2. **Immutability:** بعد از انتشار، شیء تغییر نکند؛ اشتراک خواندنی امن‌تر می‌شود (با Publication درست، فصل ۹).
3. **Synchronization / Lock:** بخش بحرانی اتمی و قابل‌مشاهده (فصل ۷ و ۱۴).
4. **Atomic / Concurrent Structure:** عملیات آمادهٔ thread-safe (فصل ۱۵ و ۱۷).
5. **عدم اشتراک پیام:** کپی یا صف؛ Consumer مالک پیام می‌شود.

اگر می‌توانید (۱) یا (۲) را انتخاب کنید، قفل ننویسید.

## ۵.۶ Thread-safe یعنی چه؟

یک کلاس Thread-safe است اگر با استفادهٔ هم‌زمان طبق قراردادش، Invariantها حفظ شوند — بدون هماهنگی اضافه از طرف Caller.

`ArrayList` Thread-safe نیست. `String` هست (Immutable). `ConcurrentHashMap` برای عملیات تکی هست؛ **ترکیب دو عمل** روی آن (contains سپس put) خودش به قرارداد جدا نیاز دارد.

جملهٔ «این متد synchronized است پس کل سیستم امن است» معمولاً غلط است: باید بگویید **کدام داده** با **کدام قفل** محافظت می‌شود.

## ۵.۷ آزمایش عملی

`Counter` بالا را با `ExecutorService` و ۱۰ Task اجرا کنید؛ نتیجه را چاپ کنید. سپس همان را با `synchronized void increment()` یا `AtomicInteger` تکرار کنید. هدف دیدن عدد غلط است نه حفظ کردن API.

اگر روی ماشین شما همیشه درست آمد: تعداد تکرار را زیاد کنید یا با `-XX:+UseParallelGC` و Load دیگر دوباره بزنید. درست آمدن اتفاقی، اثبات ایمنی نیست.

## ۵.۸ جمع‌بندی

اشتراک Heap بدون قرارداد = Lost Update + Visibility خراب. `++` اتمی نیست. اولین درمان، نساختن اشتراک است؛ دومین درمان، Synchronization آگاهانه.

---

**قبلی:** [۴. چرخهٔ حیات](04-lifecycle-states-daemon-priority-naming.md) · **بعدی:** [۶. sleep، join، Interrupt](06-sleep-join-interrupt-and-yield.md)
