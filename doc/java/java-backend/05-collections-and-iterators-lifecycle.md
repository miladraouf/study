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

# ۵. Collection و Iterator: از ساخت تا GC

**هدف یادگیری:** چرخهٔ حیات یک Collection (مجموعه) و Iterator (پیمایشگر) را بفهمید؛ تفاوت ساختارهای رایج را از دید عمر عنصر و هزینه ببینید؛ و ConcurrentModification را به مسیر اجرا وصل کنید.

**پیش‌نیاز:** فصل ۴. برای Big O عملیات‌ها → [big-o-complexity](../big-o-complexity/00-README.md).

**خروجی پایان فصل:** برای یک Use Case بک‌اند، Collection مناسب انتخاب می‌کنید و می‌گویید Iterator کی invalid می‌شود.

---

## ۵.۱ Collection خودش یک Object است

```java
List<Order> orders = new ArrayList<>();
orders.add(order);
```

چرخه:

1. خودِ `ArrayList` روی Heap ساخته می‌شود (آرایهٔ داخلی جدا).
2. `add` Reference عنصر را نگه می‌دارد — عنصر Escape می‌کند داخل Collection.
3. تا وقتی List Reachable است، عناصرش هم Reachable می‌مانند (مگر جای دیگری null شود و از List حذف شوند).
4. با Unreachable شدن List، اگر عنصر Reference دیگری نداشته باشد، هر دو کاندید GC می‌شوند.

دام: List را در فیلد Singleton پر کردن بدون حد = نشت.

---

## ۵.۲ انتخاب ساختار از دید چرخهٔ استفاده

| نیاز روزمره | گزینهٔ رایج | نکتهٔ چرخه |
|-------------|-------------|------------|
| لیست مرتب درج انتهایی | `ArrayList` | Resize آرایهٔ داخلی؛ کپی Referenceها |
| درج/حذف وسط زیاد | `LinkedList` (به‌ندرت واقعاً لازم) | Nodeهای زیاد روی Heap |
| یکتایی + Lookup | `HashSet` / `HashMap` | وابسته به `equals`/`hashCode` پایدار |
| ترتیب درج + کلید | `LinkedHashMap` | مناسب Cache سادهٔ LRU با سیاست |
| مرتب‌سازی کلید | `TreeMap` | Comparator باید پایدار بماند |
| صف کار | `ArrayDeque` / `BlockingQueue` | در همزمانی، نوع Concurrent مهم است |

در مسیر Request معمولاً Collection کوتاه‌عمر بسازید؛ Collection بلندعمر را صریح Bound کنید.

---

## ۵.۳ Iterator و Fail-Fast

```java
Iterator<String> it = list.iterator();
while (it.hasNext()) {
    String s = it.next();
    if (s.isEmpty()) {
        it.remove(); // فقط از طریق Iterator — نه list.remove وسط for-each
    }
}
```

چرخهٔ Iterator:

- **ایجاد:** وابسته به وضعیت فعلی Collection (اغلب با `modCount`)
- **استفاده:** `next` / `remove`
- **پایان معتبر:** وقتی پیمایش تمام شود یا Iterator دور انداخته شود
- **Invalid:** اگر Collection از بیرون Structurally تغییر کند → ممکن است `ConcurrentModificationException`

for-each روی Collection در باطن Iterator می‌سازد؛ وسط حلقه `list.add` نکنید.

---

## ۵.۴ Viewها و Wrapperها

`list.subList`، `Collections.unmodifiableList`، `Map.keySet` اغلب **View** هستند نه کپی:

- عمر View به Collection مادر گره خورده
- تغییر مادر روی View اثر می‌گذارد (و برعکس، اگر قابل تغییر باشد)
- برگرداندن View داخلی Entity/Bean بدون کپی دفاعی = نشت Encapsulation

```java
return Collections.unmodifiableList(items); // هنوز به همان عناصر اشاره می‌کند
```

---

## ۵.۵ Collection در مرز API و JPA

- JSON Array ↔ `List` در Binding: عمر DTO تا پایان Request
- `@OneToMany` → `Set`/`List` پشت Proxy: دسترسی خارج از Transaction ممکن است Lazy را بترکاند (فصل ۲۱)
- هرگز Entity Collection را مستقیم به‌عنوان پاسخ API برنگردانید بدون تصمیم صریح برای Lazy/DTO

---

## ۵.۶ همزمانی

`ArrayList` برای اشتراک بین Threadها بدون همگام‌سازی امن نیست. گزینه‌ها:

- Collection را Request-local نگه دارید (بهترین پیش‌فرض)
- `CopyOnWriteArrayList` برای خواندن زیاد/نوشتن کم
- `ConcurrentHashMap` برای Map اشتراکی
- جزئیات → [java-concurrency](../java-concurrency/00-README.md)

---

## ۵.۷ جمع‌بندی

Collection مالک Reference عناصر است؛ Iterator به یک لحظه از ساختار وابسته است. عمر Collection را با نقشش (Request، Cache، Session) هم‌تراز کنید.

فصل بعد: Generic و Type Erasure — چرا `List<String>` در Runtime «پاک» می‌شود.

---

[← قبلی](04-object-lifecycle-and-memory.md) | [فهرست](00-README.md) | [بعدی →](06-generics-and-type-erasure-in-practice.md)
