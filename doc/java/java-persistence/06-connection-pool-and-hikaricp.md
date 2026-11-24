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

# ۶. Connection Pool و HikariCP در عمل

**هدف یادگیری:** Pool (استخر) را به‌عنوان چرخهٔ Borrow (قرض) و Return (بازگشت) بفهمید، نه «لیست اتصال نامرئی»، و پارامترهای HikariCP را به عمر Connection وصل کنید.

**پیش‌نیاز:** فصل‌های ۲ و ۵. اندازهٔ ظرفیت در [backend-capacity](../../architecture/backend-capacity/00-README.md). استخر پیش‌فرض Boot در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** `maximumPoolSize`، `connectionTimeout` و `maxLifetime` را برای یک سرویس توضیح می‌دهید و می‌دانید `close()` در کد شما سوکت را پاره نمی‌کند.

---

## ۶.۱ چرا استخر

ساخت Session فیزیکی گران است: TCP، احراز هویت، حافظه سمت سرور. درخواست وب کوتاه است و پرشمار. استخر تعدادی Connection زنده نگه می‌دارد. `getConnection` یکی را قرض می‌دهد؛ `close` آن را به صف آزاد برمی‌گرداند.

```text
درخواست → getConnection (قرض) → SQL داخل Transaction → close (بازگشت)
                ↑                                              │
                └──────────── اتصال آزاد در HikariCP ────────┘
```

اگر همهٔ اتصال‌ها قرض باشند، فراخوان تا `connectionTimeout` منتظر می‌ماند و بعد `SQLTransientConnectionException` می‌گیرد. این صف انتظار است، نه کندی SQL. کندی SQL که اتصال را دیر برگرداند، همین صف را می‌سازد.

سقف را پایگاه‌داده هم دارد (`max_connections` در PostgreSQL). مجموع `maximumPoolSize` همهٔ نمونه‌های اپلیکیشن باید از سقف سرور، با حاشیه برای ابزار مدیریت، کمتر بماند. جزئیات ظرفیت در [backend-capacity](../../architecture/backend-capacity/00-README.md) است؛ اینجا فقط اثر روی چرخه است.

---

## ۶.۲ تنظیم‌هایی که عمر را عوض می‌کنند

نمونهٔ صریح (در Boot معمولاً `spring.datasource.hikari.*`):

```java
HikariConfig cfg = new HikariConfig();
cfg.setJdbcUrl("jdbc:postgresql://localhost:5432/shop");
cfg.setUsername("app");
cfg.setPassword("secret");
cfg.setMaximumPoolSize(10);
cfg.setMinimumIdle(2);
cfg.setConnectionTimeout(3_000);
cfg.setIdleTimeout(60_000);
cfg.setMaxLifetime(30 * 60_000);
cfg.setLeakDetectionThreshold(20_000);
HikariDataSource ds = new HikariDataSource(cfg);
```

| پارامتر | معنی در چرخه |
|---------|----------------|
| `maximumPoolSize` | بیشینهٔ Session هم‌زمان این فرآیند |
| `connectionTimeout` | حداکثر انتظار برای قرض؛ بعد از آن شکست سریع |
| `idleTimeout` | بستن اتصال بیکار اضافه (بالای `minimumIdle`) |
| `maxLifetime` | بازنشستگی اتصال حتی اگر سالم باشد، تا جلوی سوکت کهنهٔ فایروال گرفته شود |
| `leakDetectionThreshold` | اگر قرض بیش از این طول بکشد، Stack محل `getConnection` در لاگ می‌آید |
| `keepaliveTime` | پینگ سبک روی بیکارها تا تجهیزات میانی Session را بی‌صدا نکشند |

پیش‌فرض HikariCP برای حداکثر اندازه ۱۰ است. این عدد «بهینهٔ جهانی» نیست؛ تابع مدت نگه‌داشتن اتصال داخل تراکنش و تعداد Threadهای کاری است. تراکنش دراز، استخر کوچک را زودتر از CPU اشباع می‌کند.

`minimumIdle` را بی‌دلیل برابر حداکثر نگذارید مگر دلیل عملیاتی دارید. HikariCP توصیه می‌کند اندازهٔ ثابت (حداکثر معقول و بیکار نزدیک به آن) اغلب از نوسان شدید ساده‌تر است. عدد را با اندازه‌گیری صف قرض انتخاب کنید، نه با حدس.

---

## ۶.۳ قرارداد بازگشت

کدی که `DataSource` استخری می‌گیرد همان try-with-resources فصل ۳ را دارد. تفاوت در معنای `close` است:

- Statement و ResultSet واقعاً بسته می‌شوند.
- Connection فیزیکی زنده می‌ماند.
- وضعیت خطرناک (تراکنش aborted، `autoCommit` خاموش‌مانده) باید قبل از بازگشت اصلاح شود. HikariCP هنگام بازگشت، تراکنش باز را Rollback می‌کند و `autoCommit` را بازیابی می‌کند. روی این تور ایمنی حساب کنید، ولی تراکنش را خودتان در مرز درست تمام کنید (فصل ۵).

اتصال را در فیلد Singleton ذخیره نکنید. هر واحد کار قرض می‌گیرد و پس می‌دهد. نگه داشتن ارجاع `Connection` بعد از `close` و استفادهٔ دوباره، استفاده از شیء بازنشسته است.

اعتبارسنجی (`connectionTestQuery` یا JDBC `isValid`) وقتی است که اتصال مرده را قبل از تحویل به درخواست تشخیص دهید. پینگ اضافه روی هر قرض، ظرفیت را می‌خورد؛ `maxLifetime` کوتاه‌تر از مهلت بیکاری تجهیزات شبکه معمولاً کافی است.

---

## ۶.۴ علامت‌های اندازهٔ غلط

| علامت | خوانش محتمل |
|--------|----------------|
| Timeout قرض در حالی که CPU پایگاه بیکار است | استخر کوچک، یا تراکنش/قفل طولانی |
| صدها اتصال بیکار سمت سرور | `maximumPoolSize` بزرگ × تعداد Pod |
| خطای دوره‌ای «connection reset» | `maxLifetime` طولانی‌تر از مهلت NAT/فایروال |
| لاگ leak | Connection یا تراکنش بعد از پایان کار منطقی هنوز باز است |

لاگ leak را با باگ کندی کوئری قاطی نکنید: آستانه را کمی بالاتر از کندترین تراکنش مجاز بگذارید تا هشدار، نشت واقعی یا تراکنش بی‌مرز را نشان دهد (فصل ۲۲).

در Spring Boot، Bean پیش‌فرض `HikariDataSource` است اگر استخر دیگری نیاورده باشید. تنظیم در [spring-boot](../spring-boot/00-README.md) همان منبعی است که `JdbcTemplate` و JPA از آن قرض می‌گیرند. مسیر شیء تا Bean در [java-backend](../java-backend/00-README.md) است.

---

## ۶.۵ آزمایش فکری

`maximumPoolSize` برابر ۲۰ است و هر درخواست یک تراکنش ۲ ثانیه‌ای باز می‌کند. حدود چند درخواست در ثانیه را استخر تحمل می‌کند، اگر هر درخواست دقیقاً یک اتصال تا پایان تراکنش نگه دارد؟

سقف تقریبی: ۲۰ ÷ ۲ = ۱۰ درخواست در ثانیه، فارغ از سرعت CPU. بقیه در صف `connectionTimeout` می‌مانند. کوتاه کردن تراکنش اغلب از بزرگ کردن استخر مؤثرتر است.

---

## ۶.۶ جمع‌بندی

استخر یعنی Sessionهای آماده و چرخهٔ قرض/بازگشت. `close` در کد اپلیکیشن بازگشت است. اندازه را با مدت نگهداری اتصال و سقف سرور تنظیم کنید، نه با تعداد کاربر آنلاین. `leakDetectionThreshold` ابزار دیدن عمر غیرعادی است.

فصل بعد همین `DataSource` را به `JdbcTemplate` در Spring می‌سپارد بدون اینکه چرخه را پنهان کند.

---

[← قبلی](05-jdbc-transactions-commit-rollback.md) | [فهرست](00-README.md) | [بعدی →](07-spring-datasource-and-jdbctemplate.md)
