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

# ۹. Entity و Mapping پایهٔ JPA

**هدف یادگیری:** Entity (موجودیت) را از ردیف جدول جدا کنید و نگاشت پایه (`@Entity`، `@Id`، ستون، نوع ساده) را طوری بنویسید که چرخهٔ شیء و چرخهٔ SQL قاطی نشوند.

**پیش‌نیاز:** فصل ۸. کلاس و فیلد در [java-backend](../java-backend/00-README.md). راه‌اندازی `spring-boot-starter-data-jpa` در [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** یک Entity با کلید، ستون صریح و نوع امن می‌نویسید و می‌گویید `new Entity()` هنوز هیچ Connection و هیچ INSERTی مصرف نکرده است.

---

## ۹.۱ Entity شیء است، جدول قرارداد ذخیره‌سازی

تا وقتی شیء به Persistence Context (بافت پایداری) سپرده نشده، JPA وجودش را نمی‌بیند. سازندهٔ جاوا پایگاه‌داده را لمس نمی‌کند.

```java
@Entity
@Table(name = "notes")
public class Note {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "body", nullable = false, length = 500)
    private String body;

    protected Note() {
        // JPA برای بازسازی ردیف به سازندهٔ بدون‌آرگومان نیاز دارد
    }

    public Note(String body) {
        this.body = body;
    }

    public Long getId() { return id; }
    public String getBody() { return body; }
    public void setBody(String body) { this.body = body; }
}
```

`@Id` هویت پایدار است. تا قبل از Flush، با استراتژی `IDENTITY` ممکن است `id` هنوز null باشد چون سرور مقدار را هنگام INSERT می‌دهد. این همان لحظه‌ای است که Entity از «شیء جدید» به «ردیف شناخته‌شده» نزدیک می‌شود (حالت‌ها در فصل ۱۴).

نام پیش‌فرض جدول از روی نام کلاس است و نام ستون از روی فیلد. در کد محصول نام‌ها را صریح کنید تا تغییر نام جاوا، Schema (شما) را بی‌صدا عوض نکند. تولید Schema با `ddl-auto=update` ابزار یادگیری است، نه مسیر Deploy (فصل ۲۱).

---

## ۹.۲ دسترسی فیلد، نه جادوی Getter

اگر Annotation روی فیلد باشد، Hibernate فیلد را مستقیم می‌خواند (Field Access). منطق داخل getter هنگام Flush صدا زده نمی‌شود. اعتبارسنجی کسب‌وکار را در سازنده یا متد صریح بگذارید، نه در getter که ممکن است وسط Dirty Checking (تشخیص کثیفی) اجرا شود یا نشود.

`@Transient` فیلد را از نگاشت حذف می‌کند: در حافظه هست، در INSERT نیست. با کلمهٔ `transient` زبان جاوا (سریال‌سازی) یکی نیست.

انواع روزمره:

| جاوا | ستون معمول | نکته |
|------|------------|------|
| `Long` برای کلید | `bigint` | از `long` اولیه برای کلید پرهیز کنید؛ ۰ با «ندارم» قاطی می‌شود |
| `String` | `varchar(n)` | `length` را با ستون واقعی یکی کنید |
| `BigDecimal` | `numeric` | پول و مقدار دقیق |
| `Instant` / `OffsetDateTime` | `timestamptz` | منطقهٔ زمانی را در نوع جاوا گم نکنید |
| `enum` | `varchar` با `@Enumerated(EnumType.STRING)` | `ORDINAL` با جابه‌جایی ثابت enum داده را خراب می‌کند |

`@Embeddable` یک Value Object (شیء ارزشی) را در چند ستون همان جدول پهن می‌کند؛ جدول جدا نمی‌سازد و چرخهٔ Entity مستقل ندارد.

---

## ۹.۳ هویت و برابری

دو شیء Managed با یک `@Id` در یک Persistence Context همان نمونهٔ جاوا هستند (هویت نخست‌سطح، فصل ۱۳). بعد از Detach (جدا شدن)، ممکن است دو نمونه برای یک کلید داشته باشید. `equals`/`hashCode` بر اساس کلید تولیدی، قبل از INSERT ناپایدار است: شیء داخل `HashSet` بعد از گرفتن id «گم» می‌شود.

برای Entityهای تازه، یا برابری را بر پایهٔ کلید کسب‌وکار پایدار بگذارید، یا تا وقتی id قطعی نشده شیء را در مجموعه‌هایی که hash را ذخیره می‌کنند نگذارید. این باگ حافظه است و Rollback پایگاه repairاش نمی‌کند.

---

## ۹.۴ نگاشت هنوز SQL اجرا نمی‌کند

`@Column(nullable = false)` اعتبار JPA هنگام Flush است، نه الزاماً همان لحظهٔ `setBody(null)`. شکست ممکن است `PropertyValueException` قبل از SQL باشد یا `NOT NULL` سمت سرور. هر دو داخل تراکنش جاری Rollback می‌شوند اگر به RuntimeException برسند (فصل ۸).

Connection در لحظهٔ `new Note("hi")` قرض نمی‌شود. قرض هنگام شروع تراکنش و اولین نیاز به Session است. این تفکیک را در طراحی نگه دارید: ساختن گراف شیء ارزان است؛ باز کردن تراکنش ظرفیت Pool را می‌گیرد (فصل ۶).

Bootstrap در [spring-boot](../spring-boot/00-README.md) واحد پایداری را با دیدن `@Entity` روی Classpath می‌سازد. اگر کلاس Entity در بسته‌ای باشد که اسکن نمی‌شود، نگاشت اصلاً بار نمی‌شود — مشکل لایهٔ [java-backend](../java-backend/00-README.md) (کشف Bean/کلاس)، نه SQL.

---

## ۹.۵ آزمایش فکری

یک `Note` می‌سازید، `body` را ست می‌کنید، و متد بدون `@Transactional` تمام می‌شود. جدول خالی است. آیا Entity «ذخیره نشده چون JPA خراب است»؟

پاسخ: هیچ‌کس آن را به Persistence Context نداد و تراکنشی Commit نشد. نگاشت فقط دستورالعمل است. تا `persist`/`save` و Flush و Commit نیاید، ردیفی نیست.

---

## ۹.۶ جمع‌بندی

Entity کلاس جاوا با هویت و نقشهٔ ستون است. `new` نه Connection می‌گیرد و نه INSERT می‌زند. کلید، نوع شمارشی رشته‌ای، و برابری پایدار را از همین ابتدا درست کنید تا چرخهٔ حالت در فصل ۱۴ غافلگیرتان نکند.

فصل بعد Repository این Entity را در کوئری روزمره به کار می‌گیرد.

---

[← قبلی](08-transactional-for-everyday-use.md) | [فهرست](00-README.md) | [بعدی →](10-repositories-and-everyday-queries.md)
