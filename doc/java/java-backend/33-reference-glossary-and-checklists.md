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

# ۳۳. مرجع فشرده، واژه‌نامه و چک‌لیست Production

**هدف یادگیری:** یک صفحهٔ مرجع برای مرور چرخه‌ها، واژگان و چک‌لیست قبل از Release داشته باشید.

**پیش‌نیاز:** عبور از مسیر مجموعه یا استفاده به‌عنوان برگهٔ حادثه.

**خروجی پایان فصل:** می‌توانید با این فصل یک Incident سبک را لایه‌بندی و یک PR بک‌اند را Review کنید.

---

## ۳۳.۱ مسیر فشردهٔ Request

```text
Socket → HTTP → Filters (Security) → DispatcherServlet
  → Controller → Service (@Transactional?)
  → Pool Borrow → SQL/JPA Flush → Commit/Rollback → Return
  → Serialize → Response → Clear MDC/SecurityContext → Thread آزاد
```

---

## ۳۳.۲ واژه‌نامهٔ کوتاه

| اصطلاح | معنی فشرده |
|--------|------------|
| Lifecycle | از ایجاد تا پایان/آزادسازی |
| ApplicationContext | ظرف Beanهای Spring |
| Bean | شیء مدیریت‌شدهٔ Context |
| DispatcherServlet | جلوی MVC Spring |
| Persistence Context | کش سطح‌۱ Entityهای Managed |
| Borrow/Return | امانت و بازگشت به Pool |
| Idempotency | تکرار بدون اثر مخرب اضافه |
| Outbox | ذخیرهٔ قصد پیام داخل همان Tx |
| SecurityContext | هویت فعلی Thread/Request |
| Trace | زنجیرهٔ Span یک درخواست |

---

## ۳۳.۳ چک‌لیست Review کد

- [ ] مرز Transaction کوتاه و در Service است
- [ ] Entity به API برنمی‌گردد مگر تصمیم آگاهانه
- [ ] Exception قرارداد Status و Rollback را می‌شکند یا نه؟
- [ ] Resourceها (Stream/Connection) Close قطعی دارند
- [ ] Idempotency برای عملیات پولی/ایجاد حساس
- [ ] لاگ دارای Correlation و بدون دادهٔ حساس
- [ ] Pool و Timeout برای DB و HTTP Client تنظیم شده

---

## ۳۳.۴ چک‌لیست Incident

1. Status و نرخ خطا از Metric؟
2. `traceId` نمونه؟
3. Root Cause در Log؟
4. تنگنا Thread است یا Connection یا Downstream؟
5. آیا Retry طوفان ساخته؟
6. آیا Deploy/Config اخیر؟

---

## ۳۳.۵ نقشهٔ ادامهٔ مطالعه

| نیاز | مجموعه |
|------|--------|
| Boot عمیق | [spring-boot](../spring-boot/00-README.md) |
| JDBC/JPA | [java-persistence](../java-persistence/00-README.md) |
| امنیت | [spring-security](../spring-security/00-README.md) |
| JVM | [java-internals](../java-internals/00-README.md) |
| Thread | [java-threads](../java-threads/00-README.md) |
| Reactive | [java-reactive](../java-reactive/00-README.md) |
| ظرفیت | [backend-capacity](../../architecture/backend-capacity/00-README.md) |

---

## ۳۳.۶ جمع‌بندی مسیر

اگر بتوانید برای هر مفهوم بگویید **کجا نشسته، کی ساخته می‌شود، کی تمام می‌شود و چه کسی صدایش می‌زند**، جعبهٔ سیاه بک‌اند جاوا برایتان باز شده است. از اینجا عمق تخصصی را هدفمند انتخاب کنید — نه از روی اضطراب ناقص‌بودن.

---

[← قبلی](32-hands-on-labs-and-expert-projects.md) | [فهرست](00-README.md)
