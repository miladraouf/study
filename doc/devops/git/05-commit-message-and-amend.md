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

# ۵. `commit`، پیام Commit و Amend

`git commit` Snapshot فعلی Index را به‌عنوان یک Commit جدید در Repository ثبت می‌کند و Branch فعلی (و HEAD) را جلو می‌برد. کیفیت پیام و درک ایمنی `amend` تفاوت کارآموز و کسی است که تاریخچهٔ تیم را خراب نمی‌کند.

**پیش‌نیاز:** [فصل ۴ — status و staging](04-status-diff-and-staging.md)

**خروجی پایان فصل:** با Optionهای مهم `commit` کار می‌کنید؛ پیام Subject/Body استاندارد می‌نویسید؛ می‌دانید `amend` چه زمانی امن است و بعد از Push چه خطری دارد؛ و از Empty Commit آگاهانه (نه تصادفی) استفاده می‌کنید.

---

**قبلی:** [فصل ۴](04-status-diff-and-staging.md) | **بعدی:** [فصل ۶ — log و تاریخچه](06-log-show-blame-and-history.md)

## ۵.۱ `git commit` چه می‌کند؟

```bash
git commit -m "feat: add login validation"
```

مراحل ذهنی:

1. محتوای Index را می‌خواند؛
2. Tree و Commit Object می‌سازد؛
3. Refِ Branch فعلی را به Commit جدید اشاره می‌دهد؛
4. Working Tree را دست نمی‌زند (مگر Optionهایی مثل مرتبط با editor که فقط فایل موقت پیام را باز کنند).

| ناحیه | اثر Commit معمولی |
|-------|-------------------|
| Working Tree | بدون تغییر محتوا |
| Index | پایهٔ Snapshot؛ پس از Commit معمولاً با HEAD هم‌تراز می‌شود |
| Repository | Commit جدید + حرکت Branch/HEAD |

اگر Index خالی از تغییر نسبت به HEAD باشد، Commit رد می‌شود — مگر `--allow-empty`.

## ۵.۲ Optionهای پرکاربرد

| Option | معنی | هشدار |
|--------|------|-------|
| `-m <msg>` | پیام از خط فرمان | برای Subject کافی؛ Body چندخطی سخت‌تر است |
| `-a` / `--all` | Stage خودکار فایل‌های Trackedِ تغییرکرده/حذف‌شده سپس Commit | Untracked را اضافه نمی‌کند |
| `-v` / `--verbose` | نمایش Diff در ویرایشگر پیام | برای بازبینی قبل از ثبت مفید |
| `--allow-empty` | Commit بدون تغییر درختی | فقط با دلیل مشخص |
| `-S` / `--gpg-sign` | امضای Commit | نیاز به کلید و تنظیمات |
| `--no-verify` | رد شدن از Hookهای `pre-commit` / `commit-msg` | فقط وقتی Hook غلط است؛ عادت نکنید |
| `--amend` | جایگزینی آخرین Commit | بخش ۵.۴ |
| `-n` / `--no-verify` | معادل کوتاه‌تر رایج برای رد Hook | همان ریسک |
| `--author=` | تنظیم Author متفاوت | موارد خاص |

```bash
git commit -a -m "fix: handle null token"
git commit -v
git commit -S -m "feat: enable SSO"
git commit --allow-empty -m "ci: trigger pipeline"
```

> `-a` جایگزین `add` برای Untracked نیست. فایل جدید همچنان نیاز به `git add` دارد.

## ۵.۳ قرارداد پیام Commit (Subject / Body)

ساختار توصیه‌شده:

```text
subject کوتاه در یک خط (حدود ۵۰ کاراکتر ایده‌آل؛ تا ۷۲ رایج)

بدنهٔ اختیاری که چرا را توضیح می‌دهد، نه فقط چه را.
می‌تواند چند پاراگراف و بولت باشد.
```

راهنماهای عملی:

1. Subject را امری یا خلاصهٔ تغییر بنویسید: `fix: prevent crash on empty cart`.
2. با Conventional Commits در تیم‌ها رایج است: `feat`، `fix`، `docs`، `refactor`، `test`، `chore`.
3. «چرا» مهم‌تر از «چه فایلی» است؛ فایل را `diff` نشان می‌دهد.
4. از پیام‌های بی‌معنی مثل `update` یا `fix2` پرهیز کنید.
5. یک Commit = یک هدف منطقی؛ تغییرات نامرتبط را جدا Commit کنید.

مثال خوب:

```text
fix: reject expired JWT in auth middleware

Tokens past exp were accepted when clock skew logic
ran after the role check. Validate exp first.
```

مثال ضعیف:

```text
update
```

برای پیام چندخطی بدون فقط `-m`های تکراری:

```bash
git commit
# editor طبق core.editor باز می‌شود
```

یا:

```bash
git commit -m "feat: add export CSV" -m "Includes streaming for large reports."
```

## ۵.۴ `git commit --amend` — اصلاح آخرین Commit

```bash
git commit --amend
git commit --amend --no-edit
git commit --amend -m "feat: add export CSV"
```

| شکل | رفتار |
|-----|--------|
| `--amend` | آخرین Commit را با Index فعلی جایگزین می‌کند؛ editor برای پیام |
| `--amend --no-edit` | محتوا/Staging را عوض می‌کند؛ پیام قبلی می‌ماند |
| `--amend -m` | پیام را همزمان عوض می‌کند |

چه چیزی عوض می‌شود؟

- Hash Commit جدید می‌شود (Object جدید)؛
- Parent همان Parentِ Commit قبلی می‌ماند (معمولاً)؛
- اگر فایل Stage کرده باشید، Snapshot عوض می‌شود.

### چه زمانی امن است؟

| وضعیت | Amend؟ |
|-------|--------|
| Commit فقط روی ماشین شماست و Push نشده | معمولاً بله |
| آخرین Commit مال شماست و کسی بر اساس آن کار نکشیده | معمولاً بله |
| قبلاً به Remote مشترک Push شده | خطرناک — تاریخچهٔ بازنویسی‌شده |
| Commitهای دیگران روی همین Tip | خیر |

بعد از Push، amend باعث می‌شود تاریخچهٔ محلی از Remote منحرف شود و برای هم‌تراز کردن اغلب به `push --force-with-lease` نیاز باشد — روی Branch مشترک ممنوع یا بسیار محدود.

قانون سادهٔ آموزشی: **Amend فقط برای Commit منتشرنشده (یا Branch شخصی با توافق تیم).**

## ۵.۵ Empty Commit — احتیاط

```bash
git commit --allow-empty -m "ci: retrigger"
```

موارد موجه:

- تریگر کردن Pipeline بدون تغییر کد؛
- علامت‌گذاری در تاریخچه برای مهاجرت/چک‌پوینت نادر.

موارد ناموجه:

- مخفی کردن اشتباه Staging؛
- پر کردن تاریخچه با نویز؛
- دور زدن «چیزی برای Commit نیست» به‌جای فهمیدن Index خالی.

## ۵.۶ جریان توصیه‌شده قبل از Commit

```bash
git status -sb
git diff
git diff --staged
git commit -v
# یا
git commit -m "type: concise subject"
git log -1 --stat
```

لمس نواحی در یک نگاه:

| فرمان | WT | Index | Repo |
|-------|:--:|:-----:|:----:|
| `git commit` | | خواندن | ✓ |
| `git commit -a` | خواندن تغییرات tracked | ✓ سپس Commit | ✓ |
| `git commit --amend` | | خواندن | بازنویسی Tip |

## ۵.۷ اشتباهات رایج

1. Commit کردن فایل‌های Secret یا `node_modules` به‌خاطر `add .` عجولانه.
2. پیام مبهم؛ بعداً در `log`/`blame` غیرقابل‌استفاده.
3. `amend` بعد از Push روی `main` مشترک.
4. `--no-verify` دائمی برای رد کردن Linter/Hook.
5. یکی دانستن `-a` با Stage کردن فایل‌های جدید Untracked.
6. Empty Commit تصادفی در اسکریپت‌های CI بدون سیاست تیمی.

## ۵.۸ تمرین کوتاه

```bash
echo "v1" > file.txt
git add file.txt
git commit -m "chore: add file.txt"

echo "v2" >> file.txt
git add file.txt
git commit --amend --no-edit

git log -1 --oneline
# Hash عوض شده؛ پیام همان است (اگر Push نکرده باشید امن است)
```

## ۵.۹ چک‌لیست پایان فصل

- [ ] می‌دانم Commit از Index می‌آید نه لزوماً از کل Working Tree.
- [ ] Optionهای `-m`، `-a`، `-v`، `-S`، `--allow-empty`، `--no-verify` را می‌شناسم.
- [ ] Subject/Body معنادار می‌نویسم.
- [ ] قاعدهٔ ایمنی Amend قبل/بعد از Push را بلدم.
- [ ] Empty Commit را فقط آگاهانه می‌سازم.

---

**قبلی:** [فصل ۴](04-status-diff-and-staging.md) | **بعدی:** [فصل ۶ — log و تاریخچه](06-log-show-blame-and-history.md)
