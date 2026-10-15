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

# ۱۰. جابه‌جایی کار بین دسکتاپ، وب و موبایل

**هدف یادگیری:** یک کار را بدون گم‌کردن Session بین دستگاه‌ها جابه‌جا کنید.

**پیش‌نیاز:** [فصل ۶](06-everyday-workflows-home-and-away.md)، [فصل ۹](09-remote-control-local-machine.md)

**خروجی پایان فصل:** برای هر جهت Handoff (انتقال) یک روش مشخص داشته باشید.

---

## ۱۰.۱ اصل واحد

همهٔ سطوح روی یک Backend مشترک برای Agents سوارند:

- دسکتاپ Agents Window
- [cursor.com/agents](https://cursor.com/agents)
- اپ iOS

پس «شروع روی یکی، ادامه روی دیگری» طراحی اصلی محصول است، نه ترفند.

## ۱۰.۲ دسکتاپ / وب → موبایل

| وضعیت فعلی | کار درست |
|------------|----------|
| Cloud Agent در حال اجرا | فقط Inbox موبایل را باز کنید |
| Local Agent که می‌تواند ابری شود | Move to Cloud (مراقب Uncommitted باشید) |
| Local Agent وابسته به ماشین | `/remote-control` |

یادآوری Move to Cloud:

- تاریخچهٔ مکالمه منتقل می‌شود؛
- معمولاً از وضعیت تمیز Git روی ریموت شروع می‌کند؛
- تغییرات Commit‌نشده Snapshot نمی‌شوند.

## ۱۰.۳ موبایل → دسکتاپ

1. روی لپ‌تاپ Cloud Agents / Agents را باز کنید.
2. همان Run را پیدا کنید (در صورت نیاز فیلتر `source: iosApp`).
3. Follow-up بدهید یا خودتان فایل‌ها را ویرایش کنید.
4. اگر PR آماده است، Review نهایی و Merge را آنجا تمام کنید.

## ۱۰.۴ الگوی روز کاری پیشنهادی

```text
صبح روی دسکتاپ: Environment و وظیفه را تعریف کن
  → ظهر/مسیر: از موبایل Follow-up یا Agent جدید بزن
  → عصر خانه: Diff را روی موبایل غربال کن
  → شب یا فردا روی دسکتاپ: جزئیات حساس + Merge
```

## ۱۰.۵ چند Agent موازی از موبایل

می‌توانید چند کار هم‌زمان داشته باشید، ولی:

- هر کار یک هدف؛
- فایل‌های هم‌پوشان را موازی نکنید مگر استراتژی Merge دارید؛
- روی iOS تا ۸ Live Activity همزمان قابل پیگیری است — یعنی تعداد را هم از نظر توجه انسانی محدود کنید.

برای موازی‌کاری عمیق‌تر: [مجموعه parallel-agents](../parallel-agents/00-README.md).

## ۱۰.۶ جمع‌بندی

Handoff موفق یعنی انتخاب درست بین Cloud، Move to Cloud و Remote Control — نه فقط «باز کردن گوشی». قبل از ترک میز ۱۰ ثانیه تصمیم بگیرید کدام مسیر را روشن می‌گذارید.

**قبلی:** [Remote Control](09-remote-control-local-machine.md)  
**بعدی:** [عیب‌یابی](11-common-mistakes-and-troubleshooting.md)
