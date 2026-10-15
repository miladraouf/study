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

# انتقال فایل و Mount روی SSH: از مبانی تا طراحی امن

این فصل ابزارهای انتقال فایل روی SSH را از انتخاب ساده‌ی یک دستور تا طراحی سامانه‌ی انتقال قابل‌ازسرگیری، اتمیک و محدودشده بررسی می‌کند. برای تونل‌سازی، پراکسی و Bastion به فصل [تونل‌سازی، Forwarding و Proxy](./10-tunneling-forwarding-and-proxies.md) مراجعه کنید.

## اهداف یادگیری

در پایان این فصل می‌توانید:

- تفاوت **SCP (کپی امن)** قدیمی با `scp` مدرن مبتنی بر SFTP را توضیح دهید؛
- با **SFTP (پروتکل انتقال فایل SSH)** به‌صورت تعاملی و Batch کار کنید؛
- انتقال‌های بزرگ را از سر بگیرید و صحت آن‌ها را مستقل از کانال بررسی کنید؛
- میان `scp`، `sftp`، `rsync`، جریان `tar` و SSHFS انتخاب آگاهانه داشته باشید؛
- مجوزها، Symlinkها، Timestampها، فشرده‌سازی و محدودیت پهنای باند را کنترل کنید؛
- انتشار فایل را به‌صورت اتمیک انجام دهید؛
- یک حساب `internal-sftp` محصور در Chroot بسازید؛
- خطر تزریق فرمان در پیاده‌سازی‌های قدیمی SCP را تشخیص دهید.

## پیش‌نیاز

- آشنایی پایه با کلید SSH، `ssh user@host` و مسیرهای Linux/Windows؛
- دسترسی SSH به یک ماشین آزمایشی؛
- در Linux ابزارهای OpenSSH و در صورت نیاز `rsync`، `tar` و `sshfs`؛
- در Windows، OpenSSH Client داخلی یا PowerShell 7 و برای Mount یکی از WinFsp/SSHFS-Win یا WSL.

مثال‌ها از این نام‌ها استفاده می‌کنند:

```text
Client:  laptop
Server:  files.example.com
User:    alice
Remote:  /srv/incoming
```

نام میزبان و مسیرها را با محیط خود جایگزین کنید. قبل از انتقال داده‌ی واقعی، اثر دستور را در محیط آزمایشی بررسی کنید.

## مدل ذهنی: SSH کانال است، ابزار قرارداد انتقال

SSH ابتدا یک کانال رمزگذاری‌شده و احراز هویت‌شده می‌سازد. سپس ابزار انتخابی روی آن کانال یکی از این مدل‌ها را اجرا می‌کند:

```text
Local file
   |
   +-- scp (modern) ------> SFTP subsystem ------> Remote file
   +-- sftp --------------> SFTP subsystem ------> Remote file
   +-- rsync -e ssh ------> remote rsync process -> Remote tree
   +-- tar | ssh tar -----> remote shell + tar ---> Remote tree
   +-- sshfs -------------> SFTP requests --------> Mounted view
```

رمزگذاری کانال به‌تنهایی تضمین نمی‌کند فایل مقصد کامل، اتمیک یا دارای مجوز درست باشد. این ویژگی‌ها به ابزار، گزینه‌ها و الگوی انتشار وابسته‌اند.

## ۱. `scp`: نام قدیمی، رفتار مدرن

### دو معنای متفاوت SCP

از OpenSSH 9.0، فرمان `scp` به‌طور پیش‌فرض از SFTP استفاده می‌کند. در نسخه‌های قدیمی‌تر، `scp` از **SCP protocol (پروتکل قدیمی کپی امن)** استفاده می‌کرد که بر اجرای یک فرمان Remote Shell و تفسیر خروجی آن متکی بود.

```text
scp command
   OpenSSH >= 9.0: SFTP by default
   Legacy mode:    SCP protocol via remote shell
```

گزینه‌ی `-O` در OpenSSH جدید، پروتکل قدیمی SCP را اجبار می‌کند؛ `-s` در بعضی نسخه‌های قدیمی‌تر برای SFTP وجود داشت. همیشه نسخه و راهنمای همان سیستم را ببینید:

```bash
ssh -V
man scp
```

در PowerShell:

```powershell
ssh -V
scp.exe -?
```

> **هشدار امنیتی:** حالت Legacy را فقط برای سازگاری با سروری استفاده کنید که SFTP ندارد. این حالت سطح حمله‌ی بزرگ‌تری دارد و Semantics مسیر و Wildcard آن به Shell راه‌دور وابسته است.

### مثال‌های پایه

ارسال یک فایل در Linux:

```bash
scp ./report.pdf alice@files.example.com:/srv/incoming/
```

دریافت فایل:

```bash
scp alice@files.example.com:/srv/incoming/report.pdf ./
```

ارسال یک درخت:

```bash
scp -r ./assets alice@files.example.com:/srv/incoming/
```

در PowerShell بهتر است مسیرهای دارای فاصله را Quote کنید:

```powershell
scp.exe "C:\Users\Alice\Documents\report final.pdf" `
  "alice@files.example.com:/srv/incoming/report-final.pdf"
```

برای پورت SSH غیراستاندارد، `scp` از `-P` بزرگ استفاده می‌کند:

```bash
scp -P 2222 ./report.pdf alice@files.example.com:/srv/incoming/
```

### خطر Command Injection و تفسیر نام فایل

پروتکل قدیمی SCP برای شروع انتقال، فرمانی شبیه `scp -t destination` را روی سرور اجرا می‌کرد. در نتیجه:

- مسیر راه‌دور ممکن بود توسط Shell تفسیر شود؛
- فاصله، Quote، Backtick، `$()` و Wildcard می‌توانستند معنای فرمان را عوض کنند؛
- سرور مخرب یا دست‌کاری‌شده ممکن بود نام فایل غیرمنتظره برگرداند؛
- اسکریپت‌هایی که ورودی کاربر را مستقیماً داخل مقصد Remote قرار می‌دادند، مستعد تزریق فرمان بودند.

نمونه‌ی **ناامن** در یک برنامه:

```text
scp local.txt user@host:/upload/<untrusted-input>
```

Quote کردن در چند لایه‌ی Local Shell، SSH و Remote Shell دشوار و خطاپذیر است. راه‌حل اصلی:

1. از OpenSSH به‌روز و حالت پیش‌فرض SFTP استفاده کنید؛
2. مقصد را از شناسه‌ی تولیدشده در برنامه، نه نام خام کاربر، بسازید؛
3. نام فایل را با Allowlist محدود کنید؛
4. فرمان را بدون Shell و با آرایه‌ی Argument اجرا کنید؛
5. در صورت اجبار به `-O`، ورودی غیرقابل‌اعتماد را وارد مسیر Remote نکنید.

## ۲. SFTP تعاملی و Batch

SFTP یک پروتکل باینری روی SSH است و به Shell تعاملی نیاز ندارد. بنابراین برای حساب‌های محدودشده و Automation مناسب‌تر است.

### جلسه‌ی تعاملی

```bash
sftp alice@files.example.com
```

فرمان‌های مهم در Prompt:

```text
pwd                 # مسیر remote
lpwd                # مسیر local
ls -la              # فهرست remote
lls -la             # فهرست local
cd /srv/incoming
lcd ./out
put report.pdf
get archive.tar.zst
mkdir release-2026
rename draft.json ready.json
chmod 640 ready.json
bye
```

پیشوند `l` معمولاً عملیات Local را نشان می‌دهد. فرمان `help` قابلیت‌های Client جاری را نمایش می‌دهد.

در PowerShell:

```powershell
sftp.exe alice@files.example.com
```

مسیر Local داخل SFTP ممکن است با Syntax ابزار OpenSSH تفسیر شود؛ در صورت ابهام ابتدا `lcd` را تنظیم کنید.

### حالت Batch

فایل `upload.sftp`:

```text
cd /srv/incoming
lcd ./build
put app.tar.zst app.tar.zst.part
rename app.tar.zst.part app.tar.zst
bye
```

اجرا در Linux:

```bash
sftp -b upload.sftp alice@files.example.com
```

اجرا در PowerShell:

```powershell
sftp.exe -b .\upload.sftp alice@files.example.com
if ($LASTEXITCODE -ne 0) { throw "SFTP upload failed" }
```

در Batch، Exit Code را بررسی کنید. لاگ موفقیت یک فرمان جای بررسی فایل نهایی و Hash را نمی‌گیرد.

برای جلوگیری از Prompt تعاملی در Automation:

```bash
sftp \
  -o BatchMode=yes \
  -o StrictHostKeyChecking=yes \
  -o UserKnownHostsFile="$HOME/.ssh/known_hosts" \
  -b upload.sftp \
  alice@files.example.com
```

هرگز برای «رفع مشکل» بررسی Host Key را خاموش نکنید؛ این کار انتقال را در برابر **MITM (مرد میانی)** آسیب‌پذیر می‌کند.

## ۳. Resume و بررسی صحت

### ازسرگیری در SFTP

بسیاری از Clientهای OpenSSH فرمان‌های `reget` و `reput` را دارند:

```text
reget huge.iso
reput huge.iso huge.iso.part
```

قابلیت دقیق به نسخه وابسته است. Resume زمانی معتبر است که:

- فایل منبع در فاصله‌ی دو تلاش تغییر نکرده باشد؛
- فایل جزئی مقصد متعلق به همان انتقال باشد؛
- اندازه یا Hash نهایی بررسی شود.

### ازسرگیری با `rsync`

`rsync` برای انتقال‌های بزرگ و ناپایدار معمولاً انتخاب بهتری است:

```bash
rsync -a --partial --info=progress2 \
  -e ssh \
  ./huge.iso alice@files.example.com:/srv/incoming/
```

برای نگه‌داشتن قطعات در پوشه‌ای جدا:

```bash
rsync -a --partial-dir=.rsync-partial \
  -e ssh \
  ./dataset/ alice@files.example.com:/srv/incoming/dataset/
```

`--append-verify` فقط برای فایل‌هایی مناسب است که محتوای قبلی‌شان Prefix صحیح منبع است؛ استفاده‌ی کورکورانه می‌تواند هزینه یا ریسک ایجاد کند.

### Hash و مدل Integrity

SSH صحت Packetهای کانال را بررسی می‌کند، اما Hash سرتاسری کمک می‌کند خطاهای دیسک، فایل اشتباه یا تغییر پس از انتقال را کشف کنید.

Linux:

```bash
sha256sum ./huge.iso
ssh alice@files.example.com \
  'sha256sum /srv/incoming/huge.iso'
```

PowerShell:

```powershell
Get-FileHash "C:\Images\huge.iso" -Algorithm SHA256
ssh.exe alice@files.example.com `
  "sha256sum /srv/incoming/huge.iso"
```

اگر حساب فقط SFTP دارد، امکان اجرای `sha256sum` از طریق SSH وجود ندارد. گزینه‌ها:

- فایل Manifest امضاشده یا Hash را همراه داده ارسال کنید؛
- سرویس سمت سرور Hash را محاسبه و از کانالی معتبر اعلام کند؛
- فایل را دوباره دریافت و Local Hash را مقایسه کنید، هرچند پرهزینه است.

Hash بدون منبع معتبر فقط «برابری دو نسخه» را نشان می‌دهد، نه اصالت تولیدکننده. برای اصالت از Signature مانند `minisign`، `age`/SSH signing یا GPG متناسب با سیاست سازمان استفاده کنید.

## ۴. `rsync` روی SSH

**rsync (همگام‌سازی راه‌دور)** اختلاف فایل‌ها و درخت‌ها را منتقل می‌کند و برای Sync تکرارشونده، Metadata و Resume مناسب است.

```bash
rsync -a --human-readable --info=progress2 \
  -e 'ssh -p 2222' \
  ./site/ alice@files.example.com:/srv/www/site/
```

وجود Slash انتهایی مهم است:

```text
./site/   => محتوای site
./site    => خود پوشه‌ی site
```

پیش‌نمایش پیش از حذف:

```bash
rsync -a --delete --dry-run \
  -e ssh \
  ./mirror/ alice@files.example.com:/srv/mirror/
```

سپس فقط پس از بررسی خروجی، `--dry-run` را حذف کنید.

> **هشدار:** `--delete` فایل‌های موجود در مقصد و غایب در منبع را حذف می‌کند. اشتباه در Slash یا مسیر می‌تواند مخرب باشد.

### چه چیزی با `-a` حفظ می‌شود؟

`-a` تقریباً برابر `-rlptgoD` است: بازگشتی، Linkها، Permissionها، زمان، Group، Owner و Deviceها. اما حفظ Owner/Group/Device معمولاً به دسترسی ویژه و پشتیبانی مقصد نیاز دارد. برای کاربر عادی:

```bash
rsync -rt --links --safe-links \
  -e ssh \
  ./data/ alice@files.example.com:/srv/data/
```

`--safe-links` لینک‌هایی را که بیرون از درخت مقصد اشاره می‌کنند نادیده می‌گیرد. اگر هدف کپی محتوای Link است، `--copy-links` رفتار متفاوت و بالقوه خطرناک دارد؛ ممکن است داده‌ی بیرون از درخت را منتقل کند.

### محدودیت Windows

OpenSSH داخلی Windows معمولاً `rsync.exe` را همراه ندارد. راه‌های عملی:

- اجرای `rsync` در WSL؛
- نصب محیطی مانند MSYS2/Cygwin و هماهنگ‌کردن Pathها؛
- استفاده از SFTP/WinSCP در محیط Windows-native.

مثال WSL:

```bash
rsync -a -e ssh \
  /mnt/c/Build/output/ \
  alice@files.example.com:/srv/releases/output/
```

## ۵. جریان `tar` روی SSH

برای انتقال یک درخت بدون فایل موقت و با حفظ ساختار:

```bash
tar -C ./project -cf - . |
  ssh alice@files.example.com \
  'mkdir -p /srv/project && tar -C /srv/project -xf -'
```

مدل جریان:

```text
filesystem -> tar archive -> SSH stdin -> remote tar -> filesystem
```

با فشرده‌سازی:

```bash
tar -C ./project -czf - . |
  ssh alice@files.example.com \
  'tar -C /srv/project -xzf -'
```

یا با `zstd` در دو سمت:

```bash
tar -C ./project -cf - . |
  zstd -T0 |
  ssh alice@files.example.com \
  'zstd -d | tar -C /srv/project -xf -'
```

مزایا:

- فایل موقت Local لازم نیست؛
- برای تعداد بسیار زیاد فایل کوچک، سربار Round Trip کمتر است؛
- می‌تواند Permission، Symlink و Timestamp را حفظ کند.

محدودیت‌ها:

- Resume داخلی ندارد؛
- خطای وسط جریان معمولاً نیازمند تکرار است؛
- استخراج مستقیم در مقصد زنده اتمیک نیست؛
- اجرای Remote Shell برای حساب `internal-sftp` ممکن نیست؛
- تفاوت GNU tar و BSD tar و Windows tar باید آزموده شود.

در PowerShell، Pipeline متنی ممکن است داده‌ی باینری را در نسخه‌های قدیمی تغییر دهد. راه امن‌تر استفاده از `cmd.exe /c`، WSL، یا تولید آرشیو موقت و سپس `scp/sftp` است. در PowerShell 7 رفتار Native Pipeline بهتر است، اما نسخه و سناریوی خود را با Hash آزمایش کنید:

```powershell
tar.exe -C "C:\Build\project" -cf "C:\Temp\project.tar" .
scp.exe "C:\Temp\project.tar" "alice@files.example.com:/srv/incoming/"
```

## ۶. SSHFS: نمایش Remote به‌شکل فایل‌سیستم

**SSHFS (فایل‌سیستم SSH)** درخواست‌های فایل را از طریق SFTP می‌فرستد و مسیر Remote را Mount می‌کند.

Linux:

```bash
mkdir -p "$HOME/mnt/files"
sshfs alice@files.example.com:/srv/shared "$HOME/mnt/files" \
  -o reconnect,ServerAliveInterval=15,ServerAliveCountMax=3
```

Unmount:

```bash
fusermount3 -u "$HOME/mnt/files"
# یا در برخی سیستم‌ها:
umount "$HOME/mnt/files"
```

استفاده از تنظیم Host در `~/.ssh/config` خواناتر است:

```sshconfig
Host files-prod
    HostName files.example.com
    User alice
    IdentityFile ~/.ssh/id_ed25519_files
    IdentitiesOnly yes
```

```bash
sshfs files-prod:/srv/shared "$HOME/mnt/files" -o reconnect
```

در Windows می‌توان از SSHFS-Win همراه WinFsp استفاده کرد یا در WSL، در صورت پشتیبانی FUSE، Mount انجام داد. Syntax و مدل Credential ابزار Windows را از مستندات همان نسخه بگیرید؛ Drive Letter یکسان با Mount POSIX نیست.

### SSHFS کجا مناسب نیست؟

- Database، فایل Lock حساس یا Workload با IOPS زیاد؛
- Buildهایی با هزاران `stat()` و Round Trip؛
- شبکه‌ی ناپایدار که برنامه قطع Mount را تحمل نمی‌کند؛
- سناریویی که Semantics دقیق POSIX، Locking یا Cache Coherence لازم دارد.

SSHFS راحتی دسترسی تعاملی را می‌دهد، نه کارایی و Semantics یک فایل‌سیستم محلی یا Distributed Filesystem تخصصی.

## ۷. Permission، Symlink و Timestamp

### Permission و Umask

SFTP ممکن است Mode درخواستی را تحت تأثیر `umask` سرور ایجاد کند. پس از انتقال، وضعیت را بررسی کنید:

```bash
ssh alice@files.example.com \
  'stat -c "%a %U:%G %n" /srv/incoming/report.pdf'
```

روی BSD/macOS، Syntax فرمان `stat` متفاوت است. در SFTP:

```text
chmod 640 /srv/incoming/report.pdf
```

برای Secretها، مجوز را پیش از قابل‌مشاهده‌شدن فایل نهایی تنظیم کنید. حفظ UID/GID عددی میان دو سیستم فقط وقتی معنا دارد که Namespace هویت‌ها هماهنگ باشد.

### Symlink

پرسش کلیدی این است: «خود Link منتقل شود یا محتوای مقصد آن؟»

```text
link -> ../../secrets
```

دنبال‌کردن خودکار چنین Linkی ممکن است داده‌ای خارج از Root مورد انتظار را منتشر کند. سیاست پیشنهادی:

- ورودی غیرقابل‌اعتماد: Linkها را رد یا با `--safe-links` محدود کنید؛
- Backup کنترل‌شده: Link را به‌عنوان Link حفظ کنید؛
- Deployment: Artifact را بدون Link فراری تولید و Validate کنید.

رفتار `scp -r`، SFTP Clientها و rsync یکسان نیست؛ قبل از استفاده، Fixture آزمایشی شامل Link نسبی، مطلق و شکسته بسازید.

### Timestamp

`scp -p` زمان و Mode را حفظ می‌کند:

```bash
scp -p ./report.pdf alice@files.example.com:/srv/incoming/
```

در SFTP:

```text
put -p report.pdf
get -p report.pdf
```

`rsync -t` زمان Modification را نگه می‌دارد. دقت Timestamp به فایل‌سیستم دو سمت وابسته است و Clock Skew می‌تواند ابزارهای Build را گمراه کند. برای Artifactهای قابل‌بازتولید، Timestamp را بخشی از قرارداد Build بدانید.

## ۸. پهنای باند و فشرده‌سازی

### محدودکردن پهنای باند

در `scp` گزینه‌ی `-l` معمولاً بر حسب Kbit/s است:

```bash
scp -l 8000 ./archive.tar alice@files.example.com:/srv/incoming/
```

در `rsync`، `--bwlimit` در نسخه‌های جدید واحدهای قابل‌خواندن می‌پذیرد:

```bash
rsync -a --bwlimit=8m -e ssh \
  ./archive.tar alice@files.example.com:/srv/incoming/
```

واحد دقیق را از `man` همان نسخه بررسی کنید.

### فشرده‌سازی SSH

```bash
scp -C ./database.sql alice@files.example.com:/srv/incoming/
rsync -az -e ssh ./logs/ alice@files.example.com:/srv/logs/
```

فشرده‌سازی برای متن و داده‌ی کم‌فشرده مفید است، اما برای JPEG، MP4، ZIP، Zstandard و داده‌ی رمز‌شده معمولاً CPU مصرف می‌کند و سود کمی دارد. روی شبکه‌ی سریع، فشرده‌سازی حتی می‌تواند انتقال را کندتر کند.

فشرده‌سازی SSH و `rsync -z` دو لایه‌ی متفاوت‌اند؛ فعال‌کردن هم‌زمان آن‌ها بدون Benchmark لزوماً بهتر نیست.

## ۹. انتقال اتمیک و انتشار امن

**Atomic transfer (انتقال اتمیک)** یعنی مصرف‌کننده یا نسخه‌ی قدیمی کامل را ببیند یا نسخه‌ی جدید کامل را؛ نه فایل نیمه‌کاره.

الگوی فایل منفرد:

```text
1. upload: report.json.part
2. verify: size/hash/schema
3. set:    owner/mode
4. rename: report.json.part -> report.json
```

SFTP Batch:

```text
put report.json report.json.part
chmod 640 report.json.part
rename report.json.part report.json
```

Rename معمولاً فقط در همان فایل‌سیستم اتمیک است. عبور از Mount Point، رفتار سرور، یا جایگزینی فایل موجود می‌تواند متفاوت باشد.

برای Release چندفایلی:

```bash
release="releases/2026-08-02T091500Z"
rsync -a --delay-updates -e ssh ./dist/ \
  "alice@files.example.com:/srv/app/$release/"
ssh alice@files.example.com \
  "ln -sfn '$release' /srv/app/current.new &&
   mv -Tf /srv/app/current.new /srv/app/current"
```

این مثال Linux/GNU است و Quoteها باید برای داده‌ی تولیدشده توسط برنامه ثابت باشند. ورودی کاربر را داخل فرمان Remote قرار ندهید. در طراحی قوی‌تر، یک اسکریپت Deployment ثابت و محدود در سرور اجرا می‌شود.

برای Consumer، قرارداد Ready Marker نیز مفید است:

```text
dataset.tmp/...
dataset.tmp/MANIFEST.sha256
rename dataset.tmp -> dataset-42
create dataset-42.READY
```

Consumer فقط Artifact دارای Marker معتبر را می‌خواند.

## ۱۰. `chroot` و `internal-sftp`

**Chroot (تغییر ریشه‌ی فایل‌سیستم فرایند)** دید حساب را به یک Subtree محدود می‌کند. `internal-sftp` زیرسامانه‌ی SFTP داخلی `sshd` است و به Binaryها و Libraryهای داخل Chroot نیاز ندارد.

نمونه‌ی `/etc/ssh/sshd_config`:

```sshconfig
Subsystem sftp internal-sftp

Match Group sftp-only
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp -d /upload
    DisableForwarding yes
    PermitTTY no
    X11Forwarding no
```

ساختار مجوز متداول:

```bash
sudo mkdir -p /srv/sftp/alice/upload
sudo chown root:root /srv/sftp/alice
sudo chmod 755 /srv/sftp/alice
sudo chown alice:sftp-only /srv/sftp/alice/upload
sudo chmod 750 /srv/sftp/alice/upload
```

در OpenSSH، `ChrootDirectory` و اجزای مسیر آن معمولاً باید متعلق به Root و غیرقابل‌نوشتن برای کاربر باشند. پوشه‌ی قابل‌نوشتن را زیر آن بسازید.

اعتبارسنجی و Reload:

```bash
sudo sshd -t
sudo systemctl reload sshd
```

نام Service ممکن است `ssh` باشد. قبل از Reload یک Session مدیریتی باز نگه دارید تا در صورت خطا قفل نشوید.

نکات امنیتی:

- Chroot را Sandbox کامل Kernel فرض نکنید؛
- `DisableForwarding yes` تونل‌های TCP، Agent، X11 و StreamLocal را محدود می‌کند؛
- دسترسی فایل‌سیستم، ACL، Quota و SELinux/AppArmor را جداگانه تنظیم کنید؛
- اگر فقط Upload لازم است، Read/List را نیز با Permission و طراحی Directory محدود کنید؛
- Log و مانیتورینگ فضای دیسک را فعال کنید.

## ۱۱. راهنمای انتخاب ابزار

- **یک یا چند فایل ساده، سرور جدید:** `scp` پیش‌فرض یا `sftp`.
- **Automation بدون Shell راه‌دور:** SFTP Batch.
- **Sync تکراری، Resume، Metadata یا حذف کنترل‌شده:** `rsync` روی SSH.
- **درخت شامل فایل‌های کوچک بسیار زیاد و انتقال یک‌باره:** جریان `tar`.
- **ویرایش و مرور تعاملی Remote:** SSHFS، اگر Latency و Semantics قابل‌قبول است.
- **سرور محدود به SFTP:** `sftp/scp` مدرن؛ نه rsync و tar Remote.
- **انتشار Production:** Upload به نام موقت، Verify، سپس Rename/Pointer اتمیک.

هیچ ابزار واحدی هم‌زمان بهترین Resume، Portability، Isolation، Metadata و کارایی را ارائه نمی‌کند. ابتدا قرارداد داده و Failure Mode را مشخص کنید.

## ۱۲. مثال مرحله‌ای: انتشار Artifact

### گام ۱: ساخت و Hash

Linux:

```bash
tar -C ./dist -cf app.tar .
sha256sum app.tar > app.tar.sha256
```

PowerShell:

```powershell
tar.exe -C ".\dist" -cf ".\app.tar" .
Get-FileHash ".\app.tar" -Algorithm SHA256
```

### گام ۲: انتقال با نام موقت

```bash
sftp alice@files.example.com <<'EOF'
cd /srv/incoming
put app.tar app.tar.part
put app.tar.sha256 app.tar.sha256.part
rename app.tar.sha256.part app.tar.sha256
bye
EOF
```

### گام ۳: Verify سمت سرور

```bash
ssh alice@files.example.com \
  'cd /srv/incoming &&
   sha256sum -c app.tar.sha256 &&
   mv app.tar.part app.tar'
```

Manifest باید نام `app.tar.part` را در زمان Verify منعکس کند یا فرمان Hash صریح نوشته شود. نسخه‌ی دقیق‌تر:

```bash
local_hash="$(sha256sum app.tar | awk '{print $1}')"
remote_hash="$(ssh alice@files.example.com \
  'sha256sum /srv/incoming/app.tar.part' | awk '{print $1}')"
test "$local_hash" = "$remote_hash"
ssh alice@files.example.com \
  'mv /srv/incoming/app.tar.part /srv/incoming/app.tar'
```

این مثال برای توضیح است؛ در Production خروجی Remote را Validate، خطاها را Trap و عملیات را Idempotent کنید.

## ۱۳. عیب‌یابی

### `Permission denied`

```bash
ssh -vvv alice@files.example.com
sftp -vvv alice@files.example.com
```

بررسی کنید:

- کلید و User درست است؛
- Parent Directory اجازه‌ی Traverse (`x`) دارد؛
- فضای دیسک و Quota پر نیست؛
- ACL یا SELinux/AppArmor مانع نیست؛
- در Chroot، Root مالک مسیر بالایی است و Upload Subdirectory قابل‌نوشتن است.

### `subsystem request failed`

احتمال‌ها:

- `Subsystem sftp` در `sshd_config` تعریف نشده؛
- مسیر `sftp-server` اشتباه است؛
- `ForceCommand` یا `Match` ناسازگار است.

برای سرورهای جدید:

```sshconfig
Subsystem sftp internal-sftp
```

### `scp: ambiguous target` یا رفتار عجیب Wildcard

- نسخه‌ی OpenSSH را بررسی کنید؛
- از SFTP پیش‌فرض و مسیر Quoteشده استفاده کنید؛
- `-O` را مگر برای سازگاری حذف کنید؛
- Expansion را با `sftp ls` یا فهرست صریح جایگزین کنید.

### انتقال کند است

1. Latency و Packet Loss را اندازه بگیرید؛
2. CPU دو سمت و Cipher/Compression را مشاهده کنید؛
3. برای فایل‌های کوچک از tar stream یا rsync استفاده کنید؛
4. فشرده‌سازی را برای داده‌ی ازقبل‌فشرده خاموش کنید؛
5. از Multiplexing فصل بعد برای کاهش Setupهای مکرر بهره ببرید؛
6. با یک فایل بزرگ Benchmark کنید تا Metadata از Throughput جدا شود.

### `rsync: command not found`

`rsync` باید در هر دو سمت نصب و در PATH غیرتعاملی موجود باشد. مسیر را می‌توان کنترل کرد:

```bash
rsync --rsync-path=/usr/local/bin/rsync \
  -a -e ssh ./data/ alice@files.example.com:/srv/data/
```

### فایل مقصد نصفه دیده می‌شود

مستقیم روی نام نهایی ننویسید. از `.part`، Verify و Rename در همان فایل‌سیستم استفاده کنید و Consumer را ملزم به Ready Marker کنید.

## ۱۴. هشدارهای امنیتی نهایی

> - Host Key را Verify کنید؛ `StrictHostKeyChecking=no` درمان Automation نیست.
> - ورودی کاربر را در Remote Path یا Remote Command Concatenate نکنید.
> - پروتکل Legacy SCP (`scp -O`) را فقط با دلیل سازگاری و تحلیل ریسک فعال کنید.
> - Agent Forwarding برای انتقال فایل لازم نیست؛ بی‌دلیل فعالش نکنید.
> - `rsync --delete`، Symlink Following و استخراج `tar` ورودی غیرقابل‌اعتماد می‌توانند مخرب باشند.
> - Upload را با Quota، محدودیت نوع/اندازه، Malware Scan و حساب کم‌اختیار کنترل کنید.
> - Secret را در Command Line، Log یا فایل Batch دارای مجوز عمومی قرار ندهید.

## تمرین‌ها

۱. یک فایل ۱ گیگابایتی بسازید، انتقال SFTP را قطع کنید و با `reput` از سر بگیرید؛ سپس SHA-256 را مقایسه کنید.

۲. در یک پوشه‌ی آزمایشی Symlink نسبی، مطلق و شکسته بسازید و رفتار `scp -r`، `rsync -a` و `rsync --copy-links` را ثبت کنید.

۳. یک SFTP Batch بنویسید که فایل را با پسوند `.part` ارسال و سپس Rename کند؛ خطا و Exit Code را در PowerShell یا Bash مدیریت کنید.

۴. یک `internal-sftp` Chroot آزمایشی ایجاد کنید که کاربر بتواند فقط در `/upload` بنویسد و نتواند Shell یا Forwarding بگیرد.

۵. برای یک پوشه با ده‌هزار فایل کوچک، زمان `scp -r`، `rsync` و tar stream را مقایسه و علت تفاوت را تحلیل کنید.

۶. یک انتشار دو نسخه‌ای طراحی کنید که Consumer هیچ‌گاه Release ناقص نبیند و Rollback فقط با تغییر Pointer انجام شود.

## جمع‌بندی

- `scp` مدرن معمولاً از SFTP استفاده می‌کند؛ Legacy SCP و `-O` را با پروتکل امن‌تر اشتباه نگیرید.
- SFTP برای انتقال محدودشده و Batch، rsync برای Sync و Resume، tar برای Stream و SSHFS برای دسترسی تعاملی مناسب‌اند.
- صحت کانال جای Hash و Signature سرتاسری را نمی‌گیرد.
- Permission، Symlink، Timestamp و تفاوت فایل‌سیستم‌ها بخشی از قرارداد انتقال‌اند.
- انتشار امن با نام موقت، Verify و Rename/Pointer اتمیک ساخته می‌شود.
- `internal-sftp` و Chroot سطح دسترسی را کم می‌کنند، اما باید با Permission، Quota و محدودیت Forwarding تکمیل شوند.
- برای رساندن این انتقال‌ها از شبکه‌های چندمرحله‌ای، فصل [تونل‌سازی، Forwarding و Proxy](./10-tunneling-forwarding-and-proxies.md) را ادامه دهید.
