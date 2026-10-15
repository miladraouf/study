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

# ۱۵. Java Memory Model و Happens-Before

**هدف یادگیری:** بفهمید چرا Concurrent بدون Synchronization می‌تواند «غیرممکن» به نظر برسد و `volatile`/قفل چه تضمینی می‌دهند.

**پیش‌نیاز:** [فصل ۱۴](14-gc-algorithms-serial-to-g1-zgc-shenandoah.md) و آشنایی با Thread پایه

**خروجی پایان فصل:** Happens-Before را تعریف کنید، Data Race را از Race Condition منطقی جدا کنید، و سه ابزار اصلی انتشار امن را نام ببرید.

---

## ۱۵.۱ مشکل واقعی: نه فقط Interleaving

CPU و کامپایلر برای سرعت:

- دستورات را Reorder می‌کنند (با قیود)
- مقدار را در Register / Cache محلی نگه می‌دارند
- نوشتن را دیرتر به حافظهٔ مشترک Flush می‌کنند

بدون قرارداد، Thread B ممکن است نوشته‌های Thread A را دیر یا ناقص ببیند — حتی روی یک ماشین.

**JMM (Java Memory Model)** همان قرارداد است: چه زمانی اثر نوشته‌ها برای Thread دیگر **قابل‌مشاهده** و **مرتب** است.

## ۱۵.۲ Happens-Before (HB)

اگر عمل X قبل از Y در رابطهٔ HB باشد، اثر حافظه‌ای X برای Y دیده می‌شود.

قواعد مهم (خلاصهٔ کاربردی):

1. در یک Thread، ترتیب Program Order (با قیود) HB می‌سازد.
2. Unlock یک Monitor HB می‌کند قبل از Lock بعدی همان Monitor توسط هر Thread.
3. نوشتن `volatile` HB می‌کند قبل از خواندن بعدی همان متغیر.
4. `Thread.start` HB نسبت به کد داخل Thread جدید.
5. پایان Thread HB نسبت به `join` موفق.
6. مقداردهی اولیه safe برای static و final (طبق قواعد مشخص).

تراگذر بودن HB زنجیره می‌سازد: Unlock همهٔ نوشته‌های قبل از Unlock را «منتشر» می‌کند.

## ۱۵.۳ Data Race

اگر دو Thread به یک Location غیر-`volatile` دسترسی داشته باشند، حداقل یکی Write باشد، و بدون HB بین آن‌ها — **Data Race**. رفتار می‌تواند خلاف شهود باشد (حتی دیدن مقدار «غیرممکن»).

Race Condition منطقی (ترتیب کسب‌وکاری غلط) ممکن است بدون Data Race هم رخ دهد.

## ۱۵.۴ `volatile`

تضمین می‌کند:

- خواندن همیشه آخرین نوشتن volatile را (طبق JMM) می‌بیند
- Reordering خاصی اطراف آن محدود می‌شود
- برای پرچم‌ها و انتشار Reference پس از ساخت شیء (الگوی ساده) مفید است

تضمین **نمی‌کند**:

- عملیات مرکب اتمی باشند (`i++` روی volatile هنوز race دارد)
- جایگزین قفل برای Invariantهای چند فیلدی شود

## ۱۵.۵ `synchronized` و Lockها

ورود/خروج Monitor یک **دژ انتشار حافظه** است: همهٔ نوشته‌های قبل از Unlock برای کسی که بعداً Lock می‌کند دیده می‌شود. جزئیات پیاده‌سازی: [فصل ۱۶](16-locks-internals-monitors-synchronized-aqs.md).

## ۱۵.۶ `final` و Safe Publication

ساخت شیء با فیلدهای `final` و انتشار صحیح Reference (بدون this فرارکننده در سازنده) الگوی قوی برای Immutable است. فرار `this` از سازنده یکی از باگ‌های ظریف JMM است.

## ۱۵.۷ ابزار سطح بالاتر

- `java.util.concurrent` : `Atomic*`، `ConcurrentHashMap`، `Executor`، `Lock`
- این‌ها روی همان JMM سوارند؛ چرخ را از نو اختراع نکنید مگر دلیل تخصصی دارید.

## ۱۵.۸ آزمایش فکری

Thread A:

```text
data = 42;
ready = true; // ready اگر غیر volatile باشد؟
```

Thread B:

```text
if (ready) print(data);
```

بدون HB ممکن است `ready == true` و `data == 0` دیده شود. با `volatile ready` یا قفل مشترک، زنجیره درست می‌شود.

---

**قبلی:** [۱۴. الگوریتم‌های GC](14-gc-algorithms-serial-to-g1-zgc-shenandoah.md)  
**بعدی:** [۱۶. قفل‌ها از داخل](16-locks-internals-monitors-synchronized-aqs.md)
