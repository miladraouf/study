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

# ۱۵. Relationshipها: Ownership و Cascade

**هدف یادگیری:** Owning Side (سمت مالک) را از سمت معکوس جدا کنید و Cascade (آبشار) را به‌عنوان تکثیر عملیات چرخهٔ حیات ببینید، نه به‌عنوان «رابطهٔ دوطرفهٔ جادویی».

**پیش‌نیاز:** فصل‌های ۱۱ و ۱۴. مدل شیء در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای یک `@ManyToOne` / `@OneToMany` می‌گویید کلید خارجی کدام جدول است، چرا فقط تغییر یک سمت UPDATE نمی‌سازد، و `CascadeType.REMOVE` روی کجا خطرناک است.

---

## ۱۵.۱ کلید خارجی فقط یک جا نوشته می‌شود

در رابطهٔ سفارش و قلم، ستون `order_id` روی جدول قلم است. موجودیتی که آن ستون را نگاشت می‌کند سمت مالک است. سمت دیگر `mappedBy` دارد و معکوس است: برای خواندن در گراف شیء مفید است، برای نوشتن کلید خارجی دستور SQL نمی‌سازد.

```java
@Entity
public class Item {
    @Id @GeneratedValue
    private Long id;

    @ManyToOne(optional = false, fetch = FetchType.LAZY)
    @JoinColumn(name = "order_id", nullable = false)
    private Order order;

    public void setOrder(Order order) { this.order = order; }
}

@Entity
public class Order {
    @Id @GeneratedValue
    private Long id;

    @OneToMany(mappedBy = "order")
    private List<Item> items = new ArrayList<>();

    public void addItem(Item item) {
        items.add(item);
        item.setOrder(this); // هر دو سمت در حافظه؛ مالک همان Item است
    }
}
```

`FetchType.LAZY` روی `@ManyToOne` پیش‌فرض مشخصات JPA را عوض می‌کند (پیش‌فرض EAGER است). در سرویس وب، Lazy به‌اضافهٔ بارگذاری صریح معمولاً از EAGER ناخواسته بهتر است (فصل ۱۱). این انتخاب چرخهٔ SQL را عوض می‌کند، نه مالکیت را.

اگر فقط `order.getItems().add(item)` را صدا بزنید و `item.setOrder` را نه، مجموعهٔ حافظه قلم را نشان می‌دهد ولی Flush ممکن است `order_id` را null بگذارد. همگام کردن دو سمت، کار کد شماست مگر کمک‌متدهایی مثل `addItem` بنویسید.

---

## ۱۵.۲ انواع رابطه در یک نگاه

| نگاشت | مالک پیش‌فرض | جدول اضافه | دام روزمره |
|--------|----------------|------------|------------|
| `@ManyToOne` | همین سمت (FK) | نه | EAGER پیش‌فرض، N+1 برعکس |
| `@OneToMany` | سمت `mappedBy` اگر دوطرفه باشد | اگر `mappedBy` نباشد، جدول پیوند |
| `@OneToOne` | سمت دارای `@JoinColumn` | نه | Lazy روی سمت معکوس اغلب بی‌اثر می‌ماند مگر bytecode enhancement |
| `@ManyToMany` | سمتی که `mappedBy` ندارد | بله | `CascadeType.ALL` تقریباً همیشه غلط است |

`@ManyToMany` با جدول پیوند برای رابطهٔ واقعی ساده است. وقتی جدول پیوند ستون داده (تعداد، زمان) دارد، آن را Entity مستقل کنید تا چرخهٔ حیات خودش را داشته باشد. رابطهٔ ضمنی، Flush و حذف را غیرقابل‌پیش‌بینی می‌کند.

`optional = false` یعنی نگاشت Join اجباری است. با ستون `NOT NULL` پایگاه یکی کنید. نبودن ردیف والد هنگام Flush خطای قید است و تراکنش Rollback می‌شود (فصل ۸).

---

## ۱۵.۳ Cascade تکثیر حالت است

`CascadeType.PERSIST` یعنی `persist` والد، فرزند تازه را هم مدیریت‌شده می‌کند. `MERGE` همین کار را برای merge می‌کند. `REMOVE` یعنی `remove` والد، فرزند را هم در صف حذف می‌گذارد. `ALL` همهٔ این‌ها به‌اضافهٔ `REFRESH` و `DETACH` است. `orphanRemoval = true` یعنی کندن فرزند از مجموعهٔ مالک (یا null کردن تک‌فرزند) مثل حذف فرزند است، حتی اگر والد حذف نشود.

```java
@OneToMany(mappedBy = "order", cascade = CascadeType.PERSIST, orphanRemoval = true)
private List<Item> items = new ArrayList<>();
```

`orphanRemoval` فقط برای `@OneToOne` و `@OneToMany` معنی دارد، جایی که فرزند بدون والد در مدل شما حق حیات ندارد. روی `@ManyToMany` استفاده نمی‌شود؛ حذف پیوند نباید لزوماً موجودیت طرف دیگر را نابود کند.

`CascadeType.REMOVE` روی `@ManyToMany` یعنی حذف یک برچسب، همه‌چیزهایی را که به آن وصل‌اند در معرض حذف آبشاری قرار می‌دهد. این باگ دادهٔ Production است. برای پیوند، فقط سطر جدول پیوند باید حذف شود و آن کار با درآوردن از مجموعهٔ مالک انجام می‌شود، بدون REMOVE روی Entity طرف مقابل.

آبشار، تراکنش جدا نمی‌سازد. همهٔ INSERT/DELETEها در Flush همان Transaction و روی همان Connection می‌روند. اگر فرزند Transient باشد و Cascadeِ PERSIST نباشد، هنگام Flush خطای «اشاره به موجودیت ذخیره‌نشده» می‌گیرید. درمان یا persist صریح فرزند است یا Cascade.

---

## ۱۵.۴ ترتیب حذف و کلید خارجی

حذف والد قبل از فرزند، اگر FK بدون `ON DELETE CASCADE` پایگاه باشد، در Flush شکست می‌خورد. Hibernate سعی می‌کند ترتیب را درست کند، ولی ترکیب یتیم، حذف دستی، و قید DEFERRABLE رفتار را عوض می‌کند. اگر SQL حذف را خودتان نمی‌فهمید، Cascade را ساده‌تر کنید نه پیچیده‌تر.

`ON DELETE CASCADE` در پایگاه، حذف را حتی برای SQL خارج از JPA هم انجام می‌دهد. آن وقت زمینهٔ JPA ممکن است فرزند را هنوز Managed بداند. یکی از دو جا را مسئول حذف کنید تا دو چرخه با هم مسابقه ندهند. مهاجرت این قید در فصل ۲۱ است.

بارگذاری دوطرفه در JSON اگر هر دو طرف را سریال کنید حلقهٔ بی‌انتها می‌سازد. این مشکل چرخهٔ Entity نیست ولی علامت مدل دوطرفه است. DTO در مرز HTTP ([spring-boot](../spring-boot/00-README.md)) حلقه را قطع می‌کند.

---

## ۱۵.۵ آزمایش فکری

`item.setOrder(other)` را صدا می‌زنید ولی `order.items` را در حافظه دست نمی‌زنید. بعد از Commit، قلم به کدام سفارش وصل است؟

پاسخ: به `other`، چون مالک FK سمت `Item` است. مجموعهٔ `order.items` اگر از قبل در همین زمینه بار شده باشد ممکن است تا Refresh عضو کهنه را نشان دهد. حافظهٔ سمت معکوس را خودتان همگام کنید یا بعد از Commit دوباره بخوانید.

---

## ۱۵.۶ جمع‌بندی

سمت مالک تنها نویسنده‌ٔ کلید خارجی است. `mappedBy` آیینهٔ حافظه است. Cascade عملیات چرخهٔ حیات را در همان تراکنش تکثیر می‌کند. `REMOVE` و `orphanRemoval` را فقط جایی بگذارید که عمر فرزند واقعاً زیرمجموعهٔ والد است. هر دو سمت حافظه را در متد کمکی هم‌خوان نگه دارید.

فصل بعد هزینهٔ نخواندن همین رابطه‌ها را در تعداد SQL می‌شمارد.

---

[← قبلی](14-full-entity-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](16-nplusone-join-fetch-and-pagination.md)
