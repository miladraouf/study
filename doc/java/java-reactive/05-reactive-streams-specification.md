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


# ۵. مشخصات Reactive Streams

**هدف یادگیری:** نقش‌های **Publisher (ناشر)**، **Subscriber (مشترک)**، **Subscription (اشتراک)** و **Processor (پردازنده)** را بشناسید؛ قوانین سیگنال‌دهی (serialization، ممنوعیت null، demand) را درک کنید؛ و با **`java.util.concurrent.Flow`** در JDK آشنا شوید.

**پیش‌نیاز:** [فصل ۴](04-why-reactive-and-when-not-to.md) — انگیزه و backpressure.

**خروجی پایان فصل:** می‌توانید یک Subscriber کوچک بنویسید که با `request(1)` pacing می‌کند؛ و بگویید چرا `onNext(null)` ممنوع است.

---

## ۵.۱ چهار رابط اصلی

| نوع | مسئولیت |
|-----|---------|
| `Publisher<T>` | منبع؛ `subscribe(Subscriber)` |
| `Subscriber<T>` | مصرف؛ callbackهای lifecycle |
| `Subscription` | `request(n)` و `cancel()` |
| `Processor<T,R>` | هم Subscriber هم Publisher (operator) |

در JDK 9+ این‌ها در **`java.util.concurrent.Flow`** به‌صورت nested interface آمده‌اند (spec بدون وابستگی به Reactor/RxJava).

---

## ۵.۲ Subscriber — چهار callback

```java
void onSubscribe(Subscription s);
void onNext(T item);
void onError(Throwable t);
void onComplete();
```

**ترتیب منطقی:**

- همیشه **`onSubscribe`** اول.
- سپس صفر یا چند **`onNext`**.
- سپس **یا** **`onComplete`** **یا** **`onError`** (نه هر دو).
- بعد از terminal دیگر `onNext` نیست.

---

## ۵.۳ Subscription — demand و لغو

```java
public interface Subscription {
    void request(long n);
    void cancel();
}
```

- `request(n)` demand را **اضافه** می‌کند (جمعی؛ نه reset لزوماً — بسته به implementation).
- `n` باید **مثبت** باشد؛ در غیر این صورت `IllegalArgumentException` در subscriber side.
- `cancel()` جریان را متوقف می‌کند؛ Publisher باید منابع را آزاد کند.

---

## ۵.۴ Processor

Processor در pipeline میانی است — مثل `map` در Reactor که از subscriber upstream و publisher downstream است.

```text
Publisher ──► Processor (map/filter) ──► Subscriber
```

---

## ۵.۵ قوانین مهم spec (خلاصهٔ عملی)

| قانون | دلیل |
|-------|------|
| **Serialization** | `onNext` / terminalها برای یک subscriber از یک thread logic serial باشند |
| **No null** | `onNext(null)` ممنوع — خطای قرارداد |
| **Demand** | Publisher بیش از demand فعلی `onNext` نزند |
| **Negative request** | ممنوع |
| **Terminal once** | یک بار complete یا error |

> **اشتباه رایج:** فراخوانی `onComplete` بعد از `onError` — هر دو terminal هستند.

---

## ۵.۶ `java.util.concurrent.Flow`

```java
import java.util.concurrent.Flow.*;

Publisher<String> pub = sub -> sub.onSubscribe(new Subscription() {
    volatile boolean cancelled;
    @Override public void request(long n) { /* emit up to n */ }
    @Override public void cancel() { cancelled = true; }
});
```

کتابخانه‌های Reactor و RxJava adapter دارند تا با `Flow.Publisher` interop کنند.

---

## ۵.۷ اسکچ Subscriber کوچک

```java
class OneByOneSubscriber<T> implements Flow.Subscriber<T> {
    private Flow.Subscription subscription;

    @Override
    public void onSubscribe(Flow.Subscription s) {
        this.subscription = s;
        s.request(1);
    }

    @Override
    public void onNext(T item) {
        System.out.println(item);
        subscription.request(1);
    }

    @Override
    public void onError(Throwable t) {
        t.printStackTrace();
    }

    @Override
    public void onComplete() {
        System.out.println("done");
    }
}
```

---

## ۵.۸ جمع‌بندی

Spec **حداقل قرارداد** برای interop است؛ ergonomics (operator، error handling) در Reactor/RxJava ساخته می‌شود. فصل بعد اکوسystem را مقایسه می‌کند.

---

[← قبلی](04-why-reactive-and-when-not-to.md) | [فهرست](00-README.md) | [بعدی →](06-ecosystem-reactor-rxjava-mutiny-flow.md)
