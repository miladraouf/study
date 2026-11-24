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

# ۱۶. N+1، Join Fetch و Pagination

**هدف یادگیری:** مسئلهٔ N+1 را به‌صورت شمارش SQL روی یک Connection ببینید و تفاوت Join Fetch، EntityGraph، `@BatchSize` و صفحه‌بندی را روی نتیجه و روی حافظه بدانید.

**پیش‌نیاز:** فصل‌های ۱۱ و ۱۵. ظرفیت و تأخیر در [backend-capacity](../../architecture/backend-capacity/00-README.md)؛ لاگ در محیط Boot طبق [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای فهرست ۲۰ سفارش با اقلام، تعداد کوئری هر راه‌حل را پیش‌بینی می‌کنید و می‌دانید چرا `JOIN FETCH` همراه `Pageable` صفحه‌بندی را در حافظه انجام می‌دهد.

---

## ۱۶.۱ N+1 چیست

یک کوئری والد، بعد برای هر والد یک کوئری فرزند:

```text
SELECT * FROM orders LIMIT 20;          -- 1
SELECT * FROM items WHERE order_id = ?; -- تا ۲۰ بار
```

اگر هر دسترسی Lazy به `order.getItems()` داخل حلقه باشد و زمینه باز باشد، ۲۱ رفت‌وبرگشت روی همان Connection تراکنش دارید. استثنا نمی‌آید. تأخیر می‌آید. تراکنش تا پایان حلقه Connection را نگه می‌دارد (فصل ۶ و ۸).

EAGER روی `@ManyToOne` هم شکل وارونه می‌سازد: برای هر قلم یک SELECT سفارش، مگر JOIN شود. N+1 فقط مال `@OneToMany` نیست.

اولین ابزار تشخیص: شمارش SQL در تست، یا `hibernate.generate_statistics`. حدس از روی «احساس کندی» کافی نیست.

---

## ۱۶.۲ Join Fetch

```java
@Query("select distinct o from Order o join fetch o.items where o.userId = :uid")
List<Order> findWithItems(long uid);
```

یک SQL با JOIN هر دو جدول را می‌آورد و مجموعه را پر می‌کند؛ Proxy بی‌کار می‌ماند. `distinct` چون JOIN ردیف والد را تکرار می‌کند و Hibernate باید موجودیت را یکی کند.

هزینه‌ها:

- ردیف شبکه = تعداد اقلام، نه تعداد سفارش. سفارش با هزار قلم، یک پاسخ عظیم است.
- چند `join fetch` هم‌زمان روی چند مجموعه، ضرب کارتزین می‌سازد. بیش از یک مجموعه را در یک کوئری fetch نکنید.
- شرط روی فرزند در JOIN، والد بدون فرزند را حذف می‌کند؛ برای نگه داشتن والد از `left join fetch` استفاده کنید.

EntityGraph همان قصد را روی یک متد Repository اعلام می‌کند (`@EntityGraph(attributePaths = "items")`) بدون اینکه JPQL را عوض کنید. چرخهٔ SQL مشابه است: واکشی در همان بارگذاری، نه در دسترسی بعدی.

---

## ۱۶.۳ صفحه‌بندی و دام حافظه

Spring Data با `Pageable` دو کار می‌کند: `LIMIT/OFFSET` (یا معادل) و یک کوئری `count`. ترکیب با `join fetch` مجموعه:

Hibernate نمی‌تواند حد را درست روی والد اعمال کند در حالی که ردیف‌ها به‌خاطر JOIN تکرار شده‌اند. هشدار معروف (در نسخه‌های اخیر نزدیک به `HHH90003004`) می‌گوید صفحه‌بندی در حافظه اعمال می‌شود: همهٔ ردیف‌های مطابق از پایگاه می‌آیند و بعد در JVM برش می‌خورند. این هم تأخیر است هم حافظهٔ Heap؛ مدل حافظه در [java-backend](../java-backend/00-README.md).

الگوی پایدار دو کوئری:

1. صفحهٔ شناسه‌های والد با `LIMIT` بدون Join مجموعه.
2. `select o from Order o join fetch o.items where o.id in :ids`.

```java
@Query("select o.id from Order o where o.userId = :uid")
List<Long> pageIds(long uid, Pageable pageable);

@Query("select distinct o from Order o join fetch o.items where o.id in :ids")
List<Order> load(Collection<Long> ids);
```

ترتیب `IN` تضمین ترتیب صفحه نیست؛ در جاوا با نقشهٔ id به ترتیب صفحه برگردانید. کوئری count را روی والد بگذارید نه روی JOIN، وگرنه تعداد قلم را به‌جای تعداد سفارش می‌شمارید.

---

## ۱۶.۴ Batch به‌جای N+1 کامل

`@BatchSize(size = 20)` روی مجموعه: به‌جای ۲۰ SELECT تک‌تایی، یک `WHERE order_id IN (…)` وقتی اولین مجموعه مقداردهی می‌شود (و بعد دسته‌های بعدی). هنوز بیش از یک کوئری است، ولی خطی با اندازهٔ دسته است نه با N. وقتی صفحه کوچک و واکشی همیشه لازم نیست، از Join Fetch ارزان‌تر است چون اگر کسی مجموعه را لمس نکند SQL دوم نمی‌آید.

`hibernate.default_batch_fetch_size` همان رفتار را سراسری می‌کند. در Production عدد را با اندازهٔ صفحهٔ API تنظیم کنید.

پروجکشن DTO (فصل ۱۱) وقتی فیلدهای کمی لازم است از هر دو بهتر است: یک SELECT، بدون مدیریت مجموعهٔ Entity، بدون غافلگیری Lazy بعد از Commit.

---

## ۱۶.۵ آزمایش فکری

۲۰ سفارش، هر کدام ۳ قلم. سه سناریو را بشمارید: حلقهٔ Lazy، Join Fetch، BatchSize برابر ۲۰. زمینه تا پایان حلقه باز است.

پاسخ: Lazy = ۱ + ۲۰. Join Fetch = ۱ (با ۶۰ ردیف روی سیم که به ۲۰ Entity جمع می‌شود). BatchSize = ۱ + ۱. اگر بعد از بستن تراکنش حلقه بزنید، Lazy به‌جای N کوئری، N استثنا می‌دهد (فصل ۱۱). شمارش را قبل از انتخاب راه‌حل بنویسید.

---

## ۱۶.۶ جمع‌بندی

N+1 یعنی یک کوئری والد به‌اضافهٔ یک کوئری به ازای هر والد، روی Connection هنوز باز. Join Fetch آن را به یک کوئری تبدیل می‌کند و صفحه‌بندی SQL را می‌شکند. الگوی شناسهٔ صفحه بعد واکشی، حد پایگاه را حفظ می‌کند. Batch تعداد را تقسیم بر اندازهٔ دسته می‌کند. پروجکشن وقتی گراف کامل لازم نیست کوتاه‌ترین چرخه است.

فصل بعد وقتی دو تراکنش یک ردیف را هم‌زمان می‌نویسند، قفل را به همین Connectionها اضافه می‌کند.

---

[← قبلی](15-relationships-ownership-and-cascade.md) | [فهرست](00-README.md) | [بعدی →](17-optimistic-and-pessimistic-locking.md)
