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

# راهنمای جامع Persistence در جاوا؛ از JDBC تا JPA و Transaction

این مجموعه عمق تخصصی **لایهٔ داده** در بک‌اند جاوا است: JDBC، Connection Pool، Transaction و JPA/Hibernate. ستون فقرات در [java-backend](../java-backend/00-README.md) چرخه را خلاصه می‌کند؛ اینجا همان مسیر را تا Persistence Context (بافت پایداری)، Flush و قفل‌ها باز می‌کنیم.

> ORM جادو نیست. در نهایت همیشه به **SQL روی یک Connection داخل یک Transaction** می‌رسید. اگر چرخهٔ Connection، Transaction و Entity را جدا نفهمید، `@Transactional` و `LazyInitializationException` همیشه غافلگیرتان می‌کنند.

## ۱. موضوع در یک نگاه

مسیر دادهٔ معمولی:

```text
Service متد را صدا می‌زند
  → Transaction شروع می‌شود (Connection از Pool قرض گرفته می‌شود)
  → JDBC/JPA دستور SQL می‌سازد/اجرا می‌کند
  → Flush / Commit یا Rollback
  → Connection به Pool برمی‌گردد
```

سه پرسش قبل از هر تصمیم Persistence:

- **الان داخل کدام Transaction هستید و مرزش کجاست؟**
- **Entity در کدام حالت است: Transient، Managed، Detached، Removed؟**
- **Connection از Pool کی Borrow و کی Return می‌شود؟**

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی SQL از دید اپلیکیشن جاوا؛
- JDBC API: Driver، DataSource، Connection، Statement، ResultSet؛
- PreparedStatement، Batch و مدیریت منبع؛
- Connection Pool (با تمرکز روی HikariCP)؛
- Transaction محلی، Isolation، Propagation در Spring؛
- JPA: Entity، Persistence Context، Lifecycle، Relationship؛
- Hibernate: Session، Flush Mode، N+1، Cache سطح ۱/۲؛
- Migration ابزارها در حد چرخه (Flyway/Liquibase)؛
- آزمایشگاه، واژه‌نامه و چک‌لیست.

عمداً خارج (ارجاع):

- طراحی کامل Schema و DBA پیشرفته؛
- R2DBC و Reactive Data → [java-reactive](../java-reactive/00-README.md)؛
- جزئیات Spring MVC → [spring-boot](../spring-boot/00-README.md)؛
- امنیت در لایهٔ API → [spring-security](../spring-security/00-README.md).

پیش‌فرض مخاطب: SQL پایه + تجربهٔ روزمره با Repository یا Entity.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations

1. [مدل ذهنی: اپلیکیشن، Driver و پایگاه‌داده](01-mental-model-app-driver-database.md)
2. [JDBC از صفر: DriverManager تا DataSource](02-jdbc-from-drivermanager-to-datasource.md)
3. [چرخهٔ Connection، Statement و ResultSet](03-connection-statement-resultset-lifecycle.md)
4. [SQL Injection، PreparedStatement و پارامترها](04-sql-injection-and-preparedstatement.md)
5. [Transaction در JDBC خام: Commit و Rollback](05-jdbc-transactions-commit-rollback.md)

خروجی این سطح: یک واحد کار JDBC را با try-with-resources درست می‌بندید و می‌دانید Commit کجا اثر می‌گذارد.

### سطح دوم: Daily Use

6. [Connection Pool و HikariCP در عمل](06-connection-pool-and-hikaricp.md)
7. [Spring `DataSource` و `JdbcTemplate`](07-spring-datasource-and-jdbctemplate.md)
8. [`@Transactional` برای روزمره](08-transactional-for-everyday-use.md)
9. [Entity و Mapping پایهٔ JPA](09-jpa-entity-and-basic-mapping.md)
10. [Repository و Queryهای روزمره](10-repositories-and-everyday-queries.md)
11. [دام‌های Lazy و `LazyInitializationException`](11-lazy-loading-and-lazyinitializationexception.md)

خروجی این سطح: Pool را اندازه می‌گیرید، `@Transactional` را درست می‌گذارید، و Lazy را تشخیص می‌دهید.

### سطح سوم: Intermediate

12. [Propagation، Isolation و وضعیت Exception](12-propagation-isolation-and-rollback-rules.md)
13. [Persistence Context و Flush](13-persistence-context-and-flush.md)
14. [Entity Lifecycle کامل](14-full-entity-lifecycle.md)
15. [Relationshipها: Ownership و Cascade](15-relationships-ownership-and-cascade.md)
16. [N+1، Join Fetch و Pagination](16-nplusone-join-fetch-and-pagination.md)
17. [Locking خوش‌بینانه و بدبینانه](17-optimistic-and-pessimistic-locking.md)

خروجی این سطح: مرز تراکنش و Flush را کنترل می‌کنید و N+1 را با Query Plan ذهنی می‌کشید.

### سطح چهارم: Advanced و Expert

18. [داخل Spring Transaction Manager و Proxy](18-spring-transaction-manager-and-proxy-internals.md)
19. [Cache سطح ۱ و ۲ و Invalidation](19-first-and-second-level-cache.md)
20. [Batch، Bulk و Performance Writing](20-batch-bulk-and-write-performance.md)
21. [Schema Migration: Flyway و Liquibase در چرخهٔ Deploy](21-schema-migration-flyway-liquibase.md)
22. [عیب‌یابی Production: Connection Leak و Deadlock](22-production-diagnostics-leaks-and-deadlocks.md)
23. [آزمایشگاه عملی و پروژه‌های Expert](23-hands-on-labs-and-expert-projects.md)
24. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](24-reference-glossary-and-checklists.md)

خروجی این سطح: Leak را پیدا می‌کنید، Batch می‌نویسید، و Transaction Proxy را توضیح می‌دهید.

## ۴. نحوهٔ استفاده

1. اگر فقط JPA دیده‌اید و JDBC مبهم است: از ۱ تا ۵.
2. کار روزمره با Spring Data: ۶ تا ۱۱.
3. باگ‌های سخت تراکنش و Lazy: ۱۲ تا ۱۷.
4. همراهی با ستون فقرات: فصل‌های ۱۸–۲۱ در [java-backend](../java-backend/00-README.md).

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا |
|--------|-----|
| ستون فقرات بک‌اند | [java-backend](../java-backend/00-README.md) |
| Spring Boot و Tx Proxy | [spring-boot](../spring-boot/00-README.md) |
| Exception و Root Cause | [exceptions](../exceptions/00-README.md) |
| Capacity و Pool Sizing | [backend-capacity](../../architecture/backend-capacity/00-README.md) |

## ۶. محیط پیشنهادی

- JDK 17 یا ۲۱+
- PostgreSQL محلی (یا Testcontainers)
- Spring Boot + `spring-boot-starter-data-jpa` + HikariCP (پیش‌فرض Boot)
- لاگ SQL در محیط تمرین: `spring.jpa.show-sql` فقط برای یادگیری، نه Production خام
