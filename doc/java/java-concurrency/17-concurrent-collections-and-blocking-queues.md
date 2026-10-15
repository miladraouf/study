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

# ۱۷. Concurrent Collection و BlockingQueue

**هدف یادگیری:** ساختار دادهٔ مشترک را از قفل دست‌ساز جدا کنید و Producer/Consumer را با صف بسازید.

**پیش‌نیاز:** [فصل ۳](03-shared-mutable-state-races-and-critical-section.md) و [۱۳](13-executorservice-submitting-tasks.md)

**خروجی پایان فصل:** بین `ConcurrentHashMap`، `CopyOnWriteArrayList`، `Collections.synchronized*` و انواع BlockingQueue انتخاب می‌کنید.

---

## ۱. `HashMap` معمولی تحت همزمانی

چند Thread روی یک `HashMap` بدون همگام‌سازی: Lost Update، دادهٔ فاسد، در پیاده‌سازی‌های قدیمی حتی حلقهٔ بی‌نهایت هنگام resize. این باگ Production کلاسیک است.

`Hashtable` و `Collections.synchronizedMap` کل Map را قفل می‌کنند — درست اما در Contention بد. تکرار (`iterator`) روی synchronizedMap بدون قفل بیرونی fail-fast/نامشخص است.

## ۲. `ConcurrentHashMap`

- خواندن معمولاً بدون قفل سراسری؛ نوشتن روی سطل/گره با CAS.
- Iterator weakly consistent: ConcurrentModificationException نمی‌دهد؛ ممکن است تغییر حین پیمایش را نبیند یا ببیند.
- `size()` تقریبی گران؛ برای منطق کسب‌وکار به آن تکیه نکنید.
- `compute` / `computeIfAbsent` / `merge` اتمی **به‌ازای کلید** (در عمل برای همان key). لامبدا باید کوتاه و بدون قفل معکوس روی همان Map باشد (Deadlock).

```java
map.computeIfAbsent(id, this::loadFromDb);
```

مقدار `null` به‌عنوان value مجاز نیست.

ترکیب چند کلید اتمی نیست: «از A بردار و به B بگذار» نیاز به طراحی دیگر دارد.

## ۳. `CopyOnWriteArrayList` / `CopyOnWriteArraySet`

هر جهش یک کپی از آرایه می‌سازد. Iterator روی snapshot پایدار است. مناسب: Listenerها که زیاد خوانده و کم عوض می‌شوند. نامناسب: لیست کاری که دائم add/remove می‌شود.

## ۴. صف‌های Blocking — الگوی طلایی Producer/Consumer

```java
BlockingQueue<Job> q = new ArrayBlockingQueue<>(256);

// producer
q.put(job);      // اگر پر باشد منتظر می‌ماند

// consumer
Job j = q.take(); // اگر خالی باشد منتظر می‌ماند
```

| نوع | ویژگی |
|-----|--------|
| `ArrayBlockingQueue` | کران‌دار، آرایه، یک/دو قفل بسته به نسخه |
| `LinkedBlockingQueue` | اختیاری کران‌دار؛ پیش‌فرض ظرفیت `Integer.MAX_VALUE` ≈ نامحدود |
| `SynchronousQueue` | ظرفیت صفر؛ hand-off مستقیم؛ قلب `CachedThreadPool` |
| `PriorityBlockingQueue` | اولویت؛ بدون کران |
| `DelayQueue` | عنصر وقتی Delay تمام شد قابل take |
| `LinkedTransferQueue` | transfer فوری در صورت وجود مصرف‌کننده |

**صف کران‌دار = Backpressure.** صف بی‌کران = بافر حافظه تا OOM.

`offer` بدون انتظار false برمی‌گرداند؛ `poll` خالی → null؛ `put`/`take` مسدود می‌شوند.

## ۵. `ConcurrentLinkedQueue`

غیرمسدود، lock-free، بدون take مسدود. برای وقتی خودتان Coordination دارید. برای Worker معمولاً BlockingQueue بهتر است.

## ۶. `ConcurrentSkipListMap` / `Set`

ترتیب کلید، Concurrent. گران‌تر از CHM؛ وقتی ترتیب/range لازم است.

## ۷. دام Iteration و Compound Action

```java
if (!list.contains(x)) list.add(x); // روی CopyOnWrite یا CHM هم Race منطقی
```

از متدهای اتمی خود ساختار استفاده کنید، یا یک قفل جدا برای Invariant چندساختار.

`for (K k : map.keySet()) map.remove(k)` ممکن است روی بعضی ساختارها مجاز باشد؛ روی بقیه نه. Javadoc همان کلاس را بخوانید.

## ۸. انتخاب سریع

| نیاز | انتخاب |
|------|--------|
| Cache id→obj | `ConcurrentHashMap` |
| فهرست Listener | `CopyOnWriteArrayList` |
| کار بین Threadها | `ArrayBlockingQueue` کران‌دار |
| Map همگام قدیمی | فقط برای کد میراث؛ به CHM مهاجرت کنید |

## ۹. جمع‌بندی

- Collection همزمان ≠ «هر ترکیبی از متدها اتمی است».
- صف کران‌دار ستون فقرات سرویس‌های پایدار است.

---

**قبلی:** [۱۶. Synchronizerها](16-synchronizers-latch-barrier-semaphore-phaser.md) · **بعدی:** [۱۸. Deadlock](18-deadlock-livelock-starvation.md)
