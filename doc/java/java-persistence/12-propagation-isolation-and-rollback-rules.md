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

# ۱۲. Propagation، Isolation و وضعیت Exception

**هدف یادگیری:** Propagation (انتشار)، Isolation (جداسازی) و قاعدهٔ Rollback را به تعداد Connection و تعداد Transaction واقعی وصل کنید، نه به نام Annotation.

**پیش‌نیاز:** فصل‌های ۵ و ۸. Proxy در [spring-boot](../spring-boot/00-README.md)؛ استثنا در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای یک فراخوانی تو در تو می‌گویید چند تراکنش و چند قرض از Pool ساخته می‌شود، و کدام Exception Commit را نگه می‌دارد.

---

## ۱۲.۱ انتشار یعنی «با تراکنش جاری چه کنم»

پیش‌فرض `Propagation.REQUIRED` است: اگر Thread تراکنش دارد بپیوند، وگرنه بساز. پیوستن یعنی همان Connection و همان Commit نهایی. شکست در متد درونی، اگر استثنا بالا برود، کل واحد کار را Rollback می‌کند.

```java
@Transactional
public void place(OrderRequest req) {
    orders.save(new Order(req.userId()));
    audit.record(req); // REQUIRED → همان تراکنش
}

@Service
public class AuditService {
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void record(OrderRequest req) {
        // Connection دوم، Commit مستقل
    }
}
```

`REQUIRES_NEW` تراکنش بیرونی را معلق می‌کند، Connection دیگری قرض می‌گیرد، کار را Commit یا Rollback می‌کند، اتصال را برمی‌گرداند، بعد بیرونی را ادامه می‌دهد. اگر درونی Commit شده باشد و بیرونی بعداً Rollback شود، رد ممیزی می‌ماند. این گاهی مطلوب است (ثبت شکست) و گاهی شکاف داده.

| Propagation | تراکنش جاری هست | تراکنش جاری نیست |
|-------------|-----------------|------------------|
| `REQUIRED` | می‌پیوندد | جدید |
| `REQUIRES_NEW` | معلق + جدید | جدید |
| `NESTED` | Savepoint اگر بستر پشتیبانی کند | جدید |
| `SUPPORTS` | می‌پیوندد | بدون تراکنش |
| `NOT_SUPPORTED` | معلق، کار بدون تراکنش | بدون تراکنش |
| `MANDATORY` | می‌پیوندد | استثنا |
| `NEVER` | استثنا | بدون تراکنش |

`NESTED` روی JDBC با Savepoint (فصل ۵) شبیه‌سازی می‌شود، نه تراکنش کاملاً مستقل. `REQUIRES_NEW` واقعاً Commit جدا دارد. JPA و برخی درایورها با Savepoint محدودیت دارند؛ اگر Persistence Context واحد باشد، وضعیت Entity بعد از Rollback به Savepoint ممکن است با پایگاه نخواند. برای شروع، `REQUIRES_NEW` را فقط وقتی بگذارید که دوام مستقل را واقعاً می‌خواهید.

همهٔ این‌ها فقط از پشت Proxy دیده می‌شوند. `this.record()` انتشار را اعمال نمی‌کند (فصل ۸ و ۱۸).

---

## ۱۲.۲ چند Connection هم‌زمان

Thread معمول Spring یک تراکنش JDBC فعال دارد و یک Connection به آن گره خورده است. `REQUIRES_NEW` موقتاً دومی را می‌گیرد. پس سقف Pool باید بدترین عمق هم‌پوشانی را تحمل کند، نه فقط تعداد Request.

تراکنش معلق هنوز Connection خودش را تا Resume (ادامه) نگه می‌دارد. دو سرویس `REQUIRES_NEW` تو در تو یعنی دو قرض هم‌زمان روی همان درخواست. این الگوی کمیاب را در اندازهٔ استخر فراموش نکنید (فصل ۶).

`NOT_SUPPORTED` برای کاری است که نباید داخل تراکنش قفل را نگه دارد (مثلاً خواندن پیکربندی از جایی دیگر). اگر داخلش Entity را عوض کنید، Flush تراکنش بیرونی آن تغییر را نمی‌بیند چون Context همان نیست.

---

## ۱۲.۳ Isolation و پدیده‌ها

`Isolation.DEFAULT` یعنی سطح پیش‌فرض پایگاه (در PostgreSQL معمولاً `READ COMMITTED`).

| سطح | Dirty Read | Non-repeatable Read | Phantom |
|-----|------------|---------------------|---------|
| `READ_UNCOMMITTED` | ممکن | ممکن | ممکن |
| `READ_COMMITTED` | نه | ممکن | ممکن |
| `REPEATABLE_READ` | نه | نه (در مدل قفل/MVCC رایج) | بستگی به سرور |
| `SERIALIZABLE` | نه | نه | نه |

Dirty Read (خواندن کثیف): دیدن دادهٔ Commit‌نشدهٔ دیگران. Non-repeatable Read: همان ردیف در دو SELECT داخل یک تراکنش فرق کند چون دیگری Commit کرده. Phantom (شبح): مجموعهٔ ردیف‌های یک شرط در خواندن دوم عضو جدید داشته باشد.

PostgreSQL `READ UNCOMMITTED` را به `READ COMMITTED` ارتقا می‌دهد و با MVCC بسیاری از خواندن‌ها را بدون قفل خواندن طولانی انجام می‌دهد. `SERIALIZABLE` در PostgreSQL مبتنی بر SSI است و ممکن است با خطای serialization تراکنش را مجبور به Retry کند. سطح را در مستند همان نسخهٔ سرور تأیید کنید.

بالا بردن Isolation بدون کوتاه کردن تراکنش، تعارض و قفل را زیاد می‌کند. برای موجودی انبار، اغلب قفل خوش‌بینانه یا `SELECT … FOR UPDATE` هدفمند (فصل ۱۷) از سراسری کردن `SERIALIZABLE` ارزان‌تر است.

```java
@Transactional(isolation = Isolation.REPEATABLE_READ)
public Report build() { /* دو خواندن باید یک تصویر ببینند */ }
```

سطح روی تراکنش تازه اثر می‌گذارد. اگر متد به تراکنش از قبل باز با سطح دیگر بپیوندد، اعلام Isolation متد درونی نادیده می‌ماند یا در برخی نسخه‌ها خطا می‌دهد. سطح را روی همان متدی بگذارید که تراکنش را شروع می‌کند.

---

## ۱۲.۴ قاعدهٔ Rollback

پیش‌فرض Spring: Rollback برای `RuntimeException` و `Error`؛ علامت Rollback‌نشده برای استثنای چک‌شده، یعنی در نهایت Commit اگر کس دیگری مرز را Rollback نکرده باشد.

```java
@Transactional(rollbackFor = BusinessException.class, noRollbackFor = NotFoundException.class)
public void update(long id) throws BusinessException { /* ... */ }
```

`noRollbackFor` خطرناک است: خطا را بلعیده به حساب نیاورید در حالی که نیمی از کارها روی Context کثیف مانده. اگر ادامه می‌دهید، زمینه باید همچنان سازگار باشد.

`setRollbackOnly()` داخل کد، بدون پرتاب استثنا، تراکنش را محکوم به Rollback می‌کند حتی اگر متد عادی برگردد. مفید وقتی لایه‌ای بالاتر استثنا را می‌گیرد. اگر کسی بعداً `commit` را اجباری کند، `UnexpectedRollbackException` می‌آید.

ترجمهٔ `SQLException` به `DataAccessException` (فصل ۷) یعنی خطاهای پایگاه در عمل Rollback می‌سازند. استثنای چک‌شدهٔ دامنه این کار را نمی‌کند مگر `rollbackFor`. تفاوت چک‌شده و زمان‌اجرا در [java-backend](../java-backend/00-README.md) این‌جا اثر داده‌ای پیدا می‌کند.

---

## ۱۲.۵ آزمایش فکری

`place` با `REQUIRED` سفارش را ذخیره می‌کند و `payment.capture()` با `REQUIRES_NEW` را صدا می‌زند. capture Commit می‌شود. بعد `place` اعتبارسنجی را می‌شکند و RuntimeException می‌دهد. پول و سفارش چه وضعی دارند؟

پاسخ: capture دوام یافته؛ سفارش Rollback شده است. دو Connection، دو سرنوشت. اگر هر دو باید با هم بمانند، `REQUIRES_NEW` غلط است. اگر capture بیرونی و غیرقابل‌برگشت است، ثبت وضعیت «ناسازگار، نیاز به جبران» باید خودش طراحی شود، نه اینکه انتظار Rollback جادویی داشته باشید.

---

## ۱۲.۶ جمع‌بندی

`REQUIRED` یک Connection و یک Commit می‌سازد. `REQUIRES_NEW` Connection دوم و دوام مستقل می‌سازد. Isolation پدیدهٔ خواندن را محدود می‌کند و هزینهٔ تعارض را بالا می‌برد. Rollback پیش‌فرض فقط برای استثنای زمان‌اجرا است. قبل از تو در تو کردن تراکنش بپرسید: چند قرض هم‌زمان و کدام Commit باید بماند؟

فصل بعد Persistence Context و لحظهٔ Flush را بین این مرز Commit قرار می‌دهد.

---

[← قبلی](11-lazy-loading-and-lazyinitializationexception.md) | [فهرست](00-README.md) | [بعدی →](13-persistence-context-and-flush.md)
