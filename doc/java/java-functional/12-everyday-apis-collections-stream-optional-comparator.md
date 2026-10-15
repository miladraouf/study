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

# ۱۲. اتصال به APIهای روزمره: Collection، Stream، Optional، Comparator

**هدف یادگیری:** ببینید تایپ‌های `java.util.function` دقیقاً کجای JDK روزمره می‌نشینند و الگوهای درست استفاده را تمرین کنید.

**پیش‌نیاز:** فصل‌های ۵–۹.

**خروجی پایان فصل:** می‌توانید `removeIf`, `compute*`, `Optional.map`, `Comparator.comparing` و یک Pipeline Stream ساده را با تایپ درست بخوانید و بنویسید.

---

## ۱. Collection و Map

| متد | تایپ تابعی |
|-----|------------|
| `Iterable.forEach` | `Consumer<? super T>` |
| `Collection.removeIf` | `Predicate<? super E>` |
| `List.replaceAll` | `UnaryOperator<E>` |
| `Map.forEach` | `BiConsumer<? super K, ? super V>` |
| `Map.compute` | `BiFunction<? super K, ? super V, ? extends V>` |
| `Map.computeIfAbsent` | `Function<? super K, ? extends V>` |
| `Map.merge` | `BiFunction<? super V, ? super V, ? extends V>` |

```java
map.computeIfAbsent(userId, id -> new ArrayList<>()).add(order);
map.merge(sku, qty, Integer::sum);
list.removeIf(Order::isCancelled);
list.replaceAll(String::strip);
```

## ۲. Optional

| متد | تایپ |
|-----|------|
| `map` | `Function<? super T, ? extends U>` |
| `flatMap` | `Function<? super T, ? extends Optional<? extends U>>` |
| `filter` | `Predicate<? super T>` |
| `ifPresent` | `Consumer<? super T>` |
| `ifPresentOrElse` | `Consumer` + `Runnable` |
| `orElseGet` | `Supplier<? extends T>` |
| `orElseThrow` | `Supplier<? extends X>` |

```java
String email = findUser(id)
        .map(User::profile)
        .map(Profile::email)
        .filter(e -> e.contains("@"))
        .orElseGet(() -> "nobody@example.com");
```

دام: `optional.map(f).orElse(null)` را با زنجیرهٔ null قدیمی قاطی نکنید؛ اگر به null معنادار نیاز دارید صریح باشید.

## ۳. Stream (حد مصرف‌کننده)

این فصل Stream را کامل آموزش نمی‌دهد؛ فقط اتصال به FI:

```java
List<String> emails = users.stream()
        .filter(User::isActive)          // Predicate
        .map(User::email)                // Function
        .map(String::toLowerCase)        // Function / UnaryOperator
        .distinct()
        .sorted(Comparator.naturalOrder())
        .toList();

users.stream().forEach(audit::seen);     // Consumer — ترجیحاً برای اثر جانبی؛ برای ساخت Collection از Collector
```

`reduce`, `collect`, `anyMatch` همگی روی Predicate / BinaryOperator / … سوارند.

## ۴. Comparator به‌عنوان Functional Interface

`Comparator<T>` یک SAM است (`compare`) با Default Methodهای غنی:

```java
Comparator<User> byLast = Comparator.comparing(User::lastName);
Comparator<User> byLastThenAge =
        byLast.thenComparingInt(User::age);
Comparator<User> byLastDesc =
        byLast.reversed();
Comparator<User> nullsLast =
        Comparator.comparing(User::nickname, Comparator.nullsLast(String::compareToIgnoreCase));
```

`comparing` یک `Function<? super T, ? extends U>` می‌گیرد — پل مستقیم به Method Referenceهای Getter.

## ۵. `Comparator` در برابر `Comparable`

- `Comparable` = «من خودم ترتیب طبیعیم را بلدم» (`compareTo`)؛
- `Comparator` = «ترتیب بیرونی / جایگزین».

برای Lambda معمولاً `Comparator` را می‌سازید نه اینکه `Comparable` را با Lambda پیاده کنید.

## ۶. الگوی خوانا در سرویس

```java
public List<OrderView> listOpen(AccountId id) {
    return orderRepo.findByAccount(id).stream()
            .filter(OrderRules.OPEN)
            .sorted(OrderRules.BY_CREATED_DESC)
            .map(OrderMapper::toView)
            .toList();
}
```

منطق دامنه را در ثابت‌های `Predicate` / `Comparator` نام‌دار نگه دارید تا کنترلر لاغر بماند.

## ۷. جمع‌بندی

- تقریباً هر API مدرن JDK یک گوشه به `java.util.function` بند است.
- Optional برای نبود مقدار؛ Stream برای مجموعه؛ Comparator برای ترتیب — همه با همان واژگان.
- اثر جانبی را در `forEach`/`ifPresent` متمرکز کنید؛ تبدیل را در `map`.

---

**قبلی:** [۱۱. سفارشی](11-custom-functional-interfaces.md) · **بعدی:** [۱۳. دام‌ها و عیب‌یابی](13-pitfalls-readability-and-debugging.md)
