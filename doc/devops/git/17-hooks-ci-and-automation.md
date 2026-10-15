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

# ۱۷. Hook، CI و اتوماسیون

**هدف یادگیری:** بتوانید Hookهای Client-side (سمت کلاینت) را بشناسید و یک نمونهٔ عملی بسازید، رابطهٔ Hook با CI را درک کنید، خطر `--no-verify` را بدانید، و بدانید Hook سرور چه نقشی دارد.

**پیش‌نیاز:** [فصل ۱۶ — Worktree، Submodule و Subtree](16-worktree-submodule-and-subtree.md)؛ آشنایی با Commit، Push و مفاهیم CI در سطح کلی.

**خروجی پایان فصل:** یک `pre-commit` ساده می‌نویسید؛ تفاوت `.git/hooks` و ابزارهایی مثل Husky/pre-commit را توضیح می‌دهید؛ می‌دانید چرا CI جایگزین Hook محلی نیست و برعکس.

**قبلی:** [۱۶ — Worktree، Submodule و Subtree](16-worktree-submodule-and-subtree.md) · **بعدی:** [۱۸ — داخلی‌ها: Object، Ref و Plumbing](18-internals-objects-refs-and-plumbing.md)

---

## ۱۷.۱ Hook چیست؟

Hook (قلاب) یک Script است که Git در نقاط مشخصی از چرخهٔ عمر Repository اجرا می‌کند — قبل/بعد از Commit، قبل از Push، هنگام دریافت از Remote و غیره. Exit Code غیرصفر معمولاً عملیات را **متوقف** می‌کند.

دو دستهٔ اصلی:

| دسته | محل اجرا | چه کسی کنترل می‌کند |
|------|----------|---------------------|
| Client-side | ماشین Developer | خود Developer (قابل دور زدن) |
| Server-side | سرور Git (مثل bare repo، GitHub Enterprise) | مدیر Repo / سازمان |

> Hook محلی برای کیفیت و سرعت بازخورد است؛ **امنیت و سیاست تیم** باید روی Server و CI enforce شود — چون `--no-verify` و Clone بدون Hook همیشه ممکن است.

---

## ۱۷.۲ محل Hookها — `.git/hooks`

Hookهای پیش‌فرض در:

```text
.git/hooks/
  pre-commit.sample
  commit-msg.sample
  pre-push.sample
  ...
```

برای فعال‌سازی، فایل `.sample` را کپی کنید و پسوند `.sample` را بردارید، یا Script جدید با نام دقیق Hook بسازید. فایل باید **قابل اجرا** باشد (`chmod +x` روی Unix؛ روی Windows با Git Bash معمولاً shebang کافی است).

Hookهای Client-side پرکاربرد:

| Hook | زمان اجرا | کاربرد نمونه |
|------|-----------|--------------|
| `pre-commit` | قبل از ثبت Commit | Lint، Format، جلوگیری از Commit فایل بزرگ |
| `prepare-commit-msg` | قبل از باز شدن Editor پیام | پیش‌وند Issue ID |
| `commit-msg` | بعد از نوشتن پیام | بررسی قالب Conventional Commits |
| `post-commit` | بعد از Commit | اعلان محلی (معمولاً بدون Block) |
| `pre-push` | قبل از Push | تست سریع، جلوگیری از Push به Branch محافظت‌شده |
| `post-checkout` / `post-merge` | بعد از Checkout/Merge | نصب وابستگی، هشدار |
| `pre-rebase` | قبل از Rebase | جلوگیری از Rebase روی Branch عمومی |

Hookهای دریافت/ارسال (کمتر روزمره): `pre-receive`، `update`، `post-receive` روی **سرور**.

---

## ۱۷.۳ نمونهٔ Shell — `pre-commit`

```bash
#!/bin/sh
# .git/hooks/pre-commit

# جلوگیری از Commit فایل‌های بزرگ‌تر از 5MB
max_size=$((5 * 1024 * 1024))

for file in $(git diff --cached --name-only --diff-filter=ACM); do
  if [ -f "$file" ]; then
    size=$(wc -c < "$file" | tr -d ' ')
    if [ "$size" -gt "$max_size" ]; then
      echo "Error: $file is larger than 5MB ($size bytes)."
      echo "Use Git LFS or remove from commit."
      exit 1
    fi
  fi
done

# بررسی trailing whitespace روی خطوط اضافه‌شده
if git diff --cached --check; then
  :
else
  echo "Error: trailing whitespace detected in staged changes."
  exit 1
fi

exit 0
```

نصب:

```bash
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Hook باید سریع باشد؛ تست‌های سنگین را به `pre-push` یا CI بسپارید.

---

## ۱۷.۴ نمونهٔ `commit-msg` — قالب پیام

```bash
#!/bin/sh
# .git/hooks/commit-msg

commit_msg_file=$1
first_line=$(head -n1 "$commit_msg_file")

# Conventional Commits ساده: type(scope): subject
pattern='^(feat|fix|docs|chore|refactor|test)(\([a-z0-9_-]+\))?: .{5,}'

if ! echo "$first_line" | grep -Eq "$pattern"; then
  echo "Invalid commit message format."
  echo "Expected: type(scope): subject (min 5 chars in subject)"
  echo "Example: feat(auth): add refresh token rotation"
  exit 1
fi

exit 0
```

---

## ۱۷.۵ `.git/hooks` در برابر Husky و pre-commit framework

مشکل Hook خام در `.git/hooks`:

- پوشهٔ `.git` **Version Control نمی‌شود** — هر Clone دوباره Hook ندارد؛
- هماهنگی تیم سخت است؛
- روی Windows/Unix تفاوت Path و Shell.

### Husky (Node.js ecosystem)

Hookها را در Repo (مثلاً `.husky/pre-commit`) نگه می‌دارد و هنگام `npm install` به `.git/hooks` وصل می‌کند. قابل Commit و یکسان برای تیم.

```bash
npx husky init
echo "npm test" > .husky/pre-commit
```

### pre-commit framework (Python)

فایل `.pre-commit-config.yaml` با Repoهای Hook آماده (black، eslint، secrets و …):

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
```

```bash
pip install pre-commit
pre-commit install
pre-commit run --all-files
```

| رویکرد | مزیت | معایب |
|--------|------|-------|
| `.git/hooks` مستقیم | ساده، بدون وابستگی | غیرقابل اشتراک در Git |
| Husky | یکپارچه با npm/JS | نیاز به Node |
| pre-commit | اکوسیستم Hook غنی | نیاز به Python |
| CI فقط | اجبار واقعی | بازخورد دیرتر |

---

## ۱۷.۶ `git hook` (Git 2.9+)

در نسخه‌های جدید Git، زیرفرمان `git hook` برای مدیریت Hook وجود دارد (جزئیات با `git hook --help` در نسخهٔ خودتان):

```bash
git hook list
git hook run pre-commit --verbose
```

این برای **تست محلی** Hook بدون انجام Commit واقعی مفید است. پیکربندی دقیق بسته به نسخهٔ Git متفاوت است؛ همیشه `git help hook` را ببینید.

---

## ۱۷.۷ Hook سمت سرور (Server-side)

روی **bare repository** یا سرویس self-hosted:

| Hook | نقش |
|------|-----|
| `pre-receive` | قبل از پذیرش Push؛ می‌تواند کل Push را رد کند |
| `update` | برای هر Ref جدا |
| `post-receive` | بعد از پذیرش؛ Deploy، اعلان |

GitHub/GitLab/Bitbucket Hook داخلی `.git/hooks` را به Developer نمی‌دهند؛ به‌جای آن **Protected Branch**، **Required Status Check** و Webhook/CI دارند — مفهوماً همان enforce سمت سرور.

مثال سادهٔ `pre-receive` روی سرور (رد Push مستقیم به `main`):

```bash
#!/bin/sh
while read oldrev newrev refname; do
  if [ "$refname" = "refs/heads/main" ]; then
    echo "Direct push to main is forbidden. Use a pull request."
    exit 1
  fi
done
exit 0
```

---

## ۱۷.۸ رابطه با CI — چرا هر دو لازم‌اند؟

| لایه | نقش | قابل دور زدن؟ |
|------|-----|----------------|
| Hook محلی | بازخورد فوری؛ جلوگیری از Commit/Push کثیف | بله (`--no-verify`) |
| CI (GitHub Actions، GitLab CI، Jenkins) | تست کامل، Build، Scan امنیتی روی Remote | خیر برای Merge اگر Required باشد |
| Branch Protection | سیاست Merge، Review، Status Check | خیر برای کاربر عادی |

جریان سالم:

1. Developer: `pre-commit` → Lint سریع.
2. Developer: `pre-push` → تست واحد کوتاه (اختیاری).
3. Push → CI: Build کامل، Integration Test، Security Scan.
4. Merge فقط اگر Status Check سبز و Review تأیید شده.

Hook محلی **جایگزین CI نیست** (محیط متفاوت، قابل Skip). CI **جایگزین Hook نیست** (بازخورد دیر و هزینهٔ Runner).

---

## ۱۷.۹ خطر `--no-verify`

```bash
git commit --no-verify -m "quick fix"
git push --no-verify
```

| فرمان | اثر |
|-------|-----|
| `git commit --no-verify` / `-n` | `pre-commit` و `commit-msg` اجرا نمی‌شوند |
| `git push --no-verify` | `pre-push` اجرا نمی‌شود |

موارد مشروع: Debug موقت Hook، Commit نجات در حادثه. در تیم: سیاست «ممنوع مگر اضطرار + توضیح در PR» و تکیه به CI Required.

Config مرتبط (معمولاً توصیه نمی‌شود):

```bash
git config --global commit.gpgsign true   # امضا جدا از verify
# هیچ config رسمی برای غیرفعال دائمی verify همه نیست — عمداً سخت است
```

---

## ۱۷.۱۰ `pre-push` نمونه — جلوگیری از Push WIP

```bash
#!/bin/sh
# .git/hooks/pre-push

protected_branch='main'
current_branch=$(git symbolic-ref HEAD 2>/dev/null | sed 's|refs/heads/||')

while read local_ref local_sha remote_ref remote_sha; do
  if [ "$remote_ref" = "refs/heads/$protected_branch" ]; then
    if git log -1 --pretty=%B "$local_sha" | grep -qi '\bWIP\b'; then
      echo "Error: WIP commits cannot be pushed to $protected_branch."
      exit 1
    fi
  fi
done

exit 0
```

---

## ۱۷.۱۱ اشتباهات رایج

1. **تکیهٔ تنها به Hook محلی برای امنیت** — هرکس `--no-verify` می‌زند.
2. **Hook سنگین در `pre-commit`** — Developerها Hook را غیرفعال می‌کنند.
3. **فراموش کردن `chmod +x`** — Hook اجرا نمی‌شود و کسی متوجه نمی‌شود.
4. **Commit نکردن Husky/pre-commit config** — فقط یک نفر Hook دارد.
5. **عدم هماهنگی Shell** — Script bash-only روی Windows بدون Git Bash می‌شکند.
6. **فرض اینکه CI و Hook تکراری بی‌فایده‌اند** — Hook برای سرعت، CI برای اطمینان.
7. **Hook در Submodule بدون مستندسازی** — Parent Clone می‌کند ولی رفتار Submodule غافلگیر می‌کند.

---

## ۱۷.۱۲ چک‌لیست پایان فصل

- [ ] حداقل سه Hook Client-side (`pre-commit`، `commit-msg`، `pre-push`) و زمان اجرایشان را نام می‌برم.
- [ ] یک Hook Shell ساده می‌نویسم و Exit Code 1 را برای Block تست می‌کنم.
- [ ] تفاوت `.git/hooks` و Husky/pre-commit را برای تیم توضیح می‌دهم.
- [ ] می‌دانم Server-side Hook یا Branch Protection چه نقشی دارد.
- [ ] خطر `git commit --no-verify` را بیان می‌کنم و نقش CI Required را می‌شناسم.
- [ ] یک Pipeline ذهنی «Hook سریع + CI کامل» برای پروژهٔ خودم طراحی می‌کنم.

---

**قبلی:** [۱۶ — Worktree، Submodule و Subtree](16-worktree-submodule-and-subtree.md) · **بعدی:** [۱۸ — داخلی‌ها: Object، Ref و Plumbing](18-internals-objects-refs-and-plumbing.md)
