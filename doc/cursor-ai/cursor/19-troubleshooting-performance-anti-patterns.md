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

# ۱۹. عیب‌یابی، Performance و Anti-Patternها

**هدف یادگیری:** مشکلات رایج Cursor را سیستماتیک تشخیص دهید و از دام‌های تکراری دوری کنید.

**پیش‌نیاز:** آشنایی با فصل‌های ۱ تا ۱۸ به‌اندازهٔ استفادهٔ روزمره

**خروجی پایان فصل:** با دیدن یک نشانه، بدانید کدام لایه را اول چک کنید.

---

## ۱۹.۱ درخت تصمیم سریع

| نشانه | اول این را چک کن |
|-------|------------------|
| Agent فایل نامربوط را عوض می‌کند | Prompt دامنه + Rules + Chat تازه |
| پاسخ‌ها عمومی/قدیمی‌اند | Docs ایندکس + `@` فایل + مدل |
| Tab ضعیف یا مزاحم است | وضعیت Indexing + تنظیم Tab + Ignore |
| MCP fail | MCP Logs + env + فرمان دستی |
| کندی شدید | اندازهٔ ریپو + Extensionها + مدل + Context بلند |
| Cloud Agent نتیجهٔ غلط از کد محلی | Uncommitted بودن تغییرات (Move to Cloud) |
| هزینه منفجر شده | مدل گران + حلقهٔ شکست + Chat شلوغ |
| فرمان Shell اجرا نمی‌شود | Run Mode / تأیید / Sandbox / پروفایل ترمینال |

صفحات رسمی Troubleshooting:

- [Agent issues](https://cursor.com/help/troubleshooting/agent-issues.md)
- [Tab issues](https://cursor.com/help/troubleshooting/tab-issues.md)
- [Network](https://cursor.com/help/troubleshooting/network.md)
- [Performance](https://cursor.com/help/troubleshooting/performance.md)
- [Extensions](https://cursor.com/help/troubleshooting/extensions.md)

## ۱۹.۲ عیب‌یابی Agent

گام‌ها:

1. Stop کنید
2. ببینید آخرین Tool Callها چه بودند
3. معیار پذیرش را دوباره صریح بنویسید
4. در صورت بیراهه: Restore Checkpoint
5. Mode را ارزیابی کنید (شاید باید Plan/Ask می‌بود)
6. مدل را فقط اگر لازم است عوض کنید نه از روی عادت

## ۱۹.۳ عیب‌یابی Indexing و Tab

- ریشهٔ درست پروژه باز است؟
- Ignore بیش‌ازحد/کم‌ازحد نیست؟
- فایل‌های غول‌پیکر Generated از Index خارج شده‌اند؟
- Tab برای آن Language غیرفعال نشده؟
- بعد از Accept، Jump پیشنهاد می‌شود ولی شما انتظار چیز دیگری دارید؟

## ۱۹.۴ عیب‌یابی شبکه و مدل

- پروکسی/فایروال سازمانی HTTPS را نمی‌بندد؟
- SSO/حساب درست است؟
- مدل در پلن شما مجاز است؟
- Rate Limit خورده‌اید؟

## ۱۹.۵ Performance

عوامل رایج کندی:

- مونوریپو بدون Ignore
- Extensionهای سنگین همزمان
- Chat با Context بسیار بزرگ
- چند Agent موازی روی یک ماشین ضعیف
- آنتی‌ویروس روی پوشهٔ Index

اقدامات:

1. `.cursorignore` را سخت‌تر کنید
2. Extensionهای غیرضروری را غیرفعال کنید
3. Chat را بشکنید
4. کار سنگین را به Cloud بدهید

## ۱۹.۶ Anti-Patternهای سطح Expert

1. **Vibe-only Coding بدون تست:** سرعت جعلی
2. **یک Chat ابدی برای همهٔ کارها**
3. **Rules متناقض ۵۰ صفحه‌ای**
4. **نصب ۲۰ MCP برای «آمادگی»**
5. **Accept همهٔ Diffها چون زمان ندارید**
6. **Cloud Agent روی Secret وسیع Production**
7. **جایگزین کردن Code Review با Bugbot alone**
8. **تعویض مدل به‌جای بهبود Prompt**
9. **Commit خودکار بدون سیاست**
10. **نادیده گرفتن Privacy در کد مشتری**

## ۱۹.۷ بازیافتن بهره‌وری در یک ساعت

اگر حس می‌کنید Cursor «دیگر خوب کار نمی‌کند»:

1. یک وظیفهٔ کوچک مشخص تعریف کنید
2. Chat جدید + Ask برای نقشه
3. Rules هسته را به ۵ گلوله کاهش دهید
4. MCPها را تا ۲ مورد ضروری خاموش کنید
5. با Agent محدود به ۲ فایل Fix کنید
6. تست را اجرا و Diff را بلند بخوانید

معمولاً مشکل ابزار نیست؛ شلوغی Context و بی‌مرزی وظیفه است.

## ۱۹.۸ جمع‌بندی و گام بعد

عیب‌یابی خوب یعنی جدا کردن لایهٔ Prompt، Context، Tool، Network، Model و Process. با همین تفکیک، بیشتر مشکلات در چند دقیقه روشن می‌شوند.

**قبلی:** [امنیت و Enterprise](18-security-privacy-and-enterprise.md)  
**بعدی:** [آزمایشگاه‌های عملی](20-hands-on-labs-and-expert-projects.md)
