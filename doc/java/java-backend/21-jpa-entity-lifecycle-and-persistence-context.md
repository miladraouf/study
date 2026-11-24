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

# ۲۱. JPA/Hibernate: Entity Lifecycle و Persistence Context

**هدف یادگیری:** حالت‌های Entity (Transient، Managed، Detached، Removed) و نقش Persistence Context را بفهمید؛ Flush و Lazy را به Transaction وصل کنید.

**پیش‌نیاز:** فصل ۲۰. عمق → [java-persistence](../java-persistence/00-README.md).

**خروجی پایان فصل:** علت `LazyInitializationException` را با چرخهٔ Context توضیح می‌دهید و می‌گویید تغییرات Managed کی به SQL تبدیل می‌شوند.

---

## ۲۱.۱ Persistence Context چیست؟

کش سطح اولِ واحد کار: مجموعهٔ Entityهای Managed که Identity Map دارند (یک ردیف DB ↔ یک نمونه در Context).

معمولاً عمر Context ≈ عمر Transaction در Spring.

---

## ۲۱.۲ حالت‌های Entity

```text
new Order()           → Transient
em.persist(order)     → Managed
بعد از Commit/clear   → Detached
em.remove(order)      → Removed (سپس حذف در Flush/Commit)
```

| حالت | در Context؟ | تغییر خودکار به SQL؟ |
|------|-------------|----------------------|
| Transient | خیر | خیر |
| Managed | بله | بله در Flush |
| Detached | خیر | خیر تا merge |
| Removed | بله (تا حذف) | DELETE در Flush |

---

## ۲۱.۳ Flush Lifecycle

```text
تغییر فیلد Entity Managed
  → فقط حافظهٔ JVM تا Flush
  → Flush: تولید SQL
  → Commit: پایانی کردن Tx
```

Flush ممکن است قبل از Query هم برای سازگاری نتایج رخ دهد. پس «هنوز Commit نکردم» به معنی «SQL نرفته» نیست.

---

## ۲۱.۴ Lazy و مرز Context

Association Lazy تا دسترسی واقعی Load می‌شود — و نیاز به Context باز دارد.

```text
Tx Commit → Context بسته
  → بعداً order.getItems().size()
  → LazyInitializationException
```

راه‌حل‌ها: DTO در همان Tx، Fetch Join، `@EntityGraph`، Open-in-View فقط با آگاهی از هزینه‌اش.

---

## ۲۱.۵ جمع‌بندی

JPA شیء را با ردیف هم‌تراز می‌کند داخل Context؛ بیرون Context فقط POJO Detached است. فصل بعد Thread همان Request را می‌بینیم.

---

[← قبلی](20-transactions-boundary-propagation-commit-rollback.md) | [فهرست](00-README.md) | [بعدی →](22-request-thread-blocking-io-and-pools.md)
