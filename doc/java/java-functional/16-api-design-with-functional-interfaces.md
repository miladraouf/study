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

# ۱۶. طراحی API با Functional Interface

**هدف یادگیری:** هوک، Strategy و Template Method را با FI طوری طراحی کنید که خوانا، ایمن از نظر Type، و سخت برای سوءاستفاده باشد.

**پیش‌نیاز:** فصل‌های ۱۱، ۱۴، ۱۵.

**خروجی پایان فصل:** می‌توانید یک API پردازش با Filter/Map/Sink طراحی کنید، قرارداد Side-Effect را مستند کنید، و بین Overloadهای Consumer/Function تصمیم بگیرید.

---

## ۱. اصل: الگوریتم ثابت، رفتار متغیر

```java
public final class OrderProcessor {
    public void process(List<Order> orders,
                        Predicate<? super Order> filter,
                        Function<? super Order, ? extends Event> mapper,
                        Consumer<? super Event> sink) {
        Objects.requireNonNull(filter);
        Objects.requireNonNull(mapper);
        Objects.requireNonNull(sink);
        for (Order o : orders) {
            if (filter.test(o)) {
                sink.accept(mapper.apply(o));
            }
        }
    }
}
```

فراخوان:

```java
processor.process(orders, Order::isPaid, EventFactory::from, bus::publish);
```

## ۲. نام پارامتر = قرارداد

به‌جای `f1`, `f2`:

- `filter`, `mapper`, `handler`, `onSuccess`, `onError`, `factory`

Javadoc بگوید:

- آیا `null` مجاز است؟
- آیا باید Thread-Safe باشد؟
- آیا Exception از Callback به بالا می‌رود؟
- ترتیب صدا زدن تضمین شده یا نه؟

## ۳. Overload آگاهانه

```java
void forEachRemaining(Consumer<? super T> action);
// نه هم‌زمان:
// void forEachRemaining(Function<? super T, ?> f); // گیج‌کننده
```

اگر دو نقش نزدیک دارید، نام متد را عوض کنید نه فقط Type را:

```java
void onEach(Consumer<T> consumer);
<R> List<R> mapEach(Function<T, R> mapper);
```

## ۴. Builder با FI

```java
public final class JobSpec {
    private Predicate<Item> filter = x -> true;
    private Consumer<Item> handler = x -> {};

    public JobSpec filter(Predicate<? super Item> filter) {
        this.filter = Objects.requireNonNull(filter);
        return this;
    }

    public JobSpec handler(Consumer<? super Item> handler) {
        this.handler = Objects.requireNonNull(handler);
        return this;
    }
}
```

مراقب Mutable Builder و اشتراک بین Threadها باشید.

## ۵. اجتناب از «God Consumer»

یک `Consumer<Context>` که همه چیز را از Context می‌خواند، در نهایت به شیء خدا تبدیل می‌شود. بهتر است پارامترها صریح یا چند هوک کوچک باشند.

## ۶. بازگرداندن FI از API

Factoryهایی که Policy برمی‌گردانند عالی‌اند:

```java
public static Comparator<Order> byAmount(boolean asc) {
    Comparator<Order> c = Comparator.comparing(Order::amount);
    return asc ? c : c.reversed();
}
```

ترکیب‌پذیری بیرونی را حفظ کنید (`thenComparing`).

## ۷. سازگاری با Lambda و Method Reference

API خوب هر دو را طبیعی می‌پذیرد:

- Getter ساده → Method Reference؛
- منطق کوتاه → Lambda؛
- منطق سنگین → متد نام‌دار + Reference.

اگر Target Type مبهم است، Overload کمتر کنید.

## ۸. نسخهٔ Primitive در API عمومی

فقط وقتی Profiling یا قرارداد عددی دارید `ToIntFunction` را در API عمومی بگذارید؛ وگرنه `Function` ساده‌تر است و بعداً می‌توانید Overload اضافه کنید.

## ۹. جمع‌بندی

- FI پارامتر = Strategy بدون کلاس‌های انفجاری.
- نام، Javadoc، null، Thread، Exception را قرارداد کنید.
- Overload روی نقش، نه فقط روی Type نزدیک به هم.

---

**قبلی:** [۱۵. Exception](15-checked-exceptions-in-lambdas.md) · **بعدی:** [۱۷. Runtime داخلی](17-runtime-internals-invokedynamic-and-performance.md)
