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

# ۱۴. Entity Lifecycle کامل

**هدف یادگیری:** چهار حالت Transient (گذرا)، Managed (مدیریت‌شده)، Detached (جداشده) و Removed (حذف‌شده) را تشخیص دهید و هر متد `persist`، `merge`، `remove`، `detach` و `refresh` را به یک گذار روی همین حالت‌ها وصل کنید.

**پیش‌نیاز:** فصل ۱۳. برابری شیء در [java-backend](../java-backend/00-README.md).

**خروجی پایان فصل:** برای یک نمونهٔ جاوا در سه لحظه (قبل از save، وسط تراکنش، بعد از بازگشت از سرویس) حالت را نام می‌برید و می‌گویید کدام فراخوانی `EntityExistsException` یا UPDATE غیرمنتظره می‌سازد.

---

## ۱۴.۱ چهار حالت

```text
                    persist()
   Transient ─────────────────→ Managed
       ↑                           │  │
       │ merge روی نسخهٔ تازه*     │  │ remove()
       │                           │  ↓
       │                      Detached  Removed
       │                           ↑      │
       └──────── new + id دستی ────┘      │ flush/commit → DELETE
                                           │
              پایان Transaction / detach() / clear()
              Managed ──→ Detached
```

| حالت | داخل Persistence Context؟ | ردیف در پایگاه؟ | تغییر فیلد |
|------|---------------------------|-----------------|------------|
| Transient | نه | نه (هنوز) | فقط حافظه |
| Managed | بله | بله یا برنامه‌ریزی‌شده برای INSERT | در Flush به SQL |
| Detached | نه | معمولاً بله | حافظه فقط، تا merge |
| Removed | بله، تا پایان زمینه، در صف حذف | تا Flush/Commit هنوز هست | حذف برنامه‌ریزی شده |

`new Note("a")` گذرا است. `em.persist(note)` آن را مدیریت‌شده می‌کند. بعد از Commit و بسته شدن زمینه، همان مرجع جاوا جداشده است. شیء جمع نمی‌شود؛ فقط دیگر کسی snapshotاش را نگاه نمی‌کند.

---

## ۱۴.۲ persist در برابر merge

`persist` برای موجودیت جدید است. اگر شیء جداشدهٔ دارای id را `persist` کنید، `EntityExistsException` (یا معادل آن هنگام Flush) محتمل است. `persist` نمونهٔ دیگری برنمی‌گرداند؛ همان مرجع مدیریت‌شده می‌شود.

`merge` کپی حالت را روی یک نمونهٔ مدیریت‌شده می‌ریزد و **آن نمونهٔ مدیریت‌شده را برمی‌گرداند**. مرجع ورودی اگر جداشده باشد، جداشده می‌ماند.

```java
@Transactional
public Note edit(Note incoming) { // incoming از JSON، Detached
    Note managed = em.merge(incoming);
    managed.setBody(managed.getBody().trim());
    return managed; // بعد از متد، برای فراخوان Detached می‌شود
}
```

اگر فیلدهای JSON ناقص باشند، `merge` مقدار null را روی ستون‌ها کپی می‌کند و UPDATE مخرب می‌سازد. برای API، یا DTO جزئی بدهید و فقط همان فیلد را روی نمونهٔ `find`‌شده بنویسید، یا موجودیت را کامل بار کنید. الگوی «کل Entity از بدنهٔ HTTP» در [spring-boot](../spring-boot/00-README.md) راحت است و در این فصل خطرناک.

`save` در Spring Data همین شاخه را پنهان می‌کند: جدید → persist؛ وگرنه merge (فصل ۱۰).

---

## ۱۴.۳ remove، detach، refresh

`remove` فقط روی Managed معتبر است. روی گذرا خطا است. روی جداشده اول باید آن را مدیریت کنید (با `find` یا `merge`) و بعد حذف کنید. حذف واقعی SQL در Flush است. تا آن لحظه `em.find` همان id ممکن است null برگردد چون زمینه حذف را می‌شناسد، در حالی که تراکنش دیگر هنوز ردیف را می‌بیند.

`detach` نمونه را از زمینه بیرون می‌اندازد و تغییر ارسال‌نشده‌اش را از Dirty Checking حذف می‌کند. Connection را نمی‌بندد. برای «این شیء را دیگر ننویس» داخل تراکنش بلند به‌کار می‌آید.

`refresh` وضعیت پایگاه (در همین تراکنش، شامل اثر Flush خودتان) را روی Managed کپی می‌کند. کثیفی محلی از بین می‌رود. روی جداشده مستقیم صدا زده نمی‌شود.

`lock` حالت را عوض نمی‌کند؛ قفل را در فصل ۱۷ روی Managed یا روی کوئری می‌گذارید.

---

## ۱۴.۴ هویت قبل از کلید

با `IDENTITY`، id تا INSERT null است. دو بار `persist` روی همان نمونه بی‌خطر است (دیگه مدیریت‌شده است). ساختن دو `Note` جدا و persist هر دو، دو ردیف است حتی اگر فیلدها برابر باشند؛ JPA برابری کسب‌وکار را Dedup نمی‌کند.

کلید طبیعی که خودتان قبل از persist ست می‌کنید (`assigned id`) از لحظهٔ `new` هویت دارد. آن شیء را با `persist` وارد کنید نه با فرض «id دارد پس merge». `merge` با id انتسابی اگر ردیف نباشد می‌تواند به INSERT منجر شود، ولی معنای فراخوانی «الحاق حالت» است نه «ثبت اولین بار».

`equals`/`hashCode` بر پایهٔ id تولیدی را داخل `Set` قبل از Flush استفاده نکنید (فصل ۹). حالت موجودیت این باگ را توضیح می‌دهد: شیء از گذرا به مدیریت‌شده می‌رود و hash عوض می‌شود.

---

## ۱۴.۵ بعد از Rollback

Rollback پایگاه اثر SQL را برمی‌گرداند. Persistence Context در Spring هنگام Rollback بسته و دور ریخته می‌شود. نمونه‌های جاوا که در دست شما مانده‌اند حالت رسمی سالم ندارند: id ممکن است پر شده باشد در حالی که ردیف وجود ندارد. آن‌ها را بعد از استثنا دوباره در تراکنش جدید `persist` نکنید بی‌محابا. شیء تازه بسازید یا وضعیت را صریح بازنشانی کنید.

این شکاف حافظه/پایگاه همان نکتهٔ فصل ۵ است، با نام‌های JPA. Exception در [java-backend](../java-backend/00-README.md) باید به «نمونه‌های این درخواست را دور بریز» ترجمه شود.

---

## ۱۴.۶ آزمایش فکری

Controller یک `Note` با id برابر ۵ و body جدید می‌سازد (شیء گذرا با id دستی، نه نمونهٔ بارگذاری‌شده) و به `em.persist` می‌دهد. ردیف ۵ از قبل هست. چه می‌شود؟

پاسخ: این موجودیت جدید با هویت از پیش‌تعیین‌شده نیست که Hibernate آن را به‌روزرسانی کند؛ `persist` آن را جدید می‌داند و هنگام Flush با برخورد کلید اصلی شکست می‌خورد. مسیر درست به‌روزرسانی: `find` و تغییر فیلد، یا `merge` با آگاهی از null کردن فیلدهای غایب.

---

## ۱۴.۷ جمع‌بندی

گذرا یعنی JPA بی‌خبر است، مدیریت‌شده یعنی Flush متعهد به نوشتن تفاوت است، جداشده یعنی شیء زنده و زمینه مرده، حذف‌شده یعنی DELETE در صف. `merge` مرجع جدید مدیریت‌شده می‌دهد. بعد از Rollback نمونه‌های دست‌خورده را دور بریزید. نام حالت را قبل از هر `save` بگویید.

فصل بعد رابطهٔ بین دو Entity و اینکه کدام سمت مالک کلید خارجی است را به همین حالت‌ها وصل می‌کند.

---

[← قبلی](13-persistence-context-and-flush.md) | [فهرست](00-README.md) | [بعدی →](15-relationships-ownership-and-cascade.md)
