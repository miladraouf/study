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

# ۱۸. داخل Spring Transaction Manager و Proxy

**هدف یادگیری:** از `@Transactional` تا `PlatformTransactionManager`، نخ، و Connection قرضی را ردگیری کنید و بدانید Proxy (نماینده) کجا وارد چرخه می‌شود و کجا هرگز صدا زده نمی‌شود.

**پیش‌نیاز:** فصل‌های ۸ و ۱۲. ساخت Proxy و Bean در [spring-boot](../spring-boot/00-README.md). پشتهٔ فراخوانی در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** روی یک Stack Trace قاب `TransactionInterceptor` را پیدا می‌کنید، تفاوت `DataSourceTransactionManager` و `JpaTransactionManager` را می‌گویید، و self-invocation را با نمودار Thread نشان می‌دهید.

---

## ۱۸.۱ مدیر تراکنش صاحب Connection است

`PlatformTransactionManager` قرارداد شروع، Commit و Rollback است. پیاده‌سازی روزمره:

| مدیر | چه زمانی | چه چیزی را به Thread گره می‌زند |
|------|----------|----------------------------------|
| `DataSourceTransactionManager` | فقط JDBC / `JdbcTemplate` | یک `ConnectionHolder` |
| `JpaTransactionManager` | JPA و JDBC روی همان DataSource | `EntityManager` به‌اضافهٔ Connection همان Session |

اگر هر دو مدیر را ناخواسته فعال کنید، JDBC و JPA ممکن است دو تراکنش و دو Connection بگیرند و اتمی بودن بشکند. با `spring-boot-starter-data-jpa` مدیر پیش‌فرض `JpaTransactionManager` است و `JdbcTemplate` هم اگر همان DataSource را ببیند باید به همان اتصال بپیوندد. این سیم‌کشی در [spring-boot](../spring-boot/00-README.md) است؛ این فصل رفتار زمان اجرا را باز می‌کند.

`TransactionSynchronizationManager` یک نقشهٔ ThreadLocal است: این نخ الان چه منابعی دارد. `DataSourceUtils.getConnection` اول آنجا را نگاه می‌کند. قرض تازه فقط وقتی است که نگهدارنده‌ای نباشد. `close` منطقی روی همان اتصال، تا پایان تراکنش، بازگشت واقعی به Pool نیست؛ شمارندهٔ مرجع کم می‌شود و Return در `commit` یا `rollback` انجام می‌شود.

پس عمر Connection در سرویس تراکنشی برابر عمر تراکنش است، نه برابر یک `jdbc.update`. این جمله، جمع فصل‌های ۶ تا ۸ است.

---

## ۱۸.۲ Proxy و Interceptor

Spring برای `@Transactional` یک Proxy دور Bean می‌سازد (CGLIB اگر کلاس را بدون اینترفیس پروکسی کند، که در Boot رایج است). صدا از بیرون این مسیر را طی می‌کند:

```text
Controller
  → OrderService$$SpringCGLIB (Proxy)
      → TransactionInterceptor
          → manager.getTransaction()
          → OrderService.place()
          → manager.commit() یا rollback()
          → Return Connection
```

`TransactionInterceptor` استثنا را با قواعد فصل ۱۲ به Rollback یا Commit ترجمه می‌کند و سپس استثنا را دوباره پرتاب می‌کند. قاب این کلاس در Stack یعنی مرز واقعاً اجرا شده است. اگر در Stack نیست و انتظار تراکنش داشتید، یا Annotation دیده نشده (self-invocation، متد غیر public، Bean ساخته‌شده با `new`) یا صدا اصلاً از Spring نیامده.

کلاس را خودتان با `new OrderService(...)` بسازید یعنی Proxy وجود ندارد. تستی که سرویس را دستی می‌سازد چرخهٔ تراکنش Production را نشان نمی‌دهد. `@SpringBootTest` یا `@DataJpaTest` مدیر واقعی را می‌آورد.

---

## ۱۸.۳ Self-invocation روی همان Thread

```text
نخ درخواست
  Proxy.place()          ← تراکنش این‌جا باز می‌شود اگر place علامت داشته باشد
    target.place()
      target.write()     ← فراخوانی this؛ Proxy در مسیر نیست
```

ThreadLocal تراکنش را «نمی‌بیند که یک Annotation داخلی اجرا شد»؛ فقط می‌داند الان یک تراکنش باز هست یا نه. اگر `place` تراکنش را باز کرده باشد، `write` حتی بدون Interceptor داخل همان تراکنش JDBC کار می‌کند چون Connection روی نخ است. فریب اینجاست: تصور می‌کنید `REQUIRES_NEW` روی `write` اعمال شده، در حالی که Interceptor هرگز اجرا نشده و Commit جدا ساخته نشده.

در Stack، نبودن ورود دوبارهٔ `TransactionInterceptor` برای `write` تشخیص قطعی است. راه‌حل طراحی: دو Bean، یا رویداد بعد از Commit (`TransactionSynchronization.afterCommit`) برای کاری که باید بعد از دوام انجام شود.

`afterCommit` دیگر Connection تراکنش را ندارد. اگر آنجا پایگاه بنویسید، یک تراکنش جدید لازم است. کار سنگین شبکه را آنجا روی نخ درخواست نگذارید. مدل نخ در [java-backend](../java-backend/00-README.md).

---

## ۱۸.۴ تعلیق و عمق

`REQUIRES_NEW` در Interceptor، از مدیر می‌خواهد تراکنش جاری را Suspend کند: نگهدارندهٔ Connection از ThreadLocal برداشته و کنار گذاشته می‌شود، ولی سوکت هنوز قرض است. سپس تراکنش جدید نگهدارندهٔ تازه می‌گذارد. در Resume، نگهدارندهٔ قبلی سر جایش برمی‌گردد. عمق تعلیق یعنی چند Connection هم‌زمان برای یک نخ (فصل ۱۲).

اگر Commit درونی موفق باشد و بیرونی Rollback شود، همگام‌سازهای بعد از Commit درونی قبلاً صدا شده‌اند. اثر جانبی (پیام صف) را با این واقعیت طراحی کنید.

`rollbackOnly` پرچمی روی وضعیت تراکنش است. Proxy در پایان، حتی بدون استثنا، اگر پرچم باشد Rollback می‌کند و ممکن است `UnexpectedRollbackException` بدهد تا فراخوان فکر نکند Commit شده است.

`@Async` یک نخ دیگر است. ThreadLocal تراکنش به آنجا کپی نمی‌شود مگر خودتان زمینه را منتقل کنید. متد async یا تراکنش خودش را دارد یا هیچ. این شکاف را با «همان سرویس» یکی نگیرید.

---

## ۱۸.۵ آزمایش فکری

لاگ نشان می‌دهد `place` و `audit` هر دو SQL زده‌اند اما فقط یک Connection از Pool خارج شده. `audit` با `REQUIRES_NEW` علامت خورده و از داخل `place` با `this` صدا شده. تفسیر؟

پاسخ: انتشار اعمال نشده است. هر دو SQL روی همان Connection تراکنش `place` هستند. متریک borrow این را تأیید می‌کند؛ خواندن Annotation به‌تنهایی نه. یا Bean جدا بسازید یا متریک را معیار قرار دهید.

---

## ۱۸.۶ جمع‌بندی

مدیر تراکنش Connection را به ThreadLocal گره می‌زند و Proxy تنها کسی است که مدیر را صدا می‌زند. `JpaTransactionManager` زمینهٔ Entity و JDBC را یکی می‌کند. Self-invocation اینترسپتور را حذف می‌کند ولی ThreadLocal قبلی را حذف نمی‌کند؛ به همین خاطر باگ انتشار بی‌صدا است. Stack و تعداد borrow را با هم بخوانید.

فصل بعد Cache سطح ۱ همین زمینه و Cache سطح ۲ مشترک بین تراکنش‌ها را جدا می‌کند.

---

[← قبلی](17-optimistic-and-pessimistic-locking.md) | [فهرست](00-README.md) | [بعدی →](19-first-and-second-level-cache.md)
