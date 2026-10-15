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

# ۱۰. Rebase، Interactive Rebase و مقایسه با Merge

Rebase (بازچینی) Commitهای شما را **از نو روی پایهٔ دیگر Replay (بازپخش)** می‌کند. نتیجه معمولاً تاریخچهٔ خطی‌تر است، اما Hash Commitها عوض می‌شود — یعنی تاریخچهٔ بازنویسی‌شده. این فصل ایمن‌ترین کاربردها، Interactive Rebase و تفاوت با Merge را پوشش می‌دهد.

**پیش‌نیاز:** [فصل ۹ — Remote، Fetch، Pull، Push](09-remote-fetch-pull-push.md)

**خروجی پایان فصل:** Rebase معمولی و `-i` را اجرا کنید، در Conflict از `--continue`/`--abort` استفاده کنید، و بدانید روی تاریخچهٔ مشترک منتشرشده بدون توافق تیم Rebase نکنید.

---

**قبلی:** [۰۹ — Remote](09-remote-fetch-pull-push.md) | **بعدی:** [۱۱ — Undo](11-undo-reset-restore-revert-clean.md)

## ۱. Rebase چه می‌کند؟

فرض: `feature` از `main` قدیمی جدا شده و `main` جلو رفته است.

```text
قبل:
main    A──B──C
         \
feature   D──E

بعد از: git switch feature && git rebase main
main    A──B──C
               \
feature         D'──E'
```

`D'` و `E'` محتوای مشابه دارند ولی **Hash جدید**؛ Commitهای قدیمی `D` و `E` در Branch فعلی دیگر دیده نمی‌شوند (تا مدتی در `reflog` هستند).

```bash
git switch feature
git rebase main
git rebase origin/main
```

| اصطلاح | معنی |
|--------|------|
| Upstream / onto پایه | جایی که Commitها روی آن Replay می‌شوند (مثلاً `main`) |
| Commits being rebased | Commitهایی که فقط در Branch فعلی نسبت به پایه هستند |

## ۲. `git rebase` — شکل‌های رایج

```bash
git rebase main
git rebase --onto main feature-base feature
git rebase -i HEAD~5
```

| Option | معنی | بازنویسی؟ |
|--------|------|-----------|
| `<upstream>` | Replay روی نوک `<upstream>` | بله — Hashهای Branch فعلی |
| `--onto <newbase>` | پایهٔ Replay را جدا از محدودهٔ Commitها مشخص کن | بله |
| `-i` / `--interactive` | ویرایش لیست todo قبل از Replay | بله + امکان squash/drop |
| `--autosquash` | جابه‌جایی خودکار Commitهای `fixup!` / `squash!` | بله |
| `--abort` | لغو و بازگشت به قبل از Rebase | خیر (برگشت) |
| `--continue` | ادامه بعد از Resolve Conflict | ادامهٔ بازنویسی |
| `--skip` | رد کردن Commit فعلیِ مشکل‌دار | آن Patch اعمال نمی‌شود |

### `--onto` در یک جمله

وقتی می‌خواهید فقط بخشی از زنجیره را به پایهٔ جدید منتقل کنید (مثلاً یک Commit وسط را جدا کنید)، `--onto` محدوده را دقیق می‌کند. بدون نیاز روزمره؛ وقتی گراف پیچیده شد به `git help rebase` رجوع کنید.

## ۳. Interactive Rebase — `git rebase -i`

```bash
git rebase -i HEAD~4
git rebase -i main
```

ویرایشگر فهرستی شبیه این باز می‌کند (از قدیم به جدید در ترتیب پیش‌فرض Git):

```text
pick a111 aaa First
pick b222 bbb Second
pick c333 ccc Typo fix
pick d444 ddd Feature done
```

| فرمان todo | معنی |
|------------|------|
| `pick` / `p` | نگه دار |
| `reword` / `r` | نگه دار ولی پیام را عوض کن |
| `edit` / `e` | در این Commit بایست برای Amend یا Split |
| `squash` / `s` | با قبلی یکی کن؛ پیام‌ها ادغام/ویرایش می‌شوند |
| `fixup` / `f` | با قبلی یکی کن؛ پیام این Commit دور ریخته می‌شود |
| `drop` / `d` | حذف از تاریخچهٔ جدید |
| `break` / `b` | توقف برای بررسی دستی (نسخه‌های جدیدتر) |

ترتیب خطوط را عوض کنید تا ترتیب Commitها عوض شود. خالی کردن همه یا بستن با خطا معمولاً Rebase را Abort می‌کند — مراقب ذخیرهٔ اشتباه باشید.

### `--autosquash`

```bash
git commit --fixup=a111
git rebase -i --autosquash main
```

Git خطوط `fixup!` را کنار Commit هدف می‌چیند تا تمیزکاری کمتر دستی شود.

## ۴. Conflict هنگام Rebase

```bash
git rebase main
# CONFLICT ...
git status
# ویرایش فایل‌ها، حذف Markerها
git add .
git rebase --continue
```

انصراف کامل:

```bash
git rebase --abort
```

رد کردن فقط همین Commit (اگر Patch دیگر لازم نیست):

```bash
git rebase --skip
```

> در Rebase، معنی `ours`/`theirs` نسبت به Merge گیج‌کننده است: اغلب «ours» پایهٔ در حال Replay است. به‌جای حفظ اصطلاح، Diff را بخوانید.

## ۵. قانون طلایی: تاریخچهٔ مشترک منتشرشده

اگر Commitها را `push` کرده‌اید و دیگران ممکن است روی همان Hashها کار کرده باشند:

- **بدون توافق تیم Rebase نکنید.**
- اگر مجبور شدید، بعداً `--force-with-lease` لازم است و همه باید Branch را از نو هم‌تراز کنند.
- برای اصلاح Commit منتشرشدهٔ عمومی، معمولاً `git revert` امن‌تر است (فصل ۱۱).

Rebase روی Branch شخصی قبل از Merge/PR کاملاً رایج و مفید است.

## ۶. Merge در برابر Rebase — کی کدام؟

| معیار | Merge | Rebase |
|-------|-------|--------|
| تاریخچه | گراف با Merge Commit | خطی‌تر |
| Hashهای قبلی Branch | حفظ می‌شوند | عوض می‌شوند |
| Conflict | یک‌بار در ادغام نهایی (تقریباً) | ممکن است در هر Commit Replay |
| Branch مشترک منتشرشده | امن‌تر به‌عنوان پیش‌فرض | خطرناک بدون هماهنگی |
| ثبت واقعی «کی ادغام شد» | واضح با `--no-ff` | کمتر دیده می‌شود |

پیشنهاد عملی رایج:

- به‌روز کردن Feature محلی روی `main`: `rebase` روی `origin/main` قبل از PR؛
- ادغام نهایی به `main` در تیم: Merge (گاهی `--no-ff`) طبق سیاست؛
- پاک‌سازی Commitهای WIP محلی قبل از Push اول: `rebase -i`.

## ۷. اشتباهات رایج

1. **`rebase` روی `main` مشترک بعد از Push دیگران** — نیاز به Force و سردرگمی تیم.
2. **`drop` تصادفی در `-i`** — کار از تاریخچهٔ جدید حذف می‌شود (نجات با `reflog`).
3. **`--skip` برای فرار از Conflict** — ممکن است تغییر مهم را دور بیندازید.
4. **مقایسه نکردن با `log --oneline --graph` قبل/بعد** — نمی‌فهمید چه Replay شده.
5. **ترکیب `pull --rebase` کور روی Branch شلوغ** — بدون `fetch` و بررسی قبلی.

## ۸. چک‌لیست پایان فصل

- [ ] مدل Replay و عوض‌شدن Hash را توضیح می‌دهم.
- [ ] `pick` / `reword` / `squash` / `fixup` / `drop` را بلدم.
- [ ] در Conflict از `--continue` یا `--abort` درست استفاده می‌کنم.
- [ ] روی تاریخچهٔ منتشرشدهٔ مشترک بدون توافق Rebase نمی‌کنم.
- [ ] برای سناریوی خودم Merge یا Rebase را آگاهانه انتخاب می‌کنم.

---

**قبلی:** [۰۹ — Remote](09-remote-fetch-pull-push.md) | **بعدی:** [۱۱ — Undo](11-undo-reset-restore-revert-clean.md)
