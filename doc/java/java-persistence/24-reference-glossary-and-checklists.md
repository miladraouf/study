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

# ۲۴. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** چرخهٔ لایهٔ داده را در چند چک‌لیست جمع کنید و هر واژه را به همان شیئی وصل کنید که قرض می‌شود، تخلیه می‌شود، یا برمی‌گردد.

**پیش‌نیاز:** مسیر مجموعه، یا این صفحه به‌عنوان برگهٔ حادثه. نقشهٔ فصل‌ها در [فهرست](00-README.md). ستون فقرات بک‌اند در [java-backend](../java-backend/00-README.md). سیم‌کشی Boot و Proxy در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** یک PR داده یا یک حادثهٔ استخر را با این فهرست لایه‌بندی می‌کنید و می‌دانید کدام فصل جزئیات را دارد.

---

## ۲۴.۱ چرخه در یک نگاه

```text
متد public روی Proxy
  → TransactionInterceptor
  → PlatformTransactionManager.getTransaction
  → Borrow از HikariCP و گره به ThreadLocal
  → Persistence Context (سطح ۱)
  → SQL: Query / Flush / Batch
  → commit یا rollback
  → Return اتصال
```

سه پرسش ثابت: الان کدام Transaction باز است؟ Entity در کدام حالت است؟ Connection کی برمی‌گردد؟ اگر یکی را نتوانید نشان دهید، بقیهٔ بهینه‌سازی حدس است.

---

## ۲۴.۲ واژه‌نامه

| واژه | معنی در این مجموعه |
|------|---------------------|
| Driver | پیاده‌سازی پروتکل پایگاه پشت JDBC |
| DataSource | کارخانهٔ Connection؛ در تولید همان استخر |
| Connection | نشست سرور؛ واحد قرض از Pool |
| Pool / HikariCP | مجموعهٔ اتصال آماده؛ `close` یعنی Return |
| Transaction | واحد اتمی روی یک Connection؛ Commit یا Rollback |
| Isolation | میزان دیدن نوشتهٔ دیگران؛ به‌تنهایی جلوی Lost Update را نمی‌گیرد |
| Propagation | تصمیم پیوستن یا ساختن تراکنش تازه، فقط اگر Proxy در مسیر باشد |
| Persistence Context | نقشهٔ هویت Managed داخل یک تراکنش؛ همان Cache سطح ۱ |
| Flush | فرستادن کثیفی حافظه به SQL؛ هنوز Commit نیست |
| Transient / Managed / Detached / Removed | چهار حالت عمر Entity نسبت به زمینه |
| Lazy | بارگذاری به‌تعویق؛ بیرون از Session می‌شود `LazyInitializationException` |
| N+1 | یک کوئری والد به‌اضافهٔ یک کوئری به ازای هر والد |
| `@Version` | قفل خوش‌بینانه؛ تعارض در Flush |
| `PESSIMISTIC_WRITE` | قفل ردیف تا پایان همان تراکنش (`FOR UPDATE`) |
| Cache سطح ۲ | ناحیهٔ مشترک بین تراکنش‌های یک فرآیند؛ بین Podها پیش‌فرض مشترک نیست |
| JDBC Batch | چند جملهٔ هم‌شکل در یک رفت‌وبرگشت |
| Bulk | UPDATE/DELETE مستقیم که زمینه را خبر نمی‌کند |
| Migration | فایل نسخه‌دار طرح؛ تاریخچه در Flyway یا Liquibase |
| Leak | اتصال بعد از پایان کار منطقی هنوز قرض است |
| Deadlock | چرخهٔ قفل؛ قربانی با SQLState برابر `40P01` |

«JPA ذخیره کرد» یکی از این سه لحظه است: فقط فیلد جاوا عوض شده، Flush شده، یا Commit شده. این سه را جدا نام ببرید (فصل ۱۳ و ۱۸).

---

## ۲۴.۳ چک‌لیست مرز تراکنش

- متد public سرویس از بیرون Bean صدا زده شده، نه با `this` و نه با `new`.
- یک واحد کار کسب‌وکار یک تراکنش است. دو Repository که باید اتمی باشند زیر دو تراکنش جدا نیستند.
- `REQUIRES_NEW` را فقط وقتی قطعی بدانید که Borrow دوم را در متریک دیده‌اید.
- داخل تراکنش فراخوانی HTTP، فایل شبکه‌ای، یا انتظار طولانی نیست.
- `readOnly` روی مسیر گزارش است و با یک نوشتن اشتباهی آزمایش شده.
- استثنای زمان‌اجرا Rollback می‌کند. استثنای چک‌شده را اگر باید برگرداند، در `rollbackFor` آورده‌اید (فصل ۱۲).
- بعد از Rollback، نمونهٔ جاوا را در تراکنش جدید ادامه نمی‌دهید (فصل ۱۴).
- Retry قفل خوش‌بینانه یا بن‌بست، تراکنش تازه است و سقف دارد.

---

## ۲۴.۴ چک‌لیست Entity و کوئری

- حالت موجودیت را قبل از `persist` یا `merge` نام می‌برید.
- مالک رابطه همان جایی است که کلید خارجی نوشته می‌شود (فصل ۱۵).
- مجموعهٔ Lazy را یا در همان تراکنش با Join Fetch، EntityGraph یا Batch پر می‌کنید، یا پروجکشن می‌دهید.
- `JOIN FETCH` همراه صفحه‌بندی را با الگوی شناسهٔ صفحه عوض کرده‌اید (فصل ۱۶).
- `@Version` روی موجودیتی است که فرم کاربر یا هم‌زمانی نوشته دارد. Bulk همان نسخه را در `WHERE` دارد.
- حلقهٔ بزرگ `flush` و `clear` دارد، یا Bulk است. `IDENTITY` را برای درج دسته‌ای انتخاب نکرده‌اید (فصل ۲۰).
- کش سطح ۲ فقط برای دادهٔ کم‌تغییر است و مسیر ابطال، از جمله SQL مهاجرت، روشن است (فصل ۱۹).

---

## ۲۴.۵ چک‌لیست تولید و حادثه

- `ddl-auto` برابر `validate` یا `none` است و طرح فقط از مهاجرت می‌آید.
- فایل `V` که یک بار موفق ثبت شده ویرایش نشده است. تغییر جدید نسخهٔ بعد است (فصل ۲۱).
- مجموع `maximumPoolSize` نمونه‌ها از `max_connections` کمتر است.
- `leakDetectionThreshold` کمی بالاتر از کندترین تراکنش مجاز است.
- Timeout قرض را با `pg_stat_activity` خوانده‌اید: فعال، `idle in transaction`، یا `Lock`.
- `40P01` را بی‌سقف Retry نکرده‌اید و ترتیب قفل ثابت است (فصل ۲۲).
- `55P03` را بن‌بست ننامیده‌اید. آن انتظار قفل است.
- Stream و اسکرول داخل try-with-resources و داخل تراکنش بسته شده‌اند.
- ایندکس و `ALTER` سنگین را با مدت قفل طرح اندازه گرفته‌اید.

| SQLState | خوانش | فصل |
|----------|--------|-----|
| `40P01` | بن‌بست؛ یک طرف Rollback شده | ۱۷ و ۲۲ |
| `55P03` | `lock_timeout`؛ الزاماً چرخه نیست | ۲۲ |
| `40001` | شکست سریال‌سازی؛ Retry کل تراکنش | ۱۲ و ۲۲ |
| `23505` | برخورد یکتا؛ گاهی جایگزین قفل روی ردیف ناموجود | ۱۷ |

---

## ۲۴.۶ از علامت به فصل

| اگر این را می‌بینید | بروید به |
|---------------------|----------|
| `LazyInitializationException` | [۱۱](11-lazy-loading-and-lazyinitializationexception.md) |
| N کوئری در یک درخواست فهرست | [۱۶](16-nplusone-join-fetch-and-pagination.md) |
| موجودی گم‌شده بدون خطا | [۱۷](17-optimistic-and-pessimistic-locking.md) |
| `REQUIRES_NEW` اثر ندارد | [۱۸](18-spring-transaction-manager-and-proxy-internals.md) |
| مقدار کهنه بعد از SQL دستی | [۱۹](19-first-and-second-level-cache.md) |
| درج انبوه کند و حافظه بالا | [۲۰](20-batch-bulk-and-write-performance.md) |
| شکست checksum موقع استارت | [۲۱](21-schema-migration-flyway-liquibase.md) |
| استخر پر، CPU پایگاه بیکار | [۶](06-connection-pool-and-hikaricp.md) و [۲۲](22-production-diagnostics-leaks-and-deadlocks.md) |

آزمایش تکرار همین ردیف‌ها در [۲۳](23-hands-on-labs-and-expert-projects.md) است.

---

## ۲۴.۷ جمع‌بندی مسیر

لایهٔ داده در جاوا همیشه به یک Connection داخل یک Transaction برمی‌گردد. Proxy مرز را باز می‌کند، Persistence Context تفاوت حافظه را جمع می‌کند، Flush آن را به SQL تبدیل می‌کند، و Commit یا Rollback سرنوشت سرور را جدا از سرنوشت شیء جاوا تعیین می‌کند. استخر فقط تعداد این چرخه‌های هم‌زمان را محدود می‌کند.

اگر برای هر باگ داده بتوانید بگویید اتصال کجا قرض است، موجودیت در کدام حالت است، و Commit شده یا فقط در حافظه عوض شده، این مجموعه کارش را کرده است. ادامهٔ مسیر درخواست، نخ و ظرفیت در [java-backend](../java-backend/00-README.md) است.

---

[← قبلی](23-hands-on-labs-and-expert-projects.md) | [فهرست](00-README.md)
