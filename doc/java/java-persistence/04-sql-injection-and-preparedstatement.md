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

# ۴. SQL Injection، PreparedStatement و پارامترها

**هدف یادگیری:** SQL Injection (تزریق SQL) را به‌عنوان خراب شدن مرز «متن دستور» و «داده» بفهمید و چرخهٔ `PreparedStatement` را از Prepare تا Bind (اتصال پارامتر) درست بنویسید.

**پیش‌نیاز:** فصل ۳. ورودی HTTP تا متد Service در [spring-boot](../spring-boot/00-README.md) و [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** هر مقدار آمده از کاربر را فقط با `setXxx` می‌فرستید، می‌دانید اندیس پارامتر از ۱ شروع می‌شود، و می‌دانید نام جدول را نمی‌توان با `?` امن کرد.

---

## ۴.۱ دستور و داده دو کانال‌اند

پایگاه‌داده یک رشته را به‌عنوان SQL پارس می‌کند. اگر مقدار کاربر داخل همان رشتهٔ دستور چسبانده شود، پارسر تفاوت «داده» و «دستور اضافه» را نمی‌فهمد.

```java
// ناامن: داده وارد کانال دستور شده است
String sql = "SELECT * FROM users WHERE name = '" + name + "'";
```

ورودی `alice' OR '1'='1` شرط را همیشه راست می‌کند. ورودی خطرناک‌تر می‌تواند با لهجهٔ سرور چند دستور را بهم بچسباند، اگر درایور اجازهٔ چنددستوری بدهد. این باگ اعتبارسنجی UI نیست؛ باگ کانال است.

`PreparedStatement` متن را با جای‌خالی `?` یک‌بار به سرور می‌دهد و مقدارها را جدا Bind می‌کند. سرور مقدار را داده می‌بیند، حتی اگر داخلش نقل‌قول و `OR` باشد.

```java
String sql = "SELECT id, name FROM users WHERE name = ? AND active = ?";
try (Connection conn = dataSource.getConnection();
     PreparedStatement ps = conn.prepareStatement(sql)) {
    ps.setString(1, name);   // اندیس از ۱، نه ۰
    ps.setBoolean(2, true);
    try (ResultSet rs = ps.executeQuery()) {
        while (rs.next()) {
            long id = rs.getLong("id");
            // نگاشت به DTO
        }
    }
}
```

چرخه:

1. `prepareStatement` — ارسال قالب؛ ممکن است Parse و برنامه‌ریزی در سرور.
2. `setString` / `setLong` / … — بافر پارامتر سمت کلاینت.
3. `executeQuery` یا `executeUpdate` — اجرا با همان طرح.
4. بستن — مانند فصل ۳. اتصال به Pool برمی‌گردد؛ قالب آماده‌شده لزوماً روی اتصال بعدی همان شیء جاوا نیست.

---

## ۴.۲ چه چیزهایی پارامتر نمی‌شوند

`?` فقط برای مقدار Literal (لفظ) است: رشته، عدد، تاریخ، NULL، بولین. این‌ها را با Bind امن نمی‌کنید:

- نام جدول یا ستون؛
- جهت `ASC` / `DESC` اگر رشتهٔ خام کاربر باشد؛
- تکه‌های عملگر (`AND` اضافه).

اگر چاره‌ای جز نام ستون پویا نیست، مقدار را با یک فهرست سفید در کد جاوا تطبیق دهید و فقط شناسهٔ تأییدشده را در متن SQL بگذارید. هرگز رشتهٔ خام را الحاق نکنید.

`LIKE` را هم پارامتر کنید. علامت `%` بخشی از داده است:

```java
ps.setString(1, "%" + q + "%");
```

خود `%` داخل ورودی کاربر الگوی جستجو را پهن می‌کند؛ این تزریق دستور نیست، ولی معنا را عوض می‌کند. اگر لازم است، `%` و `_` را در لایهٔ اپلیکیشن Escape کنید و در SQL از `ESCAPE` استفاده کنید.

---

## ۴.۳ NULL، نوع، و استفادهٔ دوباره

| نیاز | فراخوانی | نکتهٔ چرخه |
|------|-----------|------------|
| رشته | `setString` | تهی جاوا معمولاً NULL SQL است |
| NULL صریح با نوع | `setNull(i, Types.INTEGER)` | نوع را سرور باید بداند |
| عدد بزرگ دقیق | `setBigDecimal` | از `double` برای پول استفاده نکنید |
| زمان | `setObject(i, instant)` | با نوع JDBC ۴.۲ سازگار با درایور |

یک `PreparedStatement` را می‌توان در یک حلقه دوباره Bind کرد: `set…`، `executeUpdate`، و در صورت نیاز `clearParameters`. این مقدمهٔ Batch (دسته) در فصل ۲۰ است. شیء Statement را بین چند Connection جابه‌جا نکنید؛ عمرش زیرمجموعهٔ Connection سازنده است.

`Statement` ساده برای دستور ثابت بدون ورودی کاربر (مثلاً یک گزارش کاملاً ثابت) قابل قبول است. به‌محض ورود یک مقدار خارجی، `PreparedStatement` پیش‌فرض است. `CallableStatement` همین مدل را برای Stored Procedure (رویهٔ ذخیره‌شده) دارد.

---

## ۴.۴ لایه‌های بالاتر شما را معاف نمی‌کنند

JpaRepository و `@Query` اگر پارامتر را با `:name` یا `?1` ببندند، در نهایت Bind می‌کنند. تزریق وقتی برمی‌گردد که SQL را با الحاق رشته در `@Query` یا native query بسازید، یا Criterion را از متن آزاد کاربر سرهم کنید.

ورودی HTTP در [spring-boot](../spring-boot/00-README.md) تا DTO اعتبار شکل دارد (خالی نبودن، طول، قالب). اعتبار شکل، جای Bind را نمی‌گیرد. هر دو لازم‌اند. ردگیری Stack این خطاها در [java-backend](../java-backend/00-README.md) همان مسیر Exception معمولی است: `SQLException` یا `DataIntegrityViolationException` بعد از ترجمهٔ Spring.

---

## ۴.۵ آزمایش فکری

کدی این‌طور فیلتر می‌سازد: اگر پارامتر `sort` برابر `name` یا `created_at` بود همان را به SQL اضافه می‌کند، وگرنه خطا می‌دهد. مقدار جستجو را با `?` می‌فرستد. آیا هنوز Injection از مسیر مرتب‌سازی ممکن است؟

پاسخ: از مسیر مقدار جستجو نه. از مسیر `sort` فقط اگر فهرست سفید دور زده شود. امنیت این شاخه «تطبیق دقیق با چند ثابت» است، نه `PreparedStatement`.

---

## ۴.۶ جمع‌بندی

تزریق یعنی داده وارد کانال پارس SQL شده است. `PreparedStatement` با جدا کردن قالب و Bind این کانال را می‌بندد. شناسه‌های پویا (جدول، ستون، ترتیب) فهرست سفید می‌خواهند. اندیس پارامتر از یک شروع می‌شود و عمر Statement از عمر Connection کوتاه‌تر است.

فصل بعد روی همین Connection مرز Commit و Rollback را روشن می‌کند.

---

[← قبلی](03-connection-statement-resultset-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](05-jdbc-transactions-commit-rollback.md)
