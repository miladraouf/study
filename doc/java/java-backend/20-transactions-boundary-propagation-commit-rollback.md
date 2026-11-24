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

# ۲۰. Transaction: مرز، Propagation، Commit و Rollback

**هدف یادگیری:** مرز Transaction (تراکنش) را در Spring ببینید؛ Commit/Rollback را به Exception وصل کنید؛ و Propagation را در حد تصمیم روزمره بفهمید.

**پیش‌نیاز:** فصل‌های ۱۸–۱۹. عمق → [java-persistence](../java-persistence/00-README.md).

**خروجی پایان فصل:** برای یک متد `@Transactional` می‌گویید Connection کی Borrow می‌شود و چه Exceptionای Rollback می‌کند.

---

## ۲۰.۱ واحد کار اتمی

Transaction یعنی چند خواندن/نوشتن یا همه با هم دیده شوند یا هیچ‌کدام (در حد Isolation انتخابی).

```text
BEGIN
  SQL...
COMMIT   -- یا ROLLBACK
```

---

## ۲۰.۲ چرخه در Spring

```text
فراخوانی از بیرون به Bean Proxy
  → TransactionInterceptor شروع Tx (و Borrow Connection)
  → اجرای متد
  → موفق: Commit
  → RuntimeException (پیش‌فرض): Rollback
  → Return Connection به Pool
```

خودفراخوانی داخل همان کلاس (`this.method()`) Proxy را دور می‌زند → Tx شروع نمی‌شود.

---

## ۲۰.۳ کجا مرز بگذاریم؟

- مرز کسب‌وکار در Service — نه در Repository به‌ازای هر Query ساده، نه معمولاً در Controller
- کوتاه نگه دارید؛ کار خارجی (HTTP بیرون، ایمیل) را بیرون از Tx انجام دهید یا با الگوی Outbox (فصل ۲۷)

---

## ۲۰.۴ Propagation (خلاصهٔ کاربردی)

| نوع | ایده |
|-----|------|
| `REQUIRED` (پیش‌فرض) | به Tx موجود بپیوند؛ وگرنه بساز |
| `REQUIRES_NEW` | Tx جدید؛ قبلی را معلق کن |
| `NOT_SUPPORTED` | خارج از Tx اجرا کن |

`REQUIRES_NEW` برای لاگ ممیزی که حتی با Rollback کار اصلی باید بماند — با هزینهٔ Connection بیشتر.

---

## ۲۰.۵ Isolation و واقعیت

سطح Isolation تناقض‌های همزمانی (dirty read، …) را کم/زیاد می‌کند و با قفل/کارایی معامله می‌کند. پیش‌فرض DB را بدون دلیل عوض نکنید؛ برای تعارض داده اغلب Optimistic Lock کافی است (فصل ۲۱ و مجموعهٔ persistence).

---

## ۲۰.۶ جمع‌بندی

`@Transactional` حاشیه نیست؛ Proxy + Connection + BEGIN/COMMIT است. فصل بعد Entity Lifecycle روی همین مرز می‌نشیند.

---

[← قبلی](19-connection-pool-borrow-lifecycle.md) | [فهرست](00-README.md) | [بعدی →](21-jpa-entity-lifecycle-and-persistence-context.md)
