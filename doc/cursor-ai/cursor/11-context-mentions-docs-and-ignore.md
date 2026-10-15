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

# ۱۱. Context پیشرفته: @ Mentions، Docs و Ignore

**هدف یادگیری:** Context را دقیق تزریق کنید و نویز/اسرار را از دید Agent دور نگه دارید.

**پیش‌نیاز:** [فصل ۳](03-context-indexing-and-privacy.md) و [فصل ۱۰](10-rules-and-project-conventions.md)

**خروجی پایان فصل:** یک `.cursorignore` معقول و عادت `@` هدفمند داشته باشید.

---

## ۱۱.۱ @ Mentions

در Chat می‌توانید با `@` منابع را صریح به Context اضافه کنید. انواع رایج (نام دقیق در UI ممکن است کمی فرق کند):

- `@Files` / فایل مشخص
- `@Folders`
- `@Codebase` یا تکیه بر جستجوی Agent
- `@Docs`
- `@Web`
- `@Git` / Diff / PR (در صورت موجود بودن)
- Past chats / دیگر منابع از منوی `@`

قاعده: وقتی می‌دانید فایل مهم است، `@` کنید؛ وقتی نمی‌دانید کجاست، از Agent بخواهید جستجو کند.

## ۱۱.۲ الگوی Prompt با Mention

```text
@src/api/orders.ts @tests/api/orders.test.ts
باگ: وقتی coupon منقضی است، وضعیت سفارش Pending می‌ماند.
Fix را فقط در همین دو فایل بده مگر وابستگی اجباری پیدا کنی.
```

این کار از گشت‌زنی بی‌مورد در مونوریپو کم می‌کند.

## ۱۱.۳ Docs ایندکس‌شده

در Settings مربوط به Indexing & Docs می‌توانید مستندات Framework/SDK داخلی را اضافه کنید تا Agent به نسخهٔ درست API ارجاع دهد، نه به حافظهٔ قدیمی مدل.

مناسب برای:

- کتابخانه‌های داخلی شرکت
- نسخه‌ای که با آموزش عمومی مدل فرق دارد
- SDK در حال تغییر سریع

## ۱۱.۴ Ignore Files

برای دور کردن فایل‌های بزرگ، تولیدی، محرمانه یا بی‌فایده از Index/Context از Ignore استفاده کنید.

فایل‌های رایج:

- `.gitignore` (پایه)
- `.cursorignore` (اختصاصی Cursor)

نمونهٔ `.cursorignore`:

```text
# وابستگی‌ها و بیلد
node_modules/
dist/
build/
.next/
coverage/

# داده و اسرار
.env
.env.*
*.pem
secrets/

# دارایی حجیم
**/*.mp4
**/*.zip
**/vendor/minified/
```

کمک رسمی: [Ignore files](https://cursor.com/help/customization/ignore-files.md).

## ۱۱.۵ چه چیز را Ignore نکنید؟

- کد منبع اصلی
- تست‌ها
- کانفیگ‌های لازم برای فهم رفتار (بدون Secret)
- قراردادهای API که Agent باید رعایت کند

اگر بیش‌ازحد Ignore کنید، Agent کور می‌شود.

## ۱۱.۶ مدیریت Context در Chatهای بلند

علائم Chat فاسد:

- Agent به تصمیم‌های قدیمی منسوخ پایبند است
- مدام فایل نامرتبط قبلی را لمس می‌کند
- پاسخ‌ها عمومی و تکراری شده‌اند

درمان:

1. Chat جدید
2. خلاصهٔ وضعیت فعلی را خودتان در پیام اول بنویسید
3. فقط فایل‌های زنده را `@` کنید
4. Rules پایدار را به Chat نسپارید؛ در `.cursor/rules` بگذارید

## ۱۱.۷ Conversation Search

Agent می‌تواند در گفتگوهای قبلی جستجو کند تا Context فراموش‌شده را پیدا کند. بااین‌حال، برای وظیفهٔ جدیدِ تمیز، Chat تازه معمولاً بهتر است.

## ۱۱.۸ چک‌لیست Context سالم

- [ ] ریشهٔ Workspace درست است
- [ ] Ignore برای Secret و آرتیفکت تنظیم شده
- [ ] Docs نسخهٔ درست ایندکس شده (در صورت نیاز)
- [ ] `@`ها حداقلی و مرتبط‌اند
- [ ] Chat موضوع واحد دارد

## ۱۱.۹ جمع‌بندی و گام بعد

Context مهندسی است نه شانس. با `@`، Docs و Ignore، سیگنال را بالا و نویز را پایین بیاورید.

**قبلی:** [Rules](10-rules-and-project-conventions.md)  
**بعدی:** [MCP](12-mcp-servers-and-external-tools.md)
