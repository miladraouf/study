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

# ۱۹. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرور سریع برای کار روزمره و آمادگی مصاحبه / Code Review.

**پیش‌نیاز:** هیچ — به‌عنوان برگهٔ مرجع کنار دست.

**خروجی پایان فصل:** می‌توانید با جدول تصمیم تایپ را انتخاب کنید و واژه‌های کلیدی را یک‌خطی تعریف کنید.

---

## ۱. جدول تصمیم تایپ

| سؤال | انتخاب |
|------|--------|
| شرط روی T؟ | `Predicate<T>` / `BiPredicate` / `IntPredicate`… |
| تبدیل T به R؟ | `Function<T,R>` / `BiFunction` / `ToIntFunction`… |
| T → T؟ | `UnaryOperator<T>` |
| (T,T) → T؟ | `BinaryOperator<T>` |
| اثر جانبی روی T؟ | `Consumer<T>` / `BiConsumer` |
| تولید T بدون ورودی؟ | `Supplier<T>` / `IntSupplier`… |
| کار void بدون آرگومان؟ | `Runnable` |
| کار با خروجی + Checked؟ | `Callable` یا FI سفارشی |

## ۲. چهار Method Reference

| شکل | نحو | معادل |
|-----|------|--------|
| Static | `Cls::m` | `(a…) -> Cls.m(a…)` |
| Instance + شیء | `obj::m` | `(a…) -> obj.m(a…)` |
| Instance + نوع | `Cls::m` | `(recv,a…) -> recv.m(a…)` |
| Constructor | `Cls::new` | `(a…) -> new Cls(a…)` |

## ۳. Composition

| متد | روی | معنی |
|-----|-----|------|
| `and` / `or` / `negate` | Predicate | منطق + Short-circuit |
| `andThen` | Function, Consumer, BiFunction | «بعداً» |
| `compose` | Function | «قبلاً» |
| `identity` | Function / UnaryOperator | `t -> t` |

## ۴. واژه‌نامه

| واژه | معنی کوتاه |
|------|------------|
| **Functional Interface** | Interface با دقیقاً یک Abstract Method |
| **SAM** | همان تک‌متد Abstract |
| **Lambda** | کوتاه‌نوشت پیاده‌سازی SAM |
| **Method Reference** | ارجاع به متد/سازندهٔ موجود به‌جای Lambda |
| **Target Type** | نوع FI که Context برای Lambda مشخص می‌کند |
| **Capture** | استفاده از متغیر بیرونی داخل Lambda |
| **Effectively Final** | متغیر محلی بدون Assign مجدد پس از مقداردهی |
| **Boxing** | تبدیل Primitive به Wrapper |
| **Specialization** | نسخهٔ Primitive تایپ‌های تابعی |
| **PECS** | Producer Extends, Consumer Super |
| **invokedynamic** | Bytecode لینک پویا؛ پایهٔ پیاده‌سازی Lambda |
| **LambdaMetafactory** | Bootstrap JDK برای ساخت پیاده‌کنندهٔ FI |

## ۵. چک‌لیست Code Review

- [ ] آیا تایپ استاندارد کافی بود یا سفارشی توجیه دارد؟
- [ ] آیا Lambda بیش از حد طولانی است و باید متد شود؟
- [ ] آیا Method Reference شکل درست دارد (obj در برابر Type)؟
- [ ] آیا Capture و طول عمر شیء OK است؟
- [ ] آیا Checked Exception قورت نشده؟
- [ ] آیا در Parallel، Consumer Thread-Safe است؟
- [ ] آیا Boxing غیرضروری در Hot Path هست؟
- [ ] آیا `and`/`or` ترتیب ارزان→گران دارد؟
- [ ] آیا اثر جانبی داخل `map` پنهان نشده؟
- [ ] آیا امضای API از `? super` / `? extends` درست است؟

## ۶. چک‌لیست مصاحبهٔ سریع

1. Functional Interface را تعریف کن؛ `@FunctionalInterface` اجباری است؟
2. تفاوت `this` در Lambda و Anonymous Class؟
3. چهار شکل Method Reference با مثال.
4. فرق `compose` و `andThen`.
5. چرا `orElseGet` به‌جای `orElse`؟
6. چرا `removeIf` از `Predicate<? super E>` استفاده می‌کند؟
7. Lambda در Bytecode تقریباً چطور نمایان می‌شود؟

## ۷. نقشهٔ بازگشت به فصل‌ها

| موضوع | فصل |
|--------|-----|
| مدل ذهنی | [۱](01-from-anonymous-class-to-behavior-as-data.md) |
| SAM | [۲](02-functional-interface-sam-and-annotation.md) |
| Lambda | [۳](03-lambda-syntax-target-typing-and-capture.md) |
| Method Reference | [۴](04-method-references-four-kinds.md) |
| نقشهٔ پکیج | [۵](05-java-util-function-package-map.md) |
| Predicate | [۶](06-predicate-and-bipredicate.md) |
| Function | [۷](07-function-bifunction-operators.md) |
| Consumer/Supplier | [۸](08-consumer-biconsumer-supplier.md) |
| Composition | [۹](09-composition-andthen-compose-and-or.md) |
| Primitive | [۱۰](10-primitive-specializations.md) |
| سفارشی | [۱۱](11-custom-functional-interfaces.md) |
| JDK روزمره | [۱۲](12-everyday-apis-collections-stream-optional-comparator.md) |
| دام‌ها | [۱۳](13-pitfalls-readability-and-debugging.md) |
| Generics | [۱۴](14-generics-wildcards-and-pecs.md) |
| Exception | [۱۵](15-checked-exceptions-in-lambdas.md) |
| طراحی API | [۱۶](16-api-design-with-functional-interfaces.md) |
| Runtime | [۱۷](17-runtime-internals-invokedynamic-and-performance.md) |
| Labs | [۱۸](18-hands-on-labs-and-expert-projects.md) |

---

**قبلی:** [۱۸. آزمایشگاه](18-hands-on-labs-and-expert-projects.md) · **فهرست:** [00-README](00-README.md)
