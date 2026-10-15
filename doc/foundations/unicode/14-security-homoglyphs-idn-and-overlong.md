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

# امنیت: Homoglyph، IDN و Overlong Encoding

این فصل کلاس‌های حملهٔ مرتبط با Unicode را در سطح مفهومی و دفاعی بررسی می‌کند: Homoglyph (هم‌شکل)، IDN Homograph، Punycode، سوءاستفاده از Normalization، Overlong UTF-8 تاریخی، Surrogate غیرمجاز، و Reverse Override در نام فایل. تمرکز روی Threat Model و کنترل‌های دفاعی است — نه ساخت Payload برای حمله.

**پیش‌نیاز فصل:** [فصل ۳](03-utf-8-encoding.md)، [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md)، و [فصل ۱۳](13-bidi-algorithm-and-control-characters.md) برای کنترل‌های جهت.

**خروجی پایان فصل:** برای Identifier، دامنه و نام فایل یک چک‌لیست دفاعی می‌نویسید و می‌دانید کجا Normalize، کجا Allowlist، و کجا Reject کنید.

---

**قبلی:** [الگوریتم BiDi و نویسه‌های کنترلی](13-bidi-algorithm-and-control-characters.md) | **بعدی:** [Unicode در پروتکل‌ها](15-unicode-in-protocols-http-json-db-filenames.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [مدل تهدید کوتاه](#۲-مدل-تهدید-کوتاه)
3. [Homoglyph و Confusable](#۳-homoglyph-و-confusable)
4. [حملهٔ IDN Homograph و Punycode](#۴-حملهٔ-idn-homograph-و-punycode)
5. [Normalization به‌عنوان سطح حمله](#۵-normalization-بهاعنوان-سطح-حمله)
6. [Overlong UTF-8 (پس‌زمینهٔ تاریخی)](#۶-overlong-utf-8-پسزمینهٔ-تاریخی)
7. [Surrogate غیرمجاز و UTF-8 نامعتبر](#۷-surrogate-غیرمجاز-و-utf-8-نامعتبر)
8. [RLO در نام فایل و فریب UI](#۸-rlo-در-نام-فایل-و-فریب-ui)
9. [دفاع: Allowlist، NFC، کتابخانهٔ IDNA](#۹-دفاع-allowlist-nfc-کتابخانهٔ-idna)
10. [چک‌لیست Threat Model](#۱۰-چکلیست-threat-model)
11. [خطاهای رایج](#۱۱-خطاهای-رایج)
12. [تمرین](#۱۲-تمرین)
13. [جمع‌بندی](#۱۳-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- Homoglyph را از Encoding اشتباه و BiDi جدا کنید؛
- نقش Punycode (`xn--`) را در دامنه توضیح دهید؛
- بگویید چرا مقایسهٔ Identifier بدون NFC خطرناک است؛
- Overlong UTF-8 را به‌عنوان باگ Decoder تاریخی بشناسید و دفاع را نام ببرید؛
- برای ورودی غیرقابل‌اعتماد سیاست Allowlist بنویسید.

> این فصل آموزشی و دفاعی است. اسکریپت Exploit، Payload آماده‌ٔ دور زدن سیستم، یا دستورالعمل حمله ارائه نمی‌شود. مفاهیم در سطح کلاس حمله و کنترل دفاعی مانده‌اند.

## ۲. مدل تهدید کوتاه

قبل از ابزار، سه سؤال:

1. **دارایی چیست؟** نام کاربری، URL دامنه، مسیر فایل، کوئری SQL، کلید Cache؟
2. **مهاجم چه می‌بیند یا چه می‌فرستد؟** رشتهٔ Unicode در فرم ثبت‌نام، لینک ایمیل، نام فایل آپلودی؟
3. **کدام لایه تصمیم می‌گیرد؟** چشم انسان، مرورگر، Resolver DNS، Filesystem، یا مقایسهٔ بایتی در سرور؟

بسیاری از حملات Unicode از شکاف بین «شبیه به‌نظر رسیدن برای انسان» و «متفاوت بودن برای ماشین» سوءاستفاده می‌کنند — یا برعکس: «یکسان برای انسان‌نمای UI» و «متفاوت در یک لایهٔ Validation و یکسان در لایهٔ دیگر».

## ۳. Homoglyph و Confusable

Homoglyph نویسه‌هایی از Scriptهای مختلف‌اند که Glyph مشابه دارند. نمونهٔ مفهومی کلاسیک: Latin `a` (`U+0061`) در برابر Cyrillic `а` (`U+0430`). از نظر Unicode دو Code Point جدا هستند؛ از نظر چشم در بعضی فونت‌ها تقریباً یکسان.

کاربرد سوءاستفاده (توصیف سطح بالا): ساخت Display Name یا شناسهٔ شبیه حساب معتبر تا کاربر فریب بخورد.

دفاع‌های رایج:

- محدود کردن Identifier به یک Script یا به `[a-z0-9_-]` وقتی نیاز کسب‌وکاری به یونیکد نیست؛
- استفاده از دادهٔ Confusable / Skeleton در کتابخانه‌های معتبر برای هشدار شباهت (نه به‌عنوان تنها کنترل)؛
- نمایش Code Point یا Punycode در UIهای حساس امنیتی؛
- آموزش کاربر کافی نیست؛ کنترل فنی لازم است.

## ۴. حملهٔ IDN Homograph و Punycode

IDN (Internationalized Domain Name) اجازه می‌دهد برچسب دامنه نویسه‌های غیر ASCII داشته باشد. روی سیم، شکل سازگار با DNS اغلب Punycode با پیشوند `xn--` است.

Homograph Attack در این زمینه یعنی دامنه‌ای که برای انسان شبیه دامنهٔ معتبر به‌نظر می‌رسد ولی برچسب Unicode یا Punycode متفاوتی دارد.

دفاع عملی:

- برای ثبت و مقایسهٔ دامنه از کتابخانهٔ IDNA استاندارد پلتفرم استفاده کنید؛ خودتان Punycode ننویسید.
- در لاگ امنیتی و هشدار Phishing، شکل `xn--` را هم نشان دهید.
- سیاست مرورگرها برای نمایش Unicode در برابر Punycode فرق دارد؛ روی یک مرورگر خاص شرط نبندید.
- Allowlist دامنه برای Redirect و OAuth دقیق‌تر از «شبیه بودن بصری» است.

## ۵. Normalization به‌عنوان سطح حمله

دو رشته ممکن است پس از NFC یکسان شوند یا قبل از آن متفاوت بمانند. اگر یک لایه بدون Normalize و لایهٔ دیگر با Normalize مقایسه کند، Bypass یا Denial منطقی رخ می‌دهد.

سناریوی مفهومی:

- ثبت‌نام: رشته را خام ذخیره می‌کند؛
- لاگین: همان رشته را NFC ثم مقایسه می‌کند — یا برعکس؛
- نتیجه: دو حساب «یکی» یا یک حساب «غیرقابل ورود».

دفاع:

- برای Identifier و کلیدهای امنیتی: **NFC قبل از Compare و قبل از Store** (سیاست یکسان در همهٔ مسیرها)؛
- برای جست‌وجوی فازی کاربر، NFKC را فقط با آگاهی از از‌دست‌رفتن تمایز به کار ببرید؛
- هرگز یک مسیر «خام» و یک مسیر «نرمال» موازی برای همان دارایی امنیتی نگذارید.

جزئیات فرم‌ها در [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md) است.

## ۶. Overlong UTF-8 (پس‌زمینهٔ تاریخی)

UTF-8 معتبر هر Code Point را با کوتاه‌ترین دنبالهٔ ممکن Encode می‌کند. Overlong Encoding یعنی نمایش یک Code Point با بایت‌های بیشتر از حد لازم. مثال تاریخی آموزشی که در ادبیات آسیب‌پذیری آمده: نمایش `/` به‌شکل Overlong (از جمله الگوی شناخته‌شدهٔ بایت‌های `C0 AF` در Decoderهای قدیمی).

چرا خطرناک بود (سطح بالا): فیلترهایی که فقط بایت ASCII `0x2F` را برای Slash می‌دیدند، مسیر را «امن» می‌دانستند؛ Decoder بعدی Overlong را به `/` تبدیل می‌کرد و Path Traversal منطقی رخ می‌داد.

دفاع امروز:

- فقط Decoder UTF-8 مطابق استاندارد که Overlong را **Reject** می‌کند؛
- Validation بعد از Decode به Code Point/رشته، نه فقط روی بایت خام قبل از Decode ناقص؛
- به‌روزروردن Runtime و کتابخانه؛ Overlong یک درس تاریخی است نه ویژگی.

عمداً در این فصل دستور ساخت Payload برای دور زدن سیستم واقعی نمی‌آید. اگر Decoder می‌نویسید، به RFC و تست‌های Reject Overlong مراجعه کنید.

## ۷. Surrogate غیرمجاز و UTF-8 نامعتبر

Surrogate Code Pointها (`U+D800`–`U+DFFF`) برای UTF-16 Pair هستند و نباید به‌صورت منفرد در UTF-8 ظاهر شوند. دنباله‌های UTF-8 ناقص، ادامه‌بایت یتیم، یا مقدار خارج از `U+10FFFF` نیز نامعتبرند.

دفاع:

- APIهای Decode سخت‌گیر (`strict`) در زبان؛
- رد کردن ورودی با Surrogate unpaired قبل از ذخیره؛
- عدم «تعمیر خاموش» با Replacement بدون لاگ در مسیرهای امنیتی.

## ۸. RLO در نام فایل و فریب UI

`U+202E` (Right-to-Left Override) می‌تواند ترتیب Visual نام فایل را عوض کند تا پسوند واقعی با آنچه کاربر می‌بیند فرق کند. این با Homoglyph متفاوت است: اینجا جهت Override می‌شود نه فقط شباهت Glyph.

دفاع:

- حذف یا Escape کنترل‌های BiDi خطرناک از نام فایل آپلودی؛
- نمایش نام با Escape بصری کنترل‌ها در پنل مدیریت؛
- تکیه بر Content-Type و Magic Byte سمت سرور، نه پسوند دیده‌شده؛
- همپوشانی با آموزه‌های [فصل ۱۳](13-bidi-algorithm-and-control-characters.md): Strip کور همهٔ کنترل‌ها ممکن است متن معتبر را خراب کند؛ برای **نام فایل و Identifier** سیاست سخت‌گیرانه‌تر از متن مقالهٔ چندزبانه بگیرید.

## ۹. دفاع: Allowlist، NFC، کتابخانهٔ IDNA

| کنترل | کجا |
|-------|-----|
| Allowlist نویسه | Username، Slug، نام ستون منطقی |
| NFC قبل از Compare | Identifier، Cache Key، Dedup |
| IDNA Library | دامنه، ایمیل با دامنهٔ بین‌المللی |
| Reject Overlong / UTF-8 نامعتبر | هر مرز ورودی بایتی |
| حذف Override در نام فایل | Upload، Attachment |
| نمایش Punycode در هشدار | Anti-Phishing، Audit Log |
| یک مسیر Validation | همهٔ سرویس‌ها همان Pipeline |

ترتیب پیشنهادی Pipeline ورودی متنی حساس:

1. Decode سخت‌گیر UTF-8؛
2. رد کنترل‌های ممنوع بر اساس سیاست؛
3. NFC (برای Identifier)؛
4. Allowlist یا بررسی Confusable در صورت نیاز؛
5. ذخیرهٔ فرم Canonical.

## ۱۰. چک‌لیست Threat Model

برای هر سطح حمله، کنترل را تیک بزنید:

- [ ] آیا Identifier می‌تواند چند Script مخلوط داشته باشد؟ اگر بله، آیا آگاهانه است؟
- [ ] آیا همهٔ مسیرهای Compare همان Normalization را دارند؟
- [ ] آیا دامنه با IDNA رسمی پردازش می‌شود؟
- [ ] آیا Decoder UTF-8 Overlong را رد می‌کند؟
- [ ] آیا نام فایل آپلودی از RLO/LRO و کنترل‌های فریب پاک می‌شود؟
- [ ] آیا UI امنیتی فقط به Glyph اعتماد نمی‌کند؟
- [ ] آیا لاگ، شکل Canonical و در صورت نیاز `xn--` را نگه می‌دارد؟
- [ ] آیا تست رگرسیون برای «دو رشتهٔ شبیه / یک رشتهٔ Overlong» وجود دارد؟

## ۱۱. خطاهای رایج

- مقایسهٔ `==` روی Username بدون NFC.
- فیلتر Slash فقط روی بایت ASCII قبل از Decode.
- نوشتن Punycode دستی با Replaceهای خانگی.
- اعتماد به «کاراکتر قابل چاپ است» به‌عنوان Allowlist.
- حذف تمام کنترل‌های Unicode از متن مقاله و خراب کردن BiDi معتبر — بدون تفکیک زمینهٔ نام فایل.
- فرض اینکه Homoglyph فقط مشکل «روسی» است؛ Scriptهای زیادی Confusable دارند.

## ۱۲. تمرین

1. Threat Model سه‌خطی برای «ثبت نام کاربری» بنویسید: دارایی، مهاجم، کنترل.
2. توضیح دهید چرا NFC قبل از Compare برای ایمیل Local-Part یا Username مهم است (بدون نیاز به Payload).
3. در مستند داخلی تیم، تفاوت Homoglyph با RLO را در یک پاراگراف بنویسید.
4. برای Upload نام فایل، سیاست Allowlist/Denylist سه‌مورد پیشنهاد دهید.
5. بگویید چرا «آموزش کاربر که به دامنه نگاه کند» به‌تنهایی کنترل کافی برای IDN نیست.

## ۱۳. جمع‌بندی

امنیت Unicode عمدتاً دربارهٔ شکاف چشم/ماشین و شکاف لایه‌های Decode و Compare است. Homoglyph و IDN به شباهت بصری تکیه می‌کنند؛ Normalization ناسازگار منطق دسترسی را می‌شکند؛ Overlong درس تاریخی Decoderهای سهل‌گیر است؛ RLO UI را فریب می‌دهد. دفاع: Decode سخت‌گیر، NFC یکدست، Allowlist، IDNA استاندارد، و سیاست ویژه برای نام فایل. ادامهٔ عملیاتی در پروتکل‌ها و ذخیره‌سازی: [فصل ۱۵](15-unicode-in-protocols-http-json-db-filenames.md).
