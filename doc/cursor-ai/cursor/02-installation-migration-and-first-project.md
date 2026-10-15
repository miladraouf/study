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

# ۲. نصب، مهاجرت از VS Code/JetBrains و اولین پروژه

**هدف یادگیری:** Cursor را نصب کنید، تنظیمات قبلی را منتقل کنید، و یک جریان «اولین موفقیت» را تجربه کنید.

**پیش‌نیاز:** [فصل ۱](01-what-is-cursor-and-ai-coding.md)

**خروجی پایان فصل:** یک پروژه باز شده، Indexing انجام‌شده، یک ویرایش موفق با Agent یا Inline Edit، و حساب کاربری متصل.

---

## ۲.۱ پیش‌نیاز سیستم

- حساب Cursor از [cursor.com](https://cursor.com)
- سیستم‌عامل: Windows 10/11، macOS جدید، یا Linux رایج
- RAM پیشنهادی برای پروژه‌های بزرگ: ۱۶ GB
- SSD برای Indexing سریع‌تر
- اتصال HTTPS خروجی برای مدل‌های ابری

جزئیات نصب رسمی: [Download and install](https://cursor.com/help/getting-started/install.md).

## ۲.۲ نصب Desktop

1. از [cursor.com/download](https://cursor.com/download) نسخهٔ مناسب را بگیرید.
2. نصب کنید:
   - **Windows:** installer را اجرا کنید.
   - **macOS:** اپ را به Applications بکشید.
   - **Linux:** `.deb` / `.rpm` یا AppImage.
3. Cursor را باز کنید و Sign In کنید.

Cursor و VS Code می‌توانند هم‌زمان نصب باشند؛ User Data جدا دارند.

## ۲.۳ مهاجرت از VS Code

در اولین اجرا معمولاً پیشنهاد Import می‌آید:

- Extensions
- Themes
- Keybindings
- `settings.json`

تقریباً همیشه Import را بپذیرید مگر بخواهید محیط تمیز بسازید. برخی Extensionهای محدود به Marketplace مایکروسافت ممکن است کامل منتقل نشوند؛ آن‌ها را جداگانه بررسی کنید.

راهنمای مرتبط: [Migrate from VS Code](https://cursor.com/help/getting-started/migrate-vscode.md).

## ۲.۴ JetBrains Plugin

اگر تیم روی IntelliJ / PyCharm / WebStorm و مشابه کار می‌کند:

1. در JetBrains: Settings → Plugins → Marketplace → جستجوی `Cursor`
2. نصب و Restart
3. Sign In با همان حساب Cursor

قابلیت‌هایی مثل Cloud Agent و Bugbot سمت سرور هستند و به IDE میزبان وابسته نیستند؛ تجربهٔ ویرایش محلی ممکن است با Desktop Cursor تفاوت جزئی داشته باشد.

## ۲.۵ Cursor CLI (نمای کلی)

برای ترمینال و CI:

```bash
# macOS / Linux / WSL
curl https://cursor.com/install -fsS | bash

# Windows PowerShell
irm 'https://cursor.com/install?win32=true' | iex

# شروع جلسه
agent
```

جزئیات کامل در [فصل ۱۶](16-cli-headless-and-sdk.md) و [CLI overview](https://cursor.com/docs/cli/overview.md).

## ۲.۶ اولین پروژه در ۵ دقیقه

1. **File → Open Folder** و ریشهٔ ریپو را باز کنید.
2. صبر کنید تا Indexing در Status Bar تکمیل شود.
3. یک فایل ساده باز کنید و چند خط تایپ کنید؛ پیشنهاد Tab را ببینید.
4. `Ctrl+I` را بزنید و بگویید:

```text
این پروژه را در دو جمله خلاصه کن و بگو نقطهٔ ورود اصلی کجاست.
فایل را تغییر نده.
```

اگر فقط توضیح می‌خواهید، Mode را روی Ask بگذارید ([فصل ۷](07-ask-plan-debug-modes.md)).

5. سپس یک وظیفهٔ کوچک و امن بدهید، مثلاً:

```text
یک تست واحد برای تابع X اضافه کن.
فقط فایل‌های تست را تغییر بده.
پس از تغییر، تست را اجرا کن و نتیجه را گزارش بده.
```

6. Diff را بخوانید؛ اگر اشتباه بود Reject یا Restore Checkpoint کنید ([فصل ۸](08-review-checkpoints-and-undo.md)).

## ۲.۷ تنظیمات اولیه‌ای که ارزش ۱۰ دقیقه وقت دارند

| تنظیم | کجا | پیشنهاد شروع |
|-------|-----|--------------|
| Default Model | Settings → Models | یک مدل متعادل برای کارهای روزمره |
| Privacy Mode | Settings → Privacy | برای کد حساس روشن |
| Tab | Settings → Tab | روشن؛ در صورت مزاحمت Snooze |
| Terminal Profile | Command Palette | همان شِلی که هر روز استفاده می‌کنید |
| Auto-run / Run Mode | Agent Security | ابتدا محافظه‌کار؛ بعد از اعتماد، بازتر |

جزئیات مدل و هزینه: [فصل ۹](09-models-pricing-and-usage.md).  
جزئیات امنیت: [فصل ۱۸](18-security-privacy-and-enterprise.md).

## ۲.۸ چک‌لیست «آماده به کار»

- [ ] نصب و Sign In انجام شد
- [ ] پروژه باز شد و Indexing تمام شد
- [ ] حداقل یک پاسخ Ask یا Chat موفق دیدید
- [ ] حداقل یک Diff را بررسی و Accept/Reject کردید
- [ ] محل Settings مربوط به Privacy و Models را پیدا کردید

## ۲.۹ اشتباهات رایج نصب

- باز کردن یک فایل تکی به‌جای Folder ریشهٔ پروژه → Context ضعیف
- عجله قبل از اتمام Indexing روی ریپو بزرگ
- انتظار اینکه همهٔ Extensionهای VS Code ۱۰۰٪ یکسان باشند
- شروع با وظیفهٔ عظیم («کل معماری را عوض کن») در اولین روز

## ۲.۱۰ جمع‌بندی و گام بعد

نصب فقط شروع است؛ کیفیت تجربه به باز کردن ریشهٔ درست پروژه، صبر برای Indexing، و اولین وظایف کوچک و قابل‌بررسی بستگی دارد.

**قبلی:** [Cursor چیست](01-what-is-cursor-and-ai-coding.md)  
**بعدی:** [Context، Indexing و Privacy](03-context-indexing-and-privacy.md)
