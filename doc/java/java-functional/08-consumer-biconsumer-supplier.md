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

# ۸. Consumer، BiConsumer و Supplier

**هدف یادگیری:** اثر جانبی را با Consumer و تولید دیرهنگام مقدار را با Supplier درست مدل کنید؛ تفاوت با Function / Runnable را بدانید.

**پیش‌نیاز:** [فصل ۷](07-function-bifunction-operators.md).

**خروجی پایان فصل:** می‌توانید Callback ذخیره/لاگ را با Consumer بنویسید، Factory تنبل با Supplier بسازید، و بگویید چرا `Optional.orElseGet` بهتر از `orElse` برای هزینهٔ سنگین است.

---

## ۱. Consumer و BiConsumer

```java
@FunctionalInterface
public interface Consumer<T> {
    void accept(T t);
    default Consumer<T> andThen(Consumer<? super T> after) { … }
}
```

```java
BiConsumer<T, U> → void accept(T t, U u)
```

کاربرد: هر جا نتیجهٔ محاسباتی مهم نیست و **اثر روی دنیا** مهم است — چاپ، ارسال رویداد، پر کردن Buffer، ذخیره در DB.

```java
Consumer<String> log = msg -> logger.info(msg);
Consumer<Order> persist = orderRepository::save;

List<Order> batch = …;
batch.forEach(persist.andThen(o -> audit.trail("saved", o.id())));
```

`andThen` یعنی: اول `accept` فعلی، بعد `after` — اگر اولی Exception بدهد دومی اجرا نمی‌شود.

## ۲. BiConsumer روزمره

```java
Map<String, Integer> stock = new HashMap<>();
stock.forEach((sku, qty) -> System.out.println(sku + "=" + qty));

BiConsumer<Path, byte[]> write = Files::write; // توجه به Overload و Exception
```

در UI یا Pipeline: `(request, response) -> …`.

## ۳. Supplier

```java
@FunctionalInterface
public interface Supplier<T> {
    T get();
}
```

بدون ورودی؛ خروجی می‌سازد یا برمی‌گرداند. سه انگیزهٔ اصلی:

1. **Lazy evaluation** — فقط اگر لازم شد محاسبه کن؛
2. **Factory** — هر بار Instance جدید؛
3. **Deferred message** — ساخت پیام خطا فقط هنگام Failure.

```java
Supplier<Uuid> ids = Uuid::randomUuid;
Supplier<List<String>> empty = ArrayList::new;

Optional<User> user = find(id);
User u = user.orElseGet(() -> loadDefault()); // فقط اگر empty
User bad = user.orElse(loadDefault());        // همیشه loadDefault صدا می‌شود
```

`Objects.requireNonNull(x, () -> "missing " + expensive())` هم از Supplier برای پیام استفاده می‌کند.

## ۴. مقایسه با Runnable و Callable

| تایپ | ورودی | خروجی | Checked Exception |
|------|--------|--------|-------------------|
| `Consumer<T>` | T | void | خیر (در SAM) |
| `Supplier<T>` | — | T | خیر |
| `Runnable` | — | void | خیر |
| `Callable<V>` | — | V | بله (`Exception`) |

`Runnable` ≈ `Consumer` بدون آرگومان ≈ گاهی `Supplier` که خروجی را دور می‌اندازید — اما برای Intent درست، همان تایپی را انتخاب کنید که نقش را می‌گوید.

اگر کار پس‌زمینه با Exception دارید، `Callable` یا تایپ سفارشی (فصل ۱۵) بهتر از قورت دادن در `Runnable` است.

## ۵. الگوی «قالب با هوک»

```java
void processBatch(List<Order> orders,
                  Predicate<Order> filter,
                  Consumer<Order> onAccept,
                  Consumer<Exception> onError) {
    for (Order o : orders) {
        try {
            if (filter.test(o)) onAccept.accept(o);
        } catch (Exception e) {
            onError.accept(e);
        }
    }
}
```

اینجا الگوریتم ثابت است؛ رفتار متغیر از بیرون تزریق می‌شود — نزدیکی به Strategy بدون کلاس‌های متعدد. طراحی عمیق‌تر در [فصل ۱۶](16-api-design-with-functional-interfaces.md).

## ۶. Thread-Safety و اثر جانبی

Consumer روی `parallelStream` ممکن است هم‌زمان صدا زده شود:

```java
List<String> sink = new ArrayList<>(); // Unsafe
parallel.forEach(sink::add);           // مسابقه
```

راه‌حل: Collector، ساختار Concurrent، یا `forEachOrdered` با هزینهٔ ترتیب، یا از ابتدا Sequential.

## ۷. Supplier و هزینهٔ Capture

```java
String ctx = buildHugeContext();
Supplier<String> msg = () -> "fail: " + ctx; // ctx Capture می‌شود
```

اگر Supplier را دور نگه می‌دارید، Objectهای Captureشده هم زنده می‌مانند — منبع نشت پنهان در Cache کردن Lambdaها.

## ۸. جمع‌بندی

- Consumer = اثر جانبی روی T؛ Supplier = تولید T.
- برای هزینهٔ مشروط همیشه `orElseGet` / Supplier پیام.
- در Parallel، Consumer باید Thread-Safe باشد یا Parallel نباشد.

---

**قبلی:** [۷. Function](07-function-bifunction-operators.md) · **بعدی:** [۹. Composition](09-composition-andthen-compose-and-or.md)
