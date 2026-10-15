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

# ۲۱. آزمایشگاه‌های عملی و پروژه‌های Expert

خواندن فرمان بدون کیبورد، مهارت پایدار نمی‌سازد. این فصل پنج Lab با معیار Verification و یک پروژهٔ Expert برای طراحی سیاست تیمی دارد. همه را در پوشهٔ جدا از پروژه‌های واقعی اجرا کنید.

**هدف یادگیری:** چرخهٔ کامل محلی، همکاری Remote شبیه‌سازی‌شده، Rebase تعاملی ایمن، بازیابی با `reflog` و `bisect` را دست‌به‌کیبورد تمام کنید؛ سپس سیاست Branch + Hook + Runbook بنویسید.

**پیش‌نیاز:** [فصل ۲۰](20-troubleshooting-performance-and-pitfalls.md) و مسیر عملی فصل‌های ۱ تا ۱۵؛ مخصوصاً Merge، Rebase، Undo و Reflog.

**خروجی پایان فصل:** پنج Lab با معیار پذیرش پاس‌شده؛ یک سند سیاست تیمی (Branching + Hook checklist + Incident runbook).

**قبلی:** [عیب‌یابی](20-troubleshooting-performance-and-pitfalls.md) | **بعدی:** [مرجع و Cheat Sheet](22-reference-glossary-and-command-cheatsheet.md)

---

## نکات ایمنی قبل از شروع

- مسیر پیشنهادی: `~/git-labs/` یا `C:\Users\...\Desktop\git-labs\`
- هرگز روی Repo تولید یا با Remote واقعی تیم تمرین `reset --hard` نکنید مگر Branch پرت‌شدنی بسازید
- اگر از GitHub استفاده می‌کنید، Repo را Private و موقت بسازید و در پایان حذف کنید
- پیام‌های Commit را فارسی یا انگلیسی — یکدست — بنویسید؛ در Labها انگلیسی کوتاه برای تطبیق با Conventional Commits کافی است

---

## Lab 1 — init تا حل Merge Conflict

**هدف:** Repository بسازید، روی دو Branch واگرا شوید، Conflict را حل و Merge کنید.

### گام‌ها

```bash
mkdir lab1-merge && cd lab1-merge
git init
git config user.name "Lab User"
git config user.email "lab@example.com"

echo "# Lab1" > README.md
git add README.md
git commit -m "chore: initial commit"

echo "base line" > app.txt
git add app.txt
git commit -m "feat: add app.txt"

git switch -c feature/a
echo "change from A" > app.txt
git add app.txt
git commit -m "feat(a): edit app.txt"

git switch main
git switch -c feature/b
echo "change from B" > app.txt
git add app.txt
git commit -m "feat(b): edit app.txt"

git switch main
git merge feature/a
# Fast-forward یا merge معمولی — باید تمیز باشد

git merge feature/b
# انتظار: CONFLICT روی app.txt
```

حل Conflict:

1. فایل `app.txt` را باز کنید؛ نشانگرهای `<<<<<<<` `=======` `>>>>>>>` را ببینید.
2. نسخهٔ نهایی را دستی بنویسید (مثلاً هر دو ایده را ادغام کنید).
3. ادامه دهید:

```bash
git add app.txt
git commit -m "merge: resolve app.txt from feature/b"
git log --oneline --graph --all -10
```

### Verification

- [ ] `git status` پاک است (clean working tree)
- [ ] `app.txt` بدون نشانگر Conflict است
- [ ] `git log --graph` هر دو مسیر `feature/a` و `feature/b` را نشان می‌دهد
- [ ] می‌توانید با کلمات خود بگویید Conflict در کدام ناحیه حل شد (Working Tree → Stage → Commit)

---

## Lab 2 — شبیه‌سازی Remote با دو Clone (یا GitHub)

**هدف:** Fetch/Push/Pull و واگرایی Non-fast-forward را بدون تیم واقعی تجربه کنید.

### گزینه A — Bare Repository محلی (بدون اینترنت)

```bash
cd ~/git-labs   # یا مسیر Labs شما
mkdir lab2-remote && cd lab2-remote

git init --bare server.git

git clone server.git alice
git clone server.git bob

cd alice
git config user.name "Alice"
git config user.email "alice@example.com"
echo "hello from alice" > README.md
git add README.md
git commit -m "docs: alice starts readme"
git push -u origin main
# اگر Branch پیش‌فرض master است، نام را یکدست کنید:
# git branch -M main && git push -u origin main

cd ../bob
git config user.name "Bob"
git config user.email "bob@example.com"
git pull origin main
echo "hello from bob" >> README.md
git add README.md
git commit -m "docs: bob appends readme"
git push origin main
```

واگرایی عمدی:

```bash
cd ../alice
# بدون pull، تغییر موازی
echo "alice parallel" >> README.md
git add README.md
git commit -m "docs: alice parallel edit"
git push origin main
# انتظار: rejected non-fast-forward
git pull --rebase origin main
# Conflict را حل کنید در صورت نیاز
git push origin main

cd ../bob
git pull origin main
git log --oneline --graph -10
```

### گزینه B — GitHub / GitLab

1. یک Repo خالی روی Host بسازید (بدون README اگر می‌خواهید از صفر Push کنید، یا با README و بعد Clone).
2. دو پوشهٔ محلی جدا Clone کنید (یا یک Clone + یک Worktree؛ دو Clone واضح‌تر است).
3. همان سناریوی Alice/Bob را با `origin` واقعی تکرار کنید.

### Verification

- [ ] Push رد‌شدهٔ non-fast-forward را حداقل یک‌بار دیده‌اید
- [ ] با `pull --rebase` یا `pull` (merge) همگام شده‌اید
- [ ] هر دو Clone در نهایت `README.md` یکسان دارند (`git rev-parse HEAD` برابر است)
- [ ] فرق `fetch` alone و `pull` را بلدید (در صورت تمرین اضافه: یک‌بار فقط `fetch` + `log` مقایسه)

---

## Lab 3 — Interactive Rebase: Squash و Amend ایمن

**هدف:** چند Commit محلی را تمیز کنید بدون دست زدن به تاریخچهٔ مشترک.

### گام‌ها

```bash
mkdir lab3-rebase && cd lab3-rebase
git init
git config user.name "Lab User"
git config user.email "lab@example.com"

echo "v1" > file.txt
git add file.txt
git commit -m "feat: add file"

echo "v2" >> file.txt
git add file.txt
git commit -m "feat: more work wip"

echo "v3" >> file.txt
git add file.txt
git commit -m "fix: typo"

echo "v4" >> file.txt
git add file.txt
git commit -m "feat: finish feature"
```

پشتیبان قبل از Rebase:

```bash
git branch backup/before-rebase
git log --oneline
```

Interactive Rebase (سه Commit آخر را ویرایش کنید — عدد را با log خودتان تنظیم کنید):

```bash
git rebase -i HEAD~3
```

در Editor (مثال مفهومی):

```text
pick aaaaaaa feat: more work wip
squash bbbbbbb fix: typo
squash ccccccc feat: finish feature
```

یا `fixup` برای دور ریختن پیام Commitهای میانی. پیام نهایی را به یک Conventional Commit تمیز تبدیل کنید، مثلاً:

```text
feat: complete file.txt feature
```

Amend ایمن (فقط آخرین Commit، قبل از Push):

```bash
echo "note" >> file.txt
git add file.txt
git commit --amend --no-edit
# یا با ویرایش پیام:
# git commit --amend
```

اگر Rebase خراب شد:

```bash
git rebase --abort
# یا بازگشت به پشتیبان:
git reset --hard backup/before-rebase
```

### Verification

- [ ] به‌جای ۳–۴ Commit شلوغ، تاریخچهٔ کوتاه و خوانا دارید
- [ ] `backup/before-rebase` هنوز به حالت پیش از Rebase اشاره می‌کند
- [ ] هیچ Remoteای درگیر نبوده (Push نکرده‌اید)
- [ ] می‌دانید چرا همین کار روی `main` مشترک بعد از Push خطرناک است

---

## Lab 4 — بازیابی Commit «گم‌شده» با Reflog

**هدف:** بعد از `reset --hard` اشتباه، Commit را از `reflog` برگردانید.

### گام‌ها

```bash
mkdir lab4-reflog && cd lab4-reflog
git init
git config user.name "Lab User"
git config user.email "lab@example.com"

echo "important" > data.txt
git add data.txt
git commit -m "feat: important data"

echo "more" >> data.txt
git add data.txt
git commit -m "feat: more important work"
git log --oneline
# هش Commit بالای را یادداشت کنید — مثلاً GOOD

git reset --hard HEAD~1
git log --oneline
# Commit دوم «رفته» به‌نظر می‌رسد
cat data.txt
# فقط important
```

بازیابی:

```bash
git reflog
# خطی شبیه: HEAD@{1}: commit: feat: more important work

git show HEAD@{1}
git switch -c recover/important HEAD@{1}
# یا بازگردانی Branch فعلی:
# git reset --hard HEAD@{1}

git log --oneline recover/important
cat data.txt
```

### Verification

- [ ] محتوای `more` دوباره در فایل هست
- [ ] Branch `recover/important` (یا معادل) به Commit درست اشاره می‌کند
- [ ] توضیح می‌دهید چرا Object بلافاصله پاک نشده (تا قبل از prune/gc و انقضای reflog)

---

## Lab 5 — Bisect روی یک باگ عمدی

**هدف:** با `git bisect` اولین Commit خراب را پیدا کنید.

### آماده‌سازی تاریخچه

```bash
mkdir lab5-bisect && cd lab5-bisect
git init
git config user.name "Lab User"
git config user.email "lab@example.com"

# Commitهای خوب
for i in 1 2 3; do
  echo "ok-$i" > value.txt
  git add value.txt
  git commit -m "chore: good $i"
done

# Commit بد — مقدار را خراب می‌کنیم
echo "BUG" > value.txt
git add value.txt
git commit -m "chore: accidental bug"

# چند Commit بعدی که باگ را حمل می‌کنند
for i in 4 5; do
  echo "later-$i" >> other.txt
  git add other.txt
  git commit -m "chore: later $i"
done
```

اسکریپت تست ساده (معیار good/bad): اگر `value.txt` شامل `BUG` باشد، شکست.

فایل `test.sh` (Git Bash / لینوکس / macOS):

```bash
#!/usr/bin/env bash
set -e
if grep -q "BUG" value.txt; then
  exit 1
fi
exit 0
```

روی PowerShell می‌توانید دستی `good`/`bad` بزنید بدون اسکریپت.

### اجرای Bisect

```bash
git bisect start
git bisect bad HEAD
git bisect good HEAD~5
# ادامه دهید تا Git Commit مقصر را اعلام کند:
# در هر ایستگاه:
#   bash test.sh && git bisect good || git bisect bad
# یا حالت خودکار:
git bisect run bash test.sh

git bisect reset
```

مسیر دستی بدون اسکریپت:

```bash
git bisect start
git bisect bad
git bisect good <hash-اولین-commit>
# در هر قدم value.txt را ببینید و بگویید:
git bisect good
# یا
git bisect bad
```

### Verification

- [ ] Bisect همان Commitی را که `BUG` را معرفی کرد پیدا کرد
- [ ] بعد از `bisect reset` روی Branch اصلی برگشته‌اید
- [ ] می‌توانید معیار good/bad را در یک جمله تعریف کنید (برای پروژهٔ واقعی: تست خودکار)

---

## پروژهٔ Expert — سیاست Branching + Hook + Runbook حادثه

**هدف:** برای یک تیم فرضی (مثلاً ۸ نفر، سرویس وب، Deploy چندبار در هفته) یک بستهٔ Governance بنویسید.

### تحویل‌دادنی ۱ — سیاست Branching (یک تا دو صفحه)

حداقل شامل:

| بخش | محتوا |
|-----|--------|
| مدل | Trunk-based یا GitHub Flow (با دلیل؛ چرا نه Git Flow) |
| نام Branch | مثلاً `feature/…`، `fix/…`، ممنوعیت Branch بلند‌عمر |
| قوانین `main` | Protected؛ مستقیم Push ممنوع؛ Require PR + CI |
| Rebase در برابر Merge | چه موقع Squash Merge، چه موقع Merge Commit |
| Release / Tag | چه کسی Tag می‌زند؛ Annotated + Signed یا نه |
| استثنا Hotfix | مسیر اضطراری با Review حداقلی مستند |

### تحویل‌دادنی ۲ — چک‌لیست Hook و اتوماسیون

با ارجاع به [فصل ۱۷](17-hooks-ci-and-automation.md) و [۱۹](19-security-signing-and-team-workflows.md):

- [ ] Pre-commit: Lint / Format (غیرمخرب)
- [ ] Pre-commit یا Pre-push: Secret scan
- [ ] Commit-msg: الگوی Conventional Commits (هشدار یا رد)
- [ ] منع Force Push روی `main` در Host (نه فقط Hook محلی)
- [ ] CI: تست + Build روی هر PR
- [ ] CODEOWNERS برای `/infra` و `.github/workflows`
- [ ] امضای Commit برای Merge به `main` (اختیاری ولی مشخص کنید on/off)

برای هر مورد بنویسید: محلی است یا Server-side؟ اگر کسی Hook محلی را دور بزند چه لایهٔ بعدی می‌گیرد؟

### تحویل‌دادنی ۳ — Incident Runbook (Secret در تاریخچه / Push اشتباه)

الگوی پیشنهادی:

1. **تشخیص:** چه Secret یا چه Commit بدی، کجا (محلی / Remote / چند Fork).
2. **مهار:** Revoke/Rotate فوری کلید؛ قطع دسترسی اگر لازم است.
3. **ارتباط:** چه کسانی باید مطلع شوند (Security، Team Lead).
4. **پاک‌سازی Git:** آیا History Rewrite لازم است یا فقط `revert`؟ تصمیم‌گیر کیست؟
5. **همگام‌سازی تیم:** دستورالعمل Re-clone / Reset برای همهٔ Cloneها.
6. **پس از حادثه:** اضافه کردن Scanner؛ به‌روزرسانی `.gitignore`؛ تمرین Postmortem کوتاه.

حداقل دو سناریو را جدا بنویسید:

- سناریو A: API Key در یک Commit روی Feature Branch Push‌شده
- سناریو B: `reset --hard` روی `main` محلی بعد از Merge اشتباه؛ Remote هنوز درست است

### معیار پذیرش Expert

- [ ] عضو جدید تیم با خواندن سند، می‌داند از چه Branchی شروع کند و چطور PR بدهد
- [ ] برای دور زدن Hook محلی، یک کنترل Host/CI نوشته‌اید
- [ ] Runbook بدون مراجعه به چت شفاهی قابل اجراست
- [ ] هیچ Secret واقعی در سند نمونه نیست

---

## ترتیب پیشنهادی و زمان‌بندی

| Lab / پروژه | سطح | زمان تقریبی |
|-------------|-----|-------------|
| Lab 1 | مبانی تا روزانه | ۳۰–۴۵ دقیقه |
| Lab 2 | روزانه / Remote | ۴۵–۶۰ دقیقه |
| Lab 3 | میانی | ۳۰–۴۵ دقیقه |
| Lab 4 | میانی / نجات | ۲۰–۳۰ دقیقه |
| Lab 5 | میانی | ۳۰–۴۵ دقیقه |
| پروژه Expert | Advanced | ۲–۴ ساعت |

اگر وقت کم است: Lab 1 → 4 → 2؛ سپس Expert را حداقل به‌صورت پیش‌نویس یک‌صفحه‌ای بنویسید.

---

## چک‌لیست پایان فصل

- [ ] هر پنج Lab معیار Verification را تیک زده‌اند
- [ ] حداقل یک‌بار `rebase --abort` یا بازگشت از Branch پشتیبان را تمرین کرده‌اید
- [ ] فرق بازیابی با `reflog` و خنثی‌سازی با `revert` را تجربه یا توضیح داده‌اید
- [ ] سند Expert (سه تحویل‌دادنی) آمادهٔ Review است

---

## جمع‌بندی

آزمایشگاه‌ها همان مسیر Zero→Expert را فشرده در یک پوشهٔ پرت‌شدنی تکرار می‌کنند: Conflict، Remote، تاریخچهٔ تمیز، بازیابی و شکار باگ. پروژهٔ Expert مهارت فردی را به مسئولیت تیمی وصل می‌کند.

**قبلی:** [عیب‌یابی، Performance و دام‌ها](20-troubleshooting-performance-and-pitfalls.md)  
**بعدی:** [مرجع فشرده، واژه‌نامه و Cheat Sheet](22-reference-glossary-and-command-cheatsheet.md)
