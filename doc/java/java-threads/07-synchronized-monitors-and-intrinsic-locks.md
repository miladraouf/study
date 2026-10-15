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

# ۷. `synchronized`، Monitor و Intrinsic Lock

**هدف یادگیری:** Intrinsic Lock هر Object را بفهمید، متد و بلوک synchronized را درست انتخاب کنید، و Reentrancy و دانه‌بندی قفل را در عمل ببینید.

**پیش‌نیاز:** [فصل ۶](06-sleep-join-interrupt-and-yield.md)؛ Race از [فصل ۵](05-shared-state-races-and-visibility-intro.md)

**خروجی پایان فصل:** برای یک کلاس می‌گویید قفل روی `this` است یا روی Object جدا؛ یک بخش بحرانی کوتاه می‌نویسید؛ و می‌دانید `synchronized` هم Mutual Exclusion می‌دهد هم Visibility.

---

## ۷.۱ Monitor یعنی چه؟

هر Object جاوا یک **Intrinsic Lock** (قفل درونی) دارد که به آن Monitor هم می‌گویند. `synchronized` ورود انحصاری به آن Monitor است:

- در هر لحظه حداکثر یک Thread آن قفل را در اختیار دارد؛
- بقیه برای همان قفل `BLOCKED` می‌شوند؛
- Unlock همهٔ نوشته‌های قبل از Unlock را برای Lock بعدی همان Monitor قابل‌مشاهده می‌کند (Happens-Before؛ فصل ۱۹).

پس `synchronized` فقط «یکی‌یکی» نیست؛ **انتشار حافظه** هم هست. `volatile` فقط Visibility/Ordering برای آن متغیر است، Mutual Exclusion برای `++` نیست.

## ۷.۲ متد در برابر بلوک

```java
public synchronized void increment() { // قفل: this
    value++;
}

public static synchronized void register() { // قفل: Counter.class
    instances++;
}

public void add(int n) {
    synchronized (this) { // معادل متد instance synchronized
        value += n;
    }
}
```

بلوک بهتر است وقتی:

- فقط بخشی از متد نیاز به قفل دارد (I/O را داخل قفل نگذارید)؛
- می‌خواهید روی Object خصوصی قفل بزنید نه `this` که Caller هم بتواند از بیرون قفل کند.

```java
public final class Account {
    private final Object lock = new Object();
    private int balance;

    public void deposit(int amount) {
        synchronized (lock) {
            balance += amount;
        }
    }
}
```

قفل خصوصی از این جلوگیری می‌کند که کد خارجی `synchronized (account)` بزند و با شما Deadlock بسازد.

## ۷.۳ یک قفل، یک مجموعه داده

Invariant باید با **همان** قفل محافظت شود. اگر `size` با قفل A و آرایه داخلی با قفل B عوض شوند، بین دو عمل ناسازگاری دیده می‌شود.

قانون: برای هر مجموعهٔ فیلد مرتبط، یک Monitor مشخص کنید و همهٔ خواندن/نوشتن آن فیلدها را با همان بگیرید. در کامنت یک‌خطی بنویسید: `// guarded by lock`.

دو متد `synchronized` روی یک شیء **همان** قفل `this` را دارند؛ دو شیء مختلف دو قفل جدا هستند — `a.increment()` با `b.increment()` موازی‌اند.

## ۷.۴ Reentrancy (بازورود)

همان Thread می‌تواند همان Monitor را دوباره بگیرد. شمارنده زیاد می‌شود و با هر خروج یکی کم.

```java
public synchronized void a() { b(); }
public synchronized void b() { /* ... */ }
```

بدون Reentrancy، `a` → `b` گیر می‌کرد. این ویژگی اجازه می‌دهد متدهای synchronized همدیگر را صدا بزنند.

هزینه: «من قفل را دارم پس Thread دیگر حتماً بیرون است» همیشه درست است؛ اما فراخوانی تودرتو ممکن است فرض‌های شما دربارهٔ Invariant میانی را بشکند — وسط `a` شیء نیمه‌کاره است و `b` آن را می‌بیند.

## ۷.۵ چه چیزی داخل قفل باشد

کوتاه، بدون:

- فراخوانی متد خارجی ناشناخته (Alien Method) — ممکن است قفل دیگر بگیرد → Deadlock؛
- I/O شبکه؛
- `sleep`؛
- کار سنگین CPU که می‌تواند بیرون قفل باشد.

الگوی معمول: کپی داده زیر قفل، پردازش بیرون، در صورت نیاز Commit کوتاه زیر قفل.

## ۷.۶ `synchronized` روی `this` و Iterator

```java
public synchronized void add(E e) { list.add(e); }
public synchronized int size() { return list.size(); }
```

این دو تک‌عمل امن‌اند؛ اما:

```java
for (E e : list) { /* اگر list همان فیلد باشد و قفل نگیرید */ }
```

پیمایش چندگامه است. یا کل حلقه را synchronized کنید، یا از Copy / Concurrent Collection استفاده کنید. `Collections.synchronizedList` هم **کل compound action** را خودش قفل نمی‌کند؛ مستنداتش می‌گوید Iteration را دستی synchronize کنید.

## ۷.۷ Exception و رها شدن قفل

اگر داخل بلوک synchronized استثنا پرتاب شود، قفل با خروج از بلوک رها می‌شود (bytecode `monitorexit` در مسیر Exception). این برخلاف `Lock.lock()` است که `unlock` را باید در `finally` خودتان بگذارید (فصل ۱۴).

Invariant را قبل از پرتاب درست کنید؛ وگرنه شیء خراب با قفل رهاشده باقی می‌ماند.

## ۷.۸ آزمایش فکری

دو متد: `transfer(from, to, amount)` که اول `synchronized (from)` بعد `synchronized (to)` می‌گیرد. Thread دوم برعکس. این Deadlock کلاسیک است (فصل ۱۱). دانه‌بندی ریز قفل بدون ترتیب قفل، خطرناک‌تر از یک قفل درشت حساب است.

## ۷.۹ جمع‌بندی

`synchronized` Mutual Exclusion + Visibility روی یک Monitor است. قفل را نام ببرید، دانه را کوچک نگه دارید، از قفل کردن `this` عمومی بپرهیزید، و I/O را بیرون بگذارید. Reentrancy نجات می‌دهد و گاهی Invariant میانی را لو می‌دهد.

---

**قبلی:** [۶. sleep و Interrupt](06-sleep-join-interrupt-and-yield.md) · **بعدی:** [۸. wait/notify](08-wait-notify-and-producer-consumer.md)
