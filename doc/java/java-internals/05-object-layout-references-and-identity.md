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

# ۵. چیدمان Object، Reference و هویت شیء

**هدف یادگیری:** بفهمید یک Object در حافظه تقریباً چه شکلی دارد و `==`، `hashCode` و Reference چه معنایی در سطح VM دارند.

**پیش‌نیاز:** [فصل ۴](04-runtime-data-areas-heap-stack-metaspace.md)

**خروجی پایان فصل:** اجزای Object Header را نام ببرید، Compressed Oops را توضیح دهید، و تفاوت هویت شیء با برابری منطقی را به Heap وصل کنید.

---

## ۵.۱ Reference چیست؟

در کد جاوا، متغیر نوع Reference نگه می‌دارد — نه خود Object. آن Reference در پیاده‌سازی HotSpot معمولاً یک Handle فشرده یا اشاره‌گر به جایی در Heap است (با Compressed Oops اغلب ۳۲ بیت در Heapهای رایج).

پیامدها:

- انتساب `a = b` فقط Reference را کپی می‌کند.
- GC می‌تواند Object را جابه‌جا کند و Referenceها را به‌روز کند (بسته به Collector).
- `null` یعنی هیچ Objectای هدف نیست.

## ۵.۲ Object Header (سرآیند شیء)

هر Instance تقریباً این بخش‌ها را دارد (جزئیات Exact به نسخه و گزینه‌ها وابسته است):

1. **Mark Word:** اطلاعات Synchronization (Monitor)، GC bits، گاهیhash کد هویت، وضعیت Biased/Lock
2. **Class Pointer (یا فشرده):** به Metadata کلاس — VM بداند این شیء `String` است یا `User`
3. **برای Array:** طول Array
4. **Fieldهای Instance** با Alignment و Padding

ابزار دیدن Layout:

```bash
# با وابستگی jol-core (Java Object Layout)
# یا در برخی توزیع‌ها ابزارهای تشخیصی مشابه
```

دانستن Header مهم است چون:

- `synchronized` روی Object به Mark Word گره خورده ([فصل ۱۶](16-locks-internals-monitors-synchronized-aqs.md)).
- Alignment باعث می‌شود Object کوچک «بیش از حد انتظار» جا بگیرد → فشار Heap.

## ۵.۳ Compressed Oops

روی سیستم ۶۴ بیت، اشاره‌گر ۸ بایتی Heap را باد می‌کند. **Compressed Ordinary Object Pointers** اشاره‌گرهای Heap را فشرده می‌کند (معمولاً تا حدود ۲۶–۳۲ گیگابایت Heap، بسته به تنظیم).

- پیش‌فرض در بازهٔ رایج فعال است.
- Heap خیلی بزرگ → ممکن است فشرده‌سازی غیرفعال شود و مصرف حافظه بالا برود.

## ۵.۴ هویت در برابر برابری

| مفهوم | در زبان | در زیرساخت |
|--------|---------|------------|
| هویت | `==` روی Reference | همان Object در Heap |
| برابری منطقی | `equals` | قرارداد برنامه‌نویس؛ VM چیزی «نمی‌فهمد» |
| هویت Hash | `System.identityHashCode` | اغلب از Mark Word / پایدار برای همان Instance |

`HashMap` با کلید mutable که `equals`/`hashCode` بعد از insert عوض شود، باگ منطقی است — ولی علائم آن شبیه نشت یا از دست رفتن Entry دیده می‌شود.

## ۵.۵ انواع Reference برای GC

علاوه بر strong reference معمولی:

- **SoftReference:** برای Cache؛ قبل از OOM جمع‌پذیر
- **WeakReference:** با Canonicalization / WeakHashMap؛ وقتی strong نماند جمع می‌شود
- **PhantomReference:** برای Cleanup پس از نهایی‌شدن جمع‌آوری (جایگزین بهتر برای منطق `finalize`)

`finalize` منسوخ و غیرقابل‌اعتماد است؛ زیرساخت مدرن به سمت Cleaner و Phantom می‌رود.

## ۵.۶ Escape و تخصیص

اگر Object از متد «فرار نکند»، JIT ممکن است:

- آن را روی Stack تخصیص دهد (Scalar Replacement)، یا
- کلاً حذفش کند

پس «هر `new` حتماً روی Heap فشار می‌آورد» همیشه درست نیست — اما در اندازه‌گیری باید Warm-up و JIT را در نظر بگیرید ([فصل ۱۸](18-hidden-optimizations-escape-analysis-intrinsics.md)).

## ۵.۷ جمع‌بندی سطح Foundations

تا اینجا باید بتوانید بگویید:

1. Process و حافظهٔ مجازی بستر JVM هستند.
2. JDK ابزار + Runtime است؛ HotSpot اجرا و بهینه‌سازی می‌کند.
3. Bytecode میانی است؛ Interpreter سپس JIT.
4. Heap / Stack / Metaspace / Code Cache / Direct نقش جدا دارند.
5. Object Header و Reference مدل دادهٔ زنده‌اند.

از فصل بعد وارد ابزار روزمره می‌شوید.

---

**قبلی:** [۴. نواحی حافظه](04-runtime-data-areas-heap-stack-metaspace.md)  
**بعدی:** [۶. ابزارهای تشخیص روزمره](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md)
