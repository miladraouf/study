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

# ۷. Review Diff، Follow-up و Merge از موبایل

**هدف یادگیری:** نتیجهٔ Agent را روی گوشی درست بازبینی و جمع‌بندی کنید.

**پیش‌نیاز:** [فصل ۶](06-everyday-workflows-home-and-away.md)

**خروجی پایان فصل:** یک چک‌لیست Review موبایلی داشته باشید و بدانید چه وقت Merge نکنید.

---

## ۷.۱ Follow-up یعنی چه؟

Agent هنوز همان Session است؛ شما پیام بعدی می‌فرستید:

```text
تست snapshot شکست خورده. فقط همان را Fix کن؛ API را عوض نکن.
بعد از سبز شدن، عنوان PR را دقیق‌تر کن.
```

نکته‌ها:

- Follow-up را کوچک و جهت‌دار نگه دارید؛
- اگر مسیر عوض شده، صریح بگویید چه چیزی از دستور قبلی باطل است؛
- برای کارهای جدیدِ نامرتبط، Agent تازه بهتر از چسباندن به Session شلوغ است.

## ۷.۲ خواندن Diff روی گوشی

ترتیب پیشنهادی:

1. عنوان و توضیح PR را بخوانید — آیا با درخواست شما می‌خواند؟
2. لیست فایل‌ها را ببینید — فایل غیرمنتظره هست؟
3. Diff فایل‌های حساس را دقیق‌تر بخوانید (Auth، پرداخت، Migration).
4. Artifacts (Screenshot/Video/Log) را اگر هست ببینید.
5. Checks CI را چک کنید.

اگر Diff شلوغ است، روی دسکتاپ ادامه دهید؛ عجله برای Merge از موبایل ارزش ندارد.

## ۷.۳ چه دستورهایی بعد از Review مفیدند؟

- «کامنت Reviewer را برطرف کن»
- «Check شکست‌خوردهٔ lint را Fix کن»
- «حجم Diff را کم کن؛ تغییرات قالب‌بندی نامرتبط را برگردان»
- «یک تست رگرسیون برای باگ اصلی اضافه کن»

## ۷.۴ Merge از موبایل

اپ iOS امکاناتی مثل Squash Merge، Ready، Update Branch، Auto-merge، Publish/Close را پوشش می‌دهد. قبل از Merge:

- [ ] Checks سبز یا آگاهانه نادیده گرفته‌شده طبق سیاست تیم
- [ ] فایل Secret/Credential داخل Diff نیست
- [ ] محدودهٔ تغییر با درخواست اولیه هم‌خوان است
- [ ] اگر Production است، پنجرهٔ تغییر و Approvals تیم رعایت شده

اگر شک دارید: Merge نکنید؛ فقط Follow-up یا یادداشت برای دسکتاپ بگذارید.

## ۷.۵ ادامه روی دسکتاپ

هر Agent موبایلی در دسکتاپ و `cursor.com/agents` هم دیده می‌شود. الگوی سالم:

1. شب از موبایل Review اولیه؛
2. صبح روی دسکتاپ جزئیات را ببینید؛
3. در صورت نیاز Inline Edit دستی بزنید و Merge کنید.

Agentهای شروع‌شده از iOS معمولاً با برچسب `source: iosApp` قابل فیلترند.

## ۷.۶ جمع‌بندی

موبایل برای بستن حلقهٔ «دیدن → دستور بعدی → تصمیم Merge» عالی است. برای بازبینی عمیق امنیتی یا Diffهای بزرگ، دسکتاپ را عمداً نگه دارید.

**قبلی:** [جریان‌های روزمره](06-everyday-workflows-home-and-away.md)  
**بعدی:** [Cloud Environment](08-cloud-environment-for-mobile-success.md)
