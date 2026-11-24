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

# ۲. JDBC از صفر: DriverManager تا DataSource

**هدف یادگیری:** مسیر به‌دست آوردن Connection (اتصال) را از `DriverManager` تا `DataSource` (منبع داده) طی کنید و بدانید هر فراخوانی `getConnection` در چرخهٔ عمر اتصال چه معنی‌ای دارد.

**پیش‌نیاز:** فصل ۱. آشنایی با URL پایگاه‌داده. زمینهٔ لایهٔ JDK در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** می‌توانید یک اتصال خام بسازید، بگویید چرا کد محصول باید `DataSource` بگیرد نه `DriverManager`، و نقطهٔ ورود Spring Boot را در [spring-boot](../spring-boot/00-README.md) به همین رابط وصل کنید.

---

## ۲.۱ JDBC فقط یک مجموعه رابط است

JDBC API در JDK این قراردادها را تعریف می‌کند: `Driver`، `Connection`، `Statement`، `ResultSet`، `DataSource`. پیاده‌سازی داخل درایور فروشنده است (`org.postgresql.Driver` و مانند آن). اپلیکیشن به رابط برنامه می‌نویسد تا عوض شدن پایگاه‌داده، کد SQL-محور را کمتر تکه‌تکه کند؛ لهجهٔ SQL هنوز قابل‌حمل کامل نیست.

بارگذاری Driver (راه‌انداز) امروز با SPI انجام می‌شود: فایل `META-INF/services/java.sql.Driver` داخل JAR درایور. با بودن JAR روی Classpath (مسیر کلاس)، `DriverManager` درایور را می‌بیند. ثبت دستی `Class.forName` میراث JDBC ۳ است و در کد جدید لازم نیست.

---

## ۲.۲ چرخهٔ DriverManager

`DriverManager.getConnection(url, user, password)` هر بار یک Connection فیزیکی تازه می‌سازد: TCP، احراز هویت، و یک Session سمت سرور.

```java
String url = "jdbc:postgresql://localhost:5432/shop";
try (Connection conn = DriverManager.getConnection(url, "app", "secret")) {
    // autoCommit پیش‌فرض true است؛ هر Statement موفق، خودش Commit می‌شود
    try (var st = conn.createStatement()) {
        st.executeUpdate("INSERT INTO notes(body) VALUES ('hello')");
    }
} // close() سوکت را می‌بندد
```

چرخه:

1. پارس URL و انتخاب Driver سازگار.
2. باز کردن سوکت و ورود.
3. برگرداندن `Connection` با `autoCommit == true`.
4. با `close()`، Session سرور هم تمام می‌شود.

این مسیر برای اسکریپت یک‌بارمصرف درست است. برای سرویس وب غلط است: ساخت اتصال فیزیکی ده‌ها میلی‌ثانیه می‌گیرد و سقف اتصال سرور را سریع پر می‌کند. جزئیات Statement در فصل ۳ است.

---

## ۲.۳ DataSource یعنی «اتصال را از جای دیگر بگیر»

`javax.sql.DataSource` (در JDK مدرن همان بسته) فقط `getConnection()` را استاندارد می‌کند. پیاده‌سازی می‌تواند:

- هر بار اتصال تازه بسازد (`DriverManagerDataSource` در Spring؛ مناسب تست سبک، نامناسب Production)؛
- از Pool (استخر) قرض بدهد (HikariCP؛ فصل ۶)؛
- اتصال را به Transaction جاری Thread گره بزند (لایهٔ Spring؛ فصل ۱۸).

کد کسب‌وکار فقط `DataSource` را می‌بیند. تعویض استخر یا رمز، کلاس Service را عوض نمی‌کند.

```java
public final class NoteWriter {
    private final DataSource dataSource;

    public NoteWriter(DataSource dataSource) {
        this.dataSource = dataSource;
    }

    public void insert(String body) throws SQLException {
        try (Connection conn = dataSource.getConnection();
             PreparedStatement ps = conn.prepareStatement(
                     "INSERT INTO notes(body) VALUES (?)")) {
            ps.setString(1, body);
            ps.executeUpdate();
        }
    }
}
```

در این قطعه هنوز Pool و Transaction چنددستوری نداریم. `getConnection` ممکن است سوکت جدید باشد یا اتصال قرضی. `close()` باید با قرارداد همان DataSource خوانده شود: در Pool یعنی Return (بازگشت به استخر).

---

## ۲.۴ چه چیزی داخل URL زندگی می‌کند

| بخش | مثال | اثر روی چرخه |
|-----|------|----------------|
| پروتکل | `jdbc:postgresql:` | انتخاب Driver |
| میزبان و پورت | `localhost:5432` | مقصد TCP |
| نام پایگاه | `/shop` | Session روی کدام DB |
| پارامتر | `?sslmode=require` | مذاکرهٔ اتصال، نه SQL کوئری |

رمز را داخل URL در مخزن نگذارید. در Spring Boot مقدارها از `spring.datasource.url` و `spring.datasource.username` می‌آیند و Bean نوع `DataSource` ساخته می‌شود؛ پیکربندی همان نقطه در [spring-boot](../spring-boot/00-README.md) است.

Timeout اتصال (مثلاً `connectTimeout` در URL یا تنظیم Pool) با Timeout کوئری فرق دارد. اولی یعنی «سوکت برقرار نشد»؛ دومی یعنی «Session هست ولی دستور طول کشید».

---

## ۲.۵ خطاهای این لایه

- `SQLException: No suitable driver` — JAR درایور روی Classpath نیست، یا پیشوند URL غلط است. این خطای لایهٔ [java-backend](../java-backend/00-README.md) (Classpath) است، نه منطق دامنه.
- رد شدن احراز هویت — Session اصلاً ساخته نمی‌شود؛ Transaction معنی ندارد.
- `Connection refused` — فرآیند سرور یا شبکه؛ هنوز JDBC Statement وجود ندارد.

هر سه قبل از SQL کسب‌وکار می‌میرند. در لاگ، آن‌ها را با خطای Constraint (قید) قاطی نکنید.

---

## ۲.۶ آزمایش فکری

سرویسی در هر Request یک‌بار `DriverManager.getConnection` می‌زند و `close` را در `finally` صدا می‌زند. زیر بار ۵۰ درخواست همزمان چه می‌شود؟

پاسخ: تا ۵۰ اتصال فیزیکی، اگر سرور اجازه بدهد. تأخیر هر درخواست شامل هزینهٔ ورود است. باگ منطقی نیست؛ مدل عمر اتصال غلط است. قدم بعد: همان کد پشت `DataSource` استخری، بدون تغییر SQL.

---

## ۲.۷ جمع‌بندی

`DriverManager` اتصال فیزیکی می‌سازد و با `close` نابودش می‌کند. `DataSource` همان نیاز را پشت یک رابط پنهان می‌کند تا Pool و تراکنش Spring بعداً سوار شوند. از این فصل به بعد، کد محصول `DataSource` می‌گیرد.

فصل بعد چرخهٔ سه‌تایی Connection، Statement و ResultSet را با بستن درست منابع کامل می‌کند.

---

[← قبلی](01-mental-model-app-driver-database.md) | [فهرست](00-README.md) | [بعدی →](03-connection-statement-resultset-lifecycle.md)
