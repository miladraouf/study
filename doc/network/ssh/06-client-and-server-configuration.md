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

# ۰۶ — پیکربندی کلاینت و سرور SSH

این فصل دو خانوادهٔ فایل را جدا می‌کند: `ssh_config` رفتار برنامهٔ کلاینت `ssh` را تعیین می‌کند و `sshd_config` رفتار daemon یا **Daemon (فرایند خدمت‌رسان پس‌زمینه)** سرور `sshd` را. مشابه‌بودن نام directiveها نباید باعث جابه‌جایی آن‌ها شود.

## اهداف یادگیری

- مسیر، ساختار و **Precedence (ترتیب تقدم)** تنظیمات کلاینت و سرور را بشناسید.
- از `Include`، بلوک `Host` و بلوک `Match` درست استفاده کنید.
- تنظیمات مؤثر را پیش از اتصال یا reload آزمایش کنید.
- directiveهای پرکاربرد را با defaultهای صریح و امن تنظیم کنید.
- تغییر سرور را بدون قطع دسترسی مدیریتی اعمال کنید.

## فهرست

1. [نقشهٔ فایل‌ها و تفاوت دو سمت](#نقشهٔ-فایل‌ها-و-تفاوت-دو-سمت)
2. [ترتیب تقدم در کلاینت](#ترتیب-تقدم-در-کلاینت)
3. [ساختار ssh_config](#ساختار-ssh_config)
4. [ساختار و تقدم sshd_config](#ساختار-و-تقدم-sshd_config)
5. [directiveهای مهم کلاینت](#directiveهای-مهم-کلاینت)
6. [directiveهای مهم سرور](#directiveهای-مهم-سرور)
7. [آزمون، reload و rollback](#آزمون-reload-و-rollback)
8. [سناریوی عملی](#سناریوی-عملی)
9. [خطاهای رایج](#خطاهای-رایج)
10. [چک‌لیست](#چک‌لیست)
11. [تمرین](#تمرین)
12. [جمع‌بندی](#جمع‌بندی)

## نقشهٔ فایل‌ها و تفاوت دو سمت

### کلاینت

مسیرهای معمول:

```text
Linux/macOS user:   ~/.ssh/config
Linux system-wide:  /etc/ssh/ssh_config
macOS system-wide:  /etc/ssh/ssh_config
Windows user:       %USERPROFILE%\.ssh\config
Windows system:     %PROGRAMDATA%\ssh\ssh_config
```

فایل کاربر باید فقط برای مالک قابل ویرایش باشد:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/config
```

```powershell
$config = "$HOME\.ssh\config"
icacls $config /inheritance:r
icacls $config /grant:r "${env:USERNAME}:(R,W)"
```

ACL در Windows وابسته به domain و زبان سیستم است؛ نتیجه را با `icacls $config` بازبینی کنید.

### سرور

مسیر معمول:

```text
Linux/macOS OpenSSH: /etc/ssh/sshd_config
Windows OpenSSH:     %PROGRAMDATA%\ssh\sshd_config
```

توزیع‌ها ممکن است drop-inهایی مانند `/etc/ssh/sshd_config.d/*.conf` داشته باشند. فرمان‌های `sshd -T` و واحد systemd مرجع رفتار نصب واقعی‌اند.

`ssh_config` نمی‌تواند سرور را مجبور به پذیرش الگوریتم یا روش احراز هویت کند؛ فقط پیشنهاد کلاینت را می‌سازد. `sshd_config` سیاست نهایی سرویس ورودی است. نتیجهٔ مذاکره باید در اشتراک توانمندی‌های دو سمت باشد.

## ترتیب تقدم در کلاینت

OpenSSH کلاینت منابع را معمولاً به این ترتیب پردازش می‌کند:

1. گزینه‌های خط فرمان
2. فایل کاربر `~/.ssh/config`
3. فایل سراسری `/etc/ssh/ssh_config`

قاعدهٔ مهم: برای بیشتر گزینه‌ها **اولین مقدار به‌دست‌آمده برنده است**. بنابراین بلوک‌های خاص باید پیش از default عمومی `Host *` قرار گیرند:

```sshconfig
Host prod-app
    HostName app.example.com
    User deploy
    Port 2222

Host *
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

این رفتار با تصور رایج «آخرین مقدار override می‌کند» فرق دارد. تنظیم مؤثر را ببینید:

```bash
ssh -G prod-app
```

کلیدواژه‌ها case-insensitive هستند، ولی الگوها و مقادیر ممکن است حساس باشند. هر خط یک keyword و argument دارد؛ `=` اختیاری است:

```sshconfig
Port 2222
Port=2222
```

## ساختار ssh_config

### `Host`

بلوک `Host` روی نامی منطبق می‌شود که کاربر در فرمان نوشته است، نه لزوماً `HostName` نهایی:

```sshconfig
Host app-prod
    HostName 203.0.113.20
    User deploy
    IdentityFile ~/.ssh/id_ed25519_app_prod
    IdentitiesOnly yes
```

الگو، wildcard و نفی:

```sshconfig
Host *.corp.example !bastion.corp.example
    User employee
```

### `Match`

`Match` شرط‌های غنی‌تری مانند `host`، `originalhost`, `user`, `localuser`, `canonical` یا `exec` دارد:

```sshconfig
Match host "*.corp.example" localuser "alice"
    IdentityFile ~/.ssh/id_ed25519_corp
```

`Match all` بلوک شرطی را خاتمه می‌دهد. از `Match exec` فقط با command ثابت و قابل اعتماد استفاده کنید؛ این command روی کلاینت اجرا می‌شود و quoting یا ورودی کنترل‌نشده می‌تواند خطرساز باشد.

### `Include`

برای تقسیم تنظیمات:

```sshconfig
Include ~/.ssh/conf.d/*.conf

Host *
    HashKnownHosts yes
```

مسیر نسبی در فایل کاربر نسبت به `~/.ssh` و در فایل سراسری نسبت به `/etc/ssh` تفسیر می‌شود؛ جزئیات نسخهٔ نصب‌شده را با `man ssh_config` بررسی کنید. فایل‌های includeشده نیز باید مالکیت و permission امن داشته باشند. ترتیب glob می‌تواند بر «اولین مقدار» اثر بگذارد؛ نام‌هایی مثل `10-prod.conf` و `90-defaults.conf` ترتیب را روشن می‌کنند.

## ساختار و تقدم sshd_config

سرور فایل اصلی را می‌خواند و `Include`ها را در همان نقطه پردازش می‌کند. برای بیشتر keywordهای سرور نیز اولین مقدار تنظیم‌شده استفاده می‌شود؛ اما برخی directiveها چندمقداری‌اند. به default بسته، ترتیب drop-inهای توزیع و خروجی `sshd -T` تکیه کنید، نه حدس.

نمونهٔ فایل اصلی:

```sshdconfig
Include /etc/ssh/sshd_config.d/*.conf

PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
```

### `Match`

`Match` تنظیمات بعدی را تا `Match` بعدی یا پایان فایل شرطی می‌کند:

```sshdconfig
Match Group sftp-only
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    DisableForwarding yes
    PermitTTY no

Match All
```

دایرکتوری مشخص‌شده در `ChrootDirectory` و همهٔ اجزای مسیر آن باید معمولاً متعلق به `root` و برای Group (گروه) و سایر کاربران غیرقابل‌نوشتن باشد؛ بنابراین Home Directory (دایرکتوری خانه) معمولی کاربر غالباً انتخاب معتبری نیست. یک زیرپوشهٔ قابل‌نوشتن برای داده بسازید:

```bash
sudo install -d -o root -g root -m 0755 /srv/sftp/alice
sudo install -d -o alice -g sftp-only -m 0750 /srv/sftp/alice/data
```

مالکیت و ACL واقعی را با سیاست سیستم تطبیق دهید و پیش از Reload با `sshd -t` و یک حساب آزمایشی بررسی کنید.

همهٔ directiveها داخل `Match` مجاز نیستند. `sshd -t` خطای keyword نامجاز را آشکار می‌کند. شرط‌های رایج شامل `User`، `Group`، `Host`، `LocalAddress`، `LocalPort`، `Address` و `RDomain` هستند.

برای دیدن تنظیم مؤثر یک اتصال فرضی:

```bash
sudo sshd -T -C user=alice,host=client.example.com,addr=192.0.2.40,laddr=192.0.2.10,lport=22
```

در Windows PowerShell مدیریتی:

```powershell
& "$env:WINDIR\System32\OpenSSH\sshd.exe" -T `
  -C "user=alice,host=client.example.com,addr=192.0.2.40,laddr=192.0.2.10,lport=22"
```

## directiveهای مهم کلاینت

یک baseline محدود و خوانا:

```sshconfig
Host app-prod
    HostName app.example.com
    User deploy
    Port 22
    IdentityFile ~/.ssh/id_ed25519_app_prod
    IdentitiesOnly yes
    PreferredAuthentications publickey
    StrictHostKeyChecking yes
    UpdateHostKeys yes
    ServerAliveInterval 30
    ServerAliveCountMax 3
    ForwardAgent no
    AddKeysToAgent ask

Host bastion
    HostName bastion.example.com
    User ops
    IdentityFile ~/.ssh/id_ed25519_bastion
    IdentitiesOnly yes

Host internal-app
    HostName 10.20.30.40
    User deploy
    ProxyJump bastion
    IdentityFile ~/.ssh/id_ed25519_internal
    IdentitiesOnly yes
```

توضیح‌ها:

- `HostName`: مقصد واقعی DNS یا IP.
- `User` و `Port`: هویت حساب و درگاه TCP.
- `IdentityFile`: کلید خصوصی مورد استفاده؛ فایل را روی سیستم دیگر کپی نکنید.
- `IdentitiesOnly yes`: فقط identityهای پیکربندی‌شده را ارائه می‌کند و از خطای `Too many authentication failures` می‌کاهد.
- `PreferredAuthentications`: ترتیب ترجیح است، نه مجوز سمت سرور.
- `StrictHostKeyChecking yes`: میزبان ناشناس یا تغییرکرده را خودکار قبول نمی‌کند.
- `UpdateHostKeys yes`: پس از اعتماد اولیه، چرخش کلیدهای اضافی میزبان را از کانال تأییدشده یاد می‌گیرد؛ نیازمند پشتیبانی سرور است.
- `ProxyJump`: اتصال مرحله‌ای بدون قرار دادن کلید خصوصی روی bastion.
- `ForwardAgent`: پیش‌فرض امن `no`؛ خطرها در [مدیریت کلید و agent](08-key-and-agent-management.md).
- `LocalForward`/`RemoteForward`/`DynamicForward`: تونل می‌سازند؛ فقط مقصد لازم را bind و سیاست سرور را رعایت کنید.

نمونهٔ forward محلی که فقط روی loopback گوش می‌دهد:

```sshconfig
Host db-via-bastion
    HostName db.internal.example
    User ops
    ProxyJump bastion
    LocalForward 127.0.0.1:15432 127.0.0.1:5432
    ExitOnForwardFailure yes
```

`0.0.0.0` یا `GatewayPorts` می‌تواند سرویس را برای شبکه باز کند؛ بدون نیاز و firewall مناسب استفاده نشود.

گزینه‌های الگوریتمی مانند `HostKeyAlgorithms`، `KexAlgorithms` و `Ciphers` را فقط برای سیاست مستند یا migration موقت تغییر دهید. فعال‌سازی دوبارهٔ `ssh-rsa` با امضای SHA-1، DSA، CBC یا الگوریتم‌های منسوخ درمان دائمی نیست.

## directiveهای مهم سرور

نمونهٔ پایه باید با نسخهٔ OpenSSH، سیستم‌عامل و سیاست سازمان سازگار شود:

```sshdconfig
Port 22
AddressFamily any
ListenAddress 0.0.0.0
ListenAddress ::

PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
UsePAM yes

AllowGroups ssh-users
MaxAuthTries 3
LoginGraceTime 30
MaxSessions 10

X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding local
PermitTunnel no
GatewayPorts no

ClientAliveInterval 300
ClientAliveCountMax 2
LogLevel VERBOSE
```

نکات:

- `ListenAddress` سطح bind را تعیین می‌کند؛ firewall همچنان لازم است.
- `PermitRootLogin no` ورود مستقیم root را می‌بندد؛ مدیریت با حساب نام‌دار و `sudo` auditپذیرتر است.
- خاموش‌کردن `PasswordAuthentication` فقط پس از آزمون موفق کلید یا MFA در یک نشست دوم انجام شود.
- `KbdInteractiveAuthentication` با password یکی نیست و ممکن است برای PAM/MFA لازم باشد؛ [فصل ۰۷](07-authentication-methods.md).
- `UsePAM` روی Linux می‌تواند account/session policy و MFA را اعمال کند؛ تغییر آن پیامد فراتر از گذرواژه دارد.
- `AllowUsers`/`AllowGroups` دامنهٔ حساب‌های مجاز را محدود می‌کنند. نام گروه و قواعد domain در Windows متفاوت است.
- `MaxAuthTries` تعداد تلاش در هر اتصال است؛ مقدار بسیار کم با agent پرکلید مشکل ایجاد می‌کند.
- `DisableForwarding yes` همهٔ forwardingهای قابل کنترل را یکجا می‌بندد و برای حساب محدود مناسب است.
- `ClientAliveInterval` پیام رمزگذاری‌شده از سرور است؛ با `ServerAliveInterval` کلاینت اشتباه نشود.
- `LogLevel VERBOSE` اثرانگشت کلید ورود را ثبت می‌کند؛ `DEBUG` می‌تواند دادهٔ حساس بیشتری ثبت کند و برای دائم مناسب نیست.

نمونهٔ محدودکردن حساب backup:

```sshdconfig
Match User backup
    AuthenticationMethods publickey
    ForceCommand /usr/local/sbin/receive-backup
    DisableForwarding yes
    PermitTTY no
```

فرمان اجباری باید مالک root، غیرقابل‌ویرایش برای کاربر و در برابر آرگومان‌ها و محیط ناسالم مقاوم باشد.

## آزمون، reload و rollback

### کلاینت

```bash
ssh -G app-prod
ssh -vv app-prod
```

`ssh -G` اتصال ایجاد نمی‌کند و تنظیم نهایی را چاپ می‌کند. برای فایل موقت:

```bash
ssh -F ./test_config -G app-prod
```

### سرور Linux

قبل از هر reload:

```bash
sudo sshd -t
sudo sshd -T
```

اگر executable در PATH مدیریتی نیست:

```bash
sudo /usr/sbin/sshd -t
```

سپس بسته به توزیع:

```bash
sudo systemctl reload sshd
# یا
sudo systemctl reload ssh
```

`reload` معمولاً نشست‌های موجود را حفظ می‌کند؛ `restart` ریسک بیشتری دارد. یک نشست مدیریتی باز را نگه دارید، اتصال جدید را در پنجرهٔ دوم آزمایش کنید و راه rollback کنسولی داشته باشید.

### macOS

OpenSSH تحت launchd مدیریت می‌شود و مسیرها/سیاست‌های سیستم ممکن است با نسخه فرق کنند. ابتدا syntax را آزمایش کنید:

```bash
sudo /usr/sbin/sshd -t
sudo launchctl kickstart -k system/com.openssh.sshd
```

دسترسی Remote Login و مدیریت سازمانی را در نظر بگیرید؛ تغییر مستقیم ممکن است توسط MDM بازنویسی شود.

### Windows PowerShell

در PowerShell مدیریتی:

```powershell
& "$env:WINDIR\System32\OpenSSH\sshd.exe" -t
Restart-Service sshd
Get-Service sshd
```

OpenSSH for Windows معمولاً reload بدون restart کامل ندارد. نشست دوم، دسترسی کنسول و rule درست Windows Firewall را پیش از restart آماده کنید.

## سناریوی عملی

هدف: کاربر `deploy` از لپ‌تاپ از طریق bastion به سرور داخلی برسد، بدون agent forwarding و بدون کپی کلید خصوصی.

کلاینت:

```sshconfig
Host corp-bastion
    HostName bastion.example.com
    User alice
    IdentityFile ~/.ssh/id_ed25519_bastion
    IdentitiesOnly yes
    ForwardAgent no

Host app-internal
    HostName 10.0.20.15
    User deploy
    ProxyJump corp-bastion
    IdentityFile ~/.ssh/id_ed25519_app
    IdentitiesOnly yes
    StrictHostKeyChecking yes
```

سرور داخلی:

```sshdconfig
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
AllowUsers deploy
AllowAgentForwarding no
AllowTcpForwarding no
```

مراحل:

1. کلیدهای میزبان bastion و app را از کانال مستقل در `known_hosts` ثبت کنید.
2. `ssh -G app-internal` را مرور کنید.
3. روی سرور `sshd -t` و سپس `sshd -T -C ...` اجرا کنید.
4. نشست فعلی را باز نگه دارید، reload کنید و از ترمینال دوم `ssh -v app-internal` را بیازمایید.
5. موفقیت و log احراز هویت را بررسی کنید، سپس تغییر را ثبت و peer review کنید.

## خطاهای رایج

- **قرار دادن `Host *` در ابتدا:** مقدار عمومی زودتر ثبت و مقدار خاص نادیده گرفته می‌شود.
- **ویرایش فایل اشتباه:** تغییر `ssh_config` هیچ سیاستی در `sshd` اعمال نمی‌کند.
- **اشتباه در scope بلوک `Match`:** directiveهای بعدی ناخواسته شرطی می‌شوند؛ `Match All` و ساختار روشن به‌کار ببرید.
- **reload بدون `sshd -t`:** یک typo می‌تواند اتصال‌های جدید را از کار بیندازد.
- **بستن نشست تنها:** همیشه اتصال دوم و راه کنسولی برای rollback داشته باشید.
- **فعال‌کردن الگوریتم قدیمی به‌صورت سراسری:** استثنا را به یک `Host` محدود و برای حذف آن deadline تعیین کنید.
- **استفاده از IP با چند alias:** کلیدهای `known_hosts` و matching ممکن است گیج‌کننده شوند؛ `HostKeyAlias` فقط با طراحی روشن استفاده شود.
- **permission باز روی config:** OpenSSH ممکن است فایل را رد کند یا مهاجم محلی `ProxyCommand` تزریق کند.
- **استفاده از `ProxyCommand` با ورودی کنترل‌نشده:** expansionهایی مثل `%h` باید با دقت و ابزار امن استفاده شوند؛ `ProxyJump` ساده‌تر است.
- **اشتباه‌گرفتن keepalive دو سمت:** `ServerAlive*` در کلاینت و `ClientAlive*` در سرور نام‌گذاری شده‌اند.

## چک‌لیست

- [ ] فایل کلاینت و سرور را از هم تفکیک کرده‌ام.
- [ ] بلوک‌های خاص پیش از defaultهای عمومی کلاینت قرار دارند.
- [ ] `Include`ها، ترتیب و permission امن دارند.
- [ ] تنظیم مؤثر کلاینت را با `ssh -G` دیده‌ام.
- [ ] تنظیم server را با `sshd -t` و `sshd -T` آزموده‌ام.
- [ ] ورود root، forwarding و روش‌های احراز هویت حداقل لازم هستند.
- [ ] کنترل host key خاموش نشده است.
- [ ] پیش از reload/restart نشست دوم و rollback دارم.
- [ ] استثناهای legacy محدود، مستند و زمان‌دارند.

## تمرین

1. سه alias برای dev، staging و prod بسازید که default مشترک و کلیدهای جدا داشته باشند؛ خروجی `ssh -G` را مقایسه کنید.
2. یک `Include` برای مقصدهای کاری ایجاد و permission آن را بررسی کنید.
3. بلوک `Match User` آزمایشی در `sshd_config` بنویسید و با `sshd -T -C` بدون reload ارزیابی کنید.
4. `ProxyJump` را در آزمایشگاه دو-hop راه‌اندازی کنید و ثابت کنید کلید خصوصی روی bastion وجود ندارد.
5. تفاوت `ServerAliveInterval` و `ClientAliveInterval` را با نمودار زمانی کوتاه توضیح دهید.
6. یک تغییر اشتباه syntax در فایل موقت بسازید و ببینید `sshd -t -f /path/to/test_config` چگونه جلوی اعمال آن را می‌گیرد.

## جمع‌بندی

پیکربندی امن SSH به دانستن محل فایل محدود نیست: «اولین مقدار» در کلاینت، scope بلوک‌ها، ترتیب includeها و سیاست نهایی سرور تعیین‌کننده‌اند. هر تغییر را ابتدا به تنظیم مؤثر تبدیل و آزمایش کنید، سپس با نشست پشتیبان reload کنید. برای جزئیات اتصال [فصل ۰۵](05-first-connection-and-daily-usage.md)، برای ترکیب روش‌های ورود [فصل ۰۷](07-authentication-methods.md) و برای کلیدها و agent [فصل ۰۸](08-key-and-agent-management.md) را بخوانید.
