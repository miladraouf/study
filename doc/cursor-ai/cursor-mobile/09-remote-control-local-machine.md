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

# ۹. Remote Control: هدایت کامپیوتر روشن از گوشی

**هدف یادگیری:** Session محلی را به موبایل وصل کنید بدون اینکه Repo را لزوماً به Cloud VM ببرید.

**پیش‌نیاز:** [فصل ۲](02-three-paths-web-ios-remote.md)، [فصل ۳](03-prerequisites-plan-privacy-git.md)

**خروجی پایان فصل:** بتوانید `/remote-control` را درست راه بیندازید و محدودیت «کامپیوتر باید بیدار بماند» را جدی بگیرید.

---

## ۹.۱ Remote Control چیست؟

مدل اجرا:

- **Agent loop** (تصمیم مدل) به Cloud می‌رود؛
- **Tool calls** (ویرایش فایل، Terminal، تست، Git) روی **کامپیوتر شما** می‌مانند؛
- گوشی Follow-up می‌فرستد و پیشرفت را می‌بیند.

یعنی کد، Credential محلی، و Cache بیلد روی ماشین شما می‌مانند؛ فقط Context لازم برای ادامهٔ Session به Cloud می‌رود.

## ۹.۲ پیش‌نیازها (دقیق)

- Cursor دسکتاپ نسخهٔ ۳.۹.۸ یا جدیدتر؛
- فقط در **Agents Window**؛
- Settings → Agents → Remote Control روشن؛
- پلن با دسترسی Cloud Agents؛
- Privacy اجازهٔ cloud data storage بدهد؛
- Workspace محلی یا Remote SSH پشتیبانی می‌شود؛ Git remote اجباری نیست؛
- Teams/Enterprise: Admin باید Remote Control را از Dashboard → Cloud Agents → Self-Hosted فعال کند؛
- کامپیوتر بیدار، آنلاین، Workspace باز.

پیشنهاد رسمی: گزینهٔ **Keep this computer awake** را وقتی دستگاه به برق است روشن کنید.

## ۹.۳ راه‌اندازی قدم‌به‌قدم

### روی کامپیوتر (قبل از ترک میز)

1. Cursor را آپدیت کنید.
2. پروژه را در Agents Window باز کنید.
3. Remote Control را در Settings → Agents فعال کنید.
4. در صورت نیاز Keep this computer awake را روشن کنید.
5. Agent را شروع یا ادامه دهید.
6. در ورودی Agent دستور `/remote-control` را بزنید و پیام بعدی را بفرستید.
7. مطمئن شوید Sleep/قفل شبکه، Session را نمی‌کشد (بسته به سیاست IT).

### روی موبایل

1. اپ iOS یا مسیر پشتیبانی‌شده را باز کنید.
2. Session را در Inbox ببینید.
3. Follow-up بفرستید و کار را زنده دنبال کنید.

## ۹.۴ سناریوی «PC شرکت روشن، من در خانه»

این دقیقاً همان چیزی است که خیلی‌ها می‌خواهند:

- روی میز شرکت Cursor باز است؛
- از خانه با گوشی دستور می‌دهید؛
- ابزارهای داخلی شرکت روی همان PC در دسترس می‌مانند.

ریسک‌ها:

- اگر IT کامپیوتر را Sleep/Shutdown کند، Tool call می‌ایستد؛
- اگر کسی پشت میز شما Session را ببندد، کار قطع می‌شود؛
- از نظر امنیتی، روشن گذاشتن PC با Session فعال باید با سیاست شرکت سازگار باشد.

## ۹.۵ تفاوت با Cloud Agent خالص

| موضوع | Cloud Agent | Remote Control |
|-------|-------------|----------------|
| محل اجرای Tool | VM ابری | کامپیوتر شما |
| نیاز به روشن بودن PC شما | خیر | بله |
| دسترسی به فایل Uncommitted محلی | خیر (معمولاً از ریموت تمیز) | بله |
| وابستگی به VPN/ابزار محلی PC | فقط اگر در VM تنظیم شود | همان محیط فعلی شما |
| مناسب ترک طولانی‌مدت میز | بهتر | فقط تا وقتی ماشین زنده است |

## ۹.۶ محدودیت‌های فعلی

- بتا است؛
- با Sleep/Offline ماشین می‌میرد؛
- بدون اجازهٔ Admin در تیم‌ها کار نمی‌کند؛
- جایگزین سیاست امنیتی شرکت نیست.

## ۹.۷ جمع‌بندی

Remote Control جواب «وصل کردن گوشی به Cursor روی سیستم شرکت» است — به شرط اینکه سیستم شرکت واقعاً روشن و در دسترس بماند. برای کارهای طولانی بدون وابستگی محلی، Cloud Agent معمولاً قابل‌اعتمادتر است.

**قبلی:** [Cloud Environment](08-cloud-environment-for-mobile-success.md)  
**بعدی:** [Handoff بین دستگاه‌ها](10-handoff-across-devices.md)
