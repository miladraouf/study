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

# ۳. چرخهٔ Connection، Statement و ResultSet

**هدف یادگیری:** عمر سه‌گانهٔ `Connection`، `Statement` و `ResultSet` را از ایجاد تا بستن بنویسید و با try-with-resources نشت منبع را غیرممکن کنید.

**پیش‌نیاز:** فصل ۲ (`DataSource`). مدیریت منبع در لایهٔ JDK در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** یک متد خواندن/نوشتن JDBC می‌نویسید که ترتیب بستن منابع در آن وارونهٔ ترتیب ساخت است، و می‌دانید چرا باز ماندن `ResultSet` اتصال را اسیر می‌کند.

---

## ۳.۱ سه شیء تو در تو

```text
DataSource.getConnection()
  └─ Connection.createStatement() / prepareStatement()
       └─ Statement.executeQuery()
            └─ ResultSet  (نشانگر ردیف؛ روی همان Connection)
```

`ResultSet` بدون Statement والد بی‌معنی است و Statement بدون Connection اجرا نمی‌شود. بستن والد، در JDBC استاندارد، فرزند باز را هم می‌بندد: `Connection.close()` بیانیه و مجموعهٔ نتیجهٔ بازِ همان اتصال را می‌بندد. با این حال صریح بستن هر سطح عادت درست است، چون استخر و ابزارها به «بازگشت تمیز» حساس‌اند.

---

## ۳.۲ try-with-resources و ترتیب بستن

منابع داخل پرانتز از آخر به اول بسته می‌شوند. پس ResultSet، بعد Statement، بعد Connection — حتی اگر وسط کار Exception بیاید.

```java
public Optional<String> findBody(DataSource ds, long id) throws SQLException {
    String sql = "SELECT body FROM notes WHERE id = ?";
    try (Connection conn = ds.getConnection();
         PreparedStatement ps = conn.prepareStatement(sql)) {
        ps.setLong(1, id);
        try (ResultSet rs = ps.executeQuery()) {
            if (!rs.next()) {
                return Optional.empty();
            }
            return Optional.ofNullable(rs.getString("body"));
        }
    }
}
```

مراحل عمر برای یک خواندن:

| مرحله | شیء | وضعیت |
|--------|-----|--------|
| Borrow | `Connection` | Session آماده؛ `autoCommit` معمولاً true |
| Prepare | `PreparedStatement` | طرح SQL پارامتری |
| Execute | دستور روی سرور | قفل‌های خواندن کوتاه، بسته به Isolation |
| Cursor | `ResultSet` | ردیف جاری فقط بعد از `next()` معتبر است |
| Close درونی | `ResultSet` | نشانگر آزاد |
| Close بیانیه | `PreparedStatement` | هندل سرور آزاد |
| Close اتصال | `Connection` | Return به Pool یا قطع سوکت |

قبل از `next()` ستون نخوانید. بعد از `false` شدن `next()` ردیف جاری وجود ندارد. یک `ResultSet` پیش‌فرض فقط جلو می‌رود.

---

## ۳.۳ چند Statement روی یک Connection

یک Connection هم‌زمان بیش از یک نتیجهٔ فعال را در خیلی از درایورها خوب تحمل نمی‌کند. الگوی امن: یکی را تمام کنید، بعد بعدی را شروع کنید. برای دو خواندن مستقل، یا هر دو را روی همان اتصال پشت‌سرهم اجرا کنید، یا — اگر تراکنش واحد لازم نیست — دو Borrow جدا. نگه‌داشتن Connection در طول محاسبهٔ طولانی جاوا، استخر را گرسنه می‌کند؛ این موضوع در فصل ۶ و ۲۲ برمی‌گردد.

`executeUpdate` عدد ردیف‌های اثرگرفته را برمی‌گرداند. `executeQuery` همیشه `ResultSet` می‌دهد. `execute` برای حالتی است که نوع نتیجه از قبل معلوم نیست؛ در کد روزمره کمتر لازم می‌شود.

---

## ۳.۴ وقتی close صدا زده نمی‌شود

نشت معمولی:

- برگرداندن `ResultSet` از متد و بستن‌نکردن در فراخوان؛
- گرفتن Connection در فیلد یک Singleton (تک‌نمونه) و استفادهٔ مجدد بین Requestها؛
- قورت دادن `SQLException` داخل `catch` خالی قبل از `close` در کد قدیمی بدون try-with-resources.

علامت دیررس: `Connection is not available, request timed out` از HikariCP. خود JDBC الزاماً همان لحظه فریاد نمی‌زند. آستانهٔ `leakDetectionThreshold` در فصل ۶ دقیقاً برای دیدن این عمر دراز است.

Spring `JdbcTemplate` (فصل ۷) این سه‌گانه را داخل Template می‌بندد. دانستن چرخهٔ خام لازم است تا رفتار Template جادو به‌نظر نرسد. همان لایه در [spring-boot](../spring-boot/00-README.md) روی `DataSource` تزریق‌شده سوار می‌شود.

---

## ۳.۵ خواندن نوع‌ها

`getLong` روی مقدار SQL NULL عدد `0` برمی‌گرداند و باید `wasNull()` را هم ببینید. `getObject` به‌همراه نوع جاوا در JDBC ۴.۲ برای `LocalDate` / `OffsetDateTime` تمیزتر است. تبدیل غلط نوع، `SQLException` می‌دهد و Connection را خودش نمی‌بندد؛ try-with-resources این کار را می‌کند.

اندازهٔ واکشی (`setFetchSize`) روی Statement پیشنهاد به درایور است، نه تعهد. برای حجم زیاد، واکشی دسته‌ای بهتر از بار کردن میلیون ردیف در `List` است. این هنوز Batch نوشتن نیست؛ Batch در فصل ۲۰ است.

---

## ۳.۶ آزمایش فکری

متدی `ResultSet` را برمی‌گرداند تا Controller خودش ستون بخواند. Connection داخل متد با پایان try-with-resources بسته شده است. فراخوان چه می‌بیند؟

پاسخ: `SQLException` با مضمون بسته بودن ResultSet. عمر نشانگر از عمر اتصال جدا نیست. داده را داخل همان بلوک به DTO کپی کنید و مجموعه را همان‌جا ببندید.

---

## ۳.۷ جمع‌بندی

Connection میزبان است، Statement دستور است، ResultSet نشانگر ردیف است. بستن از داخل به بیرون و کپی کردن داده قبل از close، چرخه را تمام می‌کند. اتصال باز یعنی ظرفیت استخر قفل شده، حتی اگر کوئری «تمام شده به‌نظر برسد».

فصل بعد تفاوت چسباندن رشته و `PreparedStatement` را روی همین چرخه می‌گذارد.

---

[← قبلی](02-jdbc-from-drivermanager-to-datasource.md) | [فهرست](00-README.md) | [بعدی →](04-sql-injection-and-preparedstatement.md)
