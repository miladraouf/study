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

# ۴. چرخهٔ حیات Object و حافظه

**هدف یادگیری:** بفهمید یک Object از `new` تا جمع‌شدن توسط GC چه مسیری می‌رود؛ تفاوت Stack و Heap را در مسیر Request ببینید؛ و نشت‌های رایج بک‌اند را با مدل Reachability تشخیص دهید.

**پیش‌نیاز:** فصل ۳. برای عمق JVM به [java-internals](../java-internals/00-README.md) بروید؛ اینجا مدل ذهنی بک‌اند کافی است.

**خروجی پایان فصل:** می‌توانید عمر یک DTO، یک Bean و یک Entity را مقایسه کنید و بگویید هر کدام کجا باید بمیرد.

---

## ۴.۱ ایجاد Object

```java
Order order = new Order(customerId);
```

مسیر کوتاه:

1. JVM برای شیء روی **Heap** فضا رزرو می‌کند.
2. Header شیء و فیلدها مقداردهی می‌شوند.
3. سازنده اجرا می‌شود.
4. Reference به متغیر برمی‌گردد.

تا وقتی زنجیره‌ای از Rootها (متغیر محلی Thread، فیلد استاتیک، فیلد Bean زنده، …) به شیء برسد، شیء **زنده** است.

---

## ۴.۲ Stack در برابر Heap در یک Request

| مکان | چه چیزی می‌نشیند | عمر تقریبی |
|------|-------------------|------------|
| Stack Frame متد | متغیر محلی Primitive و Reference | تا `return` متد |
| Heap | خودِ Objectها، آرایه‌ها | تا Unreachable + GC |
| Metaspace | Metadata کلاس | تا Unload کلاس (نادر در اپ ساده) |

در یک Controller:

```java
public OrderResponse create(CreateOrderRequest req) {
    Order order = service.create(req); // order روی Heap؛ متغیر محلی روی Stack
    return mapper.toResponse(order);
}
```

بعد از Return، Frame پاک می‌شود؛ اگر هیچ Reference دیگری به `order` نماند، کاندید GC است — مگر داخل Cache، Collection استاتیک، یا Session ذخیره شده باشد.

---

## ۴.۳ چرخهٔ حیات بر اساس نقش

### DTO ورودی/خروجی API

- ایجاد: Binding یا دستی در مرز HTTP
- استفاده: یک Request
- پایان: معمولاً با پایان Request (نباید در Bean Singleton نگه داشته شود)

### Bean از نوع Singleton

- ایجاد: Bootstrap Context
- استفاده: هزاران Request مشترک — **بدون state درخواست**
- پایان: Shutdown Context / `@PreDestroy`

### Entity مدیریت‌شدهٔ JPA

- ایجاد/بارگذاری: داخل Persistence Context
- استفاده: تا وقتی Context باز است (معمولاً مرز Transaction)
- پایان Managed: بعد از Commit/Clear/Close → Detached یا حذف منطقی

مخلوط کردن این سه عمر، منبع کلاسیک باگ است: مثلاً Entity را در Cache استاتیک گذاشتن.

---

## ۴.۴ Escape و اشتراک ناخواسته

شیء «Escape» می‌کند وقتی از مرز متد/Request خارج می‌شود:

- ذخیره در فیلد Singleton
- افزودن به `static Map`
- انتشار روی Thread دیگر بدون همگام‌سازی
- ثبت Listener که Reference را نگه می‌دارد

```java
@Component
public class BadCache {
    private final Map<Long, Order> cache = new HashMap<>();
    public void put(Order o) { cache.put(o.getId(), o); } // عمر نامحدود روی Heap
}
```

این‌جا GC کمکی نمی‌کند تا Entry پاک شود — نشت منطقی است نه باگ GC.

---

## ۴.۵ Finalizer و Cleaner — تقریباً نه

برای Resourceهای بیرونی (فایل، Connection) به Finalizer تکیه نکنید. چرخهٔ درست:

```java
try (Connection c = ds.getConnection()) {
    // استفاده
} // Close قطعی در پایان بلوک — حتی با Exception
```

در بک‌اند، Pool و try-with-resources چرخه را قطعی می‌کنند؛ Finalization غیرقطعی است.

---

## ۴.۶ علائم نشت از دید سرویس

- Heap به‌آرامی رشد می‌کند و Full GC کمک نمی‌کند
- Metaspace در redeploy مکرر بالا می‌رود (ClassLoader leak)
- تعداد Session/Cache Entry بی‌کران می‌شود

ابزار: Heap Dump، و فصل‌های Observability در [java-internals](../java-internals/00-README.md).

---

## ۴.۷ جمع‌بندی

Object تا Reachable است زنده است. در بک‌اند، خطر اصلی نه `new` زیاد، بلکه **نگه‌داشتن Reference فراتر از عمر طبیعی نقش شیء** است.

فصل بعد همین مدل را روی Collection و Iterator پیاده می‌کند.

---

[← قبلی](03-everyday-syntax-gaps-type-reference-null-equality.md) | [فهرست](00-README.md) | [بعدی →](05-collections-and-iterators-lifecycle.md)
