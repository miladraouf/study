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

# ۹. `volatile`، Publication امن و Immutability

**هدف یادگیری:** بفهمید `volatile` چه می‌دهد و چه نمی‌دهد، شیء را چطور بدون Data Race منتشر کنید، و Immutability را به‌عنوان استراتژی Thread-safety به کار ببرید.

**پیش‌نیاز:** [فصل ۷](07-synchronized-monitors-and-intrinsic-locks.md)؛ Visibility مقدماتی از [فصل ۵](05-shared-state-races-and-visibility-intro.md)

**خروجی پایان فصل:** یک پرچم توقف `volatile` می‌نویسید؛ می‌گویید چرا `volatile int` برای `++` کافی نیست؛ و یک Holder Immutable را با Publication امن نشان می‌دهید.

---

## ۹.۱ `volatile` چه تضمینی دارد؟

خواندن یک فیلد `volatile` آخرین نوشتن روی **همان** فیلد را (طبق JMM) می‌بیند. نوشتن volatile با خواندن بعدی همان متغیر Happens-Before می‌سازد و Reorder اطراف آن محدود می‌شود.

مناسب برای:

- پرچم‌های `boolean` (شروع/توقف) وقتی عملیات مرکب لازم نیست؛
- انتشار Reference به یک شیء **بعد از ساخت کامل** (الگوی ساده).

```java
private volatile boolean shutdown;

public void requestShutdown() {
    shutdown = true;
}

public void run() {
    while (!shutdown) {
        work();
    }
}
```

اینجا Mutual Exclusion نداریم؛ فقط Visibility پرچم. اگر `work` خودش دادهٔ مشترک دارد، هنوز قفل لازم است.

## ۹.۲ `volatile` چه چیزی نیست؟

- `++` روی `volatile int` اتمی نیست (خواندن و نوشتن جدا).
- Check-then-act اتمی نمی‌شود: `if (v == 0) v = 1` دو Thread هر دو وارد می‌شوند.
- جایگزین قفل برای Invariant چندفیلدی نیست: دو فیلد volatile جدا، Snapshot سازگار تضمین نمی‌کنند مگر الگوی دقیق (مثلاً یک Reference به شیء Immutable که هر دو فیلد را با هم دارد).

برای شمارنده: `AtomicInteger` یا `synchronized` یا `LongAdder` (فصل ۱۷).

## ۹.۳ Publication یعنی چه؟

Publication (انتشار) یعنی Reference یک شیء از Thread سازنده به Thread دیگر برسد: فیلد استاتیک، صف، فیلد نمونه، ثبت در Map مشترک، …

**Unsafe Publication:**

```java
static Holder holder;

// Thread A
holder = new Holder(42); // ممکن است Thread B فیلدهای نیمه‌مقداردهی را ببیند

// Thread B
if (holder != null) {
    holder.assertSanity(); // ممکن است مقدار پیش‌فرض 0 ببیند نه 42
}
```

بدون قفل/`volatile`/final درست، JMM اجازه می‌دهد B Reference را ببیند ولی نوشته‌های سازنده را نه.

## ۹.۴ Publication امن — راه‌های رایج

1. مقداردهی در Initializer استاتیک (`static Holder H = new Holder(42)` — کلاس با قفل کلاس‌لودر Initialize می‌شود).
2. ذخیره در فیلد `volatile`.
3. ذخیره داخل `synchronized` / `ConcurrentHashMap` / BlockingQueue (آن ساختار HB دارد).
4. فیلدهای `final` در سازنده + انتشار **بعد از** اتمام سازنده (Safe Publication برای همان فیلدهای final).

```java
public final class Holder {
    private final int n; // final کمک می‌کند بعد از اتمام سازنده پایدار دیده شود

    public Holder(int n) {
        this.n = n;
    }
}
```

`this` را در سازنده به Thread دیگر ندهید (`inner class` فرار، ثبت Listener، `start` روی `this`) — Escape قبل از اتمام سازنده، حتی `final` را خراب می‌کند.

## ۹.۵ Immutability عملی

شیء Immutable:

- همهٔ فیلدها `final`؛
- وضعیت بعد از سازنده عوض نمی‌شود؛
- هیچ Reference داخلی mutable بدون دفاعی کپی بیرون نمی‌رود؛
- `this` در سازنده Escape نمی‌کند.

```java
public final class Money {
    private final long cents;

    public Money(long cents) {
        this.cents = cents;
    }

    public Money plus(Money other) {
        return new Money(this.cents + other.cents);
    }
}
```

اشتراک خواندنی بین Threadها بدون قفل امن است **اگر Publication امن باشد**. به‌روزرسانی یعنی شیء جدید + جاگذاری اتمی Reference (`volatile` یا AtomicReference یا زیر قفل).

Immutable ≠ هر کلاس با Getter بدون Setter. اگر Getter یک `List` داخلی برگرداند که Caller `add` می‌کند، Immutable نیست.

## ۹.۶ الگوی «Volatile Bean» ضعیف است

چند فیلد `volatile` جدا در یک Bean «تقریباً thread-safe» نیست؛ خواننده می‌تواند `name` جدید و `age` قدیم ببیند. برای Snapshot سازگار: یک Record/Holder Immutable و یک Reference volatile به آن.

## ۹.۷ Double-Checked Locking (اشاره)

Singleton تنبل با DCL فقط اگر فیلد instance `volatile` باشد درست است. بدون `volatile` همان Unsafe Publication است. در کد جدید اغلب `enum` Singleton یا Holder استاتیک ساده‌تر و صحیح‌تر است. جزئیات JMM در فصل ۱۹.

## ۹.۸ جمع‌بندی

`volatile` = Visibility و Ordering برای آن متغیر، نه اتمی بودن عملیات مرکب. Publication باید امن باشد وگرنه شیء درست هم خراب دیده می‌شود. Immutability + انتشار امن قوی‌ترین الگوی کم‌قفل است.

---

**قبلی:** [۸. wait/notify](08-wait-notify-and-producer-consumer.md) · **بعدی:** [۱۰. Exception و ThreadLocal](10-uncaught-exceptions-and-threadlocal-basics.md)
