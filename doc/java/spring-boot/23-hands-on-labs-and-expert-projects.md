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

# ۲۳. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** رفتار فصل‌های ۱۸ تا ۲۲ را با یک مشاهدهٔ نوشتاری قبل از اجرا ثابت کنید.

**پیش‌نیاز:** فصل ۱۷ تا ۲۲. محیط همان فهرست است: JDK ۱۷ یا ۲۱ و Spring Boot ۳. ستون فقرات در [java-backend](../java-backend/00-README.md) (فصل ۱۲ و ۳۲). مرز تراکنش، اگر آزمایش به داده برسد، در [java-persistence](../java-persistence/00-README.md).

**خروجی پایان فصل:** پنج آزمایش کوتاه را با انتظار و نتیجه ثبت کرده‌اید و پروژهٔ پایانی را با معیار پذیرش تحویل می‌دهید: Starter کوچک، متریک کم‌تنوع، و گزارش یک شکست عمدی Bootstrap.

---

## ۲۳.۱ آزمایش ۱ — پورت قبل از Ready

1. یک برنامهٔ وب بسازید و یک `ApplicationRunner` با یک خط لاگ اضافه کنید.
2. ترتیب را بنویسید: Bind پورت، خط Runner، خط `Started`.
3. در همان اجرا بگویید Readiness کدام لحظه را نمایندگی می‌کند.

انتظار: سوکت داخل refresh و قبل از Ready باز است (فصل ۱۸). Probeای که فقط وجود Process را می‌بیند ممکن است ترافیک را قبل از Runnerها برساند. معیار بار، Readiness است.

---

## ۲۳.۲ آزمایش ۲ — خودفراخوانی

1. در یک `@Service` دو متد `public` بگذارید. دومی یک `@Around` با یک خط لاگ، یا `@Transactional(propagation = REQUIRES_NEW)` اگر Persistence را جداگانه خوانده‌اید.
2. متد اول را از `@RestController` صدا بزنید.
3. متد دوم را مستقیم از Controller صدا بزنید.
4. یک تست با `new` همان سرویس بنویسید.

انتظار: Advice فقط وقتی اجرا می‌شود که فراخوانی از Bean دیگر وارد پروکسی شود (فصل ۱۹). سبز بودن تست `new` شاهد Commit یا اجرای Aspect نیست (فصل ۱۷).

---

## ۲۳.۳ آزمایش ۳ — Starter کوچک

دو ماژول:

| ماژول | محتوا |
|--------|--------|
| `demo-autoconfigure` | `@AutoConfiguration`، Properties، `@ConditionalOnMissingBean`، فایل `AutoConfiguration.imports` |
| `demo-starter` | فقط POM وابسته به ماژول اول |

سه تست `ApplicationContextRunner` (فصل ۱۷ و ۲۰):

1. بدون Bean کاربر، یک نمونهٔ پیش‌فرض هست.
2. با Bean کاربر، همچنان یک نمونه هست.
3. اگر Property اجباری غایب باشد، refresh با پیام روشن می‌میرد.

اگر تست سوم به‌جای پیام پیکربندی، `NullPointerException` دیررس داد، Bind را در سازندهٔ Properties انجام نداده‌اید (فصل ۴ و ۲۲). اگر هر سه سبز شدند ولی برنامهٔ میزبان ساکت بود، فایل imports را داخل JAR خروجی چک کنید.

---

## ۲۳.۴ آزمایش ۴ — بودجهٔ Tag

1. Actuator و `micrometer-registry-prometheus` را اضافه کنید و Exposure را به پورت مدیریت محدود کنید.
2. یک Counter با Tag ثابت `channel` و یکی با شناسهٔ تصادفی در هر فراخوانی بسازید.
3. نام هر دو را از `/actuator/metrics/{name}` بخوانید و تعداد سری را مقایسه کنید.
4. Tag بد را حذف کنید و `env` را در Exposure نگذارید.

انتظار: نام دوم با هر فراخوانی رشد می‌کند (فصل ۲۱). این رشد را قبل از اتصال Prometheus ببینید.

---

## ۲۳.۵ آزمایش ۵ — شکست عمدی Bootstrap

1. یک Placeholder بدون پیش‌فرض به سازندهٔ یک Bean بدهید.
2. بدون متغیر محیط اجرا کنید، کد خروج را بنویسید، و آخرین `Caused by` را نقل کنید.
3. `--debug` را اضافه کنید و یک Auto-Config ردشده را با نام شرطش یادداشت کنید.
4. متغیر را تنظیم کنید و بالا آمدن را جدا ثبت کنید.

این یادداشت شکل گزارش حادثه است: نشانه، آخرین علت، شرط، درمان (فصل ۲۲). Process در این شکست هنوز به سوکت نرسیده است. مسیر Request در [java-backend](../java-backend/00-README.md) از فاز دیگری است.

---

## ۲۳.۶ پروژهٔ Expert — کاتالوگ کوچک

یک مخزن چندماژوله: سرویس HTTP و کتابخانهٔ کلاینت. Security کامل، JPA و Reactive عمداً بیرون‌اند؛ اگر لازم شد فقط به مجموعهٔ خودش ارجاع بدهید.

| بخش | معیار پذیرش |
|-----|----------------|
| API | `POST /items` با Validation و `@ControllerAdvice` (فصل ۹ و ۱۰) |
| کتابخانه | Starter با Properties نوع‌دار و عقب‌نشینی در برابر Bean میزبان |
| مشاهده | Timer مسیر POST با Tag وضعیت، بدون شناسهٔ کالا |
| عملیات | پورت مدیریت جدا، Probeهای health، پاک شدن MDC در `finally` |
| خاموشی | Graceful Shutdown روشن و مهلت نوشته‌شده کنار مهلت پلتفرم |
| آزمون | Slice کنترلر، `ApplicationContextRunner` برای Starter، یک تست که خودفراخوانی را رد می‌کند |

تحویل Expert یعنی روی تخته این چهار جمله را بگویید: چرا Bean کلاینت یکی است، چرا متریک منفجر نمی‌شود، چرا SIGTERM درخواست جاری را همان لحظه قطع نمی‌کند، و Placeholder غایب در کدام فاز Process را می‌کشد.

خروجی سطح‌های قبلی این‌ها بود: تشخیص منبع رفتار (فصل ۱ تا ۵)، API با Advice (فصل ۶ تا ۱۱)، مسیر MVC و تست لایه (فصل ۱۲ تا ۱۷). این پروژه همان‌ها را با Proxy، Starter و مشاهده یکجا می‌خواهد.

---

## ۲۳.۷ اگر مشاهده خلاف انتظار بود

| آنچه دیدید | اول این را بررسی کنید |
|------------|------------------------|
| Advice همیشه اجرا شد | فراخوانی از `this` نبوده |
| Starter در میزبان ساکت است | `AutoConfiguration.imports` داخل JAR نیست |
| متریک خالی است | Request به همان Process و همان Registry نرسیده |
| گزارش شرط Match است ولی Bean نیست | `@ConditionalOnMissingBean` عقب‌نشسته |
| خط `Started` هست و Probe قرمز است | Indicator جدا از Ready عمل می‌کند |
| تست CI سبز و خوشه مرده است | Profile یا متغیر فقط در تست وجود دارد |

هر ردیف را به شمارهٔ فصل برگردانید. حدس بدون نقل لاگ را نتیجه حساب نکنید.

---

## ۲۳.۸ چک‌لیست

- [ ] قبل از هر آزمایش انتظار را نوشته‌ام.
- [ ] نتیجهٔ خلاف انتظار را به فصل مربوط وصل کرده‌ام.
- [ ] پروژهٔ پایانی Security و JPA را پیاده نکرده و فقط ارجاع داده.
- [ ] گزارش Bootstrap آخرین `Caused by` را دارد.
- [ ] Exposure آزمایش ۴ پورت API را شامل `env` نمی‌کند.

---

## ۲۳.۹ جمع‌بندی

این آزمایش‌ها مسیر مجموعه را از تعریف واژه به مشاهدهٔ قابل تکرار می‌برند. فصل آخر واژه‌نامه و چک‌لیست‌هایی است که هنگام حادثه، بدون ورق زدن هر بیست‌وچهار فصل، نقطهٔ شروع را مشخص می‌کنند.

---

[← قبلی](22-production-pitfalls-and-bootstrap-diagnostics.md) | [فهرست](00-README.md) | [بعدی →](24-reference-glossary-and-checklists.md)
