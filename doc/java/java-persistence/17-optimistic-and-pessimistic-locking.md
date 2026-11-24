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

# ۱۷. Locking خوش‌بینانه و بدبینانه

**هدف یادگیری:** Lost Update (نوشتهٔ گم‌شده) را با Optimistic Lock (قفل خوش‌بینانه) و Pessimistic Lock (قفل بدبینانه) درمان کنید و اثر هر کدام را روی عمر Transaction و Connection ببینید.

**پیش‌نیاز:** فصل‌های ۱۲ و ۱۴. تعارض ظرفیت در [backend-capacity](../../architecture/backend-capacity/00-README.md). ستون فقرات در [java-backend](../java-backend/00-README.md) و ترجمهٔ خطا به HTTP در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** `@Version` را درست نگاشت می‌کنید، `OptimisticLockException` را به Retry یا خطای کاربر ترجمه می‌کنید، و `PESSIMISTIC_WRITE` را با `SELECT … FOR UPDATE` یکی می‌گیرید.

---

## ۱۷.۱ نوشتهٔ گم‌شده بدون قفل

دو تراکنش موجودی را ۱۰ می‌خوانند. هر کدام در حافظه یکی کم می‌کنند و ۹ را می‌نویسند. هر دو Commit می‌شوند. یک فروش گم شده است. سطح `READ COMMITTED` این را منع نمی‌کند؛ هر دو نوشته مجازند چون هنگام نوشتن ردیف را دوباره با شرط نسخه چک نکرده‌اند.

این باگ Isolation به‌تنهایی نیست. یا نسخه می‌خواهید (خوش‌بینانه) یا قفل ردیف تا پایان تراکنش (بدبینانه).

---

## ۱۷.۲ خوش‌بینانه: ستون نسخه

```java
@Entity
public class Stock {
    @Id
    private Long id;

    private int qty;

    @Version
    private long version;

    public void decrement() { this.qty--; }
}
```

هنگام UPDATE، Hibernate شرط `WHERE id = ? AND version = ?` می‌گذارد و نسخه را یکی زیاد می‌کند. اگر ردیف مطابق نباشد، صفر ردیف به‌روز می‌شود و `OptimisticLockException` (اغلب پیچیده در `ObjectOptimisticLockingFailureException` اسپرینگ) پرتاب می‌شود. این استثنای زمان‌اجرا تراکنش را Rollback می‌کند (فصل ۱۲).

چرخه:

1. تراکنش A و B هر دو نسخهٔ ۳ را می‌خوانند. هیچ قفل طولانی نیست؛ Connection را نباید بین خواندن و تصمیم کاربر نگه داشت.
2. A زودتر Commit می‌کند؛ نسخه می‌شود ۴.
3. B هنگام Flush شکست می‌خورد.
4. سرویس B یا به کاربر «دوباره تلاش کنید» می‌دهد، یا در تراکنش تازه موجودیت را از نو می‌خواند و عمل را تکرار می‌کند.

نسخه را از کلاینت بپذیرید فقط اگر همان عدد را در `WHERE` حفظ کنید. اگر API نسخه را نفرستد و شما `find` تازه کنید، تعارض را فقط نسبت به لحظهٔ `find` می‌گیرید نه نسبت به فرم قدیمی کاربر. برای فرم ویرایش، نسخهٔ نمایش‌داده‌شده باید تا UPDATE بماند.

`@Version` روی موجودیت است، نه روی DTO. افزایش نسخه کار شما نیست؛ Flush این کار را می‌کند. دستکاری دستی ستون، تشخیص تعارض را خراب می‌کند.

نوع نسخه: `long` یا `int` عددی ساده است. `Instant` هم ممکن است ولی دانهٔ زمان ممکن است دو تغییر را در یک دقت ساعت یکی کند. عدد یکنواخت پیش‌فرض بهتری است.

---

## ۱۷.۳ بدبینانه: قفل روی Connection

```java
@Lock(LockModeType.PESSIMISTIC_WRITE)
@Query("select s from Stock s where s.id = :id")
Stock lock(long id);
```

معادل رایج PostgreSQL: `SELECT … FOR UPDATE`. ردیف تا Commit یا Rollback قفل می‌ماند. تراکنش دوم روی همان ردیف منتظر می‌ماند یا با `NOWAIT` / `LockTimeout` خطا می‌گیرد.

چون قفل به تراکنش وصل است، Connection باید تا پایان واحد کار قرض بماند. تراکنش بلند به‌اضافهٔ قفل بدبینانه یعنی صف و سپس Deadlock محتمل (فصل ۲۲). فقط دور دستوری بگذارید که باید واقعاً سریال شود، مثل کسر موجودی، نه دور گزارش.

| حالت | وقتی مناسب است | هزینهٔ چرخه |
|------|----------------|-------------|
| خوش‌بینانه | تعارض کم، فاصلهٔ خواندن تا نوشتن زیاد (فرم کاربر) | شکست در Flush؛ Retry |
| `PESSIMISTIC_READ` | جلوگیری از تغییر هم‌زمان؛ پیاده‌سازی سرور متفاوت است | قفل اشتراکی، اگر سرور داشته باشد |
| `PESSIMISTIC_WRITE` | موجودی، شمارهٔ یکتا، صف کوتاه | قفل تا انتهای تراکنش |
| `PESSIMISTIC_FORCE_INCREMENT` | افزایش نسخه حتی اگر ستون داده عوض نشود | قفل به‌اضافهٔ نسخه |

`LockModeType.OPTIMISTIC` هم نسخه را در Commit چک می‌کند حتی اگر Hibernate ستون داده را UPDATE نزند. برای موجودیت نسخه‌دار، `@Version` معمولی اغلب کافی است.

قفل بدبینانه روی ردیف ناموجود رفتار سرور-وابسته دارد. برای «اگر نیست بساز» از قید یکتا و Retry روی برخورد کلید استفاده کنید، نه فقط از `FOR UPDATE`.

---

## ۱۷.۴ Retry و بن‌بست

Retry خوش‌بینانه باید تراکنش تازه باشد: زمینهٔ قبلی بعد از استثنا سالم نیست (فصل ۱۴). حلقهٔ Retry داخل همان `@Transactional` که شکست خورده، Entity کثیف را دوباره می‌فرستد.

```java
public void decrementRetry(long id) {
    for (int i = 0; i < 3; i++) {
        try {
            stockTx.decrementOnce(id); // متد دیگر با @Transactional
            return;
        } catch (ObjectOptimisticLockingFailureException ex) {
            // زمینهٔ شکست‌خورده را ادامه ندهید
        }
    }
    throw new ConflictException(id);
}
```

متد `decrementOnce` باید از بیرون Proxy صدا زده شود (فصل ۸). ترتیب قفل بدبینانه را در همهٔ تراکنش‌ها یکسان کنید (اول id کوچک‌تر) تا Deadlock کم شود. تشخیص در فصل ۲۲ است.

ترجمهٔ این استثنا به HTTP 409 در [spring-boot](../spring-boot/00-README.md) است. معنای داده‌ای‌اش اینجاست: Commit انجام نشده و ردیف متعلق به نویسندهٔ دیگر است. مسیر استثنا در [java-backend](../java-backend/00-README.md) همان Cause زنجیره‌ای است.

---

## ۱۷.۵ آزمایش فکری

کاربر فرم را با version برابر ۷ باز کرده. هم‌زمان فرآیند شبانه همان ردیف را Commit کرده و version شده ۸. کاربر ذخیره می‌کند و API همان بدنه را با version برابر ۷ به `merge` می‌دهد. نتیجه؟

پاسخ: UPDATE با شرط نسخهٔ ۷ صفر ردیف را عوض می‌کند و استثنای خوش‌بینانه می‌آید. اگر نسخه را از بدنه حذف کنید و سرویس دوباره `find` کند، فرآیند شبانه را بی‌صدا بازنویسی می‌کنید. نسخه باید تا شرط نوشتن زنده بماند.

---

## ۱۷.۶ جمع‌بندی

خوش‌بینانه تعارض را در Flush کشف می‌کند و Connection را بین کلیک‌های کاربر نگه نمی‌دارد. بدبینانه ردیف را تا پایان تراکنش روی همان Connection قفل می‌کند. Retry فقط در تراکنش تازه معنی دارد. قفل را کوتاه و به ترتیب ثابت بگیرید.

فصل بعد از رفتار Annotation به داخل Transaction Manager و Proxy می‌رود.

---

[← قبلی](16-nplusone-join-fetch-and-pagination.md) | [فهرست](00-README.md) | [بعدی →](18-spring-transaction-manager-and-proxy-internals.md)
