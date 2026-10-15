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

# مرجع فرمان‌ها، واژه‌نامه و چک‌لیست‌های SSH

این فصل مرجع عملی **Secure Shell (پوستهٔ امن، SSH)** برای Client، Server، انتقال فایل، Certificate، عیب‌یابی و عملیات امن است. Optionها ممکن است بر اساس نسخه و Vendor متفاوت باشند؛ منبع نهایی همیشه `man` محلی و خروجی تنظیم مؤثر است.

مسیر تمرین عملی: [فصل ۱۷: آزمایشگاه‌ها و پروژه‌های خبره](./17-hands-on-labs-and-expert-projects.md)

## روش استفاده و قواعد پایه

- قبل از تغییر Server: `sshd -t`، یک نشست باز، Console و Rollback آماده.
- قبل از پذیرش Host Key: Fingerprint را از کانال مستقل مقایسه کنید.
- قبل از Automation: `BatchMode=yes` و `StrictHostKeyChecking=yes`.
- برای دیدن تنظیم Client: `ssh -G host`.
- برای دیدن تنظیم Server: `sshd -T` و برای `Match`: گزینهٔ `-C`.
- از `StrictHostKeyChecking=no`، کپی Private Key روی Bastion و Algorithm منسوخ به‌عنوان راه‌حل دائمی خودداری کنید.

---

## ماتریس فرمان‌های اصلی

### `ssh` — اتصال، اجرای فرمان و Tunnel

| کار | فرمان نمونه | نکته |
|---|---|---|
| اتصال | `ssh user@host` | Port پیش‌فرض ۲۲ |
| Port دیگر | `ssh -p 2222 user@host` | `-p` کوچک |
| کلید مشخص | `ssh -i ~/.ssh/id_ed25519 user@host` | با `IdentitiesOnly=yes` دقیق‌تر |
| اجرای Remote | `ssh host 'uname -a'` | Exit Code فرمان Remote منتقل می‌شود |
| بدون Command | `ssh -N host` | مناسب Tunnel |
| بدون PTY | `ssh -T host command` | مناسب Automation |
| اجبار PTY | `ssh -tt host` | برای ابزار واقعاً تعاملی |
| Verbose | `ssh -vvv host` | ممکن است Metadata حساس چاپ شود |
| Jump Host | `ssh -J jump user@target` | کلید مقصد روی Jump کپی نمی‌شود |
| Local Forward | `ssh -N -L 127.0.0.1:8080:db:5432 jump` | Listener روی Client |
| Remote Forward | `ssh -N -R 127.0.0.1:8080:localhost:3000 host` | Listener روی Server |
| Dynamic SOCKS | `ssh -N -D 127.0.0.1:1080 host` | ترجیح `socks5h` برای DNS |
| تنظیم مؤثر | `ssh -G alias` | بدون اتصال |
| Algorithmهای قابل پشتیبانی | `ssh -Q key` | دسته‌ها: `cipher`, `mac`, `kex`, `sig` |
| Multiplex Master | `ssh -M -S ~/.ssh/cm-%C host` | Socket را محافظت کنید |
| خاتمهٔ Master | `ssh -S ~/.ssh/cm-%C -O exit host` | Control command |

### `scp` — کپی غیرتعاملی

| کار | فرمان نمونه | نکته |
|---|---|---|
| Local به Remote | `scp file user@host:/path/` | مقصد را دقیق Quote کنید |
| Remote به Local | `scp user@host:/path/file .` | Wildcard Remote حساس است |
| Recursive | `scp -r dir host:/path/` | Metadata محدودتر از Rsync |
| حفظ زمان/Mode | `scp -p file host:/path/` | `-p` کوچک؛ متفاوت از `ssh -p` |
| Port SSH | `scp -P 2222 file host:/path/` | `-P` بزرگ |
| Rate limit | `scp -l 8192 file host:/path/` | Kbit/s |
| Jump Host | `scp -J jump file target:/path/` | نسخهٔ جدید OpenSSH |
| پروتکل Legacy SCP | `scp -O file oldhost:/path/` | فقط برای سازگاری موقت |
| SFTP پیش‌فرض | `scp file host:/path/` | در OpenSSH جدید |
| Remote-to-remote مستقیم | `scp -R host1:/a host2:/b` | Trust و Route را ارزیابی کنید |

### `sftp` — انتقال تعاملی و Batch

| کار | فرمان/دستور | نکته |
|---|---|---|
| اتصال | `sftp user@host` | Subsystem سمت Server |
| Port | `sftp -P 2222 user@host` | `-P` بزرگ |
| Batch | `sftp -b batch.txt user@host` | Failure را با Exit Code بررسی کنید |
| Resume دانلود | `reget remote local` | در Prompt SFTP |
| Resume آپلود | `reput local remote` | قابلیت نسخه را بررسی کنید |
| آپلود | `put [-p] local remote` | `-p` Attributeها |
| دانلود | `get [-p] remote local` | مسیرها را Quote کنید |
| چند فایل | `mput *.csv` / `mget *.log` | Expansion را آزمایش کنید |
| مسیر محلی | `lpwd`, `lcd`, `lls` | پیشوند `l` یعنی Local |
| مسیر Remote | `pwd`, `cd`, `ls` | بدون `l` یعنی Remote |
| ساخت/حذف | `mkdir`, `rm`, `rmdir`, `rename` | مجوز Server حاکم است |
| فضای Remote | `df -h` | Extension Server لازم است |
| خروج | `bye` یا `exit` | نشست را می‌بندد |

نمونهٔ Batch:

```text
-mkdir incoming
cd incoming
put report.csv report.tmp
rename report.tmp report.csv
```

پیشوند `-` خطا را نادیده می‌گیرد؛ فقط جایی به‌کار ببرید که Idempotency آن روشن است.

### `ssh-keygen` — کلید، Fingerprint، Certificate و KRL

| کار | فرمان نمونه |
|---|---|
| Ed25519 | `ssh-keygen -t ed25519 -a 64 -f key -C comment` |
| FIDO | `ssh-keygen -t ed25519-sk -O verify-required -f key_sk` |
| RSA سازگار | `ssh-keygen -t rsa -b 3072 -o -a 64 -f key_rsa` |
| تغییر Passphrase | `ssh-keygen -p -f key` |
| Public از Private | `ssh-keygen -y -f key > key.pub` |
| Fingerprint SHA-256 | `ssh-keygen -lf key.pub -E sha256` |
| Visual Fingerprint | `ssh-keygen -lvf key.pub` |
| جست‌وجوی Known Host | `ssh-keygen -F host` |
| حذف Known Host | `ssh-keygen -R host` |
| Hash کردن `known_hosts` | `ssh-keygen -H -f known_hosts` |
| نمایش Certificate | `ssh-keygen -L -f id-cert.pub` |
| امضای User Cert | `ssh-keygen -s user_ca -I id -n principal -V +8h -z 1 key.pub` |
| امضای Host Cert | `ssh-keygen -s host_ca -I id -h -n host -V +52w -z 1 host.pub` |
| ساخت KRL | `ssh-keygen -k -f revoked.krl cert.pub` |
| Update کردن KRL | `ssh-keygen -u -k -f revoked.krl cert2.pub` |
| Query ابطال | `ssh-keygen -Q -f revoked.krl cert.pub` |
| تبدیل RFC4716/OpenSSH | `ssh-keygen -i` / `ssh-keygen -e` |

> الگوریتم `ssh-rsa` به امضای RSA/SHA-1 اشاره دارد و با «کلید RSA» یکی نیست؛ کلید RSA جدید ممکن است با `rsa-sha2-256/512` امن‌تر امضا کند. سازگاری را با Policy و نسخه بسنجید.

### `ssh-add` و `ssh-agent`

| کار | فرمان نمونه | نکته |
|---|---|---|
| شروع Agent | `eval "$(ssh-agent -s)"` | Environment همان Shell |
| افزودن کلید | `ssh-add ~/.ssh/id_ed25519` | Passphrase را Prompt می‌کند |
| عمر محدود | `ssh-add -t 1h key` | کاهش Window سوءاستفاده |
| تأیید هر استفاده | `ssh-add -c key` | وابسته به Askpass/TTY |
| فهرست Fingerprint | `ssh-add -l` | کلیدها |
| فهرست Public Key | `ssh-add -L` | خروجی Public |
| حذف یک کلید | `ssh-add -d key` | از Agent، نه Disk |
| حذف همه | `ssh-add -D` | Agent خالی می‌شود |
| قفل Agent | `ssh-add -x` | Unlock با `-X` |
| کلید FIDO Resident | `ssh-add -K` | رفتار Platform/نسخه متفاوت |
| پایان Agent | `ssh-agent -k` | Process و Variableها |
| اجرای Process زیر Agent | `ssh-agent command` | Lifecycle محدود |

### `sshd` — اعتبارسنجی و اجرای Server

| کار | فرمان نمونه | نکته |
|---|---|---|
| Syntax test | `sudo sshd -t` | بدون خروجی یعنی معمولاً موفق |
| Test پرجزئیات | `sudo sshd -T` | تنظیم مؤثر |
| ارزیابی `Match` | `sudo sshd -T -C user=alice,host=srv,addr=10.0.0.5` | ضروری برای Ruleها |
| Debug یک‌باره | `sudo /usr/sbin/sshd -Dddd -p 2222` | فقط Lab/Console |
| Foreground | `sshd -D -e` | Container |
| فایل Config دیگر | `sshd -t -f ./sshd_config.test` | امن برای CI |
| Host Key مشخص | `sshd -h /path/key` | کاربرد تخصصی |
| نسخه | `sshd -V 2>&1` | همهٔ Buildها یکسان نیستند |
| Reload Debian | `sudo systemctl reload ssh` | نام Unit وابسته به OS |
| Reload RHEL | `sudo systemctl reload sshd` | ابتدا Validate |
| Log | `journalctl -u ssh -u sshd` | مسیر Syslog نیز ممکن است |

---

## Option Cheat Sheet برای `ssh`

### اتصال و هویت

- `-4` / `-6`: اجبار IPv4 یا IPv6.
- `-l user`: نام کاربر؛ معادل `User`.
- `-p port`: پورت مقصد.
- `-i file`: Identity/Certificate مرتبط.
- `-F file`: فایل Config جایگزین؛ `-F none` یعنی بدون فایل کاربر.
- `-o name=value`: تنظیم یک Directive.
- `-v`, `-vv`, `-vvv`: افزایش Debug.
- `-E logfile`: ارسال Debug به فایل.
- `-Q query`: فهرست قابلیت‌های Cryptographic.
- `-G host`: چاپ Config نهایی و خروج.

### Session و Command

- `-N`: Command اجرا نکن؛ مناسب Forward.
- `-T`: PTY تخصیص نده.
- `-t` / `-tt`: درخواست/اجبار PTY.
- `-n`: Stdin از `/dev/null`.
- `-f`: پس از Authentication به Background؛ با Failure Handling دقیق استفاده شود.
- `-q`: Quiet؛ ممکن است Evidence مفید را پنهان کند.
- `-C`: Compression؛ برای دادهٔ فشرده یا Secret حساس همیشه مفید نیست.
- `--`: پایان Optionها، در نسخه‌های پشتیبان.

### Routing و Forwarding

- `-J destination`: ProxyJump.
- `-W host:port`: عبور Stdio به مقصد؛ مبنای ProxyJump قدیمی.
- `-L [bind:]lport:host:rport`: Local Forward.
- `-R [bind:]rport:host:lport`: Remote Forward.
- `-D [bind:]port`: Dynamic SOCKS.
- `-g`: اجازهٔ اتصال Hostهای دیگر به Forward محلی؛ پیش‌فرض امن‌تر آن خاموش است.
- `-A`: Agent Forwarding؛ سطح اعتماد را گسترش می‌دهد.
- `-X` / `-Y`: X11 Forward؛ `-Y` Trusted و پرریسک‌تر.

### Host Verification و Automation

- `-B interface`: Bind به Interface.
- `-b address`: Bind به Source Address.
- `-O command`: فرمان ControlMaster مانند `check`, `forward`, `cancel`, `exit`.
- `-S path`: Control Socket.
- `-s subsystem`: درخواست Subsystem.
- `-K`: فعال‌کردن GSSAPI Authentication و واگذاری Credential (اعتبارنامه) به Server؛ وابسته به Build و فقط برای مقصد کاملاً مورد اعتماد.
- `-k`: غیرفعال‌کردن Forwarding Credentialهای GSSAPI.

نمونهٔ Automation سخت‌گیر:

```bash
ssh -o BatchMode=yes \
    -o StrictHostKeyChecking=yes \
    -o UserKnownHostsFile=/etc/job/known_hosts \
    -o IdentitiesOnly=yes \
    -o IdentityFile=/run/secrets/job_key \
    -o ConnectTimeout=10 \
    -o ServerAliveInterval=30 \
    -o ServerAliveCountMax=2 \
    job@host command
```

---

## نمایهٔ Directiveهای Client

### مقصد، تطبیق و Include

- `Host`: الگوی Alias؛ `*` و `?` می‌پذیرد.
- `Match`: شرط‌های `host`, `originalhost`, `user`, `localuser`, `exec`, `canonical`, `final`.
- `Include`: درج فایل‌های دیگر؛ Permission و ترتیب مهم است.
- `HostName`, `User`, `Port`: مقصد نهایی.
- `CanonicalizeHostname`, `CanonicalDomains`: Canonicalization نام.
- `Tag`: برچسب برای Matchهای جدیدتر؛ سازگاری نسخه بررسی شود.

### کلید و احراز هویت

- `IdentityFile`: Private Key یا Public Key برای Agent.
- `CertificateFile`: User Certificate.
- `IdentitiesOnly`: فقط Identityهای مشخص، جلوگیری از Too many failures.
- `AddKeysToAgent`: افزودن به Agent؛ مقادیر `yes`, `ask`, مدت‌زمان.
- `IdentityAgent`: Agent Socket یا `none`.
- `PreferredAuthentications`: ترتیب روش‌ها، نه مجوز Server.
- `PubkeyAuthentication`, `PasswordAuthentication`, `KbdInteractiveAuthentication`.
- `AuthenticationMethods`: عمدتاً Server Directive؛ سمت Client روش‌ها با Preferred کنترل می‌شوند.
- `PKCS11Provider`, `SecurityKeyProvider`: Token/FIDO Provider.

### اعتماد میزبان

- `StrictHostKeyChecking`: `yes`, `ask`, `accept-new`, `no/off`.
- `UserKnownHostsFile`: فایل کاربر؛ می‌تواند چند مسیر باشد.
- `GlobalKnownHostsFile`: فایل سازمانی/System.
- `HashKnownHosts`: پنهان‌سازی نام‌ها در فایل، نه رمزگذاری اعتماد.
- `CheckHostIP`: تطبیق IP؛ تعامل آن با Hash/Certificate را آزمون کنید.
- `HostKeyAlias`: نام جایگزین برای Lookup.
- `UpdateHostKeys`: Rotation کلید Host پس از اعتماد اولیه.
- `VerifyHostKeyDNS`: استفاده از SSHFP؛ فقط با DNSSEC اعتبار مستقل قوی‌تر دارد.
- `KnownHostsCommand`: واکشی Programmatic؛ خروجی و Trust آن حیاتی است.

### اتصال و پایداری

- `AddressFamily`: `any`, `inet`, `inet6`.
- `BindAddress`, `BindInterface`: Source.
- `ConnectTimeout`: Timeout TCP/Handshake.
- `ConnectionAttempts`: تعداد تلاش.
- `ServerAliveInterval`, `ServerAliveCountMax`: Keepalive رمز‌شدهٔ Protocol.
- `TCPKeepAlive`: Keepalive سطح TCP؛ جعل‌پذیر و متفاوت.
- `IPQoS`: DSCP/TOS.
- `Compression`: فشرده‌سازی.

### Proxy و Forward

- `ProxyJump`: مسیر Jump، قابل زنجیره.
- `ProxyCommand`: فرمان Proxy؛ `%h`, `%p`, `%r`.
- `ProxyUseFdpass`: عبور FD در Unix.
- `LocalForward`, `RemoteForward`, `DynamicForward`.
- `ExitOnForwardFailure`: در Automation Tunnel حتماً `yes`.
- `GatewayPorts` در `ssh_config`: اجازه می‌دهد Local Forward به نشانی غیر Loopback متصل شود؛ معادل خط فرمان `-g` و دارای ریسک Exposure (در معرض قرارگرفتن) است.
- `GatewayPorts` در `sshd_config`: نشانی Bind برای Remote Forward را کنترل می‌کند؛ Directive هم‌نام Client و Server نقش‌های مستقل دارند.
- `PermitRemoteOpen`: مقصدهای مجاز Dynamic/Remote در Client.
- `ClearAllForwardings`: حذف Forwardهای Config برای یک invocation.
- `Tunnel`, `TunnelDevice`: TUN؛ نیازمند مجوز خاص.

### Session، UX و Multiplexing

- `RequestTTY`: `no`, `yes`, `force`, `auto`.
- `RemoteCommand`: Command پیش‌فرض.
- `SessionType`: `none`, `subsystem`, `default` در نسخه‌های جدید.
- `SendEnv`, `SetEnv`: Environment؛ Server باید بپذیرد.
- `EscapeChar`: پیش‌فرض `~`؛ `none` برای غیرفعال‌سازی.
- `EnableEscapeCommandline`: فعال‌کردن `~C` در نسخه‌های مرتبط.
- `ControlMaster`, `ControlPath`, `ControlPersist`: Multiplex.
- `ForwardAgent`, `ForwardX11`, `ForwardX11Trusted`.
- `LocalCommand`, `PermitLocalCommand`: Hook محلی؛ خطر Command Execution.
- `LogLevel`, `SyslogFacility`, `VisualHostKey`.

### Cryptography و Policy

- `Ciphers`: Cipherهای مجاز.
- `MACs`: Message Authentication Code.
- `KexAlgorithms`: Key Exchange.
- `HostKeyAlgorithms`: Algorithm کلید/امضای Host.
- `PubkeyAcceptedAlgorithms`: امضاهای User Key پذیرفته در Client negotiation.
- `CASignatureAlgorithms`: امضاهای CA مجاز.
- `RekeyLimit`: حجم/زمان Rekey.

برای افزودن موقت Algorithm از Prefix `+` و برای حذف از `-` استفاده می‌شود؛ جایگزینی کامل List می‌تواند گزینه‌های امن پیش‌فرض را ناخواسته حذف کند:

```sshconfig
Host legacy-lab
    HostKeyAlgorithms +ssh-ed25519
    KexAlgorithms -diffie-hellman-group1-sha1
```

---

## نمایهٔ Directiveهای Server

### Listener و Host Identity

- `Port`, `ListenAddress`, `AddressFamily`: محل Listen.
- `HostKey`: Private Host Key.
- `HostCertificate`: Host Certificate.
- `HostKeyAgent`: نگهداری Host Key در Agent/HSM.
- `PidFile`: فایل PID.
- `VersionAddendum`: متن Version؛ پنهان‌سازی نسخه کنترل امنیتی اصلی نیست.

### احراز هویت و Account

- `PermitRootLogin`: ترجیحاً `no`; مقادیر دیگر نسخه‌محور.
- `PubkeyAuthentication`: احراز هویت Public Key.
- `PasswordAuthentication`: Password.
- `KbdInteractiveAuthentication`: Challenge-response/PAM.
- `AuthenticationMethods`: ترکیب الزامی مانند `publickey,keyboard-interactive:pam`.
- `PermitEmptyPasswords`: همیشه `no`.
- `UsePAM`: Account/Session/Auth مربوط به PAM.
- `MaxAuthTries`, `MaxStartups`: محدودیت تلاش و اتصال تأییدنشده.
- `LoginGraceTime`: زمان Authentication.
- `MaxSessions`: Channelهای هر Connection.
- `AllowUsers`, `DenyUsers`, `AllowGroups`, `DenyGroups`: کنترل Scope؛ ترتیب و Pattern مهم.
- `StrictModes`: مالکیت/Permission Home و فایل‌ها.

### کلید، CA و ابطال

- `AuthorizedKeysFile`: مسیر کلید مجاز؛ Tokenهای `%u`, `%h`.
- `AuthorizedKeysCommand`, `AuthorizedKeysCommandUser`: Lookup خارجی با کاربر محدود.
- `TrustedUserCAKeys`: Public Key مربوط به User CA.
- `AuthorizedPrincipalsFile`: Principalهای مجاز هر حساب.
- `AuthorizedPrincipalsCommand`, `AuthorizedPrincipalsCommandUser`.
- `RevokedKeys`: فایل KRL یا فهرست Public Key؛ ناخوانا بودن می‌تواند Public-key Auth را مختل کند.
- `CASignatureAlgorithms`: Algorithmهای CA.
- `PubkeyAcceptedAlgorithms`: امضاهای User.

### Session و محدودسازی

- `ForceCommand`: اجبار Command/Wrapper.
- `ChrootDirectory`: ریشهٔ Chroot؛ Componentها معمولاً باید Root-owned و غیرقابل‌نوشتن باشند.
- `PermitTTY`: PTY.
- `PermitUserEnvironment`: معمولاً `no`; Environment می‌تواند اجرای کد را تغییر دهد.
- `AcceptEnv`, `SetEnv`: Environment پذیرفته/اعمال‌شده.
- `PermitUserRC`: اجرای `~/.ssh/rc`.
- `PrintMotd`, `PrintLastLog`, `Banner`.
- `ClientAliveInterval`, `ClientAliveCountMax`: تشخیص Client بی‌پاسخ.
- `UnusedConnectionTimeout`: بستن Connection بدون Session؛ نسخه‌محور.

### Forwarding و کانال‌ها

- `AllowTcpForwarding`: `yes`, `no`, `local`, `remote`.
- `AllowStreamLocalForwarding`: Unix Socket Forward.
- `PermitOpen`: مقصد Host:Port برای Local Forward.
- `PermitListen`: Bind/Port برای Remote Forward.
- `GatewayPorts`: Bind غیر-Loopback برای Remote Forward.
- `AllowAgentForwarding`: Agent.
- `X11Forwarding`: X11.
- `PermitTunnel`: TUN.
- `DisableForwarding`: خاموش‌کردن یک‌جای Forwardها؛ برای حساب محدود مفید.

### Logging، DNS و Subsystem

- `SyslogFacility`, `LogLevel`: `VERBOSE` برای Fingerprint/Certificate context مفید است؛ Privacy را بسنجید.
- `UseDNS`: Reverse DNS؛ می‌تواند تأخیر بسازد.
- `ExposeAuthInfo`: اطلاعات روش Auth در Environment File.
- `Subsystem`: معمولاً `sftp internal-sftp`.
- `SshdSessionPath`: مسیر Session helper در نسخه‌های جدید.

### `Match` و ترتیب

`Match` می‌تواند بر اساس `User`, `Group`, `Host`, `LocalAddress`, `LocalPort`, `Address`, `RDomain`, `All` اعمال شود. همهٔ Directiveها داخل `Match` مجاز نیستند. پایان Block با `Match all` است.

```sshconfig
Match Group sftp-only Address 203.0.113.0/24
    ForceCommand internal-sftp
    ChrootDirectory /srv/sftp/%u
    DisableForwarding yes

Match all
```

تنظیم مؤثر Context را بررسی کنید:

```bash
sudo sshd -T -C user=sftpguest,host=srv,addr=203.0.113.10,laddr=10.0.0.5,lport=22
```

---

## مسیر فایل‌ها

### Linux

Client:

- `~/.ssh/config`: تنظیم کاربر، معمولاً Mode `600`.
- `~/.ssh/known_hosts`: Host Key/CAهای مورد اعتماد.
- `~/.ssh/authorized_keys`: روی Server در Home کاربر.
- `~/.ssh/id_ed25519`, `.pub`: Private/Public User Key.
- `/etc/ssh/ssh_config`: Config سراسری Client.
- `/etc/ssh/ssh_config.d/*.conf`: Drop-in Client.
- `/etc/ssh/ssh_known_hosts`: Trust سراسری Host.

Server:

- `/etc/ssh/sshd_config`: Config اصلی.
- `/etc/ssh/sshd_config.d/*.conf`: Drop-in؛ ترتیب Include و Vendor را بررسی کنید.
- `/etc/ssh/ssh_host_*_key`: Private Host Key.
- `/etc/ssh/ssh_host_*_key.pub`: Public Host Key.
- `/etc/ssh/moduli`: گروه‌های DH برای برخی KEXها.
- `/var/log/auth.log`: Debian/Ubuntu معمول.
- `/var/log/secure`: RHEL-family معمول.
- Journal: `journalctl -u ssh -u sshd`.
- Socket Agent: مقدار `$SSH_AUTH_SOCK`.

### macOS

- User pathها همان `~/.ssh/*`.
- Config سیستمی: `/etc/ssh/ssh_config` و `/etc/ssh/sshd_config`.
- Service با Remote Login مدیریت می‌شود؛ تغییر مستقیم LaunchDaemon بدون نیاز توصیه نمی‌شود.
- Logها از Unified Logging:

```bash
log show --predicate 'process == "sshd"' --last 1h
sudo systemsetup -getremotelogin
```

- Keychain integration نسخه‌محور است؛ Directiveهایی مانند `UseKeychain` مخصوص Apple و قابل حمل نیستند.

### Windows OpenSSH

Client:

- `%USERPROFILE%\.ssh\config`
- `%USERPROFILE%\.ssh\known_hosts`
- `%USERPROFILE%\.ssh\id_ed25519`
- Agent Service: `ssh-agent`

Server:

- `C:\ProgramData\ssh\sshd_config`
- `C:\ProgramData\ssh\ssh_host_*_key`
- Authorized key عادی: `%USERPROFILE%\.ssh\authorized_keys`
- Administrators: معمولاً `C:\ProgramData\ssh\administrators_authorized_keys` با Rule مربوط در Config.
- Log: Event Viewer → `Applications and Services Logs/OpenSSH/Operational`.
- Binaryها معمولاً در `C:\Windows\System32\OpenSSH`.

نسخه و Packageهای Win32-OpenSSH می‌توانند مسیر یا قابلیت متفاوت داشته باشند؛ با `Get-Command ssh,sshd` و Config Service بررسی کنید.

---

## Permission و مالکیت

### Linux/macOS — حداقل‌های رایج

| مورد | مالک | Mode پیشنهادی |
|---|---|---|
| `~/.ssh` | کاربر | `700` |
| Private Key | کاربر | `600` یا `400` |
| Public Key | کاربر | `644` |
| `authorized_keys` | کاربر | `600` |
| `known_hosts` | کاربر | `600` یا `644` طبق Policy |
| `config` کاربر | کاربر | `600` |
| `sshd_config` | root | `600` یا `644`، فقط root قابل‌نوشتن |
| Host Private Key | root | `600` |
| Host Public/Certificate | root | `644` |
| Chroot root | root | غیرقابل‌نوشتن برای User/Group |
| KRL/CA Public | root | `644`، فقط root قابل‌نوشتن |

بررسی زنجیرهٔ مسیر:

```bash
namei -l ~/.ssh/authorized_keys
stat -c '%U:%G %a %n' ~/.ssh ~/.ssh/authorized_keys
```

`StrictModes yes` مالکیت و Permission را بررسی می‌کند. ACL، SELinux Context، NFS Root Squash و Home رمزگذاری‌شده نیز می‌توانند اثر بگذارند:

```bash
getfacl ~/.ssh/authorized_keys
ls -lZ ~/.ssh/authorized_keys
restorecon -Rv ~/.ssh
```

### Windows ACL

Private Key نباید برای `Everyone`, `Users` یا حساب‌های غیرلازم قابل خواندن باشد. نمونه را ابتدا روی فایل آزمایش کنید:

```powershell
icacls "$env:USERPROFILE\.ssh\id_ed25519"
icacls "$env:USERPROFILE\.ssh\id_ed25519" /inheritance:r
icacls "$env:USERPROFILE\.ssh\id_ed25519" /grant:r "$env:USERNAME:(R)"
```

برای فایل‌های Server، `SYSTEM` و `Administrators` و در صورت نیاز Service Account باید ACL مناسب داشته باشند. کپی‌کردن Recipe اینترنتی بدون بررسی مالک/Inheritance ممکن است سرویس را بشکند.

---

## Exit Statusها و تفسیر

### `ssh`

- `0`: اتصال و Command Remote با موفقیت صفر، یا Session موفق.
- `1` تا `254`: معمولاً Exit Status همان Command Remote؛ از خود SSH قابل تفکیک قطعی نیست مگر Protocol برنامه/Wrapper داشته باشید.
- `255`: خطای SSH مانند DNS، TCP، Host Verification، Authentication یا قطع Connection.
- Signal Remote ممکن است به Status و پیام وابسته به Shell تبدیل شود؛ برای Automation قرارداد خروجی تعریف کنید.

```bash
ssh host 'exit 42'
rc=$?
case "$rc" in
  0)   echo success ;;
  255) echo transport-or-ssh-failure ;;
  *)   echo "remote-command-failed: $rc" ;;
esac
```

### `scp` و `sftp`

- `0`: عملیات درخواست‌شده موفق.
- غیرصفر: شکست؛ `1` رایج است اما معنی دقیق همهٔ Codeها Portable نیست.
- `255`: اغلب Failure لایهٔ SSH.
- در Batch، خطاهای برخی Commandها باعث Abort می‌شوند؛ Prefix `-` عمداً Ignore می‌کند.
- برای Integrity مهم، Hash یا Protocol اتمیک `upload temp → verify → rename` اضافه کنید.

### `ssh-keygen`

- `0`: عملیات/Query موفق.
- در `ssh-keygen -Q`، نتیجهٔ «باطل است» و «باطل نیست» با Exit Code و متن نسخه‌محور بررسی شود؛ در Script ابتدا رفتار نسخهٔ نصب‌شده را Test کنید.
- خطای Parse، Permission یا فایل نامعتبر غیرصفر است.

### `ssh-add`

- `0`: موفق.
- `1`: Failure عمومی یا عدم وجود Identity در برخی عملیات.
- `2`: ناتوانی در اتصال به Agent در پیاده‌سازی‌های رایج.
- برای Script، هم `$SSH_AUTH_SOCK` و هم `ssh-add -l` را بررسی کنید.

### `sshd -t`

- `0`: Syntax و کلیدهای لازم معتبر.
- غیرصفر: Config/Host Key/Permission مشکل دارد؛ Reload نکنید.
- موفقیت `-t` مجازبودن User یا درست‌بودن `Match` را تضمین نمی‌کند؛ `-T -C` و Canary Login لازم است.

---

## Escape Sequenceهای نشست

Escape فقط پس از Newline و معمولاً با `~` در ابتدای خط شناخته می‌شود. برای نمایش Help: Enter سپس `~?`.

| توالی | کار |
|---|---|
| `~.` | قطع فوری اتصال |
| `~^Z` | Suspend کردن `ssh` در Shellهای Unix |
| `~#` | فهرست Connectionهای Forwardشده |
| `~&` | Background کردن پس از انتظار Logout |
| `~?` | Help |
| `~~` | ارسال خود کاراکتر `~` |
| `~C` | Command Line برای افزودن/حذف Forward، اگر فعال باشد |
| `~R` | درخواست Rekey |
| `~V` / `~v` | کم/زیاد کردن Verbosity در نسخه‌های مربوط |
| `~B` | ارسال BREAK |

در Session تو‌در‌تو، برای رسیدن به لایهٔ دوم ممکن است `~~.` لازم باشد. با `EscapeChar none` غیرفعال و با `EscapeChar ^]` تغییر می‌کند.

---

## درخت تصمیم عیب‌یابی

```text
شروع
 |
 +-- نام resolve می‌شود؟ -- نه --> DNS/HostName/config/hosts
 |
 +-- TCP port قابل دسترس؟ -- نه
 |     +-- refused --> سرویس listen نیست/port اشتباه/reject
 |     `-- timeout --> route/firewall/drop/security group
 |
 +-- SSH banner/negotiation؟ -- نه --> proxy/load balancer/protocol/kex
 |
 +-- Host identity معتبر؟ -- نه --> توقف؛ fingerprint/CA/DNSSEC/incident
 |
 +-- Authentication موفق؟ -- نه
 |     +-- key offered? --> -vvv, IdentitiesOnly, agent
 |     +-- server accepts algorithm? --> policy/version
 |     +-- permissions? --> home/.ssh/ACL/SELinux
 |     `-- account policy? --> Allow*/Deny*/PAM/expiry/Match
 |
 +-- Session باز می‌شود؟ -- نه --> shell/ForceCommand/chroot/PTY/quota
 |
 +-- فقط transfer/forward خراب؟ --> subsystem/PermitOpen/Allow*Forwarding/path
 |
 `-- کند/ناپایدار؟ --> DNS/GSSAPI/MTU/keepalive/rekey/proxy/load
```

### مرحلهٔ ۱ — Config واقعی

```bash
ssh -G target | sort
sudo sshd -T | sort
sudo sshd -T -C user=alice,host=server,addr=10.0.0.10
```

به Alias، `Include`، ترتیب `Host *` و `Match` توجه کنید.

### مرحلهٔ ۲ — نام و شبکه

Linux/macOS:

```bash
getent hosts target
dig target
ip route get 10.0.0.20
nc -vz target 22
```

Windows:

```powershell
Resolve-DnsName target
Test-NetConnection target -Port 22
```

- `No route to host`: Routing یا Reject شبکه.
- `Connection refused`: مقصد پاسخ داده اما Listener/Firewall Reject است.
- Timeout: Drop، Route، NAT یا مسیر بازگشت.

### مرحلهٔ ۳ — Host Verification

```bash
ssh-keygen -F target
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
ssh -vvv target
```

در `REMOTE HOST IDENTIFICATION HAS CHANGED` ابتدا احتمال Rebuild مجاز، IP reuse، Rotation و MITM را بررسی کنید. فقط پس از تأیید از کانال مستقل `ssh-keygen -R target` اجرا شود.

### مرحلهٔ ۴ — Negotiation

```bash
ssh -vvv target
ssh -Q kex
ssh -Q cipher
ssh -Q mac
ssh -Q key
```

خطاهای `no matching ... found` با Upgrade دو سمت یا استثنای بسیار محدود Lab حل شوند. Algorithm ضعیف را Global فعال نکنید.

### مرحلهٔ ۵ — Authentication

```bash
ssh -vvv -o IdentitiesOnly=yes -i key user@target
ssh-add -l
ssh-keygen -lf key.pub
```

Server:

```bash
sudo journalctl -u ssh -u sshd --since "5 min ago"
namei -l /home/user/.ssh/authorized_keys
sudo passwd -S user
```

- `Too many authentication failures`: Agent کلیدهای زیاد عرضه کرده؛ `IdentitiesOnly`.
- `Permission denied (publickey)`: User، Key، Algorithm، Permission، Account Policy و `Match`.
- Public Key روی Server فقط باید یک خط سالم باشد؛ CRLF و شکست Line را بررسی کنید.

### مرحلهٔ ۶ — Session/SFTP/Forward

- Shell: `/etc/shells`، `nologin`، `ForceCommand`, `ChrootDirectory`.
- SFTP: `Subsystem`, Path، مالکیت Chroot و فضای Disk.
- Forward: `AllowTcpForwarding`, `PermitOpen`, `PermitListen`, `GatewayPorts`.
- PTY: `PermitTTY`, `RequestTTY`.
- Command remote: Quote شدن Local در برابر Remote را با `printf '%q'` و Wrapper کنترل کنید.

### مرحلهٔ ۷ — Performance

- تأخیر قبل از Password: Reverse DNS، GSSAPI، PAM یا Proxy.
- Freeze روی Payload بزرگ: MTU/PMTUD، VPN یا Stateful Firewall.
- قطع دوره‌ای: NAT Idle Timeout؛ `ServerAliveInterval`.
- CPU بالا: Cipher، Compression، Hardware و Bandwidth.
- Multiplex مشکل‌دار: Socket قدیمی؛ `ssh -O check/exit`.

---

## چک‌لیست استقرار امن

### طراحی و شبکه

- [ ] Asset Owner، Data Classification و Threat Model ثبت شده است.
- [ ] SSH فقط از شبکهٔ مدیریتی/VPN/Bastion قابل دسترس است.
- [ ] Security Group/Firewall حالت Default-deny دارد.
- [ ] هیچ آزمایشگاه یا پورت مدیریتی مستقیم روی اینترنت Publish نشده است.
- [ ] Bastion مقصدهای Forward را با `PermitOpen` محدود می‌کند.
- [ ] مسیر Console/Out-of-band و RTO بازیابی موجود است.
- [ ] Human، Automation و SFTP حساب و Policy جدا دارند.

### هویت و Cryptography

- [ ] `PermitRootLogin no`.
- [ ] Password در صورت نبود نیاز صریح خاموش است.
- [ ] MFA برای دسترسی حساس فعال و Recovery کنترل‌شده است.
- [ ] کلیدهای Ed25519/FIDO یا Algorithm مورد تأیید Policy استفاده می‌شوند.
- [ ] User CA و Host CA جدا و Private Keyهای CA خارج از Server هستند.
- [ ] Certificateها Principal، Serial، Key ID و عمر محدود دارند.
- [ ] Host Verification با Known Host مدیریت‌شده یا Host Certificate است.
- [ ] Algorithm Legacy فقط Exception محدود، دارای مالک و تاریخ انقضا دارد.

### پیکربندی Server

- [ ] `sshd -t` در CI و پیش از Reload اجرا می‌شود.
- [ ] `sshd -T -C` برای Roleهای مهم Snapshot/Test شده است.
- [ ] `AllowUsers/AllowGroups` Scope را محدود می‌کند.
- [ ] `MaxAuthTries`, `LoginGraceTime`, `MaxStartups` تنظیم شده‌اند.
- [ ] Forwarding/X11/Agent/Tunnel طبق نیاز، نه به‌طور پیش‌فرض، مجازند.
- [ ] `authorized_keys` و Commandهای خارجی مالک/Permission امن دارند.
- [ ] `Match`ها پایان و تقدم قابل پیش‌بینی دارند.
- [ ] SFTP با `internal-sftp`, Chroot و Storage Quota محدود است.

### عملیات و Monitoring

- [ ] Log موفق/ناموفق، Source، Principal/Key ID و Change متمرکز است.
- [ ] ساعت‌ها با منبع معتبر همگام و Drift Alert دارد.
- [ ] Alert برای Brute force، Host Key change، Break-glass و CA issuance وجود دارد.
- [ ] Backup Config/KRL/CA Public و Restore Test وجود دارد.
- [ ] Rollout به‌شکل Canary و با Synthetic Login انجام می‌شود.
- [ ] Patch و Version Inventory دوره‌ای است.
- [ ] Exception Register، Owner و Expiry دارد.
- [ ] Incident Runbook و مانور دوره‌ای تکمیل شده است.

### Client و Endpoint

- [ ] Private Key با Passphrase/FIDO و Permission مناسب محافظت می‌شود.
- [ ] Agent Lifetime محدود و Agent Forwarding خاموش است.
- [ ] `StrictHostKeyChecking` در Automation فعال است.
- [ ] `known_hosts` از کانال معتبر Provision می‌شود.
- [ ] Endpoint رمزگذاری Disk، Screen Lock و EDR مناسب دارد.
- [ ] Config Aliasها Identity و ProxyJump صریح دارند.
- [ ] کلید یا Token در Repository، Image، Log یا Chat قرار ندارد.

---

## چک‌لیست تغییر بدون Lockout

### پیش از تغییر

- [ ] Console و Snapshot/Backup تأیید شده است.
- [ ] حداقل دو نشست مدیریتی باز است.
- [ ] یک روش ورود کلیدی معتبر روی حساب غیر-Root آزموده شده است.
- [ ] Config فعلی با `sshd -T` ذخیره شده است.
- [ ] تغییر کوچک، Peer-reviewed و Rollback دقیق دارد.
- [ ] نام Unit و محل Include در همان OS تأیید شده است.

### اعمال

- [ ] فایل Drop-in اتمیک و با Permission درست نصب شد.
- [ ] `sshd -t` موفق شد.
- [ ] `sshd -T -C` رفتار User/Source هدف را نشان داد.
- [ ] Reload به Restart ترجیح داده شد.
- [ ] نشست قبلی هنوز باز است.

### پس از تغییر

- [ ] Canary Login جدید موفق است.
- [ ] آزمون منفی Password/Root/Forward مطابق انتظار شکست خورد.
- [ ] Log و Metric عادی است.
- [ ] Rollback عملی یا دست‌کم Dry-run شد.
- [ ] Change Record و Evidence تکمیل شد.

---

## چک‌لیست Rotation کلید

### User/Automation Key

- [ ] Scope، مالک، Fingerprint، مقصدها و دلیل Rotation ثبت شد.
- [ ] کلید جدید روی Endpoint سالم و با Algorithm تأییدشده ساخته شد.
- [ ] Private Key از دستگاه مولد خارج نشده یا با Secret Store امن منتقل شد.
- [ ] Public Key جدید کنار قبلی نصب شد؛ Restrictionهای `from=`, `restrict`, `command=` حفظ شدند.
- [ ] ورود/Job با `IdentitiesOnly=yes` و Host Verification آزموده شد.
- [ ] تمام Consumerها به کلید جدید Cut over شدند.
- [ ] کلید قدیمی حذف یا KRL شد.
- [ ] آزمون شد که کلید قدیمی رد و جدید پذیرفته می‌شود.
- [ ] Cache/Agent/Backupهای قابل سوءاستفاده پاک یا Expire شدند.
- [ ] Inventory، Ticket و موعد Rotation بعدی به‌روز شد.

### Host Key

- [ ] دلیل Rotation: دوره‌ای، Rebuild یا Compromise مشخص است.
- [ ] Host Key جدید روی خود Host یا HSM تولید شده است.
- [ ] Host Certificate جدید با Principal صحیح صادر شده است.
- [ ] کلید جدید پیش از حذف قبلی از مسیر معتبر توزیع شده است.
- [ ] `UpdateHostKeys` یا فرآیند Managed Known Hosts آزموده شده است.
- [ ] Fingerprint از کانال مستقل اعلام شده است.
- [ ] Host Key قدیمی پس از Grace Period حذف/باطل شده است.
- [ ] در Compromise، MITM گذشته و Scope رخداد بررسی شده است.

### CA

- [ ] Rotation User CA و Host CA مستقل است.
- [ ] Trust Bundle دورهٔ هم‌پوشانی دارد.
- [ ] Issuer جدید و Serial Namespace مشخص است.
- [ ] همهٔ Verifierها CA جدید را دریافت کرده‌اند.
- [ ] صدور با CA قدیمی متوقف و Audit شده است.
- [ ] CA قدیمی پس از انقضای Certificateهایش از Trust حذف شده است.
- [ ] در Compromise، KRL/Trust removal و صدور مجدد فوری اجرا شده است.

---

## چک‌لیست رخداد SSH

### تشخیص و Triage

- [ ] Incident ID، زمان UTC، Reporter و Commander ثبت شد.
- [ ] نوع Credential مشخص شد: User Key، Host Key، CA، Password، Agent یا Session.
- [ ] Fingerprint، Certificate Serial/Key ID، User، Source IP و Hostها جمع شد.
- [ ] شدت، Blast Radius و نیاز به Legal/Privacy ارزیابی شد.

### حفظ شواهد

- [ ] ساعت و Timezone ثبت شد.
- [ ] Logها Export، Hash و Read-only شدند.
- [ ] Connection، Process، Login، Agent و فایل‌های `authorized_keys` Capture شدند.
- [ ] Chain of Custody حفظ شد.
- [ ] پیش از Capture لازم، Reimage یا حذف Log انجام نشد.

### مهار

- [ ] Credential در همهٔ مقصدها حذف یا با KRL باطل شد.
- [ ] Certificate Issuance برای Subject/CA مشکوک متوقف شد.
- [ ] Sessionهای مشکوک پس از ثبت شواهد بسته شدند.
- [ ] Firewall/Account containment متناسب و قابل Rollback اعمال شد.
- [ ] Break-glass فقط با Approval و Monitoring استفاده شد.

### ریشه‌کنی و بازیابی

- [ ] Persistence در `authorized_keys`, Cron, systemd, sudoers, profiles و حساب‌ها بررسی شد.
- [ ] کلید جدید روی دستگاه سالم تولید شد.
- [ ] Secretهای قابل دسترس از Host آلوده Rotate شدند.
- [ ] Host Integrity و نیاز به Rebuild ارزیابی شد.
- [ ] Synthetic Login و آزمون رد Credential قدیمی انجام شد.
- [ ] Monitoring تشدیدشده برای دورهٔ مشخص فعال شد.

### پس از رخداد

- [ ] Timeline، Root Cause و Control Gap نوشته شد.
- [ ] کاربران/مالکان لازم مطلع شدند.
- [ ] IOCها و Detectionها به‌روز شدند.
- [ ] Action Itemها Owner و Deadline دارند.
- [ ] Runbook و مانور بر اساس درس‌آموخته اصلاح شد.

---

## واژه‌نامهٔ انگلیسی–فارسی

### هویت و اعتماد

- **Authentication (احراز هویت):** اثبات هویت کاربر یا ماشین.
- **Authorization (مجوزدهی):** تعیین کارهایی که هویت تأییدشده می‌تواند انجام دهد.
- **Credential (اعتبارنامه):** داده/ابزاری مانند کلید، Certificate یا Password برای اثبات هویت.
- **Principal (شناسهٔ مجاز):** نام هویتی داخل SSH Certificate که به حساب/Role نگاشت می‌شود.
- **Certificate Authority, CA (مرجع صدور گواهی):** کلیدی که Certificateهای SSH را امضا می‌کند.
- **User Certificate (گواهی کاربر):** Public Key کاربر به‌همراه Principal، اعتبار و امضای CA.
- **Host Certificate (گواهی میزبان):** Host Key امضاشده برای نام‌های مشخص.
- **Trust Anchor (لنگر اعتماد):** کلید/CA که نقطهٔ شروع اعتبارسنجی است.
- **TOFU — Trust On First Use (اعتماد در اولین استفاده):** ذخیرهٔ کلید دیده‌شده در اتصال اول.
- **Fingerprint (اثر انگشت):** خلاصهٔ Hash برای شناسایی یک کلید.
- **Known Hosts (میزبان‌های شناخته‌شده):** پایگاه کلید/CA میزبان‌های مورد اعتماد Client.
- **SSHFP:** رکورد DNS حاوی Fingerprint؛ اعتبار قوی‌تر معمولاً نیازمند DNSSEC است.
- **KRL — Key Revocation List (فهرست ابطال کلید):** فرمت فشردهٔ OpenSSH برای ابطال کلید/Certificate.
- **Serial (شمارهٔ سریال):** شناسهٔ عددی Certificate برای Audit/Revocation.
- **Key ID (شناسهٔ کلید):** متن داخل Certificate برای Tracking و Log.

### کلید و رمزنگاری

- **Public Key (کلید عمومی):** بخش قابل انتشار برای Verify یا Encrypt در طرح مربوط.
- **Private Key (کلید خصوصی):** راز مالک که نباید افشا شود.
- **Host Key (کلید میزبان):** هویت بلندمدت SSH Server.
- **Session Key (کلید نشست):** کلید متقارن موقتی برای رمزگذاری Connection.
- **Passphrase (عبارت عبور):** راز محافظ فایل Private Key در حالت سکون.
- **Cipher (رمز متقارن):** الگوریتم محرمانگی داده، مانند AES-GCM یا ChaCha20-Poly1305.
- **MAC — Message Authentication Code (کد اصالت پیام):** تضمین Integrity/Authenticity رکورد؛ در AEAD یکپارچه است.
- **AEAD (رمزگذاری اصالت‌دار با دادهٔ ضمیمه):** Confidentiality و Integrity یکپارچه.
- **KEX — Key Exchange (تبادل کلید):** توافق امن بر Session Secret.
- **Rekey (کلیدگذاری مجدد):** تولید Session Key جدید در Connection موجود.
- **Algorithm Negotiation (مذاکرهٔ الگوریتم):** انتخاب اشتراک Algorithmهای Client/Server.
- **FIDO2/Security Key (کلید امنیتی):** Authenticator سخت‌افزاری/پلتفرمی برای کلیدهای `*-sk`.
- **Resident Key (کلید مقیم):** Credential قابل کشف ذخیره‌شده روی Authenticator.
- **User Presence (حضور کاربر):** لمس/تعامل فیزیکی با توکن.
- **User Verification (تأیید کاربر):** PIN/Biometric توسط Authenticator.

### Protocol و اتصال

- **SSH Transport Layer (لایهٔ انتقال SSH):** Negotiation، KEX، Host Authentication و Encryption.
- **User Authentication Protocol (پروتکل احراز هویت کاربر):** روش‌های Public key، Password و Interactive.
- **Connection Protocol (پروتکل اتصال):** چند Channel روی یک Connection.
- **Channel (کانال):** جریان منطقی Session، Forward یا Subsystem.
- **PTY — Pseudo-Terminal (پایانهٔ شبه‌مجازی):** محیط Terminal برای برنامه‌های تعاملی.
- **Subsystem (زیرسامانه):** سرویس نام‌گذاری‌شده مانند SFTP.
- **SFTP (پروتکل انتقال فایل SSH):** پروتکل فایل روی SSH؛ با FTPS متفاوت است.
- **SCP (کپی امن):** ابزار کپی؛ نسخه‌های جدید معمولاً از SFTP استفاده می‌کنند.
- **Local Forwarding (تونل محلی):** Listener روی Client و مقصد از سمت Server.
- **Remote Forwarding (تونل معکوس):** Listener روی Server و مقصد از سمت Client.
- **Dynamic Forwarding (تونل پویا):** SOCKS Proxy روی Client.
- **SOCKS Proxy (پراکسی SOCKS):** Proxy عمومی Connection؛ `socks5h` نام را Remote resolve می‌کند.
- **Jump Host/Bastion (میزبان پرش/واسط):** نقطهٔ کنترل برای رسیدن به شبکهٔ خصوصی.
- **ProxyJump:** روش استاندارد عبور SSH از Jump Host.
- **Agent Forwarding (ارسال Agent):** دسترسی Remote به Agent Client؛ Private Key منتقل نمی‌شود اما Agent قابل سوءاستفاده است.
- **Multiplexing (چندگانه‌سازی):** استفادهٔ چند Session از یک Connection اصلی.
- **Keepalive (پیام زنده‌بودن):** تشخیص Connection بی‌پاسخ در سطح SSH یا TCP.

### Server و کنترل دسترسی

- **Daemon (سرویس پس‌زمینه):** `sshd` که Connectionها را می‌پذیرد.
- **Chroot (تغییر ریشه):** محدودکردن دید Process به زیر‌درخت فایل.
- **Forced Command (فرمان اجباری):** جایگزینی Command درخواستی با Wrapper تعیین‌شده.
- **Restricted SFTP (SFTP محدود):** SFTP بدون Shell/Forward و معمولاً در Chroot.
- **PAM — Pluggable Authentication Modules (ماژول‌های قابل اتصال احراز هویت):** چارچوب Linux برای Auth/Account/Session.
- **MFA — Multi-Factor Authentication (احراز هویت چندعاملی):** ترکیب عوامل مستقل دانستن/داشتن/بودن.
- **Least Privilege (حداقل دسترسی):** فقط مجوز لازم، برای زمان و مقصد لازم.
- **Break-glass (دسترسی اضطراری):** مسیر کنترل‌شدهٔ بازیابی در خرابی سامانهٔ هویت.
- **Canary (قناری/نمونهٔ اولیه):** اعمال تغییر روی Scope کوچک و آزمون قبل از Rollout.
- **Fail-closed (شکست بسته):** در خطای کنترل امنیتی، دسترسی رد شود.
- **Fail-open (شکست باز):** در خطا دسترسی ادامه یابد؛ نیازمند توجیه قوی.

### عملیات و رخداد

- **Hardening (سخت‌سازی):** کاهش سطح حمله با Config، Patch و محدودیت.
- **Lockout (قفل‌شدن دسترسی):** از دست رفتن همهٔ مسیرهای مدیریت معتبر.
- **Rotation (چرخش):** جایگزینی برنامه‌ریزی‌شدهٔ Credential.
- **Revocation (ابطال):** بی‌اعتبارکردن Credential پیش از پایان عمر.
- **Fault Injection (تزریق خرابی):** ایجاد کنترل‌شدهٔ Failure برای آزمون تاب‌آوری.
- **Incident Response (پاسخ‌گویی به رخداد):** تشخیص، مهار، ریشه‌کنی، بازیابی و درس‌آموخته.
- **Blast Radius (دامنهٔ اثر):** گسترهٔ سامانه/داده‌ای که رخداد می‌تواند تحت تأثیر قرار دهد.
- **IOC — Indicator of Compromise (شاخص نفوذ):** نشانهٔ فنی فعالیت مخرب.
- **Chain of Custody (زنجیرهٔ نگهداری شواهد):** ثبت کنترل و انتقال Evidence.
- **RTO — Recovery Time Objective (هدف زمان بازیابی):** حداکثر زمان هدف برای بازگردانی خدمت.
- **Idempotency (هم‌توانی):** تکرار عملیات نتیجهٔ نهایی ناخواسته ایجاد نکند.

---

## RFCها و منابع معتبر

### استانداردهای پایه

- [RFC 4250 — SSH Protocol Assigned Numbers](https://www.rfc-editor.org/rfc/rfc4250)
- [RFC 4251 — SSH Protocol Architecture](https://www.rfc-editor.org/rfc/rfc4251)
- [RFC 4252 — SSH Authentication Protocol](https://www.rfc-editor.org/rfc/rfc4252)
- [RFC 4253 — SSH Transport Layer Protocol](https://www.rfc-editor.org/rfc/rfc4253)
- [RFC 4254 — SSH Connection Protocol](https://www.rfc-editor.org/rfc/rfc4254)
- [RFC 4255 — DNS SSHFP Resource Records](https://www.rfc-editor.org/rfc/rfc4255)
- [RFC 4256 — Generic Message Exchange Authentication](https://www.rfc-editor.org/rfc/rfc4256)

### به‌روزرسانی‌های الگوریتم و امنیت

- [RFC 4419 — Diffie-Hellman Group Exchange](https://www.rfc-editor.org/rfc/rfc4419)
- [RFC 4432 — RSA Key Exchange](https://www.rfc-editor.org/rfc/rfc4432)
- [RFC 4716 — SSH Public Key File Format](https://www.rfc-editor.org/rfc/rfc4716)
- [RFC 5647 — AES-GCM for SSH](https://www.rfc-editor.org/rfc/rfc5647)
- [RFC 5656 — Elliptic Curve Algorithm Integration](https://www.rfc-editor.org/rfc/rfc5656)
- [RFC 6594 — SHA-256 SSHFP](https://www.rfc-editor.org/rfc/rfc6594)
- [RFC 7479 — Ed25519 SSHFP](https://www.rfc-editor.org/rfc/rfc7479)
- [RFC 8268 — More MODP Groups](https://www.rfc-editor.org/rfc/rfc8268)
- [RFC 8270 — Increase Minimum DH Modulus Size](https://www.rfc-editor.org/rfc/rfc8270)
- [RFC 8332 — RSA SHA-2 Signature Algorithms](https://www.rfc-editor.org/rfc/rfc8332)
- [RFC 8709 — Ed25519/Ed448 Public Key Algorithms](https://www.rfc-editor.org/rfc/rfc8709)
- [RFC 9142 — Key Exchange Method Recommendations](https://www.rfc-editor.org/rfc/rfc9142)
- [RFC 9419 — SSH Authentication Recommendations](https://www.rfc-editor.org/rfc/rfc9419)

### مستندات اجرایی

- [OpenSSH Manual Pages](https://www.openssh.com/manual.html)
- [OpenBSD `ssh(1)`](https://man.openbsd.org/ssh)
- [OpenBSD `ssh_config(5)`](https://man.openbsd.org/ssh_config)
- [OpenBSD `sshd(8)`](https://man.openbsd.org/sshd)
- [OpenBSD `sshd_config(5)`](https://man.openbsd.org/sshd_config)
- [OpenBSD `ssh-keygen(1)`](https://man.openbsd.org/ssh-keygen)
- [OpenBSD `sftp(1)`](https://man.openbsd.org/sftp)
- [Microsoft OpenSSH documentation](https://learn.microsoft.com/windows-server/administration/openssh/openssh-overview)
- [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final)
- [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks)

OpenSSH Certificate و KRL عمدتاً Extensionهای OpenSSH هستند و همهٔ جزئیات آن‌ها RFC استاندارد IETF ندارد؛ Manual نسخهٔ نصب‌شده را مرجع قرار دهید:

```bash
man ssh
man ssh_config
man sshd
man sshd_config
man ssh-keygen
man ssh-keyscan
man ssh-agent
man ssh-add
man scp
man sftp
```

---

## کارت جیبی عملیات

### پیش از اتصال

```bash
ssh -G target | grep -E '^(hostname|user|port|proxyjump|identityfile) '
ssh-keygen -F target
```

### اتصال تشخیصی

```bash
ssh -vvv -o IdentitiesOnly=yes -i key user@target
```

### پیش از Reload سرور

```bash
sudo sshd -t &&
sudo sshd -T -C user=alice,host=server,addr=10.0.0.10 |
  grep -E 'permitrootlogin|passwordauthentication|pubkeyauthentication'
```

### بررسی Certificate و ابطال

```bash
ssh-keygen -L -f user-cert.pub
ssh-keygen -Q -f revoked.krl user-cert.pub
```

### شواهد رخداد

```bash
date -Is
w
ss -tnp | grep ':22'
sudo journalctl -u ssh -u sshd --since "1 hour ago" --output=short-iso
```

برای اجرای کنترل‌شدهٔ تمام این موارد، [آزمایشگاه‌های فصل ۱۷](./17-hands-on-labs-and-expert-projects.md) را از محیط ایزوله شروع کنید.
