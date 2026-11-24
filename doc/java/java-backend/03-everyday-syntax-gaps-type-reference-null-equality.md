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

# ۳. شکاف‌های سینتکس روزمره: Type، Reference، null و Equality

**هدف یادگیری:** چیزهایی از زبان جاوا را که «بلدید» اما چرخه‌شان مبهم مانده — Type (نوع)، Reference (ارجاع)، `null` و Equality (برابری) — طوری ببینید که در بک‌اند باعث باگ خاموش نشوند.

**پیش‌نیاز:** فصل‌های ۱ و ۲. نوشتن روزمرهٔ کلاس و متد.

**خروجی پایان فصل:** تفاوت `==` و `equals`، هویت شیء در برابر برابری مقداری، و مسیر یک `NullPointerException` را با چرخهٔ Reference توضیح می‌دهید.

---

## ۳.۱ Type در Compile در برابر واقعیت Runtime

جاوا زبان Statically Typed است: کامپایلر Type را چک می‌کند. اما در Runtime:

- برای Reference Type، مقدار واقعی یک **Reference** است (یا `null`) که به شیء روی Heap اشاره می‌کند — نه خودِ شیء داخل متغیر.
- Genericها Type Erasure می‌شوند (فصل ۶).
- Cast اشتباه → `ClassCastException` در Runtime.

```java
Object value = "42";
String s = (String) value;   // OK
Integer i = (Integer) value; // ClassCastException
```

چرخه: متغیر Stack یک Reference نگه می‌دارد؛ شیء روی Heap زندگی می‌کند تا دیگر Reachable نباشد (فصل ۴).

---

## ۳.۲ Primitive در برابر Wrapper

| موضوع | Primitive (`int`) | Wrapper (`Integer`) |
|--------|-------------------|---------------------|
| مقدار پیش‌فرض فیلد | `0` | `null` |
| جای ذخیرهٔ معمول | داخل شیء / Stack محلی | شیء روی Heap (+ caching برای بازهٔ کوچک) |
| Unboxing از `null` | — | `NullPointerException` |

```java
Integer total = null;
int x = total; // NPE در Unboxing — نه در «جمع»
```

در JSON/JPA گاهی `null` برای «مقدار ندارد» معنی‌دار است؛ Unboxing بی‌خبر، باگ Production می‌سازد.

---

## ۳.۳ چرخهٔ حیات یک Reference

1. **اعلان:** جای خالی برای نگه‌داشتن آدرس منطقی.
2. **انتساب:** `user = repo.find(id)` — Reference به شیء موجود یا جدید.
3. **اشتراک:** پاس‌دادن به متد فقط Reference را کپی می‌کند؛ شیء یکی است مگر Clone/کپی دفاعی.
4. **قطع Reachability:** آخرین Reference از بین برود یا بازنویسی شود.
5. **GC:** بعداً حافظه پس گرفته می‌شود — نه لزوماً همان لحظه.

```java
User a = service.load(1);
User b = a;          // همان شیء
b.setName("Ada");    // a هم همان نام را می‌بیند
a = null;            // اگر b زنده است، شیء هنوز Reachable است
```

---

## ۳.۴ معنای `null`

`null` یعنی «این Reference به هیچ شیءی اشاره نمی‌کند».

مسیر اجرای NPE:

```text
خواندن فیلد / صدا زدن متد / Unbox / طول آرایه
  روی Referenceای که null است
    → JVM NullPointerException پرتاب می‌کند
```

در بک‌اند، منبع رایج `null`:

- Optional خالی که با `get()` باز شده
- Map بدون کلید
- فیلد JSON نیامده + Binding به Wrapper
- Associationی JPA که Load نشده و دسترسی اشتباه

ترجیح مدرن: `Optional` در مرز برگشتی Service، و Validation صریح روی ورودی API — نه پخش `null` در عمق دامنه بدون قرارداد.

---

## ۳.۵ Equality: `==` در برابر `equals` / `hashCode`

| عملگر/متد | چه چیزی را می‌سنجد |
|-----------|---------------------|
| `==` روی Reference | یکسان بودن هویت (همان شیء) یا هر دو `null` |
| `equals` | برابری منطقی که کلاس تعریف می‌کند |
| `hashCode` | باید با `equals` سازگار باشد (قرارداد Collectionها) |

```java
String a = new String("pay");
String b = new String("pay");
a == b;        // false — دو شیء
a.equals(b);   // true
```

دام بک‌اند:

- Entityی JPA با `equals` روی فقط `id` وقتی `id` هنوز `null` است (Transient)
- استفاده از Entityی Mutable به‌عنوان کلید `HashMap`
- مقایسهٔ `BigDecimal` با `equals` وقتی Scale فرق دارد (`1.0` در برابر `1.00`)

---

## ۳.۶ Record و Value-like Types

از Java ۱۶، `record` برابری ساختاری پیش‌فرض می‌دهد:

```java
public record Money(BigDecimal amount, String currency) {}
```

چرخه: Reference همچنان به شیء Heap است؛ اما Equality بر اساس کامپوننت‌هاست. برای DTOی API و Value Object دامنه مناسب است؛ برای Entity دارای هویت پایدار، با دقت طراحی کنید.

---

## ۳.۷ چک‌لیست روزمره

- [ ] قبل از Unboxing، `null` بودن Wrapper را در نظر گرفتم.
- [ ] برای برابری منطقی `equals`؛ برای هویت همان نمونه `==`.
- [ ] `hashCode` را با `equals` هم‌راستا نگه داشتم.
- [ ] Reference به شیء Request-scoped را بعد از پایان Request نگه نمی‌دارم.

---

## ۳.۸ جمع‌بندی

سینتکس ساده است؛ معنا در Runtime به Reference، Reachability و قرارداد Equality بند است. فصل بعد چرخهٔ Object و حافظه را دقیق‌تر می‌کند.

---

[← قبلی](02-request-lifecycle-socket-to-response.md) | [فهرست](00-README.md) | [بعدی →](04-object-lifecycle-and-memory.md)
