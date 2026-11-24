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

# ۵. Transaction در JDBC خام: Commit و Rollback

**هدف یادگیری:** مرز Transaction (تراکنش) را در JDBC خودتان بگذارید: خاموش کردن `autoCommit`، سپس `commit` یا `rollback`، و برگرداندن Connection در وضعیت سالم به استخر.

**پیش‌نیاز:** فصل‌های ۳ و ۴. مفهوم واحد کار در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** دو `INSERT` وابسته را یا هر دو Commit می‌کنید یا هیچ‌کدام، و می‌دانید Exception چک‌شدهٔ `SQLException` خودش Rollback نمی‌کند مگر شما صدا بزنید.

---

## ۵.۱ پیش‌فرض: هر دستور یک تراکنش

اتصال تازهٔ JDBC معمولاً `autoCommit == true` است. هر `executeUpdate` موفق، بلافاصله در سرور Commit می‌شود. برای یک درج تنها این راحت است. برای «سفارش به‌همراه اقلام» خطرناک است: دستور اول دوام یافته و دستور دوم شکست خورده است. حافظهٔ جاوا خبر دارد؛ پایگاه‌داده دیگر خبر ندارد.

تراکنش محلی JDBC یعنی: روی **یک** Connection، چند دستور بین یک آغاز ضمنی و یک `commit` یا `rollback`.

```java
public void place(DataSource ds, long userId, String sku) throws SQLException {
    try (Connection conn = ds.getConnection()) {
        conn.setAutoCommit(false);
        try {
            insertOrder(conn, userId);
            insertItem(conn, sku);
            conn.commit();
        } catch (SQLException ex) {
            conn.rollback();
            throw ex;
        }
    }
}
```

چرخه:

1. Borrow اتصال.
2. `setAutoCommit(false)` — دستور بعدی تراکنش را باز می‌کند (در عمل با اولین SQL).
3. چند Statement روی **همان** `conn`.
4. موفقیت: `commit` — سرور دوام را تأیید می‌کند.
5. شکست: `rollback` — سرور اثر دستورهای باز را دور می‌ریزد.
6. `close` — بازگشت به Pool. استخر خوب، `autoCommit` را به true برمی‌گرداند تا قرض بعدی غافلگیر نشود. روی این رفتار برای HikariCP حساب کنید، ولی کد را طوری بنویسید که مرز تراکنش صریح باشد.

Connection دوم، تراکنش اول را نمی‌بیند تا Commit شود (بسته به Isolation؛ پیش‌فرض PostgreSQL یعنی `READ COMMITTED`).

---

## ۵.۲ Rollback حافظه را عوض نمی‌کند

اگر قبل از درج، شیء `Order` در JVM ساخته‌اید، `rollback` فقط وضعیت سرور را برمی‌گرداند. فیلدهای شیء همان می‌مانند. در JDBC خام Entity مدیریت‌شده نداریم؛ این تفکیک در JPA حیاتی‌تر می‌شود (فصل ۱۴) چون Persistence Context (بافت پایداری) هم وضعیت جداگانه دارد.

اگر `commit` خودش `SQLException` بدهد، نتیجه را مبهم بدانید تا وقتی سرور را نپرسیده‌اید: ممکن است Commit شده باشد و فقط پاسخ گم شده باشد. تکرار کور همان درج، ردیف تکراری می‌سازد مگر قید یکتا داشته باشید.

---

## ۵.۳ Savepoint (نقطهٔ ذخیره) در حد چرخه

`Savepoint sp = conn.setSavepoint("item")` یک نشان داخل همان تراکنش است. `rollback(sp)` اثر بعد از نشان را برمی‌گرداند و تراکنش بیرونی را باز نگه می‌دارد. `commit` هنوز یکی است و در پایان همه‌چیز را با هم قطعی می‌کند. Savepoint تراکنش مستقل تو در تو نیست؛ فصل ۱۲ این را با `NESTED` و `REQUIRES_NEW` در Spring مقایسه می‌کند.

برای واحد کار معمولی، یک commit/rollback کافی است. Savepoint را وقتی بگذارید که شکست یک بخش باید بخش قبلی همان تراکنش را زنده بگذارد و دلیل کسب‌وکارش روشن است.

---

## ۵.۴ Isolation در JDBC خام

`conn.setTransactionIsolation(...)` سطح را برای تراکنش‌های بعدی همان اتصال تنظیم می‌کند. چهار ثابت استاندارد:

| سطح | پدیدهٔ مجاز (خلاصه) |
|-----|----------------------|
| `READ_UNCOMMITTED` | خواندن دادهٔ Commit‌نشده (Dirty Read) |
| `READ_COMMITTED` | فقط دادهٔ Commit‌شده؛ ردیف بین دو خواندن ممکن است عوض شود |
| `REPEATABLE_READ` | ردیف خوانده‌شده در طول تراکنش پایدار می‌ماند |
| `SERIALIZABLE` | سخت‌گیرترین؛ تعارض نوشتن بیشتر می‌شود |

PostgreSQL سطح `READ UNCOMMITTED` را مثل `READ COMMITTED` رفتار می‌کند. سطح واقعی را از مستند سرور بگیرید، نه فقط از نام ثابت جاوا. پدیدهٔ Phantom (ردیف تازه‌ای که در خواندن دوم ظاهر می‌شود) و قفل‌ها در فصل ۱۷ دقیق‌تر می‌شوند.

نگه داشتن Isolation خیلی سخت برای گزارش طولانی، Connection را مدت زیادی قفل‌دار نگه می‌دارد. عمر تراکنش را کوتاه کنید؛ این همان توصیه‌ای است که ظرفیت در معماری بک‌اند هم تکرار می‌کند.

---

## ۵.۵ خطاهایی که مرز را سوراخ می‌کنند

- فراموش کردن `setAutoCommit(false)` و فرض کردن اتمی بودن دو درج.
- صدا زدن `commit` داخل متد کمکی که نمی‌داند تراکنش بزرگ‌تری روی همان Connection باز است.
- گرفتن Connection تازه داخل متد دوم؛ دو تراکنش مستقل ساخته‌اید حتی اگر هر دو `commit` داشته باشند.
- بلعیدن استثنا بدون `rollback`؛ با `autoCommit` خاموش، اتصال ممکن است در وضعیت aborted بماند تا Rollback شود. برگرداندن چنین اتصالی به Pool بدون Rollback، قرض بعدی را خراب می‌کند.

`SQLException` چک‌شده است. کامپایلر شما را مجبور به Rollback نمی‌کند. در Spring این سیاست روی RuntimeException سوار می‌شود (فصل ۸ و ۱۲). تفاوت را همین‌جا ببینید تا Annotation بعدی جادویی نشود. ترجمهٔ Exception در مسیر درخواست [java-backend](../java-backend/00-README.md) است؛ خود مرز تراکنش اینجاست. در [spring-boot](../spring-boot/00-README.md) همین `commit`/`rollback` را `PlatformTransactionManager` صدا می‌زند.

---

## ۵.۶ آزمایش فکری

`insertOrder` داخل خودش `conn.commit()` می‌زند و `insertItem` شکست می‌خورد. وضعیت سفارش چیست؟

پاسخ: سفارش Commit شده است. Rollback بعدی فقط کار بعد از آن Commit را برمی‌گرداند. Commit زودهنگام مرز واحد کار را شکسته است. فقط لایهٔ بیرونی که تراکنش را باز کرده باید Commit کند.

---

## ۵.۷ جمع‌بندی

یک Transaction محلی یعنی چند SQL روی یک Connection بین `setAutoCommit(false)` و `commit` یا `rollback`. پیش‌فرض JDBC اتمی بودن را تضمین نمی‌کند. Rollback ردیف را برمی‌گرداند نه شیء جاوا را. اتصال را فقط بعد از پایان تمیز مرز به استخر برگردانید.

فصل بعد همان Connection را از ساخت فیزیکی به Borrow/Return در HikariCP منتقل می‌کند.

---

[← قبلی](04-sql-injection-and-preparedstatement.md) | [فهرست](00-README.md) | [بعدی →](06-connection-pool-and-hikaricp.md)
