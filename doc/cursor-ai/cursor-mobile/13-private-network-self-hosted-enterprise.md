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

# ۱۳. شبکهٔ خصوصی، Self-Hosted و محدودیت‌های سازمانی

**هدف یادگیری:** وقتی Repo یا سرویس‌ها پشت دیوار شرکت‌اند، مسیر موبایلیِ عملی را بشناسید.

**پیش‌نیاز:** [فصل ۱۲](12-security-company-policy-trust.md)

**خروجی پایان فصل:** بین Cloud+Tunnel، Self-Hosted و Remote Control انتخاب معماری کنید.

---

## ۱۳.۱ مشکل رایج شرکت‌ها

از خانه با گوشی Agent می‌زنید، ولی:

- Git داخلی فقط از شبکهٔ شرکت دیده می‌شود؛
- npm/NuGet خصوصی پشت Artifactory است؛
- تست به دیتابیس Staging داخلی نیاز دارد.

در این حالت Cloud Agent «عمومی» شکست می‌خورد، حتی اگر UI موبایل عالی باشد.

## ۱۳.۲ گزینه‌های معماری

### الف) Cloud Agent + Private Network

با Tailscale، Cloudflare Tunnel یا مشابه، VM ابری به سرویس خصوصی وصل می‌شود بدون باز کردن Inbound عمومی.

مناسب وقتی: سیاست اجازهٔ Cloud را می‌دهد ولی سرویس‌ها خصوصی‌اند.

### ب) Self-Hosted Machines / Team Pool

Tool execution روی سخت‌افزار تحت کنترل شماست؛ موبایل همچنان کنترل می‌کند.

مناسب وقتی: داده نباید روی VM عمومی Cursor اجرا شود، ولی تجربهٔ موبایلی می‌خواهید.

### ج) Remote Control روی PC داخل شرکت

ساده‌ترین مسیر عملیاتی برای یک نفر: PC روشن داخل شبکه، گوشی فقط فرمان می‌دهد.

مناسب وقتی: راه‌حل تیمی هنوز آماده نیست و کار شخصی/موقت است.

## ۱۳.۳ کنترل‌های Admin که موبایل را قطع می‌کنند

در Teams/Enterprise ممکن است:

- Remote Control خاموش باشد؛
- Network Access روی Allowlist only قفل شود؛
- Privacy/Cloud Agents محدود شود؛
- Protected Git Scopes فقط به Org مشخص اجازه دهد.

اگر «برای من کار نمی‌کند ولی در مستند هست»، اول سیاست تیم را چک کنید نه گوشی را.

## ۱۳.۴ IP Allowlist برای Git/Firewall

اگر فایروال شرکت فقط IP مشخص را راه می‌دهد، باید IPهای Cloud Agents / git egress را طبق مستند روز Cursor allowlist کنید. فهرست تغییر می‌کند؛ به API رسمی `https://cursor.com/docs/ips.json` رجوع کنید.

این کار معمولاً با تیم Infra انجام می‌شود، نه با تنظیم گوشی.

## ۱۳.۵ توصیه برای سازمان‌های محافظه‌کار

مسیر پلکانی:

1. فقط Review/Merge از موبایل روی PRهای کم‌ریسک؛
2. Cloud Agents روی Repoهای غیرحساس با Allowlist؛
3. Self-Hosted برای Repoهای حساس‌تر؛
4. Remote Control با کنترل فیزیکی/سیاستی روی ماشین‌ها.

## ۱۳.۶ جمع‌بندی

بیرون شرکت بودنِ شما مهم نیست؛ **دسترسی شبکه و محل اجرای Tool** مهم است. موبایل فقط ریموت کنترل است؛ معماری دسترسی را جدا طراحی کنید.

**قبلی:** [امنیت](12-security-company-policy-trust.md)  
**بعدی:** [Playbook تصمیم‌گیری](14-scenario-decision-playbook.md)
