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

# ۷. Spring DataSource و JdbcTemplate

**هدف یادگیری:** ببینید Spring چطور `DataSource` (منبع داده) را به Bean وصل می‌کند و `JdbcTemplate` کدام بخش چرخهٔ Connection / Statement / ResultSet را خودش می‌بندد و کدام را به Transaction (تراکنش) واگذار می‌کند.

**پیش‌نیاز:** فصل‌های ۵ و ۶. تزریق وابستگی در [spring-boot](../spring-boot/00-README.md) و مدل لایه‌ها در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** یک متد `JdbcTemplate` می‌نویسید که پارامتر Bind می‌کند، ردیف را به DTO نگاشت می‌کند، و توضیح می‌دهید اتصال کی قرض می‌شود اگر `@Transactional` دور متد باشد یا نباشد.

---

## ۷.۱ DataSource به‌عنوان Bean

در Spring Boot با `spring-boot-starter-jdbc` (یا JPA) یک `HikariDataSource` ساخته می‌شود. ویژگی‌های `spring.datasource.url`، `username`، `password` و زیرشاخهٔ `hikari` همان تنظیم فصل ۶ هستند. کلاس سرویس `DataSource` یا ترجیحاً `JdbcTemplate` را از سازنده می‌گیرد؛ `DriverManager` را مستقیم صدا نمی‌زند.

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/shop
    username: app
    password: secret
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
```

این پیکربندی در چرخهٔ Startup (راه‌اندازی) Context انجام می‌شود، نه در هر Request. جزئیات Environment در [spring-boot](../spring-boot/00-README.md) است.

---

## ۷.۲ JdbcTemplate چه چیزی را کوتاه می‌کند

`JdbcTemplate` برای هر عملیات، Statement و ResultSet را می‌سازد و در پایان همان عملیات می‌بندد. ترجمهٔ `SQLException` چک‌شده به `DataAccessException` زمان‌اجرا (مثلاً `DuplicateKeyException`، `DataIntegrityViolationException`) هم کار اوست. شما try-with-resources دستی برای Statement نمی‌نویسید.

```java
public class NoteRepository {
    private final JdbcTemplate jdbc;

    public NoteRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void insert(String body) {
        jdbc.update("INSERT INTO notes(body) VALUES (?)", body);
    }

    public Optional<Note> find(long id) {
        var sql = "SELECT id, body FROM notes WHERE id = ?";
        var rows = jdbc.query(sql, (rs, n) -> new Note(rs.getLong("id"), rs.getString("body")), id);
        return rows.stream().findFirst();
    }
}
```

`RowMapper` داخل باز بودن ResultSet اجرا می‌شود. شیء دامنه را همان‌جا بسازید؛ `ResultSet` را به بیرون ندهید (فصل ۳).

چرخهٔ یک `update` بدون تراکنش بیرونی:

1. قرض Connection از Pool.
2. ساخت `PreparedStatement` و Bind.
3. اجرا. با `autoCommit` پیش‌فرض، همین دستور Commit می‌شود.
4. بستن Statement.
5. بازگشت Connection.

چرخهٔ همان `update` داخل `@Transactional` (فصل ۸):

1. تراکنش از قبل Connection را قرض کرده و به Thread فعلی گره زده است.
2. `JdbcTemplate` همان Connection را از همگام‌ساز تراکنش می‌گیرد، نه اتصال دوم.
3. Statement بسته می‌شود ولی Connection تا `commit`/`rollback` برنمی‌گردد.

این تفاوت، دلیل «دو درج اتمی» است. بدون تراکنش بیرونی، دو فراخوانی `jdbc.update` دو تراکنش مستقل‌اند.

---

## ۷.۳ کلید تولیدی و Batch سبک

`KeyHolder` شناسهٔ تولیدشده را بعد از INSERT برمی‌گرداند. تا وقتی `update` برنگشته، کلید را ندارید؛ چرخهٔ Statement باید تمام شود تا درایور کلید را بخواند.

```java
var key = new GeneratedKeyHolder();
jdbc.update(con -> {
    var ps = con.prepareStatement(
            "INSERT INTO notes(body) VALUES (?)", new String[] {"id"});
    ps.setString(1, body);
    return ps;
}, key);
long id = Objects.requireNonNull(key.getKey()).longValue();
```

`jdbc.batchUpdate` چند Bind را در یک رفت‌وبرگشت دسته‌ای می‌فرستد (فصل ۲۰ دقیق‌تر). هنوز مرز Commit را Template به‌تنهایی برای چند متد جدا تضمین نمی‌کند.

`queryForObject` اگر ردیف نباشد `EmptyResultDataAccessException` می‌دهد و اگر بیش از یک ردیف باشد `IncorrectResultSizeDataAccessException`. برای «صفر یا یک»، `query` به‌اضافهٔ `Optional` صریح‌تر است.

---

## ۷.۴ آنچه Template برنمی‌دارد

| موضوع | صاحب |
|--------|------|
| بستن Statement و ResultSet | `JdbcTemplate` |
| Bind پارامتر `?` | شما در آرگومان‌ها؛ الحاق رشته همچنان تزریق است |
| مرز چند دستور | `@Transactional` یا `TransactionTemplate` |
| اندازهٔ Pool | پیکربندی HikariCP |
| نگاشت غنی شیء‌گرا و Lazy | JPA، نه این فصل |

`DataSourceUtils.getConnection` اتصال را با تراکنش فعال همگام می‌کند. صدا زدن مستقیم `dataSource.getConnection()` داخل متد تراکنشی ممکن است اتصال دوم بگیرد و اتمی بودن را بشکند. اگر به Connection خام نیاز دارید، از `jdbc.execute(ConnectionCallback)` استفاده کنید تا همان اتصال تراکنش را ببینید.

ترجمهٔ استثنا به پاسخ HTTP در [spring-boot](../spring-boot/00-README.md) و خواندن علت ریشه‌ای در [java-backend](../java-backend/00-README.md) است. اینجا فقط بدانید `DataAccessException` یعنی عملیات داده شکست خورده و اگر تراکنش باز باشد، پیش‌فرض Spring آن را Rollback می‌کند چون RuntimeException است.

---

## ۷.۵ آزمایش فکری

`insertOrder` و `insertItem` هر کدام یک متد `JdbcTemplate` هستند و هیچ `@Transactional` نیست. مورد دوم قید یکتا را می‌شکند. سفارش در پایگاه می‌ماند یا نه؟

پاسخ: می‌ماند. هر `update` با autoCommit تمام شده است. Template نشت Statement ایجاد نکرده؛ مرز واحد کار را هم نساخته است.

---

## ۷.۶ جمع‌بندی

`JdbcTemplate` چرخهٔ Statement و ResultSet و ترجمهٔ `SQLException` را استاندارد می‌کند. Connection را یا برای یک عملیات قرض می‌گیرد و پس می‌دهد، یا اگر تراکنش Spring باز باشد همان اتصال گره‌خورده به Thread را استفاده می‌کند. اتمی بودن چند متد همچنان کار مرز تراکنش است.

فصل بعد همان مرز را با `@Transactional` برای کار روزمره تنظیم می‌کند.

---

[← قبلی](06-connection-pool-and-hikaricp.md) | [فهرست](00-README.md) | [بعدی →](08-transactional-for-everyday-use.md)
