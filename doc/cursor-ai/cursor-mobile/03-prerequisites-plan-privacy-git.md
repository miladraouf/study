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

# ۳. پیش‌نیازها، پلن، Privacy و اتصال Git

**هدف یادگیری:** قبل از باز کردن گوشی، زیرساخت لازم را یک‌بار درست کنید.

**پیش‌نیاز:** [فصل ۲](02-three-paths-web-ios-remote.md)

**خروجی پایان فصل:** چک‌لیست آماده‌سازی را تیک بزنید و بدانید چرا لیست Repo خالی می‌ماند.

---

## ۳.۱ پلن و دسترسی

برای شروع Agent از موبایل معمولاً لازم است:

- پلن پولی با دسترسی Cloud Agents (Start / Pro / Pro+ / Ultra / Teams / Enterprise — مطابق مستند روز)؛
- ورود با همان حساب Cursor دسکتاپ؛
- اگر سازمان SSO دارد، ابتدا SSO.

حساب Free معمولاً می‌تواند وارد شود، ولی شروع Agent را ندارد.

## ۳.۲ اتصال Source Control

موبایل خودش GitHub/GitLab را وصل نمی‌کند. باید از وب/دسکتاپ وصل شده باشد:

1. به [cursor.com](https://cursor.com) بروید و Integrations را باز کنید.
2. GitHub، GitLab، Bitbucket Cloud یا Azure DevOps را وصل کنید.
3. به Repoهای لازم دسترسی Read-Write بدهید.
4. در موبایل Inbox را Pull-to-refresh کنید.

اگر لیست Repo خالی است:

- اول روی خود [cursor.com/agents](https://cursor.com/agents) چک کنید؛ اگر آنجا هم خالی است، Integration مشکل دارد؛
- اگر وب پر است و اپ خالی، Sign out / Sign in کنید.

## ۳.۳ Privacy Mode

Cloud Agents و اپ موبایل به ذخیره‌سازی ابری برای اجرای Agent نیاز دارند.

- **Privacy Mode (Legacy)** مانع Cloud Agents است.
- باید روی **Privacy Mode** (غیر Legacy) باشید.
- Cursor همچنان اعلام می‌کند روی کد شما Train نمی‌کند؛ ولی داده برای اجرای Agent نگه داشته می‌شود.

اگر موقع شروع Agent پیام Opt-in دیدید، مسیر رسمی را دنبال کنید. برگشت به Legacy معمولاً ممکن نیست.

جزئیات بیشتر: [امنیت](12-security-company-policy-trust.md).

## ۳.۴ Environment و Secrets (حداقل لازم)

بدون Environment درست، موبایل فقط «دکمهٔ شروع» است و Agent وسط کار گیر می‌کند.

حداقل:

- یک Repo شناخته‌شده؛
- دستور نصب وابستگی‌ها / تست‌ها در Environment؛
- Secrets ضروری در داشبورد Cloud Agents (نه داخل Prompt).

عمق بیشتر: [فصل ۸](08-cloud-environment-for-mobile-success.md).

## ۳.۵ پیش‌نیاز Remote Control (اگر می‌خواهید)

- Cursor دسکتاپ ≥ ۳.۹.۸؛
- کار داخل Agents Window؛
- Settings → Agents → Remote Control روشن؛
- در Teams/Enterprise: Admin از Dashboard → Cloud Agents → Self-Hosted اجازه داده باشد؛
- Privacy اجازهٔ cloud data storage بدهد؛
- کامپیوتر بیدار، آنلاین، Workspace باز؛ ترجیحاً Keep this computer awake.

## ۳.۶ چک‌لیست آماده‌سازی یک‌باره

- [ ] پلن پولی فعال است
- [ ] با همان حساب دسکتاپ وارد موبایل/وب شده‌اید
- [ ] Source Control متصل است و Repo دیده می‌شود
- [ ] Privacy Mode مناسب Cloud Agents است
- [ ] برای یک Repo آزمایشی Environment/Secrets حداقلی دارید
- [ ] اگر Remote Control می‌خواهید: نسخه، Setting و Admin آماده است
- [ ] سیاست شرکت برای Cloud/Remote را می‌دانید

## ۳.۷ جمع‌بندی

۹۰٪ شکست‌های «موبایل کار نمی‌کند» در واقع شکست پیش‌نیاز است: Git وصل نیست، پلن اجازه نمی‌دهد، یا Privacy Legacy است. گوشی را آخر وصل کنید، زیرساخت را اول.

**قبلی:** [سه مسیر](02-three-paths-web-ios-remote.md)  
**بعدی:** [Web و PWA](04-web-and-pwa-any-phone.md)
