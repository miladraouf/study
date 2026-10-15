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

# ۱۹. هزینه، FinOps و بهینه‌سازی

**هدف یادگیری:** هزینه را از یک غافلگیری ماهانه به یک حلقهٔ بازخورد مهندسی تبدیل کنید.

**پیش‌نیاز:** [فصل ۶](06-accounts-billing-and-cost-mindset.md) و تجربهٔ ساخت Resource در فصل‌های Daily/Intermediate

**خروجی پایان فصل:** یک روال هفتگی FinOps سبک برای تیم/خودتان تعریف کنید.

---

## ۱۹.۱ FinOps چیست؟

FinOps یعنی فرهنگ و عملِ مدیریت هزینهٔ Cloud با همکاری Finance، مهندسی و محصول:

> هزینه را ببین، بفهم، بهینه کن — پیوسته؛ نه فقط وقتی صورتحساب شوکه کرد.

## ۱۹.۲ سه محور کار

1. **Visibility:** چه چیزی چقدر خرج می‌شود؟ (Tag، حساب جدا، گزارش)
2. **Accountability:** Owner هر خرج کیست؟
3. **Optimization:** Right-sizing، خاموشی، تعهد خرید، معماری ارزان‌تر

## ۱۹.۳ اهرم‌های بهینه‌سازی

| اهرم | مثال |
|------|------|
| خاموش/پاک کردن | محیط Dev شب‌ها Off |
| Right-sizing | VM چهاربرابر نیاز → کوچک‌تر |
| Architecture | Managed به‌جای Cluster بیش‌ازحد |
| Pricing model | Reserved/Savings برای بار پایدار؛ Spot برای قابل‌قطع |
| Data transfer | طراحی برای کمتر کردن Egress و Cross-Region |
| Storage class | Lifecycle به آرشیو |
| License/Idle | Node و IP و LB یتیم |

بزرگ‌ترین بردها اغلب از **پاک کردن و Right-size** می‌آید، نه از بازی پیچیدهٔ قیمت.

## ۱۹.۴ Tagگذاری اجباری برای پول

حداقل Tagها:

- `project`
- `env` (`prod` / `staging` / `dev`)
- `owner`
- `cost-center` (در سازمان)

بدون Tag، گزارش «این میکروسرویس چقدر خرج دارد؟» تبدیل به حدس می‌شود.

## ۱۹.۵ بودجه‌بندی و واحد اقتصادی

از خودتان بپرسید:

- هزینهٔ هر کاربر فعال چقدر است؟
- هزینهٔ هر محیط Staging چقدر است؟
- آیا ویژگی X ارزش هزینهٔ Y را دارد؟

اتصال هزینه به متریک محصول، بحث را از «Cloud گران است» به «این طراحی گران است» عوض می‌کند.

## ۱۹.۶ تله‌های هزینه

- Cluster همیشه روشن برای ترافیک کم؛
- Multi-Region زودهنگام؛
- لاگ بدون Retention؛
- NAT و Transfer پنهان؛
- Over-provision «برای اطمینان» بدون متریک؛
- کپی داده بین ابرها برای Multi-cloud نمایشی.

## ۱۹.۷ روال هفتگی پیشنهادی (۴۵ دقیقه)

1. Top ۱۰ سرویس پرخرج را ببینید؛
2. منابع بدون Tag یا Owner را پیدا کنید؛
3. Idleهای واضح را خاموش/پاک کنید؛
4. یک مورد Right-size را اعمال یا برنامه‌ریزی کنید؛
5. Budget Alertها را با واقعیت هفته تطبیق دهید.

## ۱۹.۸ بهینه‌سازی نباید Reliability را بکشد

صرفه‌جویی با حذف Multi-AZ از سیستم پرداخت، بهینه‌سازی نیست؛ قمار است. همیشه Trade-off را با SLA و RTO/RPO بسنجید.

---

**قبلی:** [۱۸. قابلیت اطمینان](18-reliability-ha-backup-dr.md) · **بعدی:** [۲۰. Observability](20-observability-and-operations.md)
