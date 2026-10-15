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

# ۱۴. Generics، Wildcard و PECS در تایپ‌های تابعی

**هدف یادگیری:** بفهمید چرا امضای JDK می‌گوید `Predicate<? super T>` و `Function<? super T, ? extends R>`، و خودتان API ایمن بنویسید.

**پیش‌نیاز:** Generic پایه + فصل‌های ۵–۸.

**خروجی پایان فصل:** می‌توانید PECS را روی Consumer/Predicate/Function اعمال کنید و خطای Wildcard Capture را رفع کنید.

---

## ۱. یادآوری PECS

**Producer Extends, Consumer Super:**

- اگر تایپ **خروجی می‌دهد** (می‌خوانید از آن) → `? extends T`
- اگر تایپ **ورودی می‌گیرد** (می‌نویسید به آن) → `? super T`

## ۲. اعمال روی خانوادهٔ تابعی

برای `Function<T, R>`:

- پارامتر ورودی تابع نقش Consumer برای T دارد → در API اغلب `Function<? super T, …>`
- خروجی تابع نقش Producer برای R دارد → `Function<…, ? extends R>`

مثال از `Stream.map`:

```java
<R> Stream<R> map(Function<? super T, ? extends R> mapper);
```

یعنی: mapper باید حداقل بتواند T (یا پدرش) را بگیرد و چیزی که R است (یا زیرنوعش) برگرداند.

برای `Predicate`:

```java
boolean removeIf(Predicate<? super E> filter);
```

`Predicate<Object>` می‌تواند روی `List<String>` کار کند اگر فقط متدهای `Object` لازم باشد — `? super E` این را مجاز می‌کند.

برای `Consumer`:

```java
void forEach(Consumer<? super T> action);
```

`Consumer<Object>` مجاز است برای `Stream<String>` چون هر String یک Object است.

## ۳. چرا `and` روی Predicate این شکلی است؟

```java
default Predicate<T> and(Predicate<? super T> other)
```

`other` باید بتواند همان T را بپذیرد؛ پس `? super T`. نتیجه هنوز `Predicate<T>` است.

## ۴. مثال عملی API شما

```java
public static <T> void batch(List<T> items,
                             Predicate<? super T> filter,
                             Consumer<? super T> sink) {
    for (T item : items) {
        if (filter.test(item)) sink.accept(item);
    }
}
```

فراخوان با `List<String>` و `Predicate<Object>` / `Consumer<CharSequence>` در محدودهٔ درست Type سیستم می‌گنجد.

## ۵. Wildcard Capture و خطاهای گیج‌کننده

```java
void sink(List<?> list) {
    // list.add(list.get(0)); // کامپایل نمی‌شود — Capture ناشناخته
}
```

برای Functionها مشابه: وقتی `Function<?, ?>` دارید، `apply` ورودی را به‌سختی می‌پذیرد.

رفع رایج: متد کمکی Generic:

```java
private static <T> void move(List<T> list, Consumer<? super T> c) {
    for (T t : list) c.accept(t);
}
```

## ۶. تقابل با `UnaryOperator`

`UnaryOperator<T>` یعنی `Function<T,T>` — انعطاف `? super` / `? extends` کمتر در خود تایپ است؛ وقتی فقط تبدیل هم‌نوع می‌خواهید خوب است. برای API عمومی پذیرنده، گاهی `Function<? super T, ? extends T>` انعطاف بیشتری از `UnaryOperator<T>` می‌دهد.

## ۷. جمع‌بندی

- در امضای پذیرنده: ورودی‌های تابعی با `? super`، خروجی‌ها با `? extends`.
- کپی کردن امضای `Stream` / `Optional` الگوی امن است.
- برای خطای Capture، متد Generic کمکی بنویسید.

---

**قبلی:** [۱۳. دام‌ها](13-pitfalls-readability-and-debugging.md) · **بعدی:** [۱۵. Checked Exception](15-checked-exceptions-in-lambdas.md)
