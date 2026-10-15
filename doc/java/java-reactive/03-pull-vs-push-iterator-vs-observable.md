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


# ۳. Pull در برابر Push: Iterator و Observable

**هدف یادگیری:** بفهمید **چه کسی tempo (سرعت)** را کنترل می‌کند؛ دوگانگی Iterator (pull) و Observer (push) را بشناسید؛ و ببینید Reactive Streams با **`request(n)`** چگونه «مصرف‌کننده demand می‌کشد» در حالی که «تولیدکننده item را push می‌کند».

**پیش‌نیاز:** [فصل ۲](02-mental-model-streams-over-time.md) — رویداد در زمان و subscribe.

**خروجی پایان فصل:** می‌توانید برای سناریوی overload توضیح دهید چرا push خام خطرناک است؛ و جملهٔ «async pull of demand, sync push of elements» را برای Reactive Streams بازگو کنید.

---

## ۳.۱ Iterator و for-each — مدل Pull

در **Pull** مصرف‌کننده فعال است:

```java
List<String> items = List.of("a", "b", "c");
for (String s : items) {
    process(s); // consumer تصمیم می‌گیرد کی next بگیرد
}
```

- تولیدکننده (`Iterator.hasNext/next`) **فقط وقتی** مصرف‌کننده بخواهد item می‌دهد.
- **مزیت:** کنترل حافظه و سرعت پردازش ساده است.
- **محدودیت:** منبع باید در دسترس pull باشد؛ رویدادهای async «از راه رسیدن» با Iterator کلاسیک سخت ترکیب می‌شوند.

---

## ۳.۲ Observer — مدل Push

در **Push** تولیدکننده فعال است:

```java
// الگوی کلاسیک Observer (مفهومی)
subject.addObserver(new Observer() {
    @Override public void update(Object data) {
        process(data); // ممکن است producer سریع‌تر از consumer باشد
    }
});
subject.emitMore(); // producer تصمیم می‌گیرد
```

- **مزیت:** رویدادهای real-time طبیعی هستند.
- **ریسک:** اگر `process` کند باشد، صف بی‌پایان، از دست رفتن داده، یا crash — مگر مکانیزم flow control باشد.

---

## ۳.۳ چه کسی tempo را کنترل می‌کند؟

| مدل | کنترل tempo | خطر overload |
|-----|-------------|--------------|
| Pull (Iterator) | Consumer | کم (معمولاً) |
| Push (Observer خام) | Producer | زیاد |
| Reactive Streams | Consumer via **demand**؛ delivery push | کنترل‌شده اگر spec رعایت شود |

---

## ۳.۴ دوگانگی (Duality)

بسیاری از مفاهیم dual هستند:

| Pull (Iterator) | Push (Reactive) |
|-----------------|-----------------|
| `hasNext()` | `onComplete` / پایان |
| `next()` | `onNext` |
| `throws` در caller | `onError` |
| consumer فعال | producer فعال (با gate از demand) |

درک این جدول کمک می‌کند operatorها را «تبدیل pull↔push» در ذهن نگه دارید.

---

## ۳.۵ Reactive Streams: `request(n)` — pull demand، push item

قرارداد:

1. `onSubscribe(Subscription s)` — یک بار.
2. Subscriber با **`s.request(n)`** اعلام می‌کند حاضر است **حداکثر n** item دیگر بگیرد.
3. Publisher تا سقف demand مجاز **`onNext`** می‌زند (push).
4. demand صفر یعنی «فعلاً نفرست» — Backpressure (فشار معکوس).

```java
@Override
public void onSubscribe(Subscription s) {
    this.sub = s;
    sub.request(1); // یک item؛ بعد از پردازش دوباره request
}

@Override
public void onNext(T item) {
    handle(item);
    sub.request(1); // pacing دست consumer
}
```

> **اشتباه رایج:** `request(Long.MAX_VALUE)` در production بدون اندازه‌گیری — unlimited demand یعنی عملاً backpressure خاموش.

---

## ۳.۶ چرا Iterator به‌تنهایی کافی نبود

- Iterator **blocking pull** است؛ برای non-blocking pipeline باید Thread را block یا poll کنید.
- **چند subscriber** روی یک Iterator بدون multicast/buffer سیاست مشخص ندارید.
- **cross-library** interop (Netty، Kafka، DB driver) به قرارداد مشترک نیاز داشت → Reactive Streams.

---

## ۳.۷ جمع‌بندی

Reactive Streams push خالص را با **demand صریح** ایمن می‌کند. فصل بعد می‌پرسد **کی** این پیچیدگی ارزش دارد و **کی** نه.

---

## ۳.۷ مثال overload در push خام

```java
// ضدالگو — بدون backpressure
class FastSubject {
    void emit(int n) {
        for (int i = 0; i < n; i++)
            observers.forEach(o -> o.onNext(i)); // هزاران onNext پشت سر هم
    }
}
```

مصرف‌کنندهٔ کند باید unbounded queue بسازد یا داده از دست برود. Reactive Streams با **`request`** این فشار را به producer برمی‌گرداند.

---

## ۳.۸ `cancel()` چه می‌کند؟

بعد از `cancel`:

- Publisher نباید `onNext` بیشتری بزند (مگر race کوتاه).
- منابع (subscription DB، socket) باید release شوند.
- Subscriber نباید بعد از terminal دوباره `request` بزند.

در Reactor: `Disposable.dispose()` معادل عملی در API سطح بالاست.

---

## ۳.۹ چک‌لیست

- [ ] pull vs push را با «کی next می‌گیرد» توضیح می‌دهم.
- [ ] جملهٔ demand/pull + delivery/push را می‌فهمم.
- [ ] خطر `request(Long.MAX_VALUE)` را می‌شناسم.

---

[← قبلی](02-mental-model-streams-over-time.md) | [فهرست](00-README.md) | [بعدی →](04-why-reactive-and-when-not-to.md)
