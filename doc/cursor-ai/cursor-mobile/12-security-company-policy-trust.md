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

# ۱۲. امنیت، سیاست شرکت و مرز اعتماد

**هدف یادگیری:** قبل از استفادهٔ جدی بیرون شرکت، ریسک و مرز اعتماد را شفاف کنید.

**پیش‌نیاز:** [فصل ۳](03-prerequisites-plan-privacy-git.md)، [فصل ۹](09-remote-control-local-machine.md)

**خروجی پایان فصل:** بتوانید به تیم/امنیت بگویید چه داده‌ای کجا می‌رود و کدام مسیر برای شما مجاز است.

---

## ۱۲.۱ سه مرز اعتماد جدا

| مسیر | کد کجا اجرا/ذخیره می‌شود؟ | نکتهٔ امنیتی |
|------|---------------------------|---------------|
| Cloud Agent | VM ابری Cursor + Snapshot محیط | خروج کد به زیرساخت Cursor |
| Remote Control | Tool روی ماشین شما؛ loop در Cloud | کد روی دیسک شما می‌ماند؛ Context به Cloud می‌رود |
| فقط Review PR از موبایل | وابسته به Git میزبان شما | کم‌ریسک‌تر اگر فقط خواندن/Merge طبق دسترسی موجود باشد |

هیچ‌کدام «جادوی بدون ریسک» نیستند؛ فقط نوع ریسک فرق می‌کند.

## ۱۲.۲ چه چیزهایی را با تیم امنیت چک کنید؟

- آیا استفاده از Cloud Agents برای Repoهای شرکت مجاز است؟
- آیا Privacy Mode سازمانی الزامی است؟
- آیا اتصال GitHub App / GitLab به Cursor تأیید شده؟
- آیا روشن گذاشتن PC برای Remote Control مجاز است؟
- آیا Allowlist شبکه یا Self-Hosted اجباری است؟
- آیا Merge از موبایل برای Branchهای Protected مجاز است؟

اگر جواب‌ها روشن نیست، اول با IT/Security هماهنگ کنید — این آموزش جایگزین سیاست شرکت نیست.

## ۱۲.۳ Secrets و Prompt Injection

Cloud Agents معمولاً دستورات Terminal را خودکار اجرا می‌کنند تا حلقهٔ تست بسته شود. این یعنی:

- Secret را در چت موبایل ننویسید؛
- از Runtime Secret برای کلیدهای حساس استفاده کنید؛
- شبکهٔ خروجی را در صورت امکان محدود کنید (Allowlist)؛
- به Promptهای برگرفته از Issue/کامنت عمومیِ مشکوک اعتماد کور نکنید.

منبع: [Secrets & Network](https://cursor.com/docs/cloud-agent/security-network).

## ۱۲.۴ گوشی گم‌شده / Session

اقدام‌های ساده ولی مهم:

- قفل بیومتریک/رمز قوی روی گوشی؛
- SSO سازمانی به‌جای پسورد مشترک؛
- در صورت گم شدن گوشی: Session حساب Cursor و در صورت نیاز توکن‌های Git را Revoke کنید؛
- Auto-merge و دسترسی Admin را روی حساب شخصی پرریسک نگذارید.

## ۱۲.۵ Privacy Mode به‌زبان عملی

- Legacy که Cloud storage را می‌بندد، با موبایل/Cloud Agents سازگار نیست.
- Privacy Mode فعلی برای اجرای Agent داده نگه می‌دارد، ولی طبق اعلام Cursor برای Training روی کد شما استفاده نمی‌شود.
- سیاست Retention مکالمه/Snapshot را در سطح Enterprise بررسی کنید.

## ۱۲.۶ جمع‌بندی

سؤال امنیتی درست این نیست «می‌شود از خانه وصل شد؟». سؤال درست این است: **کدام مسیر برای کدام کلاس داده مجاز است؟** Cloud برای Repoهای تأییدشده، Remote Control برای وابستگی محلی، و گاهی هم «اصلاً از موبایل نه».

**قبلی:** [عیب‌یابی](11-common-mistakes-and-troubleshooting.md)  
**بعدی:** [شبکهٔ خصوصی و Enterprise](13-private-network-self-hosted-enterprise.md)
