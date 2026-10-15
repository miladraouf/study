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

# ۱. Git چیست و مدل ذهنی سه ناحیه

Git فقط یک ابزار «ذخیرهٔ نسخه» نیست؛ یک **Distributed Version Control System** (سیستم کنترل نسخهٔ توزیع‌شده) است که تاریخچه را به‌صورت Snapshot (تصویر لحظه‌ای) نگه می‌دارد. بدون مدل ذهنی درست، هر فرمان مثل `add`، `commit` یا `reset` گیج‌کننده به‌نظر می‌رسد.

**پیش‌نیاز:** [فهرست مجموعه](00-README.md)

**خروجی پایان فصل:** می‌توانید سه ناحیهٔ Working Tree / Index / Repository را توضیح دهید؛ Commit، Branch و HEAD را به‌عنوان Pointer (اشاره‌گر) بفهمید؛ و تفاوت Local با Remote را بگویید.

---

**قبلی:** [فهرست مجموعه](00-README.md) | **بعدی:** [فصل ۲ — نصب و config](02-install-config-and-aliases.md)

## ۱.۱ Version Control System در برابر کپی پوشه

Version Control System یا VCS (سیستم کنترل نسخه) تاریخچهٔ تغییرات را با هویت، زمان و پیام ثبت می‌کند تا بتوانید:

- به نسخهٔ قبلی برگردید؛
- ببینید چه کسی چه چیزی را عوض کرده؛
- کار موازی چند نفر را ترکیب کنید.

کپی‌کردن پوشه با نام‌هایی مثل `project-final-v2` جایگزین VCS نیست؛ چون Conflict (تعارض)، Diff دقیق، و تاریخچهٔ قابل‌جستجو ندارد.

| روش | نقطهٔ قوت | ضعف اصلی |
|-----|-----------|----------|
| کپی پوشه | ساده | بدون Diff، بدون هویت نویسنده، شکننده |
| Centralized VCS (مثل SVN کلاسیک) | یک سرور مرجع | بدون سرور سخت کار می‌کنید |
| Distributed VCS (مثل Git) | هر Clone کامل است | باید مدل سه ناحیه و Branch را یاد بگیرید |

## ۱.۲ Git به‌عنوان سیستم توزیع‌شده

در Git هر `git clone` معمولاً یک کپی کامل از Objectها و Refهای تاریخچه را می‌گیرد (مگر Clone کم‌عمق با `--depth`). بنابراین:

- Commit محلی بدون اینترنت ممکن است؛
- Remote (مثل GitHub) فقط یک Peer (همتا) است، نه «تنها حقیقت»؛
- چند Remote می‌توانید داشته باشید.

جریان ذهنی درست:

```text
ویرایش فایل‌ها  →  Stage  →  Commit محلی  →  Push به Remote (اختیاری)
```

## ۱.۳ سه ناحیه: Working Tree، Index، Repository

همیشه بپرسید: **این فرمان کدام ناحیه را لمس می‌کند؟**

| ناحیه | نام‌های رایج | محتوا | فرمان‌های نمونه |
|-------|--------------|-------|-----------------|
| Working Tree | Working Directory (پوشهٔ کاری) | فایل‌های واقعی روی دیسک که ویرایش می‌کنید | ویرایشگر، `git restore`، `git clean` |
| Index | Staging Area (ناحیهٔ آماده‌سازی) | نسخهٔ «آمادهٔ Commit» | `git add`، `git rm --cached`، `git reset` (روی Index) |
| Repository | Local Repo / `.git` | تاریخچهٔ Commitها و Refها | `git commit`، `git log`، `git branch` |

مدل ساده‌شده:

```text
Working Tree  --git add-->  Index  --git commit-->  Repository (Commit)
     ↑                                                    |
     +------------- git checkout / restore / reset -------+
```

نکته‌های عملی:

1. فایل می‌تواند در Working Tree تغییر کرده باشد ولی هنوز در Index نباشد → در `git status` به‌صورت modified و unstaged دیده می‌شود.
2. بعد از `git add`، تغییر در Index است؛ Commit بعدی همان Snapshot را ثبت می‌کند.
3. `git commit` معمولاً فقط Index را به یک Commit جدید تبدیل می‌کند؛ محتوای unstaged را وارد تاریخچه نمی‌کند (مگر `-a` برای فایل‌های tracked).

## ۱.۴ Snapshot در برابر افسانهٔ Delta

افسانهٔ رایج: «Git فقط Diff بین نسخه‌ها را ذخیره می‌کند.»  
واقعیت مدل ذهنی مفید: هر Commit یک **Snapshot از درخت فایل‌ها** است (با اشاره به Tree و Blob). برای بهینه‌سازی، محتواهای تکراری به‌صورت Object مشترک و فشرده ذخیره می‌شوند؛ اما از دید کاربر، Commit یعنی «وضعیت کل پروژه در آن لحظه»، نه فقط «خط‌های عوض‌شده».

نتیجهٔ آموزشی:

- `git checkout` / `git switch` به یک Commit یعنی بازگرداندن آن Snapshot به Working Tree (با قواعد ایمنی)؛
- `git diff` بین دو Commit دو Snapshot را مقایسه می‌کند؛
- Branch فقط یک نام روی یک Snapshot است، نه یک کپی کامل جدا از دیسک.

## ۱.۵ Commit، Branch و HEAD به‌عنوان Pointer

### Commit (تعهد/ثبت)

هر Commit یک Object با شناسهٔ SHA-1/SHA-256 (بسته به نسخه/پیکربندی) است و معمولاً شامل موارد زیر است:

- اشاره به Tree ریشه (وضعیت فایل‌ها)؛
- Parent (والد) یا چند Parent در Merge؛
- Author / Committer؛
- پیام Commit.

### Branch (شاخه)

Branch یک Ref متحرک است که به یک Commit اشاره می‌کند. وقتی Commit جدید می‌سازید، Branch فعلی جلو می‌رود.

```text
main ──●──●──● ← HEAD (روی main)
              \
feature        ●──●
```

### HEAD

HEAD معمولاً به Branch فعلی اشاره می‌کند («من روی `main` هستم»). اگر HEAD مستقیماً به یک Commit بچسبد (نه به نام Branch)، حالت Detached HEAD پیش می‌آید — برای آزمایش مفید است؛ برای کار روزمره معمولاً نامطلوب.

| مفهوم | چیست؟ | حرکت می‌کند؟ |
|-------|--------|---------------|
| Commit | Snapshot ثابت تاریخچه | خیر (محتوایش ثابت است) |
| Branch | نام روی یک Commit | بله، با Commit جدید |
| HEAD | «الان کجا ایستاده‌ام» | بله، با switch/checkout/commit |

## ۱.۶ Local در برابر Remote

| لایه | محل | فرمان‌های مرتبط |
|------|-----|------------------|
| Local Working Tree / Index / Repo | ماشین شما | `add`، `commit`، `log`، `branch` |
| Remote | سرور یا Peer دیگر | `remote`، `fetch`، `pull`، `push` |
| Remote-tracking Branch | کپی محلی از وضعیت Remote (مثل `origin/main`) | با `fetch` به‌روز می‌شود |

اشتباه رایج: فکر کردن که `commit` همان `push` است. Commit فقط Local را جلو می‌برد؛ تا وقتی `push` نکنید، Remote چیزی از Commit شما نمی‌بیند.

## ۱.۷ مقایسهٔ کوتاه با SVN و کپی پوشه

| موضوع | کپی پوشه | SVN (تمرکز کلاسیک) | Git |
|-------|----------|---------------------|-----|
| واحد اصلی | پوشه | Revision مرکزی | Commit محلی + توزیع |
| کار آفلاین | بله، ولی بدون تاریخچهٔ مشترک | محدود | کامل برای Commit محلی |
| Branch | کپی پوشه | کپی مسیر روی سرور | Pointer ارزان |
| Staging | ندارد | معمولاً ندارد | Index صریح |
| شناسه | نام پوشه | عدد Revision | Hash محتوایی |

برای مهاجرت ذهنی از SVN: در Git «Commit محلی» قبل از «ارسال به سرور» وجود دارد؛ Staging Area هم لایهٔ اضافه‌ای است که SVN کلاسیک ندارد.

## ۱.۸ نقشهٔ فرمان‌ها روی سه ناحیه (چشم‌انداز)

| فرمان | Working Tree | Index | Repository |
|-------|:------------:|:-----:|:----------:|
| ویرایش فایل | ✓ | | |
| `git add` | خواندن | ✓ | |
| `git commit` | | خواندن | ✓ |
| `git status` | خواندن | خواندن | خواندن Ref |
| `git diff` | خواندن | خواندن | اختیاری |
| `git log` | | | ✓ |
| `git push` | | | Local → Remote |

جزئیات هر فرمان در فصل‌های بعدی می‌آید؛ اینجا فقط لنز مدل ذهنی را ثابت کنید.

## ۱.۹ اشتباهات رایج این فصل

1. فکر کردن که Branch یعنی کپی کامل پروژه روی دیسک.
2. یکی دانستن Index با Working Tree («من Save کردم پس Stage شده»).
3. یکی دانستن Commit با Push.
4. باور به اینکه Git فقط Diff خطی ذخیره می‌کند و Snapshot بی‌معنی است.
5. نادیده گرفتن Remote-tracking Branch و گیج شدن از تفاوت `main` و `origin/main`.

## ۱.۱۰ چک‌لیست پایان فصل

- [ ] VCS را از کپی پوشه تفکیک می‌کنم.
- [ ] سه ناحیه را نام می‌برم و برای هر کدام یک فرمان مثال می‌زنم.
- [ ] Commit را Snapshot و Branch/HEAD را Pointer توضیح می‌دهم.
- [ ] می‌دانم Commit محلی است و Push جداست.
- [ ] تفاوت ذهنی Git با SVN/کپی پوشه را در یک جمله می‌گویم.

---

**قبلی:** [فهرست مجموعه](00-README.md) | **بعدی:** [فصل ۲ — نصب و config](02-install-config-and-aliases.md)
