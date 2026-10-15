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

# نصب و راه‌اندازی OpenSSH روی Linux، macOS و Windows

این فصل **OpenSSH (پیاده‌سازی متن‌باز پروتکل SSH)** را از تشخیص نسخه تا نصب **Client/Server (کلاینت/سرور)**، مدیریت **Service (سرویس)**، **Firewall (دیوارهٔ آتش)**، مسیر فایل‌ها، **WSL (زیرسامانهٔ Windows برای Linux)**، **PuTTY (مجموعهٔ کلاینت SSH برای Windows)** و **Smoke Test (آزمون سلامت اولیه)** پوشش می‌دهد. دستورها را روی محیط آزمایشگاهی و با توجه به نسخهٔ سیستم‌عامل اجرا کنید.

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Client یا Server؟](#۲-client-یا-server)
3. [بررسی قبل از نصب](#۳-بررسی-قبل-از-نصب)
4. [Linux: نصب و راه‌اندازی](#۴-linux-نصب-و-راهاندازی)
5. [macOS: Client و Remote Login](#۵-macos-client-و-remote-login)
6. [Windows: OpenSSH Client](#۶-windows-openssh-client)
7. [Windows: OpenSSH Server](#۷-windows-openssh-server)
8. [مسیر فایل‌ها و تقدم تنظیمات](#۸-مسیر-فایلها-و-تقدم-تنظیمات)
9. [WSL](#۹-wsl)
10. [PuTTY و ابزارهای آن](#۱۰-putty-و-ابزارهای-آن)
11. [پیکربندی پایهٔ امن](#۱۱-پیکربندی-پایهٔ-امن)
12. [Smoke Test مرحله‌ای](#۱۲-smoke-test-مرحلهای)
13. [لاگ و عیب‌یابی](#۱۳-لاگ-و-عیبیابی)
14. [به‌روزرسانی و بازگشت امن](#۱۴-بهروزرسانی-و-بازگشت-امن)
15. [خطاهای رایج](#۱۵-خطاهای-رایج)
16. [تمرین](#۱۶-تمرین)
17. [جمع‌بندی](#۱۷-جمعبندی)

## ۱. اهداف یادگیری

پس از مطالعه می‌توانید:

- Client و Server را فقط در محل لازم نصب کنید؛
- سرویس `sshd` را روی Linux، macOS و Windows مدیریت کنید؛
- مسیرهای تنظیمات، کلید میزبان و کلید کاربر را تشخیص دهید؛
- فایروال را با دامنهٔ مبدأ محدود پیکربندی کنید؛
- تفاوت Windows OpenSSH، WSL و PuTTY را مدیریت کنید؛
- پیش از قطع نشست مدیریت، Syntax Test و Smoke Test انجام دهید.

## ۲. Client یا Server؟

**SSH Client (کلاینت SSH)** برنامه‌ای است که اتصال را آغاز می‌کند. فایل اجرایی اصلی `ssh` و ابزارهای متداول آن عبارت‌اند از:

- `ssh`: ورود، اجرای فرمان و تونل؛
- `ssh-keygen`: ساخت و بررسی کلید؛
- `ssh-agent` و `ssh-add`: نگهداری موقت کلیدهای بازشده؛
- `scp`: کپی فایل با پروتکل امن؛ در OpenSSH جدید به‌طور پیش‌فرض از SFTP استفاده می‌کند؛
- `sftp`: انتقال فایل تعاملی.

**SSH Server (سرور SSH)** با daemon یا service به نام `sshd` منتظر اتصال است. نصب Client به‌تنهایی پورت ۲۲ را باز نمی‌کند. نصب Server نیز به معنای دسترسی از اینترنت نیست؛ سرویس، آدرس Listen، فایروال، NAT و مسیر شبکه همگی اثر دارند.

قاعدهٔ کاهش سطح حمله:

- روی workstation فقط Client لازم است، مگر واقعاً اتصال ورودی نیاز باشد؛
- روی سرور، Client ممکن است برای عملیات خروجی لازم باشد، اما Agent Forwarding و کلید خصوصی دائمی را محدود کنید؛
- سرویس بلااستفاده را نصب/فعال نکنید.

## ۳. بررسی قبل از نصب

### ۳.۱ تشخیص برنامه و نسخه

Bash در Linux/macOS:

```bash
command -v ssh
command -v sshd
ssh -V
```

`ssh -V` معمولاً نسخه را روی stderr می‌نویسد؛ در اسکریپت:

```bash
ssh -V 2>&1
```

PowerShell:

```powershell
Get-Command ssh -All
Get-Command sshd -All -ErrorAction SilentlyContinue
ssh -V
```

`Get-Command -All` مهم است، زیرا Git for Windows، Cygwin، WSL یا PuTTY ممکن است Client دیگری در PATH داشته باشند.

### ۳.۲ ثبت وضعیت

پیش از تغییر:

- نسخهٔ سیستم‌عامل و package را ثبت کنید؛
- بررسی کنید پورت ۲۲ اشغال نباشد؛
- از فایل تنظیم فعلی نسخهٔ پشتیبان کنترل‌شده بگیرید؛
- مسیر دسترسی کنسول/Out-of-band را آماده کنید؛
- فایروال شبکه یا Cloud Security Group را جداگانه بررسی کنید.

Linux:

```bash
sudo ss -lntp | grep ':22' || true
systemctl status ssh 2>/dev/null || systemctl status sshd 2>/dev/null
```

PowerShell:

```powershell
Get-NetTCPConnection -LocalPort 22 -ErrorAction SilentlyContinue
Get-Service sshd -ErrorAction SilentlyContinue
```

> اگر سیستم از راه دور است، نشست فعلی را هنگام تغییر باز نگه دارید. فقط پس از موفقیت یک اتصال جدید آن را ببندید.

## ۴. Linux: نصب و راه‌اندازی

نام package و service بین توزیع‌ها فرق دارد. دستورهای زیر را با repository رسمی همان توزیع اجرا کنید.

### ۴.۱ Debian و Ubuntu

نصب Client:

```bash
sudo apt update
sudo apt install openssh-client
```

نصب Server:

```bash
sudo apt update
sudo apt install openssh-server
sudo systemctl enable --now ssh
sudo systemctl status ssh --no-pager
```

در Debian/Ubuntu نام unit معمولاً `ssh.service` است، هرچند alias یا تفاوت نسخه ممکن است وجود داشته باشد:

```bash
systemctl list-unit-files 'ssh*'
```

### ۴.۲ Fedora، RHEL و خانواده

```bash
sudo dnf install openssh-clients
sudo dnf install openssh-server
sudo systemctl enable --now sshd
sudo systemctl status sshd --no-pager
```

در سامانه‌های قدیمی‌تر ممکن است `yum` به‌جای `dnf` باشد.

### ۴.۳ Arch Linux

```bash
sudo pacman -S openssh
sudo systemctl enable --now sshd
sudo systemctl status sshd --no-pager
```

### ۴.۴ Alpine Linux

```bash
sudo apk add openssh-client
sudo apk add openssh-server
sudo rc-update add sshd default
sudo rc-service sshd start
```

Alpine غالباً OpenRC دارد، نه systemd. داخل container نیز الگوی بهتر معمولاً اجرای یک process اصلی و مدیریت بیرونی است؛ افزودن `sshd` به هر container را بدون نیاز روشن انجام ندهید.

### ۴.۵ اعتبارسنجی تنظیمات

پیش از reload:

```bash
sudo sshd -t
sudo sshd -T | less
```

- `sshd -t` Syntax و دسترسی اولیه به کلیدها را می‌سنجد؛
- `sshd -T` تنظیم مؤثر پایه را چاپ می‌کند؛
- برای ارزیابی بلوک `Match` از `-C user=...,host=...,addr=...` استفاده کنید.

اگر Syntax صحیح بود:

```bash
sudo systemctl reload ssh 2>/dev/null || sudo systemctl reload sshd
```

Reload معمولاً نشست‌های موجود را حفظ می‌کند. تغییرهایی مانند package upgrade ممکن است رفتار متفاوت داشته باشند؛ مستندات توزیع را بررسی کنید.

### ۴.۶ Firewall در Linux

UFW:

```bash
sudo ufw allow from 203.0.113.0/24 to any port 22 proto tcp
sudo ufw status verbose
```

firewalld، با zone درست:

```bash
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --zone=public --add-service=ssh
sudo firewall-cmd --zone=public --add-service=ssh --permanent
sudo firewall-cmd --reload
```

برای محدودسازی مبدأ در firewalld از rich rule متناسب با zone استفاده کنید:

```bash
sudo firewall-cmd --zone=public \
  --add-rich-rule='rule family="ipv4" source address="203.0.113.0/24" service name="ssh" accept'
```

بازکردن service عمومی و افزودن rich rule محدودکننده هم‌زمان ممکن است همچنان دسترسی عمومی را باز بگذارد. Ruleها و precedence را کامل بررسی کنید.

### ۴.۷ SELinux و پورت غیراستاندارد

روی سامانهٔ دارای **SELinux (لینوکس با کنترل دسترسی اجباری امنیتی)**، تغییر `Port` ممکن است علاوه بر فایروال به label پورت نیاز داشته باشد:

```bash
sudo semanage port -a -t ssh_port_t -p tcp 2222
sudo firewall-cmd --zone=public --add-port=2222/tcp --permanent
sudo firewall-cmd --reload
```

اگر mapping از قبل وجود دارد، `-m` مناسب است. `semanage` ممکن است در package جدا مانند `policycoreutils-python-utils` باشد.

> پورت غیراستاندارد کنترل امنیتی اصلی نیست. فایروال محدود، کلید امن، patch و لاگ مهم‌ترند.

## ۵. macOS: Client و Remote Login

macOS معمولاً OpenSSH Client را همراه سیستم دارد:

```bash
/usr/bin/ssh -V
which -a ssh
```

نسخهٔ Apple ممکن است با نسخهٔ upstream تفاوت patch یا شماره داشته باشد. جایگزین‌کردن binary سیستمی توصیه نمی‌شود. اگر Client جدید از package manager نصب می‌کنید، PATH و مسیر دقیق را آگاهانه مدیریت کنید.

### ۵.۱ فعال‌سازی Server از رابط گرافیکی

در نسخه‌های جدید macOS:

1. **System Settings** را باز کنید؛
2. به **General → Sharing** بروید؛
3. **Remote Login (ورود راه دور)** را فعال کنید؛
4. دسترسی را به کاربران مشخص محدود کنید.

نام و محل دقیق گزینه‌ها ممکن است بین نسخه‌ها تغییر کند.

### ۵.۲ مدیریت خط فرمان

مشاهده:

```bash
sudo systemsetup -getremotelogin
```

فعال‌سازی:

```bash
sudo systemsetup -setremotelogin on
```

غیرفعال‌سازی:

```bash
sudo systemsetup -setremotelogin off
```

macOS سرویس را با launchd مدیریت می‌کند؛ دستورهای `systemctl` کاربرد ندارند. استفادهٔ مستقیم از `launchctl` برای overrideهای سیستمی به نسخه وابسته است؛ رابط Sharing یا `systemsetup` امن‌تر و پشتیبانی‌شده‌تر است.

### ۵.۳ مسیرها در macOS

```text
/etc/ssh/sshd_config
/etc/ssh/ssh_config
/etc/ssh/ssh_host_*_key
~/.ssh/config
~/.ssh/authorized_keys
~/.ssh/known_hosts
```

اعتبارسنجی:

```bash
sudo /usr/sbin/sshd -t
sudo /usr/sbin/sshd -T
```

فایروال Application Firewall در macOS دقیقاً معادل Rule پورت ساده نیست. وضعیت Sharing و فایروال سازمانی/شبکه را جدا بررسی کنید.

## ۶. Windows: OpenSSH Client

نسخه‌های پشتیبانی‌شدهٔ Windows 10/11 و Windows Server قابلیت‌های OpenSSH را به‌صورت **Optional Capability (قابلیت اختیاری)** ارائه می‌کنند. availability و نسخه به build، policy و منبع Feature on Demand وابسته است.

PowerShell را با سطح مناسب باز کنید و وضعیت را ببینید:

```powershell
Get-WindowsCapability -Online |
  Where-Object Name -Like 'OpenSSH.Client*'
```

نصب:

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
```

بررسی:

```powershell
Get-Command ssh -All
ssh -V
Get-ChildItem "$env:WINDIR\System32\OpenSSH"
```

اگر Windows Update/WSUS منبع feature را نمی‌دهد، خطای نصب را با نصب دستی ناشناس دور نزنید. source مجاز سازمان یا package رسمی Microsoft را طبق راهنمای همان نسخه استفاده کنید.

### ۶.۱ ssh-agent در Windows

```powershell
Get-Service ssh-agent
Set-Service -Name ssh-agent -StartupType Manual
Start-Service ssh-agent
ssh-add "$HOME\.ssh\id_ed25519"
ssh-add -l
```

تغییر service به دسترسی Administrator نیاز دارد. Auto-start را فقط اگر مدل تهدید و usability آن را توجیه می‌کند فعال کنید.

## ۷. Windows: OpenSSH Server

### ۷.۱ نصب Capability

در PowerShell با **Run as Administrator (اجرا به‌عنوان مدیر)**:

```powershell
Get-WindowsCapability -Online |
  Where-Object Name -Like 'OpenSSH.Server*'

Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
```

### ۷.۲ راه‌اندازی Service

```powershell
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic
Get-Service sshd
```

بررسی Listen:

```powershell
Get-NetTCPConnection -State Listen -LocalPort 22
Get-Process sshd
```

### ۷.۳ Firewall

نصب معمولاً Ruleای مانند `OpenSSH-Server-In-TCP` می‌سازد، اما وجود و دامنهٔ آن را فرض نکنید:

```powershell
Get-NetFirewallRule -Name OpenSSH-Server-In-TCP -ErrorAction SilentlyContinue |
  Format-List Name, Enabled, Direction, Action, Profile
```

اگر Rule وجود ندارد، نمونهٔ محدود:

```powershell
New-NetFirewallRule -Name "OpenSSH-Server-In-TCP-AdminSubnet" `
  -DisplayName "OpenSSH Server from admin subnet" `
  -Enabled True -Direction Inbound -Protocol TCP `
  -LocalPort 22 -RemoteAddress 203.0.113.0/24 -Action Allow
```

وجود Rule عمومی قبلی می‌تواند محدودسازی را بی‌اثر کند. همهٔ Ruleهای منطبق را بررسی کنید:

```powershell
Get-NetFirewallRule -Direction Inbound -Enabled True |
  Where-Object DisplayName -Match 'SSH|OpenSSH'
```

### ۷.۴ تنظیم و اعتبارسنجی

مسیر اصلی:

```text
C:\ProgramData\ssh\sshd_config
```

اعتبارسنجی:

```powershell
& "$env:WINDIR\System32\OpenSSH\sshd.exe" -t
& "$env:WINDIR\System32\OpenSSH\sshd.exe" -T
```

پس از موفقیت:

```powershell
Restart-Service sshd
Get-Service sshd
```

برخلاف reload رایج Unix، Windows service معمولاً restart می‌شود؛ نشست‌های فعال ممکن است اثر ببینند. اتصال کنسول و نشست دوم آماده باشد.

### ۷.۵ authorized_keys و ACL

برای حساب عادی:

```text
%USERPROFILE%\.ssh\authorized_keys
```

برای اعضای گروه Administrators، پیکربندی پیش‌فرض معمولاً از این فایل استفاده می‌کند:

```text
C:\ProgramData\ssh\administrators_authorized_keys
```

اما بلوک `Match Group administrators` در `sshd_config` مرجع واقعی است. ACL نامناسب سبب رد فایل می‌شود.

نمونهٔ سخت‌کردن ACL فایل مدیران، پس از بررسی نام گروه‌های محلی/زبان سیستم:

```powershell
icacls.exe "C:\ProgramData\ssh\administrators_authorized_keys" /inheritance:r
icacls.exe "C:\ProgramData\ssh\administrators_authorized_keys" `
  /grant "Administrators:F" /grant "SYSTEM:F"
```

در سیستم غیرا‌نگلیسی، SID یا نام localized را طبق مستندات Microsoft به‌کار ببرید. پیش از حذف inheritance مطمئن شوید حساب مدیریتی و SYSTEM دسترسی لازم دارند.

## ۸. مسیر فایل‌ها و تقدم تنظیمات

### ۸.۱ مسیرهای Linux/macOS

Client سراسری و کاربر:

```text
/etc/ssh/ssh_config
/etc/ssh/ssh_config.d/*.conf
~/.ssh/config
~/.ssh/known_hosts
~/.ssh/id_*
```

Server:

```text
/etc/ssh/sshd_config
/etc/ssh/sshd_config.d/*.conf
/etc/ssh/ssh_host_*_key
~/.ssh/authorized_keys
```

توزیع می‌تواند include، مسیر و default متفاوت داشته باشد. خروجی `ssh -G host` و `sshd -T` را مرجع تنظیم مؤثر قرار دهید.

### ۸.۲ مسیرهای Windows

```text
%USERPROFILE%\.ssh\config
%USERPROFILE%\.ssh\known_hosts
%USERPROFILE%\.ssh\authorized_keys
%ProgramData%\ssh\ssh_config
%ProgramData%\ssh\sshd_config
%ProgramData%\ssh\ssh_host_*_key
```

### ۸.۳ قانون «نخستین مقدار»

در OpenSSH Client، برای بیشتر keywordها نخستین مقدار به‌دست‌آمده استفاده می‌شود. بنابراین الگوی خاص را پیش از `Host *` قرار دهید:

```text
Host prod-bastion
    HostName bastion.example.com
    User alice
    IdentityFile ~/.ssh/id_ed25519_prod
    IdentitiesOnly yes

Host *
    ServerAliveInterval 30
```

از خروجی زیر برای اثبات نتیجه استفاده کنید:

```bash
ssh -G prod-bastion
```

## ۹. WSL

**WSL یا Windows Subsystem for Linux (زیرسامانهٔ Windows برای Linux)** یک محیط Linux روی Windows است. OpenSSH داخل WSL و OpenSSH بومی Windows دو نصب مستقل‌اند:

- binary و version متفاوت؛
- home و `.ssh` متفاوت؛
- service و log متفاوت؛
- network namespace/port exposure وابسته به WSL1 یا WSL2 و نسخه؛
- permission model متفاوت.

### ۹.۱ Client داخل WSL

داخل توزیع:

```bash
sudo apt update
sudo apt install openssh-client
ssh -V
```

کلید را ترجیحاً در filesystem لینوکسی مانند `~/.ssh` نگه دارید، نه `/mnt/c/...`، تا مجوز و عملکرد قابل پیش‌بینی‌تر باشد:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519
```

`ssh-agent` Windows خودکار همان Agent داخل WSL نیست. bridgeهای ثالث سطح اعتماد جدید دارند؛ بدون بررسی امنیتی نصب نکنید.

### ۹.۲ Server داخل WSL

نصب:

```bash
sudo apt install openssh-server
sudo sshd -t
sudo systemctl enable --now ssh
```

کارکرد systemd به تنظیم و نسخهٔ WSL وابسته است. اگر فعال نیست، از سازوکار service همان توزیع استفاده کنید.

چالش‌های دسترسی ورودی:

- WSL2 ممکن است IP مجازی و NAT داشته باشد؛
- با restart ممکن است IP تغییر کند؛
- Windows Firewall همچنان مؤثر است؛
- Port forwarding یا mirrored networking به نسخهٔ Windows/WSL وابسته است؛
- `localhost` forwarding رفتار نسخه‌محور دارد.

برای سرور مدیریتی پایدار، Windows OpenSSH یا VM/سرور واقعی معمولاً lifecycle روشن‌تری از `sshd` داخل WSL workstation دارد.

> هم‌زمان Windows `sshd` و WSL `sshd` را روی یک IP:port یکسان منتشر نکنید. دقیقاً مشخص کنید اتصال به کدام هویت و filesystem می‌رسد.

## ۱۰. PuTTY و ابزارهای آن

**PuTTY (کلاینت پایانه و SSH برای Windows)** مجموعه‌ای مستقل از OpenSSH است:

- PuTTY: رابط گرافیکی؛
- `plink.exe`: کلاینت خط فرمان؛
- `pscp.exe` و `psftp.exe`: انتقال فایل؛
- PuTTYgen: ساخت/تبدیل کلید؛
- Pageant: Agent کلید.

نسخه را از About در GUI یا در نسخه‌هایی که پشتیبانی می‌کنند از خط فرمان بررسی کنید:

```powershell
plink.exe -V
```

### ۱۰.۱ Session امن

در PuTTY:

1. Host Name و Port را وارد کنید؛
2. Connection type را SSH بگذارید؛
3. در Connection → Data نام کاربر را تنظیم کنید؛
4. در SSH → Auth/Credentials کلید را انتخاب کنید؛
5. در اتصال نخست، اثرانگشت host key را با مرجع مستقل مقایسه کنید؛
6. فقط پس از تأیید آن را cache کنید.

### ۱۰.۲ قالب کلید

نسخه‌های جدید PuTTY و OpenSSH قابلیت‌های تبدیل بهتری دارند، اما native private-key formatهایشان ممکن است متفاوت باشد. PuTTYgen می‌تواند کلید را import/export کند.

> تبدیل کلید یک کپی خصوصی جدید می‌سازد. فایل موقت را امن حذف، ACL را محدود و passphrase را حفظ کنید. کلید را در وب‌سایت «مبدل آنلاین» بارگذاری نکنید.

### ۱۰.۳ نمونهٔ Plink

```powershell
plink.exe -ssh -P 22 alice@server.example.com
```

برای automation، host key مورد انتظار را صریح pin کنید؛ پذیرش تعاملی نخستین کلید در CI هم غیرقابل اعتماد و هم شکننده است. Syntax دقیق `-hostkey` را مطابق نسخهٔ PuTTY بررسی کنید.

OpenSSH config و Registry sessionهای PuTTY خودکار همدیگر را نمی‌خوانند. مشخص کنید هر automation از کدام client استفاده می‌کند.

## ۱۱. پیکربندی پایهٔ امن

### ۱۱.۱ ساخت حساب و کلید

روی کلاینت Bash:

```bash
umask 077
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/id_ed25519_admin \
  -C "alice@admin-workstation"
```

PowerShell:

```powershell
ssh-keygen -t ed25519 -a 64 `
  -f "$HOME\.ssh\id_ed25519_admin" `
  -C "alice@admin-workstation"
```

کلید عمومی را از کانال احرازشده به حساب مقصد اضافه کنید. private key باید روی کلاینت بماند.

### ۱۱.۲ نمونهٔ Server policy

نمونهٔ کوچک؛ قبل از استفاده سازگاری نسخه و نیاز سازمان را بسنجید:

```text
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
AllowUsers alice
```

هشدارها:

- تا پیش از اثبات ورود با کلید، Password را خاموش نکنید؛
- اگر MFA با keyboard-interactive دارید، خاموش‌کردن آن MFA را می‌شکند؛
- `AllowUsers` حساب automation یا rescue را ممکن است حذف کند؛
- روی Windows، نام گروه/کاربر و domain syntax حساس است؛
- defaultهای الگوریتم را بدون الزام compliance قدیمی pin نکنید.

### ۱۱.۳ Port و ListenAddress

```text
Port 22
ListenAddress 192.0.2.10
ListenAddress 2001:db8::10
```

پیش از محدودکردن ListenAddress مطمئن شوید IP پایدار و روی میزبان موجود است. خطای bind می‌تواند service را از start بازدارد.

### ۱۱.۴ ترتیب تغییر امن

1. دسترسی کنسول را تأیید کنید.
2. کلید کاربر را نصب کنید.
3. با نشست دوم ورود کلیدی را تست کنید.
4. Syntax و effective config را بررسی کنید.
5. فایروال را برای مبدأ مدیریتی باز/محدود کنید.
6. reload/restart انجام دهید.
7. نشست سوم و عملیات لازم مانند `sudo` را تست کنید.
8. سپس روش ضعیف قبلی را حذف کنید.

## ۱۲. Smoke Test مرحله‌ای

**Smoke Test (آزمون دود/سلامت اولیه)** بررسی سریع مسیر حیاتی پس از نصب است؛ جایگزین آزمون امنیتی کامل نیست.

فرض‌ها:

```text
server = server.example.com
user   = alice
port   = 22
```

### ۱۲.۱ تست محلی سرور

Linux/macOS:

```bash
sudo sshd -t
sudo ss -lntp | grep ':22'
ssh -o StrictHostKeyChecking=ask -p 22 alice@localhost
```

macOS ممکن است `ss` نداشته باشد:

```bash
sudo lsof -nP -iTCP:22 -sTCP:LISTEN
```

Windows:

```powershell
& "$env:WINDIR\System32\OpenSSH\sshd.exe" -t
Get-NetTCPConnection -State Listen -LocalPort 22
Test-NetConnection localhost -Port 22
ssh -o StrictHostKeyChecking=ask alice@localhost
```

تست localhost فایروال/NAT مسیر خارجی را کامل نمی‌آزماید.

### ۱۲.۲ تست از دستگاه دیگر

Bash:

```bash
getent hosts server.example.com
nc -vz -w 5 server.example.com 22
ssh -vv -o ConnectTimeout=5 -p 22 alice@server.example.com
```

PowerShell:

```powershell
Resolve-DnsName server.example.com
Test-NetConnection server.example.com -Port 22
ssh -vv -o ConnectTimeout=5 -p 22 alice@server.example.com
```

در اتصال نخست، اثرانگشت را با خروجی کنسول سرور مقایسه کنید:

```bash
sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

Windows Server:

```powershell
ssh-keygen -lf "C:\ProgramData\ssh\ssh_host_ed25519_key.pub"
```

### ۱۲.۳ تست غیرتعاملی و وضعیت خروج

Bash:

```bash
ssh alice@server.example.com 'id && hostname'
echo "$?"
```

PowerShell، برای مقصد Linux:

```powershell
ssh alice@server.example.com 'id && hostname'
$LASTEXITCODE
```

برای مقصد Windows، Shell پیش‌فرض سرور ممکن است PowerShell یا `cmd.exe` باشد؛ command syntax را مطابق آن تنظیم کنید:

```powershell
ssh alice@windows-server 'whoami & hostname'
$LASTEXITCODE
```

### ۱۲.۴ معیار قبولی

- DNS به مقصد مورد انتظار می‌رسد؛
- TCP از شبکهٔ واقعی باز است؛
- نسخه و الگوریتم امن مذاکره می‌شود؛
- host fingerprint با مرجع مستقل برابر است؛
- user authentication با روش مورد انتظار موفق است؛
- فرمان با هویت صحیح اجرا می‌شود؛
- `sudo`/دسترسی برنامه فقط در صورت نیاز کار می‌کند؛
- لاگ سرور رویداد را با زمان و کاربر درست ثبت می‌کند؛
- نشست نامجاز از IP خارج از دامنه رد می‌شود.

## ۱۳. لاگ و عیب‌یابی

### ۱۳.۱ Linux

```bash
sudo journalctl -u ssh -u sshd --since "20 minutes ago"
sudo sshd -t
sudo sshd -T | grep -E '^(port|listenaddress|passwordauthentication|pubkeyauthentication)'
```

در توزیع بدون journald، فایل‌هایی مانند `/var/log/auth.log` یا `/var/log/secure` ممکن است استفاده شوند.

### ۱۳.۲ macOS

```bash
log show --last 20m --predicate 'process == "sshd"' --info
sudo /usr/sbin/sshd -t
```

### ۱۳.۳ Windows

```powershell
Get-WinEvent -LogName "OpenSSH/Operational" -MaxEvents 100 |
  Format-List TimeCreated, Id, LevelDisplayName, Message

Get-Service sshd
Get-NetTCPConnection -LocalPort 22 -ErrorAction SilentlyContinue
```

### ۱۳.۴ Debug موقت Server

در محیط آزمایش و روی پورت جدا:

```bash
sudo /usr/sbin/sshd -ddd -D -p 2222 -f /tmp/sshd_config.test
```

این process foreground است و لاگ حساس تولید می‌کند. آن را جایگزین service تولید نکنید، config و host key آزمایشی را امن کنید و پورت را عمومی باز نگذارید.

سمت Client:

```bash
ssh -vvv -p 2222 alice@server.example.com
```

معنی خطاهای رایج:

- `Connection timed out`: مسیر/فایروال/آدرس؛
- `Connection refused`: service گوش نمی‌دهد یا reject صریح؛
- `No matching ...`: شکست مذاکرهٔ الگوریتم؛
- `Host key verification failed`: اعتماد میزبان؛
- `Permission denied (publickey)`: کلید مجاز، ACL، حساب یا policy؛
- ورود موفق و خروج فوری: Shell، home، command اجباری یا startup script.

## ۱۴. به‌روزرسانی و بازگشت امن

### ۱۴.۱ به‌روزرسانی

Linux از package manager توزیع:

```bash
sudo apt update && sudo apt upgrade openssh-client openssh-server
```

یا:

```bash
sudo dnf upgrade openssh openssh-clients openssh-server
```

macOS OpenSSH سیستمی را با update رسمی macOS دریافت می‌کند. Windows Capability نیز از servicing رسمی Windows/سازوکار سازمانی به‌روز می‌شود. PuTTY را از منبع رسمی و با بررسی امضای ناشر دریافت کنید.

نسخهٔ upstream تنها معیار patch نیست؛ vendor ممکن است اصلاح امنیتی را backport کند بدون اینکه شمارهٔ اصلی جهش کند. advisory توزیع را بررسی کنید.

### ۱۴.۲ برنامهٔ بازگشت

پیش از تغییر:

```bash
sudo cp -a /etc/ssh/sshd_config "/etc/ssh/sshd_config.backup.$(date +%Y%m%d%H%M%S)"
```

فایل backup حاوی راز معمولاً نیست، اما می‌تواند اطلاعات زیرساخت داشته باشد. مجوز آن را حفظ کنید.

در PowerShell:

```powershell
$stamp = Get-Date -Format 'yyyyMMddHHmmss'
Copy-Item "C:\ProgramData\ssh\sshd_config" `
  "C:\ProgramData\ssh\sshd_config.backup.$stamp"
```

Rollback فقط کپی فایل نیست:

- Syntax نسخهٔ قبلی را با binary جدید بسنجید؛
- تغییر package، firewall، SELinux و ACL را ثبت کنید؛
- host key جدید را بی‌دلیل با backup قدیمی جایگزین نکنید؛
- پس از rollback نیز smoke test بگیرید.

## ۱۵. خطاهای رایج

1. **نصب Client به‌جای Server:** وجود `ssh` به معنای وجود `sshd` نیست.
2. **نام service اشتباه:** Debian معمولاً `ssh` و RHEL معمولاً `sshd` دارد.
3. **restart بدون `sshd -t`:** یک typo می‌تواند دسترسی بعدی را قطع کند.
4. **بستن نشست نخست زودهنگام:** خطای key، sudo یا firewall بعداً آشکار می‌شود.
5. **بازکردن پورت برای `Any`:** IP/VPN مدیریتی را محدود کنید.
6. **فرض بازشدن Cloud Firewall:** Rule میزبان Security Group را تغییر نمی‌دهد.
7. **تداخل چند `ssh.exe`:** PATH ممکن است Git، Windows یا ابزار دیگری را انتخاب کند.
8. **یکی‌دانستن Windows و WSL:** فایل، Agent، service و network مستقل‌اند.
9. **کپی private key روی Server:** فقط public key باید مجاز شود.
10. **ACL نامناسب Windows:** محتوا درست است ولی `sshd` آن را ناامن تشخیص می‌دهد.
11. **پذیرش host key بدون مقایسه:** Smoke test موفق فنی می‌شود ولی امنیت هویت شکست می‌خورد.
12. **غیرفعال‌کردن Password پیش از تست key:** خطر lockout واقعی دارد.
13. **فعال‌کردن الگوریتم قدیمی globally:** استثنای یک legacy host نباید همهٔ مقصدها را ضعیف کند.
14. **فرض نسخه از Banner:** backportهای vendor و patch level را از advisory/package metadata بررسی کنید.

## ۱۶. تمرین

1. روی سیستم خود مسیر همهٔ binaryهای `ssh` و نسخهٔ هرکدام را پیدا کنید.
2. Client و Server package را در توزیع آزمایشی جداگانه شناسایی کنید.
3. `sshd -T` را اجرا و پورت، روش‌های احراز هویت و مسیر host key را استخراج کنید.
4. Rule فایروال فقط برای subnet آزمایشی بسازید و از دو مبدأ مجاز/غیرمجاز تست کنید.
5. host fingerprint را روی کنسول Server بگیرید و در اتصال Client مقایسه کنید.
6. یک خطای عمدی در کپی config ایجاد کنید و با `sshd -t -f` بدون آسیب به service کشفش کنید.
7. روی Windows تفاوت `%USERPROFILE%\.ssh` و `%ProgramData%\ssh` را توضیح دهید.
8. اگر WSL دارید، خروجی `which ssh` داخل WSL و `Get-Command ssh -All` در Windows را مقایسه کنید.
9. یک Runbook کوتاه شامل backup، syntax test، reload/restart، smoke test و rollback بنویسید.
10. بررسی کنید PuTTY و OpenSSH اثرانگشت یک host key را با چه قالب نمایشی نشان می‌دهند و مقدار را درست تطبیق دهید.

## ۱۷. جمع‌بندی

نصب OpenSSH فقط افزودن package نیست. باید نقش Client/Server، binary واقعی، service manager، آدرس Listen، فایروال، ACL، مسیر تنظیمات و اعتماد به host key را یک زنجیره ببینید. روش حرفه‌ای همیشه با ثبت وضعیت و مسیر بازگشت آغاز می‌شود، با Syntax Test ادامه می‌یابد و تنها پس از Smoke Test از دستگاه دوم و بررسی لاگ پایان می‌گیرد.

### پیوندهای مجموعه

- [پیش‌نیازها و مبانی شبکه](01-prerequisites-and-network-foundations.md)
- [تاریخچه، معماری و پروتکل](02-ssh-history-architecture-and-protocol.md)
- [رمزنگاری و مدل اعتماد](03-cryptography-and-trust-model.md)
