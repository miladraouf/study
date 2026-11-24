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

# ۱۳. Persistence Context و Flush

**هدف یادگیری:** Persistence Context (بافت پایداری) را به‌عنوان نقشهٔ هویت داخل یک Transaction ببینید و Flush (تخلیه) را لحظه‌ای بدانید که کثیفی حافظه به SQL روی Connection تبدیل می‌شود.

**پیش‌نیاز:** فصل‌های ۱۰ و ۱۲. Session در معماری لایهٔ [java-backend](../java-backend/00-README.md) زیر Service است؛ در Boot با [spring-boot](../spring-boot/00-README.md) معمولاً زمینهٔ هم‌عمر تراکنش ساخته می‌شود.

**خروجی پایان فصل:** توضیح می‌دهید چرا دو `find` با یک id یک شیء جاوا برمی‌گردانند، چه زمانی قبل از کوئری Flush می‌شود، و `COMMIT` در برابر `AUTO` چه SQLی را جابه‌جا می‌کند.

---

## ۱۳.۱ زمینه، Cache سطح ۱ است

در Spring، `@Transactional` معمولی یک Persistence Context هم‌عمر تراکنش می‌سازد و به Thread می‌بندد. `EntityManager` / Session هیبرنت نمای همین زمینه است. موجودیت Managed داخل یک Map با کلید `(نوع، id)` می‌نشیند.

```text
Transaction شروع
  → Persistence Context خالی
  → find(Order, 1)  → SELECT → یک نمونهٔ جاوا داخل نقشه
  → find(Order, 1)  → بدون SELECT → همان نمونه
  → تغییر فیلد      → هنوز ممکن است UPDATE نرفته باشد
  → Flush           → UPDATE روی Connection تراکنش
  → Commit          → سرور دوام را قطعی می‌کند
  → Context بسته    → نمونه‌ها Detached
```

هویت: در یک زمینه، یک id یعنی یک مرجع جاوا. `==` بین دو نتیجهٔ `find` همان id راست است. این Cache سطح ۱ است و خاموش‌کردنی نیست (فصل ۱۹). بین دو Request اشتراک ندارد.

زمینهٔ Extended (بلند) که چند تراکنش را در یک EntityManager زنده می‌ماند، الگوی Java EE روی Stateful Bean است. در API بی‌حالت Spring پیش‌فرض نیست. اگر جایی `EntityManager` را در فیلد Singleton نگه دارید، زمینه را بین Threadها قاطی کرده‌اید؛ این باگ عمر است.

---

## ۱۳.۲ Dirty Checking (تشخیص کثیفی)

Hibernate هنگام بارگذاری، تصویری از ستون‌ها نگه می‌دارد (snapshot). در Flush، فیلدهای Managed را با تصویر مقایسه می‌کند. تفاوت یعنی UPDATE. شما `save` مجدد لازم ندارید (فصل ۱۰).

مقایسه روی فیلدهای نگاشت‌شده است. عوض کردن شیء داخل یک فیلد `@Transient` نوشته نمی‌سازد. عوض کردن محتوای یک مجموعهٔ Managed (اضافه کردن عضو با Cascade درست) می‌تواند INSERT فرزند بسازد.

اگر فیلد را عوض کنید و دوباره به مقدار اولیه برگردانید، UPDATEی در کار نیست. اگر خودتان SQL دستی بزنید و فیلد جاوا را دست نزنید، snapshot دروغ می‌گوید: حافظه و پایگاه از هم جدا می‌شوند. بعد از Bulk Query یا `clearAutomatically` (فصل ۱۰) همین شکاف را جدی بگیرید.

---

## ۱۳.۳ کی Flush می‌شود

`FlushModeType.AUTO` (پیش‌فرض): قبل از کوئری که ممکن است دادهٔ کثیف را ببیند، و در Commit.

`FlushModeType.COMMIT`: فقط در Commit (و Flush صریح). کوئری میانی ممکن است دادهٔ حافظه را نبیند و ردیف کهنهٔ پایگاه را بخواند.

```java
@Transactional
public void renameThenSearch(long id, String body) {
    Note note = em.find(Note.class, id);
    note.setBody(body);
    // AUTO: قبل از این کوئری UPDATE می‌رود تا شرط body درست ببیند
    em.createQuery("select n from Note n where n.body = :b", Note.class)
            .setParameter("b", body)
            .getResultList();
}
```

Flush صریح: `em.flush()`. این Commit نیست. SQL به سرور می‌رود و داخل تراکنش باز می‌ماند تا `commit` یا `rollback`. اگر بعد از Flush استثنا بیاید، سرور INSERT/UPDATE را هم برمی‌گرداند، ولی باید بدانید برخی قیدها همان لحظهٔ Flush شلیک می‌شوند نه در انتهای متد.

ترتیب معمول SQL در Flush: INSERT، بعد UPDATE، بعد حذف مجموعه، بعد DELETE موجودیت. این ترتیب را Hibernate برای ارضای کلید خارجی تنظیم می‌کند و همیشه با ترتیب خط‌های کد شما یکی نیست. برای وابستگی حساس، Flush میانی یا ترتیب association را آگاهانه طراحی کنید.

`IDENTITY` درج را زودتر Flush می‌کند چون کلید باید از سرور برگردد. آن INSERT زودهنگام هنوز Commit نشده است.

---

## ۱۳.۴ کوئری و زمینه با هم

وقتی JPQL موجودیت برمی‌گرداند، نتایج وارد همان نقشه می‌شوند. اگر id از قبل Managed باشد، دادهٔ کوئری نمونهٔ موجود را بازنویسی نمی‌کند؛ نمونهٔ حافظه برنده است. این منبع باگ «دیتابیس را دستی عوض کردم ولی شیء مقدار قدیمی را نشان می‌دهد» داخل یک تراکنش است. `refresh` از پایگاه روی نمونه کپی می‌کند و کثیفی محلی آن فیلدها را دور می‌ریزد.

`clear()` همه را Detach می‌کند و کثیفی ارسال‌نشده را از صف SQL حذف می‌کند بدون Rollback سرور. چیزی که قبلاً Flush شده روی Connection می‌ماند تا Rollback تراکنش. `clear` بی‌موقع یعنی از دست دادن تغییر هنوز ارسال‌نشده.

Connection در تمام این مدت همان اتصال تراکنش است. Flush سوکت جدید باز نمی‌کند. اگر Flush کند است، یا SQL زیاد است (فصل ۱۶ و ۲۰) یا قفل/ایندکس سمت سرور.

در لاگ، چند UPDATE پشت‌سرهم در یک لحظه معمولاً یعنی Flush دسته‌ای آخر تراکنش، نه «JPA هر set را جدا Commit کرد». تفکیک این دو، تحلیل تأخیر را درست می‌کند. ابزار لاگ SQL کنار Boot در [spring-boot](../spring-boot/00-README.md) برای یادگیری روشن می‌شود و در Production باید ساخت‌یافته و محدود باشد.

---

## ۱۳.۵ آزمایش فکری

متد تراکنشی قیمت را روی Entity عوض می‌کند، بعد یک native query `SELECT price` می‌زند، و هنوز Commit نشده. `AUTO` است. native query چه قیمتی را می‌بیند؟

پاسخ: Hibernate قبل از اجرای کوئری (در AUTO) زمینه را Flush می‌کند تا جدول، تغییر را ببیند؛ پس قیمت جدید را می‌بینید، ولی اگر تراکنش بعداً Rollback شود آن قیمت دوام ندارد. اگر حالت `COMMIT` باشد، SELECT ممکن است قیمت قدیم پایگاه را ببیند در حالی که فیلد جاوا جدید است. برای کوئری بومی، همگام‌سازی را مفروض نگیرید مگر Flush Mode و نوع کوئری را چک کرده باشید؛ در Hibernate کوئری بومی هم معمولاً قبلش Flush در AUTO دارد، ولی فضای خالی را با تست همان نسخه ببندید.

---

## ۱۳.۶ جمع‌بندی

Persistence Context نقشهٔ موجودیت‌های یک تراکنش است: یک id، یک شیء، یک snapshot. Flush پل حافظه به SQL روی همان Connection است و با Commit یکی نیست. `AUTO` قبل از کوئری همگام می‌کند؛ `COMMIT` این کار را به آخر وامی‌گذارد. Rollback سرور، ردیف Flush‌شده را برمی‌گرداند ولی شما باید شیء جاوا را دور بیندازید.

فصل بعد نام‌های رسمی حالت Entity را روی همین زمینه می‌گذارد.

---

[← قبلی](12-propagation-isolation-and-rollback-rules.md) | [فهرست](00-README.md) | [بعدی →](14-full-entity-lifecycle.md)
