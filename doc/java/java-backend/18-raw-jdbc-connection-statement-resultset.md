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

# ۱۸. JDBC خام: Connection، Statement، ResultSet

**هدف یادگیری:** چرخهٔ حیات سه شیء اصلی JDBC را بدون ORM ببینید؛ بدانید هر Close چه معنایی دارد و SQL از کجا روی سیم می‌رود.

**پیش‌نیاز:** فصل ۲. عمق → [java-persistence](../java-persistence/00-README.md).

**خروجی پایان فصل:** یک واحد کار JDBC را با try-with-resources درست می‌بندید و ترتیب Close را می‌دانید.

---

## ۱۸.۱ مسیر اجرا

```text
DataSource.getConnection()
  → Connection.prepareStatement(sql)
  → set پارامترها
  → executeQuery / executeUpdate
  → پیمایش ResultSet
  → close RS → Statement → Connection
```

در عمل Connection را به Pool برمی‌گردانید (فصل ۱۹)، نه لزوماً TCP را قطع می‌کنید.

---

## ۱۸.۲ چرخهٔ هر شیء

| شیء | ایجاد | پایان |
|-----|--------|------|
| Connection | Borrow از DataSource | `close()` = Recycle/قطع |
| PreparedStatement | روی Connection | `close()` آزادسازی منبع سمت Client/Server |
| ResultSet | اجرای Query | `close()`؛ وابسته به Statement |

ترتیب امن: اول ResultSet، بعد Statement، بعد Connection — یا همه در try-with-resources تو در تو/چندمنبعی.

```java
try (Connection c = ds.getConnection();
     PreparedStatement ps = c.prepareStatement("select id from orders where id=?")) {
    ps.setLong(1, id);
    try (ResultSet rs = ps.executeQuery()) {
        if (rs.next()) {
            return rs.getLong(1);
        }
    }
}
```

---

## ۱۸.۳ Statement در برابر PreparedStatement

`PreparedStatement` پارامتر را جدا از SQL می‌فرستد → دفاع در برابر SQL Injection + امکان Reuse Plan. رشته‌چسبانی ورودی کاربر ممنوع است.

---

## ۱۸.۴ Auto-Commit

پیش‌فرض بسیاری از Connectionها Auto-Commit روشن است: هر Statement یک Transaction کوچک. برای چند نوشتن اتمی باید Auto-Commit را خاموش و Commit/Rollback صریح کنید (فصل ۲۰).

---

## ۱۸.۵ جمع‌بندی

ORM همین چرخه را پنهان می‌کند؛ حذف نمی‌کند. فصل بعد Pool را روی Borrow/Return می‌شکافد.

---

[← قبلی](17-logging-correlation-and-framework-stacktraces.md) | [فهرست](00-README.md) | [بعدی →](19-connection-pool-borrow-lifecycle.md)
