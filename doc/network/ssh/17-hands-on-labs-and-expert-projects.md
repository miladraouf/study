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

# آزمایشگاه‌های عملی و پروژه‌های خبرهٔ SSH

این فصل یک مسیر عملی از صفر تا طراحی تولیدی برای **Secure Shell (پوستهٔ امن، SSH)** است. هدف، یادگیری با محیط ایزوله، ثبت شواهد، شکست کنترل‌شده و بازیابی امن است؛ نه اجرای آزمایش روی سامانهٔ واقعی.

مرجع سریع فرمان‌ها، مسیرها و چک‌لیست‌ها: [فصل ۱۸: مرجع فرمان‌ها، واژه‌نامه و چک‌لیست‌ها](./18-command-reference-glossary-and-checklists.md)

## قواعد ایمنی و قراردادهای مسیر

> **هشدار جدی:** هیچ ماشین آزمایشگاهی را مستقیم روی اینترنت یا شبکهٔ سازمانی در معرض دسترس قرار ندهید. از شبکهٔ `host-only` یا شبکهٔ داخلی Container استفاده کنید، هیچ Port Forward از Router نسازید و پورت `22` میزبان را Publish نکنید. کلید، گواهی و لاگ آزمایشگاه دادهٔ واقعی نیست و نباید در تولید استفاده شود.

- حداقل دو ماشین مجازی یا Container با نام‌های `client` و `server` بسازید؛ برای Bastion یک نمونهٔ `bastion` نیز اضافه می‌شود.
- نشانی‌های نمونه: `client=10.10.10.10`، `bastion=10.10.10.20` و `server=10.10.10.30`.
- شبکهٔ `server` در آزمایش Bastion باید فقط از `bastion` قابل دسترس باشد.
- حساب عادی `alice` برای کاربر، `ops` برای عملیات و `sftpguest` برای SFTP در نظر گرفته می‌شود.
- پیش از تغییر `sshd_config` یک نشست مدیریتی دوم باز نگه دارید و همیشه ابتدا `sshd -t` را اجرا کنید.
- در توزیع‌ها ممکن است سرویس `ssh` یا `sshd` و فایل تنظیمات `/etc/ssh/sshd_config` یا Drop-inهای `/etc/ssh/sshd_config.d/*.conf` باشد.
- فرمان‌های مدیریتی Linux با `sudo` نوشته شده‌اند. در Container فاقد systemd، `sshd -D -e` را در Foreground اجرا کنید.
- خروجی‌ها نمونه‌اند؛ Fingerprint، PID، پورت و نسخه در محیط شما متفاوت است.

### توپولوژی پیشنهادی

```text
Management host
   |
   +-- host-only 10.10.10.0/24
       |-- client   10.10.10.10
       |-- bastion  10.10.10.20
       `-- server   10.10.10.30

Advanced isolation:
client -- mgmt-net -- bastion -- private-net -- server
```

گزینه‌های ساخت:

1. **VM:** سه Ubuntu/Debian یا Rocky/Alma VM با Snapshot؛ گزینهٔ مناسب برای `systemd`، Firewall و Incident Drill.
2. **Container:** یک شبکهٔ Bridge داخلی و سه Container؛ سریع‌تر، ولی برای PAM، FIDO و رفتار کامل سرویس مناسب نیست.
3. **Windows Client:** قابلیت OpenSSH Client ویندوز یا PowerShell؛ سرور ترجیحاً VM لینوکسی باشد.

### خط مبنا و دفتر آزمایش

پیش از هر آزمایش Snapshot بگیرید و این شواهد را نگه دارید:

```bash
date -Is
ssh -V
sshd -V 2>&1 || true
ip addr
ip route
ss -lntp
sudo sshd -T | sort > baseline-sshd-effective.txt
```

---

## آزمایش ۱ — نصب و راه‌اندازی ایزوله

### هدف

نصب Client و Server، تشخیص نام سرویس و اثبات اینکه SSH فقط در شبکهٔ آزمایشگاه گوش می‌دهد.

### پیش‌نیاز

- دو VM در شبکهٔ Host-only و دسترسی Console.
- Snapshot و یک حساب دارای `sudo`.

### مراحل Linux

روی Client:

```bash
# Debian/Ubuntu
sudo apt update && sudo apt install -y openssh-client

# RHEL-family
sudo dnf install -y openssh-clients
ssh -V
```

روی Server:

```bash
# Debian/Ubuntu
sudo apt install -y openssh-server
sudo systemctl enable --now ssh

# RHEL-family
sudo dnf install -y openssh-server
sudo systemctl enable --now sshd

sudo sshd -t
sudo ss -lntp | grep ':22'
```

در Hypervisor بررسی کنید Adapter از نوع Bridged نباشد. در صورت پشتیبانی، Firewall را فقط برای Subnet آزمایشگاه باز کنید:

```bash
sudo ufw allow from 10.10.10.0/24 to any port 22 proto tcp
```

### نکتهٔ Windows

در PowerShell مدیریتی وضعیت Client را بررسی کنید:

```powershell
Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH.Client*'
Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
ssh -V
```

از Publish کردن پورت VM روی `0.0.0.0` خودداری کنید.

### انتظار خروجی

`ssh -V` نسخهٔ OpenSSH و `ss` یک Listener روی پورت ۲۲ نشان می‌دهد؛ از شبکه‌ای غیر از Host-only اتصال ممکن نیست.

### پاک‌سازی

در صورت پایان محیط، Rule موقت Firewall را حذف یا Snapshot را Restore کنید.

### سؤال تحلیلی

چرا NAT خروجی برای دریافت Update قابل قبول است، اما Bridged Adapter برای این آزمایش ریسک بیشتری دارد؟

### معیار موفقیت

- سرویس فعال و `sshd -t` بدون خروجی و Exit Code صفر است.
- فقط Client آزمایشگاهی به پورت ۲۲ دسترسی دارد.

---

## آزمایش ۲ — اتصال نخست و تأیید هویت میزبان

### هدف

شناخت **Host Key (کلید میزبان)**، Fingerprint و رفتار `known_hosts` بدون پذیرش کورکورانه.

### پیش‌نیاز

آزمایش ۱ و دسترسی Console به Server.

### مراحل Linux

روی Server Fingerprint را از کانال قابل اعتماد بخوانید:

```bash
sudo ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

روی Client اتصال بزنید و Fingerprint نمایش‌داده‌شده را دقیقاً مقایسه کنید:

```bash
ssh alice@10.10.10.30
ssh-keygen -F 10.10.10.30
ssh-keygen -lf ~/.ssh/known_hosts
```

برای آزمایش Strict Verification یک فایل مستقل بسازید:

```bash
ssh -o UserKnownHostsFile=./lab_known_hosts \
    -o StrictHostKeyChecking=yes alice@10.10.10.30
```

ابتدا باید شکست بخورد. سپس کلید تأییدشده را با یک کانال معتبر وارد کنید؛ `ssh-keyscan` فقط جمع‌آوری می‌کند و خودش هویت را اثبات نمی‌کند:

```bash
ssh-keyscan -H 10.10.10.30 > lab_known_hosts
ssh-keygen -lf lab_known_hosts
ssh -o UserKnownHostsFile=./lab_known_hosts \
    -o StrictHostKeyChecking=yes alice@10.10.10.30
```

### نکتهٔ Windows

فایل معمولاً در `$env:USERPROFILE\.ssh\known_hosts` است. فرمان‌های `ssh-keygen -F` و `ssh-keyscan` در OpenSSH ویندوز نیز قابل استفاده‌اند.

### انتظار خروجی

اتصال اول Prompt تأیید نشان می‌دهد؛ اتصال Strict پیش از ثبت کلید با `Host key verification failed` شکست می‌خورد و بعد از ثبت کلید درست موفق می‌شود.

### پاک‌سازی

```bash
rm -f ./lab_known_hosts
ssh-keygen -R 10.10.10.30
```

### سؤال تحلیلی

چرا انتقال Fingerprint در همان کانالی که احتمال حملهٔ Man-in-the-Middle دارد، تأیید مستقل محسوب نمی‌شود؟

### معیار موفقیت

Fingerprint از Console مقایسه و تغییر کلید بدون حذف کورکورانهٔ رکورد بررسی می‌شود.

---

## آزمایش ۳ — کلید کاربر و Agent

### هدف

ساخت **Key Pair (جفت‌کلید)** امن، نصب Public Key و استفادهٔ کنترل‌شده از `ssh-agent`.

### پیش‌نیاز

اتصال Password موقت و Home سالم برای `alice`.

### مراحل Linux

```bash
umask 077
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/id_ed25519_lab \
  -C "alice@ssh-lab-2026"
ssh-copy-id -i ~/.ssh/id_ed25519_lab.pub alice@10.10.10.30
ssh -i ~/.ssh/id_ed25519_lab -o IdentitiesOnly=yes alice@10.10.10.30
```

برای کلید Passphrase تعیین کنید. Agent را با عمر محدود به‌کار ببرید:

```bash
eval "$(ssh-agent -s)"
ssh-add -t 15m ~/.ssh/id_ed25519_lab
ssh-add -l
ssh alice@10.10.10.30
```

سمت Server:

```bash
namei -l /home/alice/.ssh/authorized_keys
chmod 700 /home/alice/.ssh
chmod 600 /home/alice/.ssh/authorized_keys
chown -R alice:alice /home/alice/.ssh
```

### نکتهٔ Windows

```powershell
ssh-keygen -t ed25519 -a 64 -f "$env:USERPROFILE\.ssh\id_ed25519_lab"
Get-Service ssh-agent
Start-Service ssh-agent
ssh-add "$env:USERPROFILE\.ssh\id_ed25519_lab"
```

در Windows ممکن است سرویس Agent غیرفعال باشد و فعال‌سازی آن Policy سازمانی بخواهد. محتوای فایل `.pub` را امن به `authorized_keys` اضافه کنید؛ `ssh-copy-id` معمولاً نصب نیست.

### انتظار خروجی

ورود با کلید انجام می‌شود، `ssh-add -l` Fingerprint کلید را نشان می‌دهد و پس از ۱۵ دقیقه کلید از Agent حذف می‌شود.

### پاک‌سازی

```bash
ssh-add -d ~/.ssh/id_ed25519_lab
ssh alice@10.10.10.30 \
  "sed -i '\|alice@ssh-lab-2026$|d' ~/.ssh/authorized_keys"
rm -f ~/.ssh/id_ed25519_lab ~/.ssh/id_ed25519_lab.pub
```

### سؤال تحلیلی

Passphrase چه تهدیدی را کاهش می‌دهد و چرا جایگزین مجوزهای فایل یا Rotation نیست؟

### معیار موفقیت

ورود بدون ارسال Private Key، با `IdentitiesOnly=yes` و Agent زمان‌دار موفق است.

---

## آزمایش ۴ — Alias و تقدم تنظیمات Client

### هدف

ساخت **Host Alias (نام مستعار میزبان)** و مشاهدهٔ تنظیم مؤثر.

### پیش‌نیاز

کلید آزمایش ۳ یا یک کلید جدید معتبر.

### مراحل Linux

فایل `~/.ssh/config`:

```sshconfig
Host lab-server
    HostName 10.10.10.30
    User alice
    Port 22
    IdentityFile ~/.ssh/id_ed25519_lab
    IdentitiesOnly yes
    StrictHostKeyChecking yes
    ServerAliveInterval 30
    ServerAliveCountMax 3

Host *
    HashKnownHosts yes
    AddKeysToAgent no
```

```bash
chmod 600 ~/.ssh/config
ssh -G lab-server | sort
ssh lab-server
```

توجه کنید در Client، «اولین مقدار به‌دست‌آمده» برای بسیاری از گزینه‌ها برنده است؛ Block اختصاصی را قبل از `Host *` قرار دهید.

### نکتهٔ Windows

همان Syntax در `$env:USERPROFILE\.ssh\config` کار می‌کند. از مسیرهایی مثل `C:/Users/name/.ssh/key` استفاده کنید و ACL فایل کلید را محدود نگه دارید.

### انتظار خروجی

`ssh -G` مقدار `hostname 10.10.10.30`، کاربر `alice` و Identity موردنظر را نشان می‌دهد.

### پاک‌سازی

Block مربوط به `lab-server` را حذف و Backup را Restore کنید.

### سؤال تحلیلی

قرار دادن `Host *` در ابتدای فایل چگونه ممکن است تنظیم اختصاصی بعدی را بی‌اثر کند؟

### معیار موفقیت

`ssh lab-server` بدون گزینهٔ اضافی به مقصد درست و با کلید درست متصل می‌شود.

---

## آزمایش ۵ — انتقال فایل با SCP، SFTP و Rsync

### هدف

انتقال، Resume، کنترل Integrity و اجتناب از تفسیر ناخواستهٔ مسیر.

### پیش‌نیاز

Alias فعال و فضای موقت روی Server.

### مراحل Linux

```bash
mkdir -p ~/ssh-lab-transfer
dd if=/dev/urandom of=~/ssh-lab-transfer/sample.bin bs=1M count=4
sha256sum ~/ssh-lab-transfer/sample.bin

scp ~/ssh-lab-transfer/sample.bin lab-server:/tmp/
sftp lab-server
```

در Prompt مربوط به SFTP:

```text
put ssh-lab-transfer/sample.bin /tmp/sample-sftp.bin
ls -l /tmp/sample-sftp.bin
get /tmp/sample-sftp.bin ssh-lab-transfer/roundtrip.bin
bye
```

برای مجموعهٔ بزرگ و Resume:

```bash
rsync -avP -e ssh ~/ssh-lab-transfer/ lab-server:/tmp/ssh-lab-transfer/
sha256sum ~/ssh-lab-transfer/sample.bin
ssh lab-server 'sha256sum /tmp/ssh-lab-transfer/sample.bin'
```

در OpenSSH جدید، `scp` به‌طور پیش‌فرض از SFTP استفاده می‌کند. فقط برای سامانهٔ Legacy و پس از ارزیابی، `scp -O` پروتکل قدیمی SCP را فعال می‌کند.

### نکتهٔ Windows

`scp.exe` و `sftp.exe` موجودند. مسیر دارای Space را Quote کنید:

```powershell
scp "$env:USERPROFILE\Documents\sample.bin" lab-server:/tmp/
```

### انتظار خروجی

Hash مبدأ، مقصد و فایل Round-trip یکسان است.

### پاک‌سازی

```bash
rm -rf ~/ssh-lab-transfer
ssh lab-server 'rm -rf /tmp/sample.bin /tmp/sample-sftp.bin /tmp/ssh-lab-transfer'
```

### سؤال تحلیلی

چرا موفقیت Exit Code انتقال، به‌تنهایی اثبات Integrity انتها‌به‌انتها نیست؟

### معیار موفقیت

هر سه روش آزموده و SHA-256 دو سمت برابر است.

---

## آزمایش ۶ — سه نوع Port Forwarding

### هدف

تمایز **Local Forwarding (تونل محلی)**، **Remote Forwarding (تونل معکوس)** و **Dynamic Forwarding (پراکسی پویا)**.

### پیش‌نیاز

یک HTTP Server آزمایشی روی Server و ابزار `curl`.

### مراحل Linux

روی Server:

```bash
mkdir -p /tmp/web && echo "ssh-lab-ok" > /tmp/web/index.html
cd /tmp/web && python3 -m http.server 8080 --bind 127.0.0.1
```

**Local (`-L`)**؛ پورت Client به سرویس Loopback سرور:

```bash
ssh -N -T -L 127.0.0.1:18080:127.0.0.1:8080 lab-server
curl http://127.0.0.1:18080/
```

**Remote (`-R`)**؛ یک سرویس Client را روی Loopback سرور عرضه کنید:

```bash
# روی client، در ترمینال اول
mkdir -p /tmp/client-web
echo client-side > /tmp/client-web/index.html
cd /tmp/client-web && python3 -m http.server 9090 --bind 127.0.0.1

# روی client، در ترمینال دوم
ssh -N -T -R 127.0.0.1:19090:127.0.0.1:9090 lab-server

# روی server
curl http://127.0.0.1:19090/
```

**Dynamic (`-D`)**؛ SOCKS Proxy محلی:

```bash
ssh -N -T -D 127.0.0.1:1080 lab-server
curl --proxy socks5h://127.0.0.1:1080 http://127.0.0.1:8080/
```

همیشه Bind Address را صریحاً `127.0.0.1` بگذارید. گزینهٔ `-g` یا `GatewayPorts yes` سطح دسترسی را گسترش می‌دهد و در آزمایش لازم نیست.

### نکتهٔ Windows

فرمان‌های `ssh -L/-R/-D` در PowerShell یکسان‌اند. برای دیدن Listener:

```powershell
Get-NetTCPConnection -State Listen | Where-Object LocalPort -in 18080,19090,1080
```

### انتظار خروجی

Local متن `ssh-lab-ok`، Remote متن `client-side` و Dynamic پاسخ سرویس Server را برمی‌گرداند.

### پاک‌سازی

نشست‌های Tunnel را با `Ctrl+C` ببندید و Processهای HTTP موقت را متوقف کنید.

### سؤال تحلیلی

در هر سه حالت، TCP Listener دقیقاً روی کدام ماشین ساخته می‌شود و اتصال خروجی از کدام سمت برقرار می‌گردد؟

### معیار موفقیت

هر سه جریان با `ss -lntp`/`Get-NetTCPConnection` مشاهده شده و هیچ Listener روی `0.0.0.0` نیست.

---

## آزمایش ۷ — Bastion و ProxyJump

### هدف

دسترسی به میزبان خصوصی فقط از طریق **Bastion Host (میزبان واسط سخت‌سازی‌شده)**، بدون کپی Private Key روی Bastion.

### پیش‌نیاز

سه VM و دو Subnet؛ Client نباید Route مستقیم به Server داشته باشد.

### مراحل Linux

فایل Client:

```sshconfig
Host lab-bastion
    HostName 10.10.10.20
    User ops
    IdentityFile ~/.ssh/id_ed25519_bastion
    IdentitiesOnly yes

Host lab-private
    HostName 172.20.0.30
    User alice
    IdentityFile ~/.ssh/id_ed25519_server
    IdentitiesOnly yes
    ProxyJump lab-bastion
```

```bash
ping -c 1 172.20.0.30 || true
ssh -vv lab-private
ssh -J ops@10.10.10.20 alice@172.20.0.30
```

روی Bastion، Forwarding را به مقصد لازم محدود کنید:

```sshconfig
Match User ops
    AllowTcpForwarding local
    PermitOpen 172.20.0.30:22
    X11Forwarding no
    PermitTunnel no
```

```bash
sudo sshd -t
sudo systemctl reload ssh || sudo systemctl reload sshd
```

از Agent Forwarding (`-A`) استفاده نکنید مگر مدل تهدید و Trust آن روشن باشد؛ ProxyJump به کپی کلید یا Forward کردن Agent نیاز ندارد.

### نکتهٔ Windows

OpenSSH جدید Windows از `-J` و `ProxyJump` پشتیبانی می‌کند. با `ssh -V` نسخه را بررسی کنید؛ در نسخهٔ قدیمی از `ProxyCommand ssh -W %h:%p lab-bastion` استفاده می‌شود.

### انتظار خروجی

اتصال مستقیم شکست و `ssh lab-private` موفق می‌شود؛ لاگ Verbose عبور از Bastion را نشان می‌دهد.

### پاک‌سازی

Ruleهای `Match` و Aliasها را حذف و Route/Firewall آزمایش را Restore کنید.

### سؤال تحلیلی

چرا قرار دادن Private Key سرور مقصد روی Bastion اصل جداسازی اعتماد را نقض می‌کند؟

### معیار موفقیت

Server از Client Route مستقیم ندارد، Bastion فقط مقصد `server:22` را Forward می‌کند و Private Key روی Bastion نیست.

---

## آزمایش ۸ — Hardening بدون Lockout

### هدف

سخت‌سازی مرحله‌ای **SSH Daemon (سرویس SSH، sshd)** با Validation، Canary Session و Rollback.

### پیش‌نیاز

Console، Snapshot، دو نشست مدیریتی باز و ورود Key-based تأییدشده.

### مراحل Linux

ابتدا تنظیم مؤثر و نسخه را ثبت کنید:

```bash
sudo sshd -T > /tmp/sshd-before.txt
sudo cp -a /etc/ssh/sshd_config /etc/ssh/sshd_config.bak
```

فایل `/etc/ssh/sshd_config.d/60-lab-hardening.conf`:

```sshconfig
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
MaxAuthTries 3
LoginGraceTime 30
AllowUsers alice ops
X11Forwarding no
AllowAgentForwarding no
PermitTunnel no
GatewayPorts no
LogLevel VERBOSE
ClientAliveInterval 300
ClientAliveCountMax 2
```

ترتیب امن:

```bash
sudo sshd -t
sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication|allowusers'
sudo systemctl reload ssh || sudo systemctl reload sshd
# نشست فعلی را نبندید؛ از ترمینال سوم:
ssh -o PreferredAuthentications=publickey lab-server true
```

اگر PAM/MFA دارید، خاموش کردن `KbdInteractiveAuthentication` ممکن است MFA را از کار بیندازد. تنظیم را با طراحی آزمایش ۹ هماهنگ کنید.

Rollback:

```bash
sudo rm -f /etc/ssh/sshd_config.d/60-lab-hardening.conf
sudo sshd -t
sudo systemctl reload ssh || sudo systemctl reload sshd
```

### نکتهٔ Windows

برای OpenSSH Server ویندوز، تنظیم معمولاً در `C:\ProgramData\ssh\sshd_config` است:

```powershell
sshd.exe -t
Restart-Service sshd
Get-WinEvent -LogName 'OpenSSH/Operational' -MaxEvents 20
```

پیش از Restart یک PowerShell محلی مدیریتی و یک نشست SSH باز نگه دارید.

### انتظار خروجی

ورود کلیدی کاربر مجاز برقرار، ورود Root/Password مسدود و فایل تنظیم بدون خطای Syntax است.

### پاک‌سازی

برای ادامهٔ آزمایش‌ها می‌توانید Hardening را نگه دارید؛ در غیر این صورت Drop-in را حذف و Reload کنید.

### سؤال تحلیلی

چرا `restart` از `reload` پرریسک‌تر است و چرا حتی `sshd -t` موفق تضمین نمی‌کند که کاربر مجاز باقی می‌ماند؟

### معیار موفقیت

Canary Login پیش و پس از Reload موفق، روش‌های ممنوع شکست و مسیر Rollback در کمتر از دو دقیقه اجرا می‌شود.

---

## آزمایش ۹ — MFA و کلید FIDO با گزینهٔ جایگزین

### هدف

افزودن **Multi-Factor Authentication (احراز هویت چندعاملی، MFA)** با FIDO2 و طراحی Recovery امن.

### پیش‌نیاز

OpenSSH دارای پشتیبانی `sk`، توکن FIDO2 یا روش جایگزین TOTP/PAM، و Console.

### مراحل Linux

گزینهٔ A، کلید سخت‌افزاری:

```bash
ssh-keygen -t ed25519-sk -O resident -O verify-required \
  -f ~/.ssh/id_ed25519_sk_lab -C "alice-fido-lab"
ssh-copy-id -i ~/.ssh/id_ed25519_sk_lab.pub lab-server
ssh -i ~/.ssh/id_ed25519_sk_lab -o IdentitiesOnly=yes lab-server
```

اگر الگوریتم Ed25519-SK پشتیبانی نشد:

```bash
ssh-keygen -t ecdsa-sk -O verify-required \
  -f ~/.ssh/id_ecdsa_sk_lab -C "alice-fido-fallback"
```

گزینهٔ B، ترکیب Public Key و PAM/TOTP؛ نام ماژول و تنظیم PAM وابسته به توزیع است. پس از نصب Authenticator آزمایشگاهی:

```sshconfig
UsePAM yes
PubkeyAuthentication yes
KbdInteractiveAuthentication yes
PasswordAuthentication no
AuthenticationMethods publickey,keyboard-interactive:pam
```

```bash
sudo sshd -t
sudo systemctl reload ssh || sudo systemctl reload sshd
ssh -o PreferredAuthentications=publickey,keyboard-interactive lab-server
```

برای Recovery، یک کلید اضطراری آفلاین با مالکیت دو نفره، تاریخ انقضا و لاگ استفاده تعریف کنید؛ هرگز با فعال‌کردن Password عمومی «Fallback» نسازید.

### نکتهٔ Windows

پشتیبانی FIDO در Buildهای Windows OpenSSH متفاوت است. `ssh -Q key | Select-String sk-` را بررسی کنید. اگر وجود ندارد، از WSL دارای `libfido2` و دسترسی USB یا TOTP سمت Server استفاده کنید.

### انتظار خروجی

FIDO حضور/تأیید کاربر می‌خواهد؛ در حالت ترکیبی، داشتن کلید به‌تنهایی کافی نیست و Challenge دوم ظاهر می‌شود.

### پاک‌سازی

کلید آزمایش را از `authorized_keys` حذف، TOTP Secret را با روش امن باطل و تنظیم `AuthenticationMethods` را فقط پس از بازگرداندن روش معتبر دیگر حذف کنید.

### سؤال تحلیلی

تفاوت «دو کلید عمومی» با «دو عامل» چیست و PIN توکن چه نقشی دارد؟

### معیار موفقیت

ورود با دو شرط طراحی‌شده موفق، با حذف هر عامل شکست، و Recovery بدون بازکردن Password عمومی مستند است.

---

## آزمایش ۱۰ — CA و گواهی کاربر OpenSSH

### هدف

راه‌اندازی **Certificate Authority (مرجع صدور گواهی، CA)** برای User Certificate کوتاه‌عمر.

### پیش‌نیاز

یک VM آفلاین یا Directory محافظت‌شده برای CA؛ عدم استفاده از کلید CA در Host مقصد.

### مراحل Linux

روی CA:

```bash
umask 077
ssh-keygen -t ed25519 -f user_ca -C "SSH User CA Lab"
ssh-keygen -lf user_ca.pub
```

Public Key مربوط به CA را روی Server در `/etc/ssh/user_ca.pub` قرار دهید:

```sshconfig
TrustedUserCAKeys /etc/ssh/user_ca.pub
```

```bash
sudo chown root:root /etc/ssh/user_ca.pub
sudo chmod 644 /etc/ssh/user_ca.pub
sudo sshd -t
sudo systemctl reload ssh || sudo systemctl reload sshd
```

روی Client یک کلید User بسازید و فقط Public Key را برای امضا به CA بدهید:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_alice_cert -C alice
```

روی CA، Certificate با Principal و عمر محدود صادر کنید:

```bash
ssh-keygen -s user_ca -I alice-ticket-1042 \
  -n alice -V -5m:+30m -z 1001 id_alice_cert.pub
ssh-keygen -L -f id_alice_cert-cert.pub
```

فایل Certificate را کنار Private Key Client قرار دهید:

```bash
ssh -i ~/.ssh/id_alice_cert \
  -o CertificateFile=~/.ssh/id_alice_cert-cert.pub lab-server
```

### نکتهٔ Windows

فرمان `ssh-keygen -s/-L` مشابه است. Private Key مربوط به CA را روی Windows Client روزمره نگه ندارید؛ فقط Certificate صادرشده را به `%USERPROFILE%\.ssh` منتقل کنید.

### انتظار خروجی

`ssh-keygen -L` شناسه، Serial، Principal=`alice` و بازهٔ اعتبار را نشان می‌دهد و Server بدون رکورد کلید Alice در `authorized_keys` گواهی را می‌پذیرد.

### پاک‌سازی

Drop-in اعتماد به CA را در پایان حذف کنید یا Snapshot را Restore کنید؛ Private Key مربوط به CA آزمایشگاه را امن نابود کنید.

### سؤال تحلیلی

چرا Backdate پنج‌دقیقه‌ای (`-5m`) مفید است و چه چیزی جایگزین همگام‌سازی زمان نمی‌شود؟

### معیار موفقیت

گواهی معتبر متصل، گواهی منقضی یا Principal اشتباه رد، و CA Private Key روی Server وجود ندارد.

---

## آزمایش ۱۱ — گواهی Host و حذف TOFU

### هدف

اعتماد به Host Certificate به‌جای **Trust On First Use (اعتماد در اولین استفاده، TOFU)**.

### پیش‌نیاز

CA مستقل Host و دسترسی Root به Server.

### مراحل Linux

روی CA:

```bash
ssh-keygen -t ed25519 -f host_ca -C "SSH Host CA Lab"
ssh-keygen -s host_ca -I server-2026 \
  -h -n lab-server,10.10.10.30 -V -5m:+52w -z 2001 \
  ssh_host_ed25519_key.pub
```

Certificate را در `/etc/ssh/ssh_host_ed25519_key-cert.pub` نصب و معرفی کنید:

```sshconfig
HostKey /etc/ssh/ssh_host_ed25519_key
HostCertificate /etc/ssh/ssh_host_ed25519_key-cert.pub
```

روی Client، Public Key مربوط به Host CA:

```text
@cert-authority lab-server,10.10.10.30 ssh-ed25519 AAAAC3... comment
```

آن را در `~/.ssh/known_hosts` قرار دهید:

```bash
sudo sshd -t
ssh-keygen -L -f /etc/ssh/ssh_host_ed25519_key-cert.pub
ssh -vv lab-server
```

### نکتهٔ Windows

خط `@cert-authority` در `%USERPROFILE%\.ssh\known_hosts` پشتیبانی می‌شود. مراقب CRLF و شکسته‌شدن خط بلند کلید باشید.

### انتظار خروجی

Client لاگ `Server host certificate` و CA مورد اعتماد را نشان می‌دهد و برای Host جدید دارای Certificate معتبر Prompt نمی‌دهد.

### پاک‌سازی

خط `@cert-authority` و `HostCertificate` آزمایش را حذف، `sshd -t` و Reload کنید.

### سؤال تحلیلی

چرا User CA و Host CA بهتر است کلیدهای مستقل داشته باشند؟

### معیار موفقیت

نام موجود در Principal پذیرفته و همان Certificate برای نامی خارج از Principal رد می‌شود.

---

## آزمایش ۱۲ — ابطال با KRL

### هدف

ساخت **Key Revocation List (فهرست ابطال کلید، KRL)** و ابطال Certificate بر اساس Serial یا کلید.

### پیش‌نیاز

Certificateهای آزمایش ۱۰ و کلید Public مربوط به CA.

### مراحل Linux

KRL اولیه:

```bash
ssh-keygen -k -f revoked.krl -s user_ca.pub \
  id_alice_cert-cert.pub
ssh-keygen -Q -f revoked.krl id_alice_cert-cert.pub
echo $?
```

فایل را روی Server در `/etc/ssh/revoked.krl` نصب کنید:

```sshconfig
RevokedKeys /etc/ssh/revoked.krl
```

```bash
sudo chown root:root /etc/ssh/revoked.krl
sudo chmod 644 /etc/ssh/revoked.krl
sudo sshd -t
sudo systemctl reload ssh || sudo systemctl reload sshd
```

ورود با Certificate باطل‌شده را امتحان کنید و لاگ را ببینید:

```bash
ssh -i ~/.ssh/id_alice_cert \
  -o CertificateFile=~/.ssh/id_alice_cert-cert.pub lab-server
sudo journalctl -u ssh -u sshd --since "5 min ago"
```

### نکتهٔ Windows

`ssh-keygen -k/-Q` در نسخه‌های جدید موجود است. برای OpenSSH Server ویندوز، مسیر KRL را در `C:\ProgramData\ssh` و ACL را فقط برای Administrators/SYSTEM قابل‌نوشتن کنید.

### انتظار خروجی

Query فایل KRL کلید را `REVOKED` اعلام و Server ورود را رد می‌کند.

### پاک‌سازی

فقط در محیط آزمایش `RevokedKeys` را حذف کنید. در تولید، KRL را حذف نکنید؛ نسخهٔ جدید و اتمیک جایگزین کنید.

### سؤال تحلیلی

مزیت Certificate کوتاه‌عمر نسبت به اتکای کامل به انتشار فوری KRL چیست؟

### معیار موفقیت

Certificate قبل از KRL پذیرفته و پس از نصب همان KRL رد می‌شود؛ کلید دیگری بدون ابطال همچنان کار می‌کند.

---

## آزمایش ۱۳ — SFTP محدودشده و Chroot

### هدف

ساخت **Restricted SFTP (انتقال فایل محدود)** بدون Shell و بدون خروج از Chroot.

### پیش‌نیاز

یک Disk آزمایشگاهی و حساب جداگانه.

### مراحل Linux

```bash
sudo groupadd -f sftp-only
sudo useradd -m -G sftp-only -s /usr/sbin/nologin sftpguest
sudo passwd sftpguest
sudo mkdir -p /srv/sftp/sftpguest/upload
sudo chown root:root /srv/sftp/sftpguest
sudo chmod 755 /srv/sftp/sftpguest
sudo chown sftpguest:sftp-only /srv/sftp/sftpguest/upload
```

تنظیم Server:

```sshconfig
Subsystem sftp internal-sftp

Match Group sftp-only
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    PasswordAuthentication no
    PubkeyAuthentication yes
    AllowTcpForwarding no
    AllowAgentForwarding no
    X11Forwarding no
    PermitTunnel no
```

Public Key را در مسیری خارج از Chroot و با `AuthorizedKeysFile` مناسب مدیریت کنید، مثلاً:

```sshconfig
AuthorizedKeysFile /etc/ssh/authorized_keys/%u
```

```bash
sudo install -d -m 755 /etc/ssh/authorized_keys
sudo install -o root -g root -m 644 sftpguest.pub \
  /etc/ssh/authorized_keys/sftpguest
sudo sshd -t
sudo systemctl reload ssh || sudo systemctl reload sshd
sftp sftpguest@10.10.10.30
ssh sftpguest@10.10.10.30
```

### نکتهٔ Windows

Windows Client با `sftp` متصل می‌شود. Chroot و مالکیت Unix را روی Linux Server اجرا کنید؛ OpenSSH Server ویندوز semantics متفاوتی برای ACL و `ChrootDirectory` دارد و باید جداگانه آزموده شود.

### انتظار خروجی

SFTP در `/` مجازی وارد می‌شود، نوشتن در `/upload` ممکن است، تغییر فایل Root Chroot ممکن نیست و Shell شکست می‌خورد.

### پاک‌سازی

```bash
sudo userdel -r sftpguest
sudo groupdel sftp-only
sudo rm -rf /srv/sftp/sftpguest /etc/ssh/authorized_keys/sftpguest
```

Block `Match` را حذف، Validate و Reload کنید.

### سؤال تحلیلی

چرا Directory ریشهٔ Chroot نباید برای کاربر قابل‌نوشتن باشد؟

### معیار موفقیت

فقط SFTP مجاز، Traversal با `..` ناموفق و هیچ Forwarding یا Shell قابل استفاده نیست.

---

## آزمایش ۱۴ — Automation امن و غیرتعاملی

### هدف

اجرای Job خودکار با Least Privilege، Host Verification قطعی و Failure شفاف.

### پیش‌نیاز

Service Account، کلید اختصاصی Job و Command محدود.

### مراحل Linux

روی Server یک Wrapper متعلق به Root بسازید:

```bash
sudo install -o root -g root -m 755 /dev/stdin /usr/local/sbin/backup-receive <<'EOF'
#!/bin/sh
set -eu
exec /usr/bin/logger -t ssh-backup -- "backup invoked by ${USER:-unknown}"
EOF
```

در `authorized_keys` حساب Automation:

```text
restrict,command="/usr/local/sbin/backup-receive" ssh-ed25519 AAAAC3... backup-job
```

Host Key تأییدشده را از کانال امن در فایل اختصاصی CI قرار دهید:

```bash
ssh -o BatchMode=yes \
    -o StrictHostKeyChecking=yes \
    -o UserKnownHostsFile=/etc/backup/known_hosts \
    -o ConnectTimeout=10 \
    backup@10.10.10.30
rc=$?
printf 'ssh exit=%s\n' "$rc"
exit "$rc"
```

Secret را در Log چاپ نکنید، `StrictHostKeyChecking=no` به‌کار نبرید و Agent اشتراکی Runner را Forward نکنید.

### نکتهٔ Windows

در Task Scheduler از حساب Service محدود، فایل `known_hosts` اختصاصی و `-o BatchMode=yes` استفاده کنید. Exit Code در `$LASTEXITCODE` است:

```powershell
ssh -o BatchMode=yes backup@lab-server
if ($LASTEXITCODE -ne 0) { throw "SSH failed: $LASTEXITCODE" }
```

### انتظار خروجی

فقط Wrapper اجرا می‌شود؛ Shell، PTY و Forwarding به دلیل `restrict` رد می‌شوند و Log ثبت می‌گردد.

### پاک‌سازی

رکورد `authorized_keys`، کلید Job، Wrapper و فایل `known_hosts` مخصوص Lab را حذف کنید.

### سؤال تحلیلی

چرا کلید بدون Passphrase در Automation فقط با محدودیت Command، مقصد، Permission، Rotation و Secret Store قابل دفاع است؟

### معیار موفقیت

Job در حالت `BatchMode` موفق، تغییر Host Key باعث Failure قطعی و هر Command دلخواه به Wrapper تبدیل می‌شود.

---

## آزمایش ۱۵ — تزریق故障 و عیب‌یابی لایه‌ای

### هدف

تمرین **Fault Injection (تزریق故障/خرابی کنترل‌شده)** و تفکیک DNS، Network، Host Verification، Authentication و Session.

### پیش‌نیاز

Snapshot و دسترسی Console. هر Fault را جداگانه اعمال و سپس بازگردانید.

### مراحل Linux

خط مبنا:

```bash
ssh -vvv -o ConnectTimeout=5 lab-server true
```

Faultهای کنترل‌شده:

1. **نام اشتباه:** `HostName lab-server.invalid`؛ انتظار `Could not resolve hostname`.
2. **پورت اشتباه:** `-p 2222`؛ انتظار `Connection refused` یا Timeout.
3. **Firewall Drop:** فقط از Console و با Rule زمان‌دار؛ انتظار Timeout.
4. **Host Key تغییرکرده:** Snapshot یک Server دیگر را با همان IP بالا بیاورید؛ انتظار هشدار بزرگ و توقف.
5. **Permission خراب Client:** `chmod 644 private_key`؛ انتظار `UNPROTECTED PRIVATE KEY FILE`.
6. **Permission خراب Server:** `chmod 777 ~/.ssh`؛ بسته به `StrictModes` انتظار رد Public Key.
7. **کلید بیش از حد Agent:** انتظار `Too many authentication failures`؛ با `IdentitiesOnly=yes` اصلاح کنید.
8. **Algorithm Legacy:** فقط در Lab یک Algorithm منسوخ را حذف/درخواست کنید و خطای Negotiation را ثبت کنید.
9. **Disk Full/Quota:** آپلود SFTP به Filesystem کوچک؛ انتظار Failure انتقال.
10. **Command Exit:** `ssh lab-server 'exit 42'; echo $?`؛ انتظار ۴۲.

برای شواهد Server:

```bash
sudo journalctl -u ssh -u sshd --since "10 min ago"
sudo tail -n 100 /var/log/auth.log 2>/dev/null || true
sudo sshd -T
```

### نکتهٔ Windows

از `Resolve-DnsName`، `Test-NetConnection lab-server -Port 22` و `ssh -vvv` استفاده کنید. ACL کلید را با `icacls` بررسی کنید؛ Permissionهای POSIX عیناً قابل قیاس نیستند.

### انتظار خروجی

هر Fault یک Signature قابل تکرار دارد و راه‌حل فقط همان لایه را تغییر می‌دهد؛ برای Host Key mismatch هرگز خودکار `known_hosts` پاک نمی‌شود.

### پاک‌سازی

پس از هر مورد، Snapshot/Config/Permission را Restore و اتصال خط مبنا را دوباره اجرا کنید. Rule Firewall زمان‌دار باشد تا Lockout دائمی نشود.

### سؤال تحلیلی

فرق `Connection refused`، Timeout و `Permission denied (publickey)` دربارهٔ لایهٔ شکست چیست؟

### معیار موفقیت

برای هر ده Fault: فرضیه، شاهد Client، شاهد Server، اصلاح حداقلی و آزمون Regression ثبت شده است.

---

## آزمایش ۱۶ — مانور رخداد کلید سرقت‌شده

### هدف

اجرای **Incident Response (پاسخ‌گویی به رخداد)** برای افشای Private Key بدون تخریب شواهد.

### پیش‌نیاز

کلید قربانی آزمایشگاهی، لاگ متمرکز یا محلی، ساعت همگام و نقش‌های Incident Commander/Operator/Observer.

### مراحل Linux

سناریو: Fingerprint کلید `alice` افشاشده و یک ورود ناشناس دیده شده است.

1. زمان کشف، Reporter، Scope و Fingerprint را ثبت کنید.
2. نشست‌ها و لاگ را بدون تغییر اصل شواهد Capture کنید:

```bash
date -Is
w
ss -tnp | grep ':22'
sudo journalctl -u ssh -u sshd --since "2 hours ago" \
  --output=short-iso > /root/ssh-incident.log
sha256sum /root/ssh-incident.log
```

3. کلید را بر اساس Fingerprint پیدا کنید:

```bash
ssh-keygen -lf /home/alice/.ssh/authorized_keys
```

4. Containment: همان رکورد را حذف یا در KRL ابطال کنید؛ حساب را فقط اگر Scope توجیه می‌کند Lock کنید.
5. نشست مشکوک را پس از ثبت شواهد Terminate کنید.
6. کلید جدید روی دستگاه سالم بسازید؛ Credential وابسته و Tokenهای قابل دسترس را Rotate کنید.
7. Persistence را بررسی کنید: `authorized_keys`، `sudoers`، Cron، systemd، Shell profile و حساب‌های جدید.
8. Timeline، Root Cause، Blast Radius و اقدامات بلندمدت را بنویسید.

اگر Host Private Key افشا شد، تمام Host Keyهای آسیب‌دیده را Rotate، Known-host/Host Certificate را از کانال معتبر توزیع و احتمال MITM را ارزیابی کنید.

### نکتهٔ Windows

لاگ `OpenSSH/Operational`، Event Time و Active Connectionها را Export کنید:

```powershell
Get-WinEvent -LogName 'OpenSSH/Operational' -MaxEvents 200 |
  Export-Csv .\openssh-incident.csv -NoTypeInformation
Get-FileHash .\openssh-incident.csv -Algorithm SHA256
```

### انتظار خروجی

کلید افشاشده دیگر ورود نمی‌کند، کلید سالم طبق Change کنترل‌شده کار می‌کند و شواهد دارای Hash و Timeline هستند.

### پاک‌سازی

محیط را به Snapshot پیش از Drill برگردانید؛ شواهد مصنوعی را با برچسب Training نگه دارید یا طبق Policy حذف کنید.

### سؤال تحلیلی

چرا حذف سریع همهٔ لاگ‌ها و بازسازی فوری Server می‌تواند پاسخ‌گویی را ضعیف کند؟

### معیار موفقیت

زمان تشخیص تا Containment اندازه‌گیری، Scope مستدل، Recovery آزموده و Action Item دارای مالک و موعد است.

---

## پروژهٔ نهایی — طراحی تولیدی Capstone

### هدف

طراحی و اثبات یک سرویس SSH تولیدی برای تیم عملیات و تبادل فایل، با Zero Trust نسبی، Certificate کوتاه‌عمر، Bastion محدود، SFTP ایزوله و پاسخ‌گویی به رخداد.

### پیش‌نیاز

تکمیل آزمایش‌های ۱ تا ۱۶، حداقل سه VM، یک CA آفلاین آزمایشگاهی، Log Collector و Git Repository جداگانه برای Configuration غیرمحرمانه.

### صورت مسئله

سازمان فرضی ۲۰ Administrator، پنج Job خودکار و سه Partner SFTP دارد:

- Serverهای خصوصی Route مستقیم از Laptop ندارند.
- دسترسی Human با User Certificate حداکثر ۸ ساعته و MFA انجام می‌شود.
- Bastion Shell عمومی ندارد و Forwarding را به Inventory مجاز محدود می‌کند.
- Hostها Host Certificate دارند.
- Partnerها فقط SFTP و Directory جدا دارند.
- Jobها Command محدود، Key مستقل و Rotation سه‌ماهه دارند.
- Log احراز هویت، صدور Certificate و تغییر Configuration متمرکز است.
- RTO دسترسی اضطراری ۳۰ دقیقه و هدف ابطال Credential حداکثر ۱۵ دقیقه است.

### مراحل Linux

#### ۱. Threat Model و جریان اعتماد

دارایی‌ها، Actorها، Trust Boundaryها و تهدیدهای MITM، Credential Theft، Bastion Compromise، CA Compromise، Insider و Supply-chain را ثبت کنید. تصمیم دهید چه چیزی در صورت قطع CA یا MFA باید Fail-closed باشد.

#### ۲. معماری شبکه

```text
Admin workstation
   |  user cert + MFA
   v
Bastion pair (DMZ/mgmt)
   |  PermitOpen inventory:22
   v
Private SSH hosts

Partner -> dedicated SFTP endpoint -> per-partner chroot/storage
Offline CA -> audited issuance service -> short-lived certificates
All nodes -> append-only central logs
```

Security Groupها را Default-deny کنید. SSH مقصد فقط Bastionها، SSH Bastion فقط Subnet مدیریتی/VPN و SFTP فقط IPهای Partner را بپذیرد.

#### ۳. هویت و Certificate

- User CA و Host CA جدا، ترجیحاً Hardware-backed.
- Principalها Role-based، نه ایمیل آزاد.
- Serial یکتا، `Key ID` شامل Ticket و Subject، عمر کوتاه و Clock Monitoring.
- KRL با انتشار اتمیک، Health Check و آزمون ابطال.
- Break-glass دو نفره، آفلاین، زمان‌دار و Alert فوری.

#### ۴. Baseline پیکربندی

```sshconfig
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
TrustedUserCAKeys /etc/ssh/user_ca.pub
RevokedKeys /etc/ssh/revoked.krl
AllowGroups ssh-admins
MaxAuthTries 3
LoginGraceTime 30
X11Forwarding no
AllowAgentForwarding no
PermitTunnel no
GatewayPorts no
LogLevel VERBOSE
```

استثناها را با `Match` محدود، مستند و دارای Expiry کنید. خروجی `sshd -T -C user=...,host=...,addr=...` را در CI بررسی کنید.

#### ۵. Availability و تغییر امن

- دو Bastion در Failure Domain جدا، DNS/Load-balancing با حفظ Host Verification.
- Canary Deployment: Validate، Deploy یک Node، Synthetic Login، سپس Rollout.
- اتصال Console/Out-of-band و Rollback خودکار.
- Backup رمزگذاری‌شده از Config، CA Public Key، KRL و Inventory؛ نه Private Key کاربر.

#### ۶. Observability

رویدادهای لازم: موفق/ناموفق بودن ورود، Principal، Certificate Serial/Key ID، Source IP، تغییر Config، صدور/ابطال، اجرای Break-glass و SFTP Audit. Alertها را برای Surge شکست، Impossible Travel، Principal حساس، Key منقضی‌نشدهٔ غیرعادی و تغییر Host Key طراحی کنید.

#### ۷. آزمون پذیرش

```bash
sudo sshd -t
sudo sshd -T -C user=alice,host=prod-01,addr=10.10.10.10
ssh -G prod-via-bastion
ssh -vv prod-via-bastion true
ssh-keygen -L -f user-cert.pub
ssh-keygen -Q -f /etc/ssh/revoked.krl user-cert.pub
```

آزمون‌های منفی:

- Password، Root، Certificate منقضی، Principal غلط و KRL باطل‌شده رد شوند.
- اتصال مستقیم و Forward مقصد غیرمجاز رد شود.
- SFTP Partner نتواند Shell، Path همسایه یا Tunnel بگیرد.
- خرابی یک Bastion دسترسی مجاز را طبق RTO حفظ کند.
- تغییر Host Key غیرمنتظره Client را متوقف کند.

### نکتهٔ Windows

Clientهای Windows را با `%USERPROFILE%\.ssh\config`، Host CA سازمانی، FIDO سازگار یا روش MFA تأییدشده و Log جمع‌آوری‌شده مدیریت کنید. برای Server ویندوز، قابلیت هر Directive، ACL فایل‌های `C:\ProgramData\ssh` و Event Forwarding را جداگانه در Matrix سازگاری ثبت کنید.

### انتظار خروجی

بستهٔ تحویل شامل Diagram، Threat Model، Inventory، Baseline، Exception Register، Runbook صدور/ابطال، KRL Pipeline، SFTP Design، Dashboard/Alert، Change/Rollback Plan و گزارش آزمون مثبت/منفی است.

### پاک‌سازی

تمام Certificateها و کلیدهای CA آزمایشگاهی را باطل/نابود، Secretهای CI را حذف، شبکه‌ها را Destroy و Logهای Training را طبق Policy پاک کنید. اثبات کنید هیچ پورت Published یا Rule موقت باقی نمانده است.

### سؤال تحلیلی

اگر Bastion، CA Issuer و Log Collector هرکدام جداگانه از دسترس خارج یا Compromise شوند، کنترل پیشگیرانه، آشکارساز و بازیابی شما چیست؟

### معیار موفقیت

- هیچ Password یا Root Login وجود ندارد و تمام Trust Pathها مستندند.
- User Certificate کوتاه‌عمر، Host Certificate و KRL عملاً آزموده شده‌اند.
- Least Privilege برای Human، Automation و Partner متفاوت است.
- Lockout و Rollback Drill در RTO انجام شده است.
- Incident Drill با ابطال زیر ۱۵ دقیقه و شواهد قابل ممیزی کامل شده است.
- یک Reviewer مستقل با استفاده از [چک‌لیست‌های فصل ۱۸](./18-command-reference-glossary-and-checklists.md#چکلیست-استقرار-امن) طراحی را تأیید می‌کند.

---

## الگوی گزارش هر آزمایش

```text
Lab:
Date / Operator:
Environment and snapshot:
Objective:
Commands executed:
Expected result:
Actual result:
Client evidence:
Server evidence:
Failure injected:
Root cause:
Cleanup performed:
Security observation:
Success criteria: PASS / FAIL
Reviewer:
```

## مسیر پیشنهادی پیشرفت

- **مقدماتی:** آزمایش‌های ۱ تا ۵؛ اتصال صحیح، هویت میزبان، کلید و انتقال.
- **میانی:** آزمایش‌های ۶ تا ۹؛ Tunnel، Bastion، Hardening و MFA.
- **پیشرفته:** آزمایش‌های ۱۰ تا ۱۴؛ CA، Certificate، KRL، SFTP و Automation.
- **خبره:** آزمایش‌های ۱۵ و ۱۶ و پروژهٔ نهایی؛ Fault، Incident و طراحی تولیدی.

برای مرور Optionها، Exit Statusها، مسیر فایل‌ها، Decision Tree و واژه‌نامه به [مرجع سریع SSH](./18-command-reference-glossary-and-checklists.md) بروید.
