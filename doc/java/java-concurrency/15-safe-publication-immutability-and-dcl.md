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

# ۱۵. Safe Publication، Immutability، `final` و Double-Checked Locking

**هدف یادگیری:** شیء را طوری به Threadهای دیگر نشان دهید که نیمه‌ساخته یا کهنه دیده نشود.

**پیش‌نیاز:** [فصل ۱۴](14-java-memory-model-and-happens-before.md) و [۸](08-volatile-flags-and-safe-publication.md)

**خروجی پایان فصل:** پنج روش Safe Publication را نام می‌برید، فرار `this` را می‌شناسید، و DCL را فقط با `volatile` می‌نویسید.

---

## ۱. Unsafe Publication چیست؟

```java
Holder h; // غیر volatile

void publish() {
    h = new Holder(42); // ممکن است خواننده فیلد داخل Holder را پیش‌فرض ببیند
}
```

بدون HB، Thread دیگر ممکن است Reference را ببیند اما نوشته‌های سازنده را نه. این برای اشیاء Mutable و حتی بعضی فیلدهای غیرfinal فاجعه است.

## ۲. پنج روش انتشار امن (کلاسیک)

1. مقداردهی در Initializer استاتیک؛
2. ذخیره در فیلد `volatile`؛
3. ذخیره در فیلد `final` (با اتمام سازنده و بدون فرار `this`)؛
4. ذخیره پشت قفلی که خواننده هم همان را می‌گیرد؛
5. گذاشتن در ساختار thread-safe مطمئن: `ConcurrentHashMap`، `BlockingQueue`، `AtomicReference`، نتیجهٔ `Future.get`.

## ۳. Immutability عملی

شیء **عملاً Immutable** است اگر:

- همهٔ فیلدها `final` باشند (توصیه)؛
- پس از سازنده جهش نکنند (حتی از طریق اشیاء داخلی Mutable که escape شده‌اند)؛
- `this` در سازنده به Thread دیگر نرسد.

آن‌وقت پس از Safe Publication، خواننده‌ها بدون قفل می‌توانند متدهایش را صدا بزنند. جهش داخلی (مثل `Date` mutable برگشتی) Immutability را می‌شکند — کپی دفاعی بدهید.

## ۴. فرار `this` از سازنده

```java
class Broken {
    static Broken leaked;
    int x;

    Broken() {
        leaked = this; // هنوز x مقدار نگرفته
        x = 1;
    }
}
```

Thread دیگر `leaked.x == 0` می‌بیند. ثبت Listener در سازنده (`eventBus.register(this)`) همین خانواده است. ابتدا شیء را کامل بسازید، بعد publish.

## ۵. Double-Checked Locking (DCL)

الگوی تنبل با هزینهٔ قفل کمتر بعد از Initialize:

```java
private volatile Service instance;

Service get() {
    Service local = instance;
    if (local == null) {
        synchronized (this) {
            local = instance;
            if (local == null) {
                instance = local = new Service();
            }
        }
    }
    return local;
}
```

**بدون `volatile` روی `instance` این الگو در JMM خراب است:** Thread ممکن است Reference غیرnull ببیند و شیء نیمه‌ساخته مصرف کند.

جایگزین ساده‌تر: Holder استاتیک (Initialization-on-demand) یا `enum` singleton.

```java
private static class Holder {
    static final Service INSTANCE = new Service();
}
static Service get() { return Holder.INSTANCE; }
```

## ۶. `final` چه می‌خرد؟

پس از اتمام سازنده، نوشته‌های فیلد `final` (و از طریق آن‌ها، اشیاء به‌درستی ساخته‌شدهٔ دسترس از آن فیلد، با قیود) برای هر Threadی که Reference را بعد از اتمام سازنده می‌بیند پایدارند. این Initialization Safety است.

اگر فیلد `final` به آرایه/لیست Mutable اشاره کند، خانه‌های بعداً عوض‌شده نیازمند همگام‌سازی جدا هستند.

## ۷. انتشار از طریق Thread start و صف

- گذاشتن شیء در فیلد، بعد `t.start()`: Thread جدید سازنده را می‌بیند (HB از start).
- `queue.put(obj)` سپس `take` در Thread دیگر: Javadoc ساختارهای j.u.c HB را تضمین می‌کند.

## ۸. جمع‌بندی

- دیدن Reference ≠ دیدن داخل شیء، مگر مسیر انتشار امن.
- Immutable + `final` + عدم فرار `this` قوی‌ترین جایگزین خیلی از قفل‌های خواندن است.
- DCL فقط با `volatile`.

---

**قبلی:** [۱۴. JMM](14-java-memory-model-and-happens-before.md) · **بعدی:** [۱۶. Synchronizerها](16-synchronizers-latch-barrier-semaphore-phaser.md)
