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

# ۱۰. Repository و Queryهای روزمره

**هدف یادگیری:** متد Repository را به لحظهٔ اجرای SQL وصل کنید و تفاوت `save`، کوئری مشتق، JPQL و `@Modifying` را روی چرخهٔ Transaction و Entity ببینید.

**پیش‌نیاز:** فصل‌های ۸ و ۹. Beanهای Spring Data در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک متد `find` و یک `save` می‌گویید Connection کی قرض است، شیء برگشتی Managed است یا Detached، و چرا `delete` سفارشی بدون تراکنش شکست می‌خورد.

---

## ۱۰.۱ Repository Facade روی EntityManager است

`JpaRepository` کد SQL را پنهان می‌کند ولی چرخه را حذف نمی‌کند. پیاده‌سازی در زمان اجرا ساخته می‌شود و هر متد، در نبود تراکنش بیرونی، اغلب تراکنش کوتاه خودش را باز می‌کند (بسته به تنظیم Spring Data). برای واحد کار چند repository، مرز را روی سرویس بگذارید (فصل ۸) تا همه به یک Connection بپیوندند.

```java
public interface NoteRepository extends JpaRepository<Note, Long> {
    List<Note> findByBodyContaining(String q);

    @Query("select n from Note n where n.id = :id")
    Optional<Note> findOne(long id);

    @Modifying(clearAutomatically = true)
    @Query("update Note n set n.body = :body where n.id = :id")
    int rename(long id, String body);
}
```

`findByBodyContaining` به یک SQL با پارامتر Bind تبدیل می‌شود (فصل ۴). نام متد قرارداد است؛ اگر نام خاصیت غلط باشد، شکست در Startup است نه در اولین Request.

---

## ۱۰.۲ save و هویت

`SimpleJpaRepository.save` تقریباً این تصمیم را می‌گیرد: اگر Entity جدید است `persist`، وگرنه `merge`. «جدید» با `Persistable.isNew` یا null بودن شناسهٔ شیء جدید (و استراتژی تولید کلید) تعیین می‌شود.

اثر روی چرخه داخل یک `@Transactional` سرویس:

| فراخوانی | حالت Entity بعد از فراخوانی | SQL |
|----------|------------------------------|-----|
| `save` روی شیء بی‌شناسه | Managed | INSERT معمولاً هنگام Flush، یا فوری با `IDENTITY` |
| `save` روی شیء Detached دارای id | نمونهٔ Managed برگشتی؛ نمونهٔ ورودی لزوماً همان نیست | UPDATE اگر کثیف باشد |
| `findById` | Managed تا پایان Persistence Context | SELECT |
| `delete` | Removed | DELETE هنگام Flush |

با `GenerationType.IDENTITY`، Hibernate برای گرفتن کلید اغلب همان لحظه INSERT را Flush می‌کند. «هیچ SQL تا آخر متد اجرا نمی‌شود» همیشه راست نیست. فصل ۱۳ این استثنا را در کنار Flush Mode دقیق می‌کند.

بعد از تمام شدن تراکنش، شیء برگشتی به سرویس و سپس به Controller معمولاً Detached است. دستکاری فیلد بعد از آن، UPDATE نمی‌سازد مگر دوباره به یک Persistence Context وارد شود.

---

## ۱۰.۳ کوئری خواندن

JPQL روی نام Entity و خاصیت جاوا است (`Note` و `body`)، نه الزاماً نام جدول. Native Query روی SQL واقعی است و نگاشت نتیجه به Entity باید صریح باشد. پارامتر `:id` یا `?1` Bind می‌شود.

کوئری داخل تراکنش، نتیجهٔ Entity را Managed می‌کند: اگر همان id را دوباره بخواهید، ممکن است SELECT دوم نیاید (Cache سطح ۱، فصل ۱۹). اگر فیلد را روی نمونهٔ Managed عوض کنید، UPDATE هنگام Flush می‌آید حتی اگر `save` را دوباره صدا نزنید. این غافلگیری روزمره است.

`Optional` خالی یعنی ردیف نیست، نه اینکه Connection شکست خورده باشد. Exceptionهای داده هنوز از نوع `DataAccessException` هستند.

صفحه‌بندی را با `Pageable` همین‌جا بشناسید ولی ترکیبش با Join Fetch را به فصل ۱۶ بسپارید؛ آن ترکیب دام کلاسیک است.

---

## ۱۰.۴ کوئری تغییردهنده

`@Modifying` برای UPDATE/DELETE دسته‌ای در JPQL است. قواعد چرخه:

- باید داخل تراکنش باشد وگرنه `TransactionRequiredException`.
- Persistence Context را دور می‌زند: ردیف در پایگاه عوض می‌شود ولی شیء از قبل Managed ممکن است مقدار کهنه را در حافظه نگه دارد.
- `clearAutomatically = true` زمینه را بعد از اجرا خالی می‌کند تا کهنگی نماند. بدون آن، خواندن بعدی همان Entity در همان تراکنش می‌تواند دادهٔ حافظه را به‌جای پایگاه برگرداند.

این مسیر Bulk است (فصل ۲۰). برای تغییر یک شیء که همین حالا Managed است، عوض کردن فیلد کافی است و کوئری دستی لازم نیست.

---

## ۱۰.۵ مرز با لایهٔ HTTP

برنگرداندن Entity به JSON مستقیم، فقط سلیقهٔ API نیست. Serializer ممکن است به ارتباط Lazy دست بزند وقتی تراکنش تمام شده (فصل ۱۱). DTO بسازید و داخل تراکنش پر کنید. شکل Endpoint در [spring-boot](../spring-boot/00-README.md) است؛ عمر شیء برگشتی را اینجا تعیین می‌کنید.

اگر Repository را در یک Thread پس‌زمینه صدا بزنید، تراکنش Thread درخواست را به ارث نمی‌برد. همگام‌سازی Connection روی Thread است (فصل ۱۸). مدل Thread در [java-backend](../java-backend/00-README.md).

---

## ۱۰.۶ آزمایش فکری

سرویس تراکنشی `note.setBody("x")` را روی نتیجهٔ `findById` صدا می‌زند و `save` نمی‌کند. آیا UPDATE می‌رود؟

پاسخ: بله، اگر شیء Managed بماند تا Flush پایان تراکنش، و فیلد واقعاً عوض شده باشد. `save` مجدد برای نمونهٔ از قبل Managed لازم نیست. اگر تراکنش `readOnly` باشد، این نوشتن را «مجاز و ارزان» فرض نکنید.

---

## ۱۰.۷ جمع‌بندی

Repository محل کوئری روزمره است، نه مرز جادویی اتمی بودن. `save` یعنی persist یا merge. تغییر فیلد Managed تا Flush نوشته می‌شود. `@Modifying` پایگاه را بی‌خبر از حافظه عوض می‌کند و باید زمینه را جدی بگیرید. شیء را بعد از Commit، Detached حساب کنید.

فصل بعد جایی است که دسترسی به ارتباط بعد از پایان همین تراکنش می‌ترکد.

---

[← قبلی](09-jpa-entity-and-basic-mapping.md) | [فهرست](00-README.md) | [بعدی →](11-lazy-loading-and-lazyinitializationexception.md)
