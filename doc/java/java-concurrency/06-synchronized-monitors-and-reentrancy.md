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

# ۶. `synchronized`: Monitor، Reentrancy و دام‌های قفل روی this

**هدف یادگیری:** Intrinsic Lock را ابزار پیش‌فرض روزمره کنید: کجا قفل بگذارید، روی چه شیئی، و چرا قفل عمومی روی `this` خطرناک است.

**پیش‌نیاز:** [فصل ۵](05-atomicity-visibility-and-ordering.md)

**خروجی پایان فصل:** متد و بلوک synchronized می‌نویسید، Reentrancy را توضیح می‌دهید، و بین قفل نمونه، قفل کلاس، و قفل خصوصی انتخاب می‌کنید.

---

## ۱. Monitor یعنی چه؟

هر Object جاوا می‌تواند یک **Monitor (Intrinsic Lock)** باشد. در هر لحظه حداکثر یک Thread آن Monitor را «در اختیار» دارد (با شمارندهٔ Reentrant). بقیه برای ورود `BLOCKED` می‌شوند.

```java
synchronized (lock) {
    // Critical Section: Invariant همین lock
}
```

خروج از بلوک (حتی با Exception) قفل را رها می‌کند. این مزیت بزرگ نسبت به `Lock.lock()` دستی است.

Bytecode: `monitorenter` / `monitorexit`. داخلی HotSpot: [فصل ۲۱](21-monitor-internals-mark-word-and-inflation.md).

## ۲. متد synchronized

```java
public synchronized void deposit(int amount) {
    balance += amount;
}

public static synchronized void register(Service s) {
    REGISTRY.add(s);
}
```

- متد نمونه: قفل روی `this`.
- متد `static`: قفل روی شیء `Class` مثلاً `Service.class`.

معادل متد نمونه:

```java
public void deposit(int amount) {
    synchronized (this) {
        balance += amount;
    }
}
```

## ۳. Reentrancy (ورود مجدد)

همان Thread می‌تواند همان Monitor را دوباره بگیرد. شمارنده افزایش می‌یابد؛ باید به همان تعداد خروج کند.

```java
synchronized void a() { b(); }
synchronized void b() { /* همان this */ }
```

بدون Reentrancy این الگوی طبیعی Deadlock با خود می‌شد. هزینه: فراخوانی تو در تو طولانی Critical Section را بزرگ می‌کند.

## ۴. چه چیزی را قفل کنیم؟

قاعده: **یک قفل برای یک Invariant**، و ترجیحاً شیئی که Client نتواند از بیرون قفلش کند.

```java
public final class Account {
    private final Object lock = new Object();
    private int balance;

    public void deposit(int amount) {
        synchronized (lock) {
            balance += amount;
        }
    }

    public int getBalance() {
        synchronized (lock) {
            return balance;
        }
    }
}
```

خواندن `balance` هم باید با همان قفل (یا معادل حافظه‌ای) باشد وگرنه Visibility می‌شکند.

## ۵. دام: قفل روی `this` یا نوع عمومی

اگر API شما `synchronized` روی متد public بگذارد، کد بیرونی می‌تواند `synchronized (account)` بگیرد و شما را دچار Starvation کند. قفل خصوصی (`private final Object lock`) این سطح حمله/تداخل را می‌بندد.

دام‌های هویت قفل:

- `synchronized (this)` وقتی subclass یا Client همان `this` را قفل کند؛
- `synchronized ("lock")` یا `synchronized (Integer.valueOf(1))` چون String intern و Integer cache **اشتراکی جهانی**اند — قفل با کدهای بی‌ربط یکی می‌شود؛
- `synchronized (Account.class)` برای State نمونه: همهٔ حساب‌ها یک صف می‌شوند.

## ۶. چند قفل، چند Invariant

دو فیلد مستقل گاهی دو قفل می‌خواهند (کمتر Contention). دو فیلد وابسته **باید** یک قفل (یا ترتیب ثابت دو قفل) داشته باشند. انتقال بین دو `Account`: [فصل ۱۸](18-deadlock-livelock-starvation.md).

## ۷. چه چیزی synchronized نیست؟

- ساخت Thread، شروع آن، یا «اتمیک بودن کل متد کسب‌وکار» خودبه‌خود.
- I/O داخل قفل: دیگران منتظر دیسک می‌مانند — قفل را کوتاه نگه دارید.
- `StringBuilder` محلی: معمولاً نیاز به قفل ندارد؛ `StringBuffer` همگام است و برای محلی اضافی است.

## ۸. کی `synchronized` کافی است؟

انتخاب پیش‌فرض خوب وقتی:

- Critical Section کوتاه است؛
- نیازی به `tryLock`، قفل Interruptible، یا چند Condition ندارید؛
- خوانایی مهم‌تر از Fairness است.

اگر `tryLock` یا چند صف انتظار می‌خواهید: [فصل ۹](09-reentrantlock-trylock-interrupt-fairness.md) و [۱۰](10-condition-await-signal.md).

## ۹. تمرین

یک کلاس `BoundedInt` با `min`/`max` بسازید که `set` هر دو را با هم عوض کند و `get` هرگز min>max نبیند. قفل را خصوصی بگذارید. تست ذهنی: یک Thread `set`، دیگری `get`.

## ۱۰. جمع‌بندی

- `synchronized` هم اتمی بودن مرکب می‌دهد هم دژ حافظه.
- قفل را روی شیء خصوصی، حول Invariant، کوتاه نگه دارید.
- هویت قفل را با String/Integer اشتراکی یکی نکنید.

---

**قبلی:** [۵. سه مسئله](05-atomicity-visibility-and-ordering.md) · **بعدی:** [۷. wait و notify](07-wait-notify-and-monitor-coordination.md)
