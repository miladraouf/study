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

# ۸. `@Transactional` برای روزمره

**هدف یادگیری:** `@Transactional` را به‌عنوان مرز Transaction (تراکنش) روی متد public سرویس بگذارید و اثرش را روی قرض Connection و Rollback ببینید، نه به‌عنوان «برچسب ذخیره در پایگاه».

**پیش‌نیاز:** فصل‌های ۵ و ۷. Proxy (نماینده) در سطح استفادهٔ روزمره؛ درون‌مایه‌اش فصل ۱۸ است. مسیر متد در [spring-boot](../spring-boot/00-README.md) و [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** محل درست Annotation، معنای `readOnly`، و دلیل بی‌اثر بودن فراخوانی درونی `this.method()` را با یک مثال توضیح می‌دهید.

---

## ۸.۱ مرز را کجا بگذارید

پیش‌فرض درست: روی متد public لایهٔ Service که یک واحد کار کسب‌وکار است. Controller فقط ورودی را به سرویس می‌دهد. Repository هر فراخوانی را تراکنش مستقل نکنید اگر دو Repository باید اتمی باشند؛ آن دو باید زیر یک مرز سرویس باشند.

```java
@Service
public class OrderService {
    private final OrderRepository orders;
    private final ItemRepository items;

    public OrderService(OrderRepository orders, ItemRepository items) {
        this.orders = orders;
        this.items = items;
    }

    @Transactional
    public void place(long userId, String sku) {
        long orderId = orders.insert(userId);
        items.insert(orderId, sku); // شکست اینجا هر دو را Rollback می‌کند
    }
}
```

چرخه وقتی متد از **بیرون** Bean صدا زده شود:

1. Proxy وارد می‌شود و اگر تراکنش فعالی نباشد یکی می‌سازد (انتشار پیش‌فرض `REQUIRED`، فصل ۱۲).
2. `JpaTransactionManager` یا `DataSourceTransactionManager` یک Connection قرض می‌گیرد، `autoCommit` را خاموش می‌کند و آن را به Thread می‌بندد.
3. JDBC/JPA همان Connection را برمی‌دارند.
4. خروج عادی: Commit، سپس Return اتصال به Pool.
5. `RuntimeException` یا `Error`: Rollback، سپس Return.

`SQLException` خام را معمولاً نمی‌بینید؛ Template/JPA آن را به `DataAccessException` تبدیل کرده که زیرکلاس `RuntimeException` است و Rollback می‌شود.

---

## ۸.۲ آنچه Annotation انجام نمی‌دهد

فراخوانی درونی Proxy را دور می‌زند:

```java
public void place(long userId, String sku) {
    write(userId, sku); // this.write — Annotation روش write دیده نمی‌شود
}

@Transactional
public void write(long userId, String sku) { /* ... */ }
```

`place` اگر خودش تراکنش نداشته باشد، `write` هم مرز ندارد. راه‌حل روزمره: واحد کار را از Bean دیگر صدا بزنید، یا Annotation را روی همان متد ورودی بگذارید. جزئیات Proxy در فصل ۱۸ و در [spring-boot](../spring-boot/00-README.md) است.

Annotation روی متد private یا protected اثر استاندارد Spring AOP را ندارد چون Proxy متد public را واسط می‌کند (CGLIB روی public). روی اینترفییس self-invocation باز هم Proxy را رد نمی‌کند.

`readOnly = true` یک راهنما است: برای JDBC یعنی Connection فقط‌خواندنی اگر درایور احترام بگذارد؛ برای Hibernate یعنی Flush (تخلیه) در پایان تراکنش انتظار نوشته ندارد و می‌تواند بهینه‌سازی کند. جلوی `INSERT` را در سطح کامپایلر نمی‌گیرد. اگر داخلش Entity را عوض کنید، رفتار را «بی‌خطر» فرض نکنید.

```java
@Transactional(readOnly = true)
public Note view(long id) {
    return notes.find(id);
}
```

خواندن‌های فقط‌نمایش را `readOnly` کنید تا اتصال و زمینهٔ پایداری بیهوده کثیف نشوند. نوشتن را در متد جدا با تراکنش خواندنی-نوشتنی بگذارید.

---

## ۸.۳ Rollback روزمره

پیش‌فرض: Rollback برای `RuntimeException` و `Error`؛ Commit برای خروج عادی، **حتی اگر** استثنای چک‌شده پرتاب شود. این برعکس تصور «هر Exception یعنی Rollback» است.

برای استثنای کسب‌وکار چک‌شده، یا آن را Unchecked کنید، یا صریح بنویسید:

```java
@Transactional(rollbackFor = InsufficientFundsException.class)
public void pay(long id) throws InsufficientFundsException {
    // ...
}
```

قورت دادن استثنا داخل متد تراکنشی و برگرداندن `null` یعنی Commit. لاگ خطا بدون پرتاب مجدد، واحد کار را موفق اعلام می‌کند.

تراکنش را دور کل درخواست HTTP، شامل تماس شبکهٔ بیرونی، نگذارید. تا وقتی Connection قرض است، ظرفیت Pool اشغال است (فصل ۶). تماس درگاه را بیرون مرز انجام دهید و فقط نوشتن نتیجه را داخل تراکنش کوتاه بگذارید. مسیر درخواست در [java-backend](../java-backend/00-README.md) نشان می‌دهد Transaction یکی از بازه‌های میانی است، نه عمر کل Socket.

---

## ۸.۴ چند دام پرتکرار

| دام | اثر روی چرخه |
|-----|----------------|
| `@Transactional` فقط روی Repository `save` | هر save جدا Commit می‌شود اگر سرویس مرز نداشته باشد |
| کار طولانی داخل متد | Connection تا پایان متد برنمی‌گردد |
| catch کلی و ادامه | Rollback لغو می‌شود |
| باز کردن Lazy بعد از return | تراکنش تمام شده؛ فصل ۱۱ |
| فرض اتمی بودن بین دو سرویس جدا که هر کدام REQUIRED دارند | اگر هر دو از یک متد تراکنشی صدا زده شوند به همان تراکنش می‌پیوندند؛ اگر جدا باشند جدا Commit می‌شوند |

انتشار پیش‌فرض `REQUIRED` یعنی «اگر هست بپیوند، وگرنه بساز». تفاوت `REQUIRES_NEW` را تا فصل ۱۲ لازم ندارید؛ فقط بدانید Commit داخلی مستقل می‌تواند حتی وقتی بیرونی Rollback می‌شود دوام بماند.

---

## ۸.۵ آزمایش فکری

`place` تراکنشی است. داخلش `mail.send()` یک RuntimeException می‌دهد بعد از `insert`. سفارش Commit شده است؟

پاسخ: نه، اگر استثنا از متد `place` خارج شود. اگر `catch` داخل `place` آن را ببلعد، Commit می‌شود. ارسال ایمیل داخل همین مرز هم یعنی اتصال تا پایان SMTP نگه داشته شده؛ طراحی بهتر: ثبت «باید ایمیل شود» در پایگاه، و ارسال بعد از Commit.

---

## ۸.۶ جمع‌بندی

`@Transactional` روی متد public سرویس، Connection را برای یک واحد کار قرض می‌گیرد و در پایان Commit یا Rollback می‌کند. Proxy فقط وقتی کار می‌کند که صدا از بیرون Bean بیاید. استثنای چک‌شده به‌تنهایی Rollback نمی‌سازد. تراکنش را کوتاه و دور منطق اتمی داده نگه دارید.

فصل بعد از SQL صریح به Entity و نگاشت پایهٔ JPA می‌رود؛ مرز تراکنش همین می‌ماند.

---

[← قبلی](07-spring-datasource-and-jdbctemplate.md) | [فهرست](00-README.md) | [بعدی →](09-jpa-entity-and-basic-mapping.md)
