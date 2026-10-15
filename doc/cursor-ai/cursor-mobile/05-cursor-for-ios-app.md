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

# ۵. اپ بومی Cursor for iOS

**هدف یادگیری:** اپ iPhone/iPad را نصب، وارد، و مقایسه با Web کنید.

**پیش‌نیاز:** [فصل ۳](03-prerequisites-plan-privacy-git.md)؛ در صورت تمایل [فصل ۴](04-web-and-pwa-any-phone.md)

**خروجی پایان فصل:** بدانید اپ چه قابلیت‌هایی دارد و چه چیزهایی عمداً روی وب مانده‌اند.

---

## ۵.۱ نصب و ورود

1. از App Store اپ Cursor را نصب کنید ([صفحهٔ موبایل](https://cursor.com/mobile)).
2. با حساب Cursor وارد شوید؛ اگر سازمان SSO دارد، از همان مسیر بروید.
3. Repo را انتخاب کنید (باید از قبل در Integrations وصل شده باشد).
4. یک وظیفه بفرستید و Agent را ببینید.

نیاز سیستم (طبق مستند رسمی فعلی):

- iPhone با iOS ۲۶.۰+ یا iPad با iPadOS ۲۶.۰+؛
- زبان رابط فعلاً انگلیسی؛
- در دسترس در مناطق App Store به‌جز mainland China.

## ۵.۲ چه می‌توانید بکنید؟

- اجرای Cloud Agents روی ماشین ابری / Team Pool / My Machines؛
- دنبال کردن چت زنده و ارسال Follow-up؛
- Review و Merge PR (Diff، Checks، Comments، Auto-merge و غیره)؛
- Voice Input برای دستور دادن؛
- Design Mode با عکس/دوربین و علامت‌گذاری بصری؛
- انتخاب MCP برای هر Run (مدیریت سرورها روی وب می‌ماند)؛
- Push Notification و Live Activities (تا ۸ Agent همزمان روی Lock Screen / Dynamic Island)؛
- Remote Control برای Agentهای روی کامپیوتر خودتان.

## ۵.۳ چه چیزی روی وب می‌ماند؟

اپ عمداً IDE و Admin Console نیست. این‌ها را در [cursor.com/agents](https://cursor.com/agents) یا Dashboard انجام دهید:

- Editor، Terminal، File Browser کامل؛
- ساخت/ویرایش Secrets و Environments؛
- مدیریت MCP Servers؛
- اتصال اولیهٔ GitHub/GitLab؛
- تنظیم Automations / Rules / Skills در سطح حساب؛
- Billing و Admin.

## ۵.۴ iPad

روی iPad لایوت وسیع‌تر است:

- چت در Sidebar؛
- Review کنار چت؛
- Diff تمام‌عرض؛
- علامت‌گذاری با Apple Pencil روی Screenshot.

## ۵.۵ تفاوت عملی با Web/PWA

| موضوع | Web/PWA | اپ iOS |
|-------|---------|--------|
| Android | مسیر اصلی | ندارد |
| نوتیفیکیشن | محدودتر | Push + Live Activities |
| سرعت باز شدن Inbox | خوب | معمولاً سریع‌تر (cache-first) |
| Remote Control | محدود به سطح پشتیبانی وب/اکوسیستم | مسیر اصلی مستندشده با اپ |
| نیاز نسخهٔ iOS خیلی جدید | کمتر سخت‌گیرانه برای وب | iOS/iPadOS ۲۶+ |

## ۵.۶ جمع‌بندی

اگر iPhone سازگار دارید، اپ بومی بهترین پوستهٔ موبایلی برای همان Cloud Agents است. اگر ندارید، هیچ بن‌بستی نیست: Web/PWA همان کار اصلی را می‌کند.

**قبلی:** [Web و PWA](04-web-and-pwa-any-phone.md)  
**بعدی:** [جریان‌های روزمره](06-everyday-workflows-home-and-away.md)
