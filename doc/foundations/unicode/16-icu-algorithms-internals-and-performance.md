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

# ICU، الگوریتم‌های داخلی و کارایی

این فصل International Components for Unicode (ICU) را به‌عنوان موتور رایج پردازش متن معرفی می‌کند: Segmentation، Collation، Normalization، و پیامدهای نسخهٔ Unicode در OS و Runtime. سپس مبادلهٔ حافظه و سرعت بین UTF-8 و UTF-16، پیمایش Code Point، هزینهٔ Validation، ذخیرهٔ NFC، و افسانه‌های کارایی را بررسی می‌کند.

**پیش‌نیاز فصل:** [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md)، [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md)، [فصل ۱۱](11-case-collation-and-locales.md)، و [فصل ۱۵](15-unicode-in-protocols-http-json-db-filenames.md).

**خروجی پایان فصل:** می‌توانید بگویید برنامه از کجا رفتار Unicode می‌گیرد، کجا NFC ذخیره کنید، و یک Myth کارایی را با استدلال رد کنید.

---

**قبلی:** [Unicode در پروتکل‌ها](15-unicode-in-protocols-http-json-db-filenames.md) | **بعدی:** [آزمایشگاه‌های عملی و پروژه‌های Expert](17-hands-on-labs-and-expert-projects.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [ICU چیست و چرا همه‌جا هست؟](#۲-icu-چیست-و-چرا-همهجاست)
3. [موتورهای مفهومی: Segmentation، Collation، Normalization](#۳-موتورهای-مفهومی-segmentation-collation-normalization)
4. [Skew نسخهٔ Unicode](#۴-skew-نسخهٔ-unicode)
5. [حافظه: UTF-8 در برابر UTF-16](#۵-حافظه-utf-8-در-برابر-utf-16)
6. [پیمایش کارآمد Code Point](#۶-پیمایش-کارآمد-code-point)
7. [هزینهٔ Validation](#۷-هزینهٔ-validation)
8. [کی NFC ذخیره کنیم؟](#۸-کی-nfc-ذخیره-کنیم)
9. [Index و Search](#۹-index-و-search)
10. [افسانه‌های کارایی](#۱۰-افسانههای-کارایی)
11. [خطاهای رایج](#۱۱-خطاهای-رایج)
12. [تمرین](#۱۲-تمرین)
13. [جمع‌بندی](#۱۳-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- نقش ICU را در سیستم‌عامل، مرورگر و زبان‌ها نام ببرید؛
- Segmentation را از «Split روی فاصله» جدا کنید؛
- ریسک اختلاف نسخهٔ Unicode بین Client و Server را توضیح دهید؛
- برای متن عمدتاً فارسی/لاتین انتخاب ذخیرهٔ UTF-8 را توجیه کنید؛
- بگویید Truncate روی بایت یا Code Unit چرا برای UI خطرناک است.

## ۲. ICU چیست و چرا همه‌جا هست؟

ICU مجموعه‌ای از کتابخانه‌های C/C++ و Java برای پیاده‌سازی الگوریتم‌های Unicode است: نرمال‌سازی، شکست خط، Collation، تقویم، Format عدد و پیام، و موارد بیشتر. بسیاری از Runtimeها مستقیم یا غیرمستقیم به ICU یا دادهٔ مشابه وابسته‌اند.

چرا برنامه‌ها وابسته‌اند:

- استاندارد Unicode بزرگ‌تر از آن است که هر تیم از صفر پیاده کند؛
- Locale و Collation جداول داده می‌خواهند؛
- رفتار «درست برای کاربر» بدون موتور مشترک بین پلتفرم‌ها واگرا می‌شود.

وابستگی پنهان: ممکن است در کدتان `import ICU` نباشد، ولی OS، موتور JS، یا کتابخانهٔ i18n همان داده را استفاده کند. برای Expert بودن باید بپرسید: **رفتار از کدام نسخه و کدام موتور می‌آید؟**

## ۳. موتورهای مفهومی: Segmentation، Collation، Normalization

### Segmentation (بخش‌بندی)

شکست Grapheme، واژه، و خط طبق UAXهای Unicode. «یک کاراکتر دیده‌شده» اغلب یک Grapheme Cluster است نه یک Code Point — فصل ۱۰.

کاربرد: Truncate امن برای UI، شمارش طول نمایشی، Highlight جست‌وجو بدون نصف کردن Emoji.

### Collation (مرتب‌سازی و مقایسهٔ زبانی)

ترتیب الفبایی وابسته به Locale است. بایت‌مقایسه کردن UTF-8 ترتیب فارسی درست نمی‌دهد. ICU Collator وزن‌های چندسطحی می‌سازد؛ جزئیات مفهومی در فصل ۱۱.

### Normalization

موتور تبدیل به NFC/NFD/NFKC/NFKD. هزینه CPU روی رشته‌های بلند محسوس است؛ به همین دلیل سیاست «یک‌بار در مرز ورودی» بهتر از «هر بار در هر Render» است.

این سه موتور اغلب زنجیره می‌شوند: Normalize → Segment → Collate برای Index.

## ۴. Skew نسخهٔ Unicode

Emoji جدید، Propertyهای تازه، و قوانین Segmentation بین نسخه‌ها عوض می‌شوند. Skew یعنی:

- گوشی کاربر Unicode جدیدتر دارد و Emoji را یک Grapheme می‌بیند؛
- سرور قدیمی همان دنباله را چند قطعه می‌شمارد یا `?` نشان می‌دهد؛
- یا Collation در DB با رفتار اپ فرق دارد.

کاهش ریسک:

- نسخهٔ Unicode/ICU را در محیط‌های CI و Production نزدیک نگه دارید؛
- برای دادهٔ پایدار کسب‌وکاری به Emoji خیلی جدید وابسته نشوید؛
- تست رگرسیون با رشته‌های نمونه از نسخهٔ هدف؛
- در مستندات، «پشتیبانی Emoji» را به نسخه گره بزنید نه به شعار بازاری.

## ۵. حافظه: UTF-8 در برابر UTF-16

| Encoding | لاتین | فارسی (معمولاً ۳ بایت در UTF-8) | Emoji Supplementary |
|----------|-------|----------------------------------|---------------------|
| UTF-8 | ۱ بایت | غالباً ۲–۳ بایت | ۴ بایت |
| UTF-16 | ۲ بایت (BMP) | ۲ بایت (BMP) | ۴ بایت (Surrogate Pair) |

نتیجه‌گیری عملی:

- متن وب و API و فایل: UTF-8 غالب و فشرده‌تر برای لاتین؛
- فارسی خالص در UTF-8 اغلب ۳ بایت برای هر حرف؛ در UTF-16 دو بایت — پس برای فقط‌فارسی UTF-16 ممکن است جمع‌وجورتر باشد؛
- اکوسیستم، تعامل‌پذیری و ابزار مهم‌تر از چند درصد حافظه است؛ پیش‌فرض شبکه همچنان UTF-8؛
- داخل برخی Runtimeها (مثلاً مدل تاریخی JS/Java) رشته UTF-16 است حتی اگر روی سیم UTF-8 باشد — تبدیل مرز هزینه دارد.

## ۶. پیمایش کارآمد Code Point

اشتباه رایج در UTF-8: ایندکس بایت را با ایندکس نویسه یکی دانستن. اشتباه در UTF-16: ایندکس Code Unit را با Code Point یکی دانستن وقتی Surrogate دارید.

الگوهای بهتر:

- در Python 3، `for ch in s` روی Code Point می‌چرخد؛ `len(s)` تعداد Code Point است (نه Grapheme).
- در JS، `for (const ch of s)` Code Point؛ `.length` تعداد UTF-16 Code Unit است.
- برای Grapheme از کتابخانهٔ Segmenter / ICU / `Intl.Segmenter` استفاده کنید.

از ایندکس تصادفی وسط بایت UTF-8 برای Substring پرهیز کنید؛ رشتهٔ نامعتبر یا نویسهٔ شکسته می‌سازید.

## ۷. هزینهٔ Validation

Validation UTF-8 یعنی اطمینان از خوش‌فرمی بایت‌ها (و معمولاً Reject Overlong و Surrogate). هزینه roughly خطی با طول ورودی است.

استراتژی:

- یک‌بار در مرز سیستم (HTTP Body، خواندن فایل، پیام Queue)؛
- درون هسته، روی رشتهٔ از‌قبل‌معتبر، دوباره Decode سخت‌گیرانه تکرار نکنید مگر از مرز جدید آمده باشد؛
- «تعمیر خاموش» با Replacement در مسیر امنیتی ممنوع؛ در مسیر نمایش کاربر می‌تواند با لاگ مجاز باشد.

## ۸. کی NFC ذخیره کنیم؟

ذخیرهٔ NFC برای Identifier، Username، URL Slug، و کلید Cache تقریباً همیشه درست است — یک فرم Canonical.

موارد ظریف‌تر:

- متن ادبی یا داده‌ای که باید NFD را حفظ کند (نادر در وب فارسی)؛ سیاست را صریح کنید؛
- فایل‌سیستم‌هایی که NFD ترجیح می‌دهند (میراث macOS): هنگام Sync، Normalize کنید تا Duplicate نسازید؛
- جست‌وجو: اغلب Normalize هنگام Index و هنگام Query.

Normalize مکرر روی همان رشتهٔ از‌قبل‌NFC ارزان‌تر از تصور است ولی رایگان نیست؛ در حلقهٔ داغ پروفایل کنید.

## ۹. Index و Search

پیامدها برای موتور جست‌وجو و DB Index:

- بدون Normalization، دو فرم ترکیب‌شده / جدا برای کاربر یکسان و برای Index دو کلیدند؛
- Collation Locale روی `ORDER BY` اثر دارد؛ Index با Collation نادرست برای UI فارسی گیج‌کننده است؛
- Truncate برای Snippet باید روی Grapheme باشد وگرنه نویسهٔ شکسته در نتیجهٔ Search دیده می‌شود؛
- Case Folding و NFKC برای جست‌وجوی «شل» مفید و برای Identifier خطرناک‌اند — زمینه را قاطی نکنید.

## ۱۰. افسانه‌های کارایی

| افسانه | واقعیت نزدیک‌تر |
|--------|------------------|
| «UTF-8 همیشه کندتر از UTF-16 است» | بستگی به عملیات دارد؛ پیمایش بایت در برابر شاخه‌های Surrogate |
| «باید همه چیز را در حافظه UTF-32 کنیم تا O(1) باشد» | حافظه ۴ برابر؛ Cache Miss اغلب گران‌تر است |
| «Normalize در هر فریم UI مشکلی نیست» | روی لیست بلند پروفایل کنید؛ مرز ورودی بهتر است |
| «`len` سریع است پس طول نمایشی هم همان است» | طول نمایشی = Grapheme یا Width؛ هزینهٔ Segment جداست |
| «اگر ICU نباشد سریع‌تریم» | پیاده‌سازی خانگی ناقص معمولاً هم غلط است هم در مجموع گران‌تر |

قانون Expert: اول درستی لایه (Code Point در برابر Grapheme)، بعد اندازه‌گیری روی دادهٔ واقعی زبان هدف.

## ۱۱. خطاهای رایج

- Truncate با `substring(0, 20)` در JS و بریدن Surrogate یا ZWJ Sequence.
- فرض یکسان بودن رفتار Emoji روی Android قدیمی و iOS جدید بدون تست.
- ذخیرهٔ NFD و NFC مخلوط برای Username.
- مقایسهٔ Collation در حافظه با `ORDER BY` باینری در DB.
- بهینه‌سازی premature با تبدیل تمام متن‌ها به UTF-32.

## ۱۲. تمرین

1. یک رشته با Emoji خانواده (ZWJ) انتخاب کنید؛ تعداد Code Point، Code Unit در JS، و Grapheme (با Segmenter) را بنویسید.
2. توضیح دهید چرا سرور با ICU قدیمی ممکن است طول «یک Emoji» را با کلاینت جدید یکی گزارش نکند.
3. برای سرویس Username، یک پاراگراف سیاست بنویسید: کجا NFC، کجا Allowlist، کجا Collation لازم نیست.
4. Myth «UTF-8 برای فارسی همیشه بدتر از UTF-16 است» را با جدول بایت تقریبی برای ۱۰ حرف فارسی نقد کنید.
5. مسیر یک Request JSON تا Index جست‌وجو را بکشید و نقاط Normalize را علامت بزنید.

## ۱۳. جمع‌بندی

ICU و موتورهای مشابه پیاده‌سازی واقعی Segmentation، Collation و Normalization را می‌سازند. نسخهٔ Unicode بین اجزا باید مدیریت شود. UTF-8 و UTF-16 مبادلهٔ حافظه/پیچیدگی دارند؛ پیش‌فرض تبادل همچنان UTF-8 است. Validation و NFC را در مرز متمرکز کنید؛ Index را با همان فرم Canonical بسازید؛ Mythها را با پروفایل و تعریف لایه رد کنید. اجرای عملی: [فصل ۱۷](17-hands-on-labs-and-expert-projects.md).
