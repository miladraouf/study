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

# ۱۱. دام‌های Lazy و LazyInitializationException

**هدف یادگیری:** Lazy Loading (بارگذاری تنبل) را به عمر Persistence Context وصل کنید و `LazyInitializationException` را به‌عنوان «دسترسی بعد از برگرداندن Connection» تشخیص دهید، نه به‌عنوان باگ تصادفی Hibernate.

**پیش‌نیاز:** فصل‌های ۸ و ۱۰. سریال‌سازی پاسخ در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** سه راه درست (تراکنش تا نقطهٔ خواندن، Join Fetch، DTO) را از Open Session in View جدا می‌کنید و می‌دانید کدام Connection را طولانی‌تر نگه می‌دارد.

---

## ۱۱.۱ Proxy یعنی «هنوز SQL نزده‌ام»

ارتباط مجموعه‌ای در JPA پیش‌فرض Lazy است (`@OneToMany`، `@ManyToMany`). `@ManyToOne` و `@OneToOne` در مشخصات JPA پیش‌فرض EAGER (فوری) هستند. Hibernate به این پیش‌فرض‌ها احترام می‌گذارد. EAGER یعنی با بار شدن والد، فرزند هم در همان چرخهٔ بارگذاری می‌آید — گاهی با JOIN، گاهی با SELECT اضافه.

Lazy یعنی فیلد در واقع یک Proxy (نماینده) است. اولین دسترسی به وضعیت واقعی، اگر Persistence Context باز باشد، SELECT می‌زند و Connection تراکنش جاری را به کار می‌گیرد. اگر زمینه بسته باشد، دسترسی `LazyInitializationException` می‌دهد.

```java
@Entity
public class Order {
    @Id
    @GeneratedValue
    private Long id;

    @OneToMany(mappedBy = "order")
    private List<Item> items = new ArrayList<>();

    public List<Item> getItems() { return items; }
}
```

```java
@Transactional(readOnly = true)
public Order load(long id) {
    return orders.findById(id).orElseThrow();
} // با بازگشت، تراکنش Commit و Session بسته می‌شود

// در Controller، بیرون تراکنش:
order.getItems().size(); // LazyInitializationException
```

چرخهٔ خطا:

1. `findById` فقط ردیف سفارش را می‌آورد (مجموعهٔ items یک Proxy است).
2. متد سرویس تمام می‌شود؛ Commit/بستن زمینه؛ Connection به Pool برمی‌گردد.
3. Jackson یا کد شما `getItems()` را صدا می‌زند.
4. Proxy به Session بسته برمی‌خورد.

این استثنا RuntimeException است. اگر هنوز داخل تراکنش بودید، همان تراکنش Rollback می‌شد. وقتی بیرون است، نوشته‌ای Rollback نمی‌شود چون تراکنش قبلاً تمام شده؛ درخواست HTTP خطا می‌شود. مسیر این Exception در [java-backend](../java-backend/00-README.md) مثل بقیهٔ استثناهای لایهٔ Service/View است.

---

## ۱۱.۲ سه علاج که چرخه را صادق نگه می‌دارند

**خواندن داخل همان تراکنش.** اگر سرویس DTO را خودش پر کند، دسترسی به `items` قبل از بسته شدن زمینه است و SELECT اضافه همان Connection را استفاده می‌کند. برای گراف کوچک قابل قبول است. برای گراف بزرگ، تعداد SQL را در فصل ۱۶ بشمارید (N+1).

**Join Fetch یا EntityGraph.** داده را در همان SELECT اولیه بیاورید تا Proxy لازم نشود. هزینه: ردیف پهن‌تر و دام صفحه‌بندی (فصل ۱۶).

**DTO داخل تراکنش.** فقط فیلدهای لازم را در JPQL به سازندهٔ DTO بدهید. بعد از متد، هیچ Proxyای زنده نیست و Connection برگشته است. این برای API بهترین پیش‌فرض است.

```java
public record OrderView(Long id, int itemCount) {}

@Query("""
    select new com.example.OrderView(o.id, count(i))
    from Order o left join o.items i
    where o.id = :id
    group by o.id
    """)
OrderView view(long id);
```

پروژکشن، Entity مدیریت‌شده برنمی‌گرداند؛ تغییر فیلد روی `record` اثری در Flush ندارد. این را آگاهانه انتخاب کنید.

---

## ۱۱.۳ Open Session in View

`spring.jpa.open-in-view` در Spring Boot پیش‌فرض true است: یک Session در طول رندر View باز می‌ماند تا Lazy در لایهٔ وب هم کار کند. اثر چرخه: Connection (یا Session و در نتیجه اغلب اتصال) تا پایان نوشتن پاسخ نگه داشته می‌شود، حتی وقتی منطق کسب‌وکار تمام شده است.

علامت: استخر زود تمام می‌شود در حالی که «فقط JSON می‌سازیم». درمان محصول معمولاً خاموش کردن آن و بار کردن صریح داده در سرویس است. خاموش کردن بدون اصلاح کوئری، `LazyInitializationException` را برمی‌گرداند؛ این بازگشت باگ جدید نیست، نمایان شدن مرز واقعی است. تنظیم در [spring-boot](../spring-boot/00-README.md) کنار بقیهٔ خواص JPA است.

`enable_lazy_load_no_trans` در Hibernate (بار Lazy بدون تراکنش با Connection لحظه‌ای) را روشن نکنید. هر دسترسی یک قرض کوتاه و unordered می‌سازد و N+1 را قشنگ‌تر پنهان می‌کند.

---

## ۱۱.۴ دام‌های مجاور

- `Hibernate.initialize(order.getItems())` داخل تراکنش مجموعه را پر می‌کند. بیرون تراکنش همان استثنا را می‌دهد.
- EAGER روی `@OneToMany` گراف را در هر بارگذاری پدر می‌کشد، حتی وقتی API فقط نام سفارش را می‌خواهد. Lazy به‌اضافهٔ واکشی صریح قابل‌کنترل‌تر است.
- مقایسهٔ Proxy با `==` یا لمس `getClass()` گاهی Proxy را مقداردهی نمی‌کند، ولی `size()` و سریال‌سازی مقداردهی می‌کند. تست را با دسترسی واقعی بنویسید.
- Mapperهایی که همهٔ Getterها را بازتابی صدا می‌زنند، Lazy را بی‌صدا شلیک می‌کنند.

---

## ۱۱.۵ آزمایش فکری

Open Session in View روشن است و استثنا نمی‌بینید، ولی HikariCP زیر بار کم Timeout می‌دهد. لاگ SQL برای هر سفارش یک SELECT اقلام نشان می‌دهد، هنگام نوشتن JSON.

پاسخ: Lazy در لایهٔ وب و روی Connection هنوز قرضی اجرا می‌شود. مرز تراکنش منطقی تمام شده ولی عمر اتصال تا آخر پاسخ کش آمده است. DTO یا Join Fetch داخل سرویس، و سپس بستن زودتر Session، قرض را کوتاه می‌کند.

---

## ۱۱.۶ جمع‌بندی

Lazy یعنی SQL به اولین دسترسی موکول شده و آن دسترسی فقط با Persistence Context زنده ممکن است. استثنای معروف یعنی Connection/Session قبلاً برگشته است. داده را داخل تراکنش کامل کنید یا پروجکشن بدهید. باز گذاشتن Session تا پایان View، نشت ظرفیت استخر است نه راه‌حل دامنه.

فصل بعد انتشار، Isolation و قواعد Rollback را از سطح روزمره به سطح کنترل‌شده می‌برد.

---

[← قبلی](10-repositories-and-everyday-queries.md) | [فهرست](00-README.md) | [بعدی →](12-propagation-isolation-and-rollback-rules.md)
