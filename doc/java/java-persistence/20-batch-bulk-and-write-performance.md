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

# ۲۰. Batch، Bulk و Performance Writing

**هدف یادگیری:** نوشتن انبوه را با چرخهٔ درست انجام دهید: JDBC Batch روی یک Connection، محدود کردن Persistence Context، و جدا کردن Bulk JPQL از Dirty Checking.

**پیش‌نیاز:** فصل‌های ۴، ۱۳ و ۱۹. حافظه در [java-backend](../java-backend/00-README.md). تنظیم JPA در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** یک حلقهٔ ده هزار درج را طوری طراحی می‌کنید که هم Batch شود و هم زمینهٔ Entity هر چند صد ردیف خالی شود، و می‌دانید چرا `IDENTITY` دسته‌بندی را می‌شکند.

---

## ۲۰.۱ سه معنای «دسته»

| مسیر | چه چیزی دسته می‌شود | حالت Entity |
|------|---------------------|-------------|
| `PreparedStatement.addBatch` | چند اجرای یک قالب روی یک Connection | Entityای در کار نیست |
| `hibernate.jdbc.batch_size` | INSERT و UPDATEهای Flush در گروه‌های JDBC | Managed تا وقتی clear کنید |
| JPQL با `@Modifying` | یک UPDATE یا DELETE سمت سرور | زمینه را دور می‌زند |

هر سه هنوز داخل Transaction هستند اگر شما مرز گذاشته باشید. Batch با Commit یکی نیست. یک تراکنش ده هزار ردیفی، WAL و قفل را بزرگ می‌کند و Connection را طولانی نگه می‌دارد. دسته‌های چندصدتایی با Commit دوره‌ای اغلب از یک تراکنش غول‌آسا سالم‌ترند، به‌شرط آنکه نیمه‌کاره ماندن از نظر کسب‌وکار قابل ادامه باشد.

---

## ۲۰.۲ JDBC خام

```java
String sql = "INSERT INTO notes(body) VALUES (?)";
try (Connection conn = ds.getConnection();
     PreparedStatement ps = conn.prepareStatement(sql)) {
    conn.setAutoCommit(false);
    int n = 0;
    for (String body : bodies) {
        ps.setString(1, body);
        ps.addBatch();
        if (++n % 500 == 0) {
            ps.executeBatch();
        }
    }
    ps.executeBatch();
    conn.commit();
}
```

یک Prepare، چند Bind، رفت‌وبرگشت کمتر. پارامترها همچنان Bind هستند (فصل ۴). `executeBatch` آرایهٔ تعداد اثر هر دستور را می‌دهد؛ صفر یا استثنای دسته‌ای را نادیده نگیرید. درایور PostgreSQL دسته‌ای را وقتی واقعاً گروه‌بندی می‌کند که SQL یکی باشد. پارامتر `rewriteBatchedInserts=true` در URL چند INSERT را به یک INSERT چندمقداری تبدیل می‌کند؛ معنا همان تراکنش است، شکل روی سیم فرق می‌کند.

این مسیر Persistence Context ندارد. برای بارگذاری فایل، اغلب از Hibernate مستقیم سریع‌تر و پیش‌بینی‌پذیرتر است.

---

## ۲۰.۳ Hibernate و حافظهٔ زمینه

هر `persist` نمونه را تا پایان زمینه در سطح ۱ نگه می‌دارد (فصل ۱۹). ده هزار Entity یعنی ده هزار snapshot. Heap قبل از آنکه پایگاه خسته شود تمام می‌شود. مدل حافظه در [java-backend](../java-backend/00-README.md).

```java
@Transactional
public void importNotes(List<String> bodies) {
    for (int i = 0; i < bodies.size(); i++) {
        em.persist(new Note(bodies.get(i)));
        if (i % 500 == 0) {
            em.flush();
            em.clear();
        }
    }
}
```

`flush` SQL را می‌فرستد؛ `clear` سطح ۱ را رها می‌کند. بعد از `clear` به نمونه‌های قبلی به‌عنوان Managed دست نزنید (فصل ۱۴).

خواص همراه:

```yaml
spring.jpa.properties.hibernate.jdbc.batch_size: 50
spring.jpa.properties.hibernate.order_inserts: true
spring.jpa.properties.hibernate.order_updates: true
```

`order_inserts` دستورهای هم‌شکل را کنار هم می‌چیند تا Batch واقعاً پر شود. بدون آن، ترتیب گراف والد و فرزند ممکن است دسته را بشکند. این کلیدها کنار بقیهٔ خواص JPA در [spring-boot](../spring-boot/00-README.md) قرار می‌گیرند.

`GenerationType.IDENTITY` در Hibernate درج را یکی‌یکی Flush می‌کند تا کلید برگردد؛ `batch_size` روی آن INSERTها اثر عملی ندارد. برای بار انبوه، Sequence با `allocationSize` بزرگ (و sequence پایگاه هماهنگ با همان گام) اجازه می‌دهد id در حافظه تخصیص یابد و INSERT دسته شود. این تصمیم Schema است (فصل ۲۱).

یک `@Transactional` دور کل import یعنی یک Connection تا انتها (فصل ۱۸). اگر حلقه طولانی است، تراکنش را در لایهٔ بالاتر تکه‌تکه کنید: متد تراکنشی هر تکه از Proxy جدا صدا زده شود، نه با `this` داخل همان تراکنش باز.

---

## ۲۰.۴ Bulk JPQL

```java
@Modifying(clearAutomatically = true)
@Query("update Note n set n.body = concat(n.body, :suffix) where n.id in :ids")
int append(String suffix, Collection<Long> ids);
```

یک SQL، بدون بار کردن Entity، بدون Dirty Checking. نسخهٔ `@Version` را JPQL خودش زیاد نمی‌کند مگر در عبارت SET بیاورید؛ وگرنه قفل خوش‌بینانه (فصل ۱۷) از هم می‌پاشد. زمینه را `clearAutomatically` کنید تا سطح ۱ کهنه نماند. کش سطح ۲ هم با این UPDATE بی‌خبر می‌ماند مگر ناحیه را باطل کنید.

`StatelessSession` در Hibernate حالت و snapshot نگه نمی‌دارد و برای بارگذاری مناسب است، ولی Cascade، Dirty Checking و سطح ۱ را ندارید. اگر از آن استفاده می‌کنید، چرخه را «SQL با پوستهٔ Entity» حساب کنید نه JPA روزمره.

---

## ۲۰.۵ آزمایش فکری

`batch_size` برابر ۵۰ است، استراتژی کلید `IDENTITY` است، و حلقه `persist` بدون `clear` دارد. انتظار چه رفتاری را دارید؟

پاسخ: درج‌ها اغلب تکی می‌روند چون کلید IDENTITY باید فوری برگردد، و حافظهٔ زمینه تا Commit رشد می‌کند. عدد batch به‌تنهایی هیچ‌کدام را علاج نمی‌کند. Sequence یا JDBC خام، به‌اضافهٔ تکه‌تکه کردن زمینه، لازم است.

---

## ۲۰.۶ جمع‌بندی

Batch یعنی چند دستور هم‌قالب روی یک Connection در یک تراکنش. زمینهٔ JPA را دوره‌ای Flush و clear کنید وگرنه سطح ۱ جا را می‌گیرد. `IDENTITY` دسته‌بندی درج Hibernate را از کار می‌اندازد. Bulk JPQL سریع است و نسخه و کش را با خبر نمی‌کند مگر خودتان در عبارت و در ابطال لحاظ کنید. اندازهٔ تراکنش را با قفل و WAL تنظیم کنید، نه فقط با راحتی یک Annotation.

فصل بعد همین Schemaای که Batch به آن وابسته است را در چرخهٔ Deploy قرار می‌دهد.

---

[← قبلی](19-first-and-second-level-cache.md) | [فهرست](00-README.md) | [بعدی →](21-schema-migration-flyway-liquibase.md)
