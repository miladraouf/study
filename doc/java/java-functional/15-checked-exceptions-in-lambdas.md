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

# ۱۵. Checked Exception داخل Lambda: الگوها و محدودیت‌ها

**هدف یادگیری:** محدودیت SAMهای `java.util.function` نسبت به Checked Exception را بشناسید و الگوهای امن Wrapper / FI سفارشی را به‌کار ببرید.

**پیش‌نیاز:** فصل‌های ۳، ۸، ۱۱؛ آشنایی با Checked در برابر Unchecked.

**خروجی پایان فصل:** می‌توانید یک `Function` با IO را بدون قورت خاموش Exception به Pipeline وصل کنید و بین Wrapping و SAM سفارشی انتخاب کنید.

---

## ۱. ریشهٔ محدودیت

امضای استاندارد:

```java
R apply(T t); // بدون throws
```

پس این Compile نمی‌شود:

```java
Function<Path, String> read = path -> Files.readString(path); // IOException
```

`Callable` و بسیاری SAMهای سفارشی `throws Exception` دارند؛ خانوادهٔ `java.util.function` عمداً ساده و بدون Checked مانده‌اند.

## ۲. الگوی ۱: try/catch داخل Lambda

```java
Function<Path, String> read = path -> {
    try {
        return Files.readString(path);
    } catch (IOException e) {
        throw new UncheckedIOException(e);
    }
};
```

مناسب وقتی:

- در مرز Stream/Collection هستید؛
- Unchecked کردن قرارداد لایهٔ بالاتر قابل‌قبول است.

`UncheckedIOException` برای IO رسمی JDK است؛ برای بقیه اغلب `RuntimeException` با Cause یا Exception دامنه.

## ۳. الگوی ۲: Functional Interface با throws

```java
@FunctionalInterface
public interface IoFunction<T, R> {
    R apply(T t) throws IOException;
}
```

استفاده در API خودتان:

```java
public <R> R withPath(Path p, IoFunction<Path, R> f) throws IOException {
    return f.apply(p);
}
```

وقتی از Stream JDK رد می‌شوید، باز هم به آداپتر نیاز دارید.

## ۴. الگوی ۳: آداپتر به Function استاندارد

```java
public static <T, R> Function<T, R> unchecked(IoFunction<T, R> f) {
    return t -> {
        try {
            return f.apply(t);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    };
}

list.stream().map(unchecked(Files::readString)); // اگر Signature بخورد
```

کتابخانه‌هایی شبیه این ایده دارند؛ خودتان هم می‌توانید کوچک نگه دارید.

## ۵. الگوی ۴: نتیجه به‌صورت Either / Try

به‌جای پرتاب، موفقیت/شکست را در تایپ برگردانید (بدون وابستگی اجباری به Library):

```java
sealed interface Result<T> {
    record Ok<T>(T value) implements Result<T> {}
    record Err<T>(Exception error) implements Result<T> {}
}

Function<Path, Result<String>> read = path -> {
    try {
        return new Result.Ok<>(Files.readString(path));
    } catch (IOException e) {
        return new Result.Err<>(e);
    }
};
```

Pipeline صریح‌تر می‌شود؛ مصرف‌کننده باید Err را handle کند — مخفی نمی‌شود.

## ۶. آنچه نباید بکنید

- `catch (Exception e) { return null; }` بدون لاگ و سیگنال؛
- Sneaky Throws در کد تجاری بدون توافق تیم (با Reflection یا trick جنریک Exception را دور بزنند)؛
- بلعیدن در `forEach` و فرض اینکه Pipeline «موفق» بوده.

## ۷. Runnable در برابر Callable

برای کار با Exception در Executor:

```java
executor.submit(() -> Files.readString(path)); // Callable استنباط می‌شود اگر return داشته باشد
executor.execute(() -> { … }); // Runnable — IOException باید catch شود
```

تفاوت دقیق Signature را در Overloadهای `submit` ببینید.

## ۸. جمع‌بندی

- FIهای استاندارد Checked پرتاب نمی‌کنند.
- یا Wrap به Unchecked، یا SAM با throws، یا Result Type.
- سکوت کردن Exception بدترین گزینه است.

---

**قبلی:** [۱۴. Generics](14-generics-wildcards-and-pecs.md) · **بعدی:** [۱۶. طراحی API](16-api-design-with-functional-interfaces.md)
