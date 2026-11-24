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

# ۱. مدل ذهنی: اپلیکیشن، Driver و پایگاه‌داده

**هدف یادگیری:** سه بازیگر لایهٔ داده را از هم جدا کنید — اپلیکیشن جاوا، JDBC Driver (راه‌انداز) و پایگاه‌داده — و بدانید Connection (اتصال)، Transaction (تراکنش) و Entity (موجودیت) هر کدام کجا زندگی می‌کنند.

**پیش‌نیاز:** SQL پایه (SELECT، INSERT، مفهوم جدول و کلید). ستون فقرات درخواست در [java-backend](../java-backend/00-README.md)؛ جایگاه Spring در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک `POST` که یک ردیف می‌نویسد، روی کاغذ می‌گویید Driver چه می‌کند، Transaction کی شروع و ختم می‌شود، و Entity قبل از Commit هنوز «ردیف قطعی» نیست.

---

## ۱.۱ سه بازیگر، سه مسئولیت

```text
اپلیکیشن جاوا          JDBC Driver                 پایگاه‌داده
─────────────────      ─────────────────           ─────────────────
شیء، متد، Entity  →    بایت پروتکل سیمی      →    صفحه، قفل، WAL/Redo
SQL به‌صورت متن        Connection فیزیکی           Commit پایدار
مرز Transaction        ترجمه نوع جاوا ↔ ستون       Isolation واقعی
```

اپلیکیشن SQL را «معنا» می‌دهد. Driver (راه‌انداز) همان متن را روی سوکت به پروتکل سرور (مثلاً PostgreSQL) ترجمه می‌کند. پایگاه‌داده تنها جایی است که Commit (تثبیت) واقعاً دوام می‌آورد. تا وقتی سرور Commit را تأیید نکرده، داده فقط نیت برنامه است.

> ORM جادو نیست. JPA در نهایت همین سه بازیگر را صدا می‌زند. اگر این مدل را نداشته باشید، `@Transactional` در [spring-boot](../spring-boot/00-README.md) فقط یک Annotation (حاشیه‌نویسی) مرموز می‌ماند.

---

## ۱.۲ قرارداد، SQL است

هر کتابخانهٔ بالاتر (JdbcTemplate، Hibernate، Spring Data) یک تولیدکنندهٔ SQL است. قرارداد پایدار این‌هاست:

| مفهوم در جاوا | قرارداد روی سیم | صاحب واقعی |
|---------------|------------------|------------|
| `Connection` | یک Session (نشست) سمت سرور | Driver + سرور |
| `PreparedStatement` | یک طرح اجرای پارامتری | سرور (پس از Parse) |
| Transaction | آغاز/Commit/Rollback روی همان Session | سرور |
| Entity | ردیفی که ممکن است هنوز Flush نشده باشد | حافظهٔ اپلیکیشن تا Flush |

اگر SQL تولیدشده را نتوانید با چشم بخوانید، لایهٔ بالاتر را هنوز نفهمیده‌اید. لاگ SQL در محیط تمرین ابزار یادگیری است؛ در Production (عملیات) خام روشن نماند.

---

## ۱.۳ سه چرخه که باید جدا بمانند

این مجموعه روی سه چرخه می‌چرخد. قاطی کردنشان ریشهٔ `LazyInitializationException`، Connection Leak (نشت اتصال) و دادهٔ نصفه‌کاره است.

**Connection (اتصال).** کی از Pool (استخر) Borrow (قرض) می‌شود و کی Return (بازگشت) می‌شود. بستن `Connection` در کد Poolدار یعنی «برگردان به استخر»، نه لزوماً بستن سوکت.

**Transaction (تراکنش).** مرز واحد کار. چند دستور SQL یا همگی Commit می‌شوند یا همگی Rollback. پیش‌فرض JDBC این است که هر دستور خودش Commit می‌شود (`autoCommit = true`) تا وقتی خودتان مرز بگذارید.

**Entity (موجودیت).** شیء داخل JVM. می‌تواند Transient (گذرا)، Managed (مدیریت‌شده)، Detached (جداشده) یا Removed (حذف‌شده) باشد. «ساخته شدن در حافظه» با «نوشته شدن در جدول» یکی نیست؛ فاصله‌شان Flush (تخلیه) و Commit است.

```text
new Order()          →  Entity گذرا (هنوز SQL نیست)
persist / save       →  برنامه‌ریزی INSERT داخل Persistence Context
flush                →  SQL روی Connection جاری
commit               →  سرور دوام را تأیید می‌کند
connection return    →  استخر دوباره همان اتصال را قرض می‌دهد
```

---

## ۱.۴ یک درخواست، پنج سؤال

برای هر مسیر نوشتن، قبل از کد این‌ها را جواب دهید:

1. SQL نهایی چیست و چند بار اجرا می‌شود؟
2. Connection از کدام DataSource (منبع داده) می‌آید و تا کی نگه داشته می‌شود؟
3. مرز Transaction کدام متد است؟
4. Entity در پایان متد هنوز Managed است یا Detached؟
5. اگر Exception (استثنا) پرتاب شود، Rollback می‌شود یا فقط لاگ؟

فصل‌های ۲ تا ۵ سؤال ۱ تا ۳ را با JDBC خام جواب می‌دهند. از فصل ۹ به بعد سؤال ۴ وارد JPA می‌شود. فصل ۱۸ نشان می‌دهد Spring چطور Connection را به Thread (نخ) تراکنش گره می‌زند؛ همان مکانیسم در ستون فقرات [java-backend](../java-backend/00-README.md) زیر لایهٔ Service قرار می‌گیرد.

---

## ۱.۵ آنچه این مدل عمداً کنار می‌گذارد

- طراحی فیزیکی دیسک، ایندکس پیشرفته و DBA. اینجا فقط اثرشان روی قفل و Latency (تأخیر) مهم است.
- R2DBC و درایور Reactive. چرخهٔ Connection آنجا غیرمسدودکننده است و مجموعهٔ جدا می‌خواهد.
- جزئیات DispatcherServlet. درخواست HTTP تا Service در [spring-boot](../spring-boot/00-README.md) است؛ از Service به پایین، کار این مجموعه است.

---

## ۱.۶ آزمایش فکری

یک سرویس `placeOrder` دو کار می‌کند: درج `orders` و درج `order_items`. وسط کار اعتبار کیف پول کافی نیست و Exception می‌آید.

- اگر `autoCommit` روشن باشد، ردیف سفارش ممکن است بماند و اقلام نماند.
- اگر هر دو داخل یک Transaction باشند، Rollback هر دو را برمی‌گرداند.
- شیء `Order` در حافظه هنوز هست؛ Rollback حافظهٔ JVM را پاک نمی‌کند. این تفاوت Entity و ردیف است.

پاسخ درست عملی: یک Transaction، یک Connection قرضی برای تمام واحد کار، و بعد Return.

---

## ۱.۷ جمع‌بندی

اپلیکیشن نیت را در شیء و SQL نگه می‌دارد، Driver آن را به پروتکل ترجمه می‌کند، و فقط پایگاه‌داده Commit را قطعی می‌کند. سه چرخهٔ Connection، Transaction و Entity را جدا نام ببرید؛ بقیهٔ فصل‌ها جزئیات همان سه چرخه‌اند.

فصل بعد اولین API واقعی این مدل است: از `DriverManager` تا `DataSource`.

---

[فهرست](00-README.md) | [بعدی →](02-jdbc-from-drivermanager-to-datasource.md)
