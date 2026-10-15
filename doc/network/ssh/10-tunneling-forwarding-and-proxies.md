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

# تونل‌سازی، Port Forwarding و Proxy در SSH: از صفر تا Expert

این فصل SSH را به‌عنوان ابزار حمل ترافیک TCP و Unix Socket بررسی می‌کند: Forward محلی، راه‌دور و پویا، Bastion، Reverse Tunnel، Multiplexing و محدودسازی سمت سرور. برای انتقال فایل، rsync، SFTP و SSHFS به فصل [انتقال فایل و Mount روی SSH](./09-file-transfer-and-mounting.md) مراجعه کنید.

## اهداف یادگیری

پس از مطالعه می‌توانید:

- **Port forwarding (هدایت پورت)** محلی، راه‌دور و پویا را از روی محل Listen تشخیص دهید؛
- Syntax گزینه‌های `-L`، `-R` و `-D` و Bind Address را درست بنویسید؛
- اثر `GatewayPorts` و تفاوت Bind روی Loopback با همه‌ی Interfaceها را تحلیل کنید؛
- با **SOCKS (پروتکل پراکسی Socket Secure)** و Dynamic Forwarding کار کنید؛
- `ProxyJump`، `ProxyCommand` و Bastion را درست انتخاب کنید؛
- Reverse Tunnel پایدار و محدودشده طراحی کنید؛
- تفاوت Tunnel SSH با VPN را توضیح دهید؛
- `ControlMaster` را برای Multiplexing امن تنظیم کنید؛
- در صورت پشتیبانی OpenSSH از Unix Domain Socket و StreamLocal استفاده کنید؛
- محدودیت‌های Forwarding و Threat Model را در `sshd` اعمال کنید؛
- خطاهای Listen، DNS، Route و Policy را مرحله‌به‌مرحله عیب‌یابی کنید.

## پیش‌نیاز

- توانایی اتصال با `ssh user@host`؛
- شناخت اولیه‌ی IP، TCP، Port، Loopback و DNS؛
- OpenSSH Client در Linux یا Windows؛
- دسترسی مدیریتی به سرور فقط برای بخش تنظیم `sshd_config`.

محیط مثال‌ها:

```text
Laptop:       192.0.2.10
Bastion:      bastion.example.com
SSH server:   gateway.example.com
Internal DB:  db.internal:5432
Internal Web: web.internal:8080
```

آدرس‌های `192.0.2.0/24`، `198.51.100.0/24` و `203.0.113.0/24` برای مستندات رزرو شده‌اند.

## مدل ذهنی: سه سؤال

برای فهم هر Tunnel سه سؤال بپرسید:

1. Socket در کدام ماشین **Listen** می‌کند؟
2. اتصال نهایی از دید کدام ماشین به مقصد برقرار می‌شود؟
3. چه کسانی اجازه دارند به Socket شنونده وصل شوند؟

SSH یک Connection رمزگذاری‌شده دارد و Channelهای متعددی داخل آن حمل می‌کند:

```text
+------------------------ encrypted SSH connection ------------------------+
| interactive shell | local forward | remote forward | SFTP | agent?     |
+-------------------------------------------------------------------------+
```

Port Forwarding معمولاً TCP Payload را حمل می‌کند؛ خودش پروتکل Application را نمی‌فهمد. TLS، Authentication و Authorization سرویس مقصد همچنان مهم‌اند.

## ۱. Forward محلی با `-L`

**Local forwarding (هدایت محلی)** روی ماشین Client گوش می‌دهد. هر اتصال ورودی از داخل SSH عبور می‌کند و از سمت سرور SSH به مقصد می‌رسد.

Syntax:

```text
ssh -L [bind_address:]listen_port:destination_host:destination_port user@ssh_server
```

مثال دسترسی Laptop به PostgreSQL داخلی:

```bash
ssh -N \
  -L 127.0.0.1:15432:db.internal:5432 \
  alice@gateway.example.com
```

دیاگرام:

```text
Laptop                    SSH gateway                 Internal DB
127.0.0.1:15432  ======>  encrypted SSH  =========>  db.internal:5432
     LISTEN                                             CONNECT target

psql connects here
```

سپس:

```bash
psql -h 127.0.0.1 -p 15432 appdb
```

در PowerShell:

```powershell
ssh.exe -N `
  -L "127.0.0.1:15432:db.internal:5432" `
  alice@gateway.example.com
```

گزینه‌ها:

- `-N`: فرمان Remote اجرا نکن؛ فقط Channelهایی مانند Forwarding؛
- `-T`: TTY تخصیص نده؛
- `-f`: در Unix پس از Authentication به Background برود؛ در Script مدیریت Process شفاف‌تر است؛
- `ExitOnForwardFailure=yes`: اگر Listen اولیه ساخته نشد، اتصال را شکست‌خورده اعلام کن.

نسخه‌ی مقاوم‌تر:

```bash
ssh -NT \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 \
  -L 127.0.0.1:15432:db.internal:5432 \
  alice@gateway.example.com
```

### DNS مقصد را چه کسی Resolve می‌کند؟

در `-L`، `destination_host` معمولاً از سمت سرور SSH Resolve و Connect می‌شود. بنابراین `db.internal` لازم نیست روی Laptop قابل Resolve باشد؛ باید از دید Gateway معتبر باشد.

### Bind Address

```text
-L 127.0.0.1:15432:db.internal:5432   فقط IPv4 loopback
-L [::1]:15432:db.internal:5432       فقط IPv6 loopback
-L 0.0.0.0:15432:db.internal:5432     تمام IPv4 interfaceها
-L *:15432:db.internal:5432           wildcard، وابسته به parsing/version
```

حذف Bind Address معمولاً از `GatewayPorts` Client و رفتار نسخه تأثیر می‌گیرد، اما به‌طور امن روی Loopback تنظیم کنید و به Default تکیه نکنید.

> **هشدار:** Bind روی `0.0.0.0` یا آدرس LAN، سرویس داخلی را برای دیگر ماشین‌های شبکه قابل‌دسترسی می‌کند. Firewall، Authentication سرویس و Threat Model را قبل از آن بررسی کنید.

## ۲. Forward راه‌دور با `-R`

**Remote forwarding (هدایت راه‌دور)** روی سمت سرور SSH Listen می‌کند. اتصال از آن‌جا داخل SSH به سمت Client برمی‌گردد و Client به مقصد Connect می‌شود.

Syntax:

```text
ssh -R [bind_address:]listen_port:destination_host:destination_port user@ssh_server
```

مثال: نمایش وب‌سرور Local روی Loopback سرور:

```bash
ssh -NT \
  -R 127.0.0.1:18080:127.0.0.1:3000 \
  alice@gateway.example.com
```

دیاگرام:

```text
Remote user / process         SSH gateway               Laptop
connect 127.0.0.1:18080 ---> LISTEN ===== SSH =====> 127.0.0.1:3000
                                                        local dev server
```

نکته‌ی ظریف: مقصد `127.0.0.1:3000` از دید Client SSH یعنی Laptop است، نه Gateway.

در PowerShell:

```powershell
ssh.exe -NT `
  -o ExitOnForwardFailure=yes `
  -R "127.0.0.1:18080:127.0.0.1:3000" `
  alice@gateway.example.com
```

### پورت تخصیص‌یافته توسط سرور

با Listen Port صفر، OpenSSH می‌تواند یک پورت آزاد از سرور بخواهد:

```bash
ssh -NT -R 127.0.0.1:0:127.0.0.1:3000 \
  alice@gateway.example.com
```

پورت تخصیص‌یافته در خروجی Verbose/Control Protocol گزارش می‌شود و رفتار Automation به نسخه بستگی دارد.

### `GatewayPorts`

حتی اگر Client درخواست کند:

```bash
ssh -R 0.0.0.0:18080:127.0.0.1:3000 alice@gateway.example.com
```

سرور درباره‌ی Bind خارجی تصمیم نهایی دارد. در `sshd_config`:

```sshconfig
GatewayPorts no
```

حالت‌های رایج:

- `no`: Remote Forwardها به Loopback محدود می‌شوند؛ امن‌ترین Default؛
- `yes`: Bind در Wildcard Address مجاز/اعمال می‌شود؛ Exposure وسیع؛
- `clientspecified`: Client می‌تواند Bind Address را تعیین کند.

Syntax و رفتار دقیق را با `man sshd_config` نسخه‌ی سرور بررسی کنید.

> فعال‌کردن `GatewayPorts yes` برای کل سرور ممکن است سرویس Laptop را ناخواسته به Internet منتشر کند. `clientspecified` همراه `PermitListen`، Firewall و Match Block کنترل دقیق‌تری می‌دهد.

## ۳. Forward پویا و SOCKS با `-D`

**Dynamic forwarding (هدایت پویا)** یک SOCKS Proxy روی Client می‌سازد. برنامه به‌جای یک مقصد ثابت، مقصد هر Connection را از طریق SOCKS اعلام می‌کند.

Syntax:

```text
ssh -D [bind_address:]listen_port user@ssh_server
```

مثال:

```bash
ssh -NT \
  -D 127.0.0.1:1080 \
  alice@gateway.example.com
```

دیاگرام:

```text
Browser/curl             Laptop                 SSH gateway       Any target
SOCKS request ------> 127.0.0.1:1080 ======> encrypted ======> host:port
                      SOCKS LISTEN
```

آزمایش با curl:

```bash
curl --proxy socks5h://127.0.0.1:1080 https://example.com/
```

تفاوت مهم:

- `socks5://`: ممکن است DNS روی Client Resolve شود؛
- `socks5h://`: Hostname از طریق Proxy Resolve می‌شود و DNS Leak را کاهش می‌دهد.

در PowerShell با `curl.exe`، نه Alias قدیمی PowerShell:

```powershell
curl.exe --proxy "socks5h://127.0.0.1:1080" `
  "https://example.com/"
```

SOCKS در OpenSSH عمدتاً TCP را پوشش می‌دهد. UDP، ICMP، Broadcast، QUIC و همه‌ی رفتارهای Network Stack الزاماً از آن عبور نمی‌کنند. برنامه باید SOCKS را پشتیبانی یا با ابزار واسط سازگار شود.

## ۴. Forwarding با Unix Domain Socket و StreamLocal

در Unix، OpenSSHهای پشتیبان می‌توانند به‌جای TCP Port از **Unix domain socket (سوکت دامنه‌ی یونیکس)** استفاده کنند. این قابلیت در مستندات با StreamLocal شناخته می‌شود.

Local Socket به Remote TCP:

```bash
ssh -NT \
  -L "$HOME/run/db.sock:db.internal:5432" \
  alice@gateway.example.com
```

Remote Socket به Local TCP:

```bash
ssh -NT \
  -R "/run/user/1000/dev.sock:127.0.0.1:3000" \
  alice@gateway.example.com
```

Forward میان Socketها نیز در نسخه‌های پشتیبان ممکن است:

```text
-L local_socket:remote_socket
-R remote_socket:local_socket
```

تنظیمات مرتبط:

```sshconfig
StreamLocalBindUnlink yes
StreamLocalBindMask 0177
```

- `StreamLocalBindUnlink`: Socket قدیمی موجود را پیش از Bind حذف می‌کند؛
- `StreamLocalBindMask`: مجوز Socket جدید را با Umask کنترل می‌کند.

> حذف خودکار Socket را فقط در مسیر تحت مالکیت همان کاربر فعال کنید؛ مسیر قابل‌نوشتن برای دیگران می‌تواند ریسک حذف یا جایگزینی ایجاد کند.

Unix Socket روی Windows OpenSSH و نسخه‌های مختلف یکسان پشتیبانی نمی‌شود. با `ssh -V` و `ssh -G host` و مستندات همان Build بررسی کنید. برای Portability در Windows از TCP Loopback استفاده کنید.

## ۵. تعریف Forwardها در `ssh_config`

به‌جای فرمان طولانی:

```sshconfig
Host app-tunnel
    HostName gateway.example.com
    User alice
    IdentityFile ~/.ssh/id_ed25519_gateway
    IdentitiesOnly yes
    LocalForward 127.0.0.1:15432 db.internal:5432
    LocalForward 127.0.0.1:18080 web.internal:8080
    ExitOnForwardFailure yes
    ServerAliveInterval 30
    ServerAliveCountMax 3
    RequestTTY no
```

اجرا:

```bash
ssh -N app-tunnel
```

در Windows، فایل معمولاً این‌جاست:

```text
C:\Users\Alice\.ssh\config
```

و اجرا:

```powershell
ssh.exe -N app-tunnel
```

پیکربندی مؤثر را ببینید:

```bash
ssh -G app-tunnel
```

این فرمان Secret چاپ نمی‌کند، اما مسیرها و جزئیات Policy را ممکن است نشان دهد؛ Log را با دقت به اشتراک بگذارید.

## ۶. Bastion، `ProxyJump` و `ProxyCommand`

**Bastion host (میزبان واسط امن)** نقطه‌ی کنترل‌شده‌ای است که برای رسیدن به شبکه‌ی داخلی استفاده می‌شود.

```text
Laptop ---> Bastion ---> Internal host
 public       DMZ          private network
```

### `ProxyJump`

فرمان یک‌مرحله‌ای:

```bash
ssh -J ops@bastion.example.com alice@app.internal
```

Config:

```sshconfig
Host bastion
    HostName bastion.example.com
    User ops
    IdentityFile ~/.ssh/id_ed25519_bastion
    IdentitiesOnly yes

Host app-internal
    HostName app.internal
    User alice
    IdentityFile ~/.ssh/id_ed25519_app
    IdentitiesOnly yes
    ProxyJump bastion
```

```bash
ssh app-internal
scp ./release.tar app-internal:/srv/incoming/
```

اتصال SSH سرتاسری به `app.internal` است؛ Bastion فقط جریان TCP را عبور می‌دهد. Host Key مقصد داخلی همچنان جداگانه Verify می‌شود.

چند Jump:

```bash
ssh -J user1@jump1.example.com,user2@jump2.internal alice@app.deep
```

### `ProxyCommand`

روش قدیمی‌تر و انعطاف‌پذیرتر:

```sshconfig
Host app-legacy
    HostName app.internal
    User alice
    ProxyCommand ssh -W %h:%p ops@bastion.example.com
```

`%h` و `%p` توسط OpenSSH از Host/Port مقصد جایگزین می‌شوند. `-W host:port` ورودی/خروجی استاندارد را به TCP مقصد وصل می‌کند.

از `ProxyCommand` زمانی استفاده کنید که:

- OpenSSH قدیمی `ProxyJump` ندارد؛
- واسط غیرSSH مانند `nc`، Cloud CLI یا Proxy سازمانی لازم است؛
- کنترل ویژه‌ی Transport نیاز دارید.

> مقدار `ProxyCommand` فرمان Shell است. داده‌ی غیرقابل‌اعتماد را وارد آن نکنید و Config دریافتی از منبع ناشناس را اجرا نکنید.

### Forward از طریق Bastion

```bash
ssh -NT \
  -J ops@bastion.example.com \
  -L 127.0.0.1:15432:db.internal:5432 \
  alice@app.internal
```

مقصد Forward از دید `app.internal` Connect می‌شود، نه لزوماً Bastion. این تفاوت در Firewall و DNS مهم است.

### Agent Forwarding راه‌حل Bastion نیست

برای `ProxyJump` معمولاً نیازی به `ssh -A` نیست. Agent Forwarding، Socket امضاکننده‌ی شما را در اختیار Processهای Remote قرار می‌دهد؛ مدیر یا مهاجم روی Host واسط می‌تواند تا زمان اتصال از Agent برای امضای Challenge استفاده کند. برای هر Hop کلید جدا و ProxyJump مستقیم ترجیح دارد.

## ۷. تفاوت SSH Tunnel و VPN

**VPN (شبکه‌ی خصوصی مجازی)** معمولاً یک Interface و Routeهای شبکه ایجاد می‌کند؛ SSH Tunnel یک یا چند جریان Application را حمل می‌کند.

```text
SSH forward: app -> local port/SOCKS -> SSH -> selected destination
VPN:         OS routes -> virtual interface -> VPN gateway -> subnet(s)
```

تفاوت‌های عملی:

- SSH `-L/-R`: مقصدهای TCP مشخص؛ VPN: Subnet یا شبکه‌ی گسترده؛
- `-D`: برنامه باید SOCKS بداند؛ VPN برای برنامه‌ها شفاف‌تر است؛
- SSH معمولاً UDP/ICMP را پوشش نمی‌دهد؛ VPN می‌تواند IP Packet حمل کند؛
- SSH برای دسترسی موردی و Least Privilege ساده‌تر است؛
- VPN برای Service Discovery، چندین Protocol و Routeهای سازمانی مناسب‌تر است؛
- هر دو نیازمند Policy، DNS، Logging، Key Lifecycle و کنترل Endpoint هستند.

تونل SSH را «VPN رایگان کامل» فرض نکنید. اگر هدف دسترسی شبکه‌ای عمومی است، WireGuard/IPsec یا راهکار Zero Trust Network Access ممکن است مدل مناسب‌تری باشد.

## ۸. Reverse Tunnel برای NAT و پشتیبانی

Reverse Tunnel کاربرد `-R` است که یک ماشین پشت NAT اتصال خروجی به سرور عمومی می‌سازد.

```text
Operator ---> relay.example.com:2222
                    |
                    | existing outbound SSH tunnel
                    v
              device localhost:22
```

روی Device:

```bash
ssh -NT \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 \
  -R 127.0.0.1:2222:127.0.0.1:22 \
  tunnel@relay.example.com
```

روی Relay:

```bash
ssh -p 2222 deviceuser@127.0.0.1
```

این مثال Listen را به Loopback Relay محدود می‌کند؛ Operator ابتدا باید وارد Relay شود. انتشار `0.0.0.0:2222` سطح حمله را به‌شدت افزایش می‌دهد.

برای پایداری در Linux از `systemd` استفاده کنید:

```ini
[Unit]
Description=Restricted reverse SSH tunnel
After=network-online.target
Wants=network-online.target

[Service]
User=tunnel-client
ExecStart=/usr/bin/ssh -NT \
  -o BatchMode=yes \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 \
  -R 127.0.0.1:2222:127.0.0.1:22 \
  tunnel@relay.example.com
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

در Windows می‌توان Scheduled Task یا Service Wrapper امن ساخت؛ Credential و Private Key باید فقط برای Service Account قابل‌خواندن باشد:

```powershell
ssh.exe -NT `
  -o BatchMode=yes `
  -o ExitOnForwardFailure=yes `
  -o ServerAliveInterval=30 `
  -o ServerAliveCountMax=3 `
  -R "127.0.0.1:2222:127.0.0.1:22" `
  tunnel@relay.example.com
```

### حساب محدود روی Relay

در `sshd_config` جدید:

```sshconfig
Match User tunnel
    AllowTcpForwarding remote
    PermitListen 127.0.0.1:2222
    X11Forwarding no
    AllowAgentForwarding no
    PermitTTY no
    GatewayPorts no
```

در `authorized_keys` می‌توان محدودیت Key-specific گذاشت:

```text
restrict,port-forwarding ssh-ed25519 AAAAC3... device-42
```

اما `restrict,port-forwarding` به‌تنهایی مقصد یا Listen Port را محدود نمی‌کند. قابلیت و Syntax گزینه‌هایی مانند `permitlisten=` و `permitopen=` به نسخه بستگی دارد؛ آن‌ها را همراه Policy سرور استفاده کنید:

```text
restrict,port-forwarding,permitlisten="127.0.0.1:2222" ssh-ed25519 AAAAC3... device-42
```

پس از تغییر:

```bash
sudo sshd -t
sudo systemctl reload sshd
```

## ۹. Multiplexing با `ControlMaster`

**Multiplexing (چندگانه‌سازی اتصال)** چند Session و Forward را روی یک اتصال SSH احراز هویت‌شده سوار می‌کند. Setup سریع‌تر و تعداد Connectionها کمتر می‌شود.

Linux/macOS:

```sshconfig
Host *.internal
    ControlMaster auto
    ControlPath ~/.ssh/cm-%C
    ControlPersist 10m
```

- `ControlMaster auto`: در نبود Master، یکی بساز؛ در غیر این صورت استفاده کن؛
- `%C`: Hash ترکیب Host/User/Port/Jump برای مسیر کوتاه و یکتا؛
- `ControlPersist 10m`: پس از آخرین Session، Master موقتاً بماند.

کنترل:

```bash
ssh -MNf app-internal
ssh -O check app-internal
ssh -O exit app-internal
```

افزودن Forward به Master موجود:

```bash
ssh -O forward \
  -L 127.0.0.1:15432:db.internal:5432 \
  app-internal
```

لغو Forward در نسخه‌های پشتیبان:

```bash
ssh -O cancel \
  -L 127.0.0.1:15432:db.internal:5432 \
  app-internal
```

### ریسک Control Socket

هر Process دارای دسترسی به Control Socket می‌تواند از Master موجود استفاده کند. پوشه باید خصوصی باشد:

```bash
mkdir -p ~/.ssh/control
chmod 700 ~/.ssh/control
```

```sshconfig
ControlPath ~/.ssh/control/%C
```

روی Share شبکه، `/tmp` عمومی یا Filesystem با Permission ضعیف قرار ندهید. Windows OpenSSH ممکن است Named Pipe/ControlMaster را پشتیبانی نکند یا رفتار نسخه متفاوت باشد؛ خروجی `ssh -V` و Manual همان Build مرجع است.

Multiplexing Boundary احراز هویت را تغییر می‌دهد: تغییر Key یا Config ممکن است تا بسته‌شدن Master اعمال نشود. برای تست Policy جدید، Master را ببندید.

## ۱۰. محدودیت‌های Forwarding سمت سرور

تنظیمات مهم `sshd_config`:

```sshconfig
AllowTcpForwarding yes
AllowStreamLocalForwarding yes
GatewayPorts no
PermitOpen any
PermitListen any
DisableForwarding no
```

برای یک گروه محدود:

```sshconfig
Match Group db-tunnel
    AllowTcpForwarding local
    PermitOpen db.internal:5432
    GatewayPorts no
    X11Forwarding no
    AllowAgentForwarding no
    PermitTTY no
```

برای حساب SFTP-only:

```sshconfig
Match Group sftp-only
    ForceCommand internal-sftp
    DisableForwarding yes
    PermitTTY no
```

معنا:

- `AllowTcpForwarding local|remote|yes|no`: جهت‌های TCP Forward؛
- `AllowStreamLocalForwarding`: Forward سوکت Unix؛
- `PermitOpen host:port`: مقصدهای مجاز برای Forwardهای Local/Dynamic؛
- `PermitListen host:port`: Listenهای مجاز برای Remote Forward؛
- `DisableForwarding yes`: TCP، Agent، X11 و StreamLocal را یکجا منع می‌کند؛
- `GatewayPorts`: Exposure آدرس Remote Listen.

> فقط `ForceCommand` برای جلوگیری از Forwarding کافی نیست. Forwardها Channel جدا هستند؛ صریحاً `DisableForwarding yes` یا محدودیت‌های دقیق را تنظیم کنید.

همیشه Syntax نسخه را Validate کنید:

```bash
sudo sshd -t
sudo sshd -T | grep -E \
  'allowtcpforwarding|allowstreamlocalforwarding|gatewayports|permitopen|permitlisten|disableforwarding'
```

برای دیدن اثر Match روی یک کاربر/آدرس:

```bash
sudo sshd -T \
  -C user=alice,host=client.example,addr=192.0.2.10
```

## ۱۱. Threat Model: تونل چه مرزی را دور می‌زند؟

Forwarding می‌تواند یک قابلیت قدرتمند یا مسیر دورزدن Segmentation باشد. برای هر Tunnel این Assetها و مهاجمان را بررسی کنید:

### دارایی‌ها

- Database و Admin Panel داخلی؛
- Credential داخل Application Protocol؛
- Private Key و SSH Agent؛
- DNS نام‌های داخلی؛
- Control Socket و Listening Port؛
- Log و Metadata اتصال‌ها.

### مهاجمان و سناریوها

1. **کاربر محلی دیگر روی Client:** به Forward روی `0.0.0.0` یا Control Socket ضعیف وصل می‌شود.
2. **مهاجم روی Bastion:** Agent Forwardشده یا Config/Log را سوءاستفاده می‌کند.
3. **حساب SSH سرقت‌شده:** با `-D` سرور را به Egress Proxy یا با `-R` سرویس داخلی را منتشر می‌کند.
4. **سرور SSH مخرب:** مقصد Forward را می‌بیند و می‌تواند ترافیک بدون TLS را در نقطه‌ی خروج مشاهده کند.
5. **کاربر Remote غیرمجاز:** به Remote Forward با `GatewayPorts` باز وصل می‌شود.
6. **برنامه‌ی Local آسیب‌پذیر:** از Tunnel مجاز برای دسترسی به مقصدی بیش از نیاز استفاده می‌کند.

### کنترل‌ها

- Bind پیش‌فرض روی `127.0.0.1`/`::1`؛
- کلید اختصاصی برای هر Device و Purpose؛
- `PermitOpen`، `PermitListen` و `AllowTcpForwarding` با کمترین دامنه؛
- Firewall در دو سمت و Authentication خود سرویس؛
- TLS سرتاسری حتی داخل SSH برای جداسازی Trust؛
- عدم استفاده‌ی بی‌دلیل از Agent Forwarding؛
- Log، Expiry، Rotation و Revocation کلیدها؛
- جداسازی حساب Tunnel از Shell/SFTP؛
- Rate Limit و Monitoring برای Forwardهای طولانی؛
- عدم خاموش‌کردن Host Key Verification.

نکته‌ی مهم: سرور SSH که Local/Dynamic Forward از آن خارج می‌شود، Metadata مقصد و ترافیک Plaintext بدون TLS را در Endpoint خروجی می‌بیند. «رمزشده داخل SSH» به معنی رمزگذاری سرتاسری تا Application Server نیست.

## ۱۲. مثال مرحله‌ای Linux: دسترسی امن به DB

### گام ۱: Config

```sshconfig
Host db-via-bastion
    HostName app.internal
    User alice
    ProxyJump ops@bastion.example.com
    IdentityFile ~/.ssh/id_ed25519_app
    IdentitiesOnly yes
    LocalForward 127.0.0.1:15432 db.internal:5432
    ExitOnForwardFailure yes
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

### گام ۲: بررسی Config و اتصال

```bash
ssh -G db-via-bastion
ssh -NTv db-via-bastion
```

### گام ۳: بررسی Listen

```bash
ss -lntp | grep 15432
```

باید `127.0.0.1:15432` ببینید، نه `0.0.0.0:15432`.

### گام ۴: اتصال Application

```bash
psql \
  "host=127.0.0.1 port=15432 dbname=appdb user=appuser sslmode=verify-full"
```

اگر TLS Certificate برای `db.internal` صادر شده، اتصال به IP Loopback ممکن است Hostname Verification را پیچیده کند. از قابلیت `hostaddr`/`host` Driver، SNI و CA درست مطابق مستندات Client استفاده کنید؛ TLS را خاموش نکنید.

## ۱۳. مثال مرحله‌ای Windows: Forward وب داخلی

### گام ۱: اتصال در PowerShell

```powershell
$sshArgs = @(
  "-NT"
  "-o", "ExitOnForwardFailure=yes"
  "-o", "ServerAliveInterval=30"
  "-o", "ServerAliveCountMax=3"
  "-L", "127.0.0.1:18080:web.internal:8080"
  "alice@gateway.example.com"
)
$process = Start-Process ssh.exe -ArgumentList $sshArgs -PassThru
```

آرایه‌ی Argument از ساخت Command String با ورودی غیرقابل‌اعتماد امن‌تر است، هرچند Quoting نهایی `Start-Process` به نسخه‌ی PowerShell وابسته است. Host، Port و User را از Allowlist بگیرید.

### گام ۲: بررسی Listen

```powershell
Get-NetTCPConnection -State Listen -LocalPort 18080
```

یا:

```powershell
netstat.exe -ano | Select-String ":18080"
```

### گام ۳: آزمایش

```powershell
curl.exe "http://127.0.0.1:18080/health"
```

### گام ۴: توقف

```powershell
Stop-Process -Id $process.Id
```

Process را با PID ذخیره‌شده متوقف کنید، نه با Kill کردن همه‌ی `ssh.exe`ها؛ ممکن است Sessionهای دیگر کاربر فعال باشند.

## ۱۴. عیب‌یابی نظام‌مند

### مرحله‌ی ۱: آیا SSH برقرار است؟

```bash
ssh -vvv alice@gateway.example.com
```

در Windows:

```powershell
ssh.exe -vvv alice@gateway.example.com
```

Host Key، Authentication و Config اعمال‌شده را بررسی کنید. Log Verbose ممکن است نام میزبان و مسیر کلید را افشا کند.

### مرحله‌ی ۲: آیا Forward پذیرفته شد؟

```bash
ssh -vvv -NT \
  -o ExitOnForwardFailure=yes \
  -L 127.0.0.1:15432:db.internal:5432 \
  alice@gateway.example.com
```

خطاهای رایج:

```text
bind: Address already in use
administratively prohibited
open failed: connect failed
remote port forwarding failed
```

### `Address already in use`

یک Process دیگر روی Port گوش می‌دهد:

```bash
ss -lntp | grep 15432
lsof -nP -iTCP:15432 -sTCP:LISTEN
```

PowerShell:

```powershell
Get-NetTCPConnection -State Listen -LocalPort 15432 |
  Select-Object LocalAddress, LocalPort, OwningProcess
```

Port دیگری انتخاب یا Process مالک را آگاهانه مدیریت کنید.

### `administratively prohibited`

سرور Forward را با `AllowTcpForwarding`، `PermitOpen`، `PermitListen`، `DisableForwarding` یا گزینه‌ی Key منع کرده است. این خطا را با تغییر Client دور نمی‌زنید؛ Policy سرور باید توسط Administrator بررسی شود.

### `connect failed: Name or service not known`

برای `-L`، DNS مقصد را از سرور SSH تست کنید:

```bash
ssh alice@gateway.example.com \
  'getent hosts db.internal'
```

اگر Shell مجاز نیست، Administrator باید Resolution و Route را بررسی کند.

### `Connection refused`

معمولاً Route وجود دارد اما سرویس روی مقصد/Port Listen نیست یا Firewall با Reject پاسخ می‌دهد:

```bash
ssh alice@gateway.example.com \
  'nc -vz db.internal 5432'
```

ممکن است `nc` نصب نباشد. از ابزار استاندارد محیط و Log سرویس استفاده کنید.

### Remote Forward فقط روی Loopback است

این رفتار معمولاً نتیجه‌ی `GatewayPorts no` است. اگر Exposure خارجی واقعاً لازم است:

1. `GatewayPorts clientspecified` را فقط در Scope مناسب بررسی کنید؛
2. `PermitListen` را محدود کنید؛
3. Firewall Source IP را محدود کند؛
4. سرویس مقصد Authentication/TLS داشته باشد؛
5. با `ss -lntp` آدرس واقعی Bind را تأیید کنید.

### Tunnel برقرار است اما برنامه کار نمی‌کند

- برنامه ممکن است UDP/QUIC استفاده کند؛ SSH Forward TCP است؛
- TLS Hostname/SNI با `127.0.0.1` تطبیق ندارد؛
- Proxy برنامه DNS را Local Resolve می‌کند؛ از `socks5h` استفاده کنید؛
- مقصد از دید Hop اشتباه انتخاب شده است؛
- HTTP Proxy را با SOCKS Proxy اشتباه تنظیم کرده‌اید؛
- Tunnel Idle توسط NAT/Firewall قطع شده؛ Keepalive و Policy شبکه را بررسی کنید.

### `ExitOnForwardFailure` کافی نیست

این گزینه شکست ساخت Listen اولیه را تشخیص می‌دهد، اما تضمین نمی‌کند مقصد نهایی در تمام عمر Tunnel در دسترس است. Health Check Application و Monitoring جدا لازم است.

## ۱۵. الگوهای ناامن و اصلاح آن‌ها

### انتشار ناخواسته‌ی Database

ناامن:

```bash
ssh -L 0.0.0.0:5432:db.internal:5432 user@gateway
```

محدود:

```bash
ssh -L 127.0.0.1:15432:db.internal:5432 user@gateway
```

### Reverse Tunnel عمومی

پرریسک:

```bash
ssh -R 0.0.0.0:2222:127.0.0.1:22 user@relay
```

کم‌دامنه‌تر:

```bash
ssh -R 127.0.0.1:2222:127.0.0.1:22 tunnel@relay
```

### کلید همه‌کاره

به‌جای یک کلید برای Shell، SFTP و Tunnel، کلید Tunnel را با User و Policy اختصاصی، Expiry و `PermitListen/PermitOpen` محدود کنید.

### Dynamic Proxy بدون محدودیت

`-D` می‌تواند Egress عمومی از شبکه‌ی سرور فراهم کند. روی حساب‌هایی که نیاز ندارند:

```sshconfig
AllowTcpForwarding no
```

یا برای نیاز مشخص:

```sshconfig
AllowTcpForwarding local
PermitOpen db.internal:5432
```

## ۱۶. تمرین‌ها

۱. یک `-L` برای وب‌سرور داخلی بسازید، با `ss` یا `Get-NetTCPConnection` ثابت کنید فقط روی Loopback است و سپس آن را عمداً روی Port اشغال‌شده اجرا کنید.

۲. یک `-R` Loopback بسازید و از خود سرور به آن وصل شوید. نقش Client و Server را در هر سمت دیاگرام بنویسید.

۳. با `-D` و `curl --proxy socks5h://...` آدرس خروجی را ببینید؛ سپس تفاوت DNS در `socks5` و `socks5h` را در یک محیط آزمایشی Capture کنید.

۴. `ProxyJump` را برای دو Hop تعریف کنید و با `ssh -G` Config مؤثر Host نهایی را تحلیل کنید.

۵. یک حساب Reverse Tunnel بسازید که Shell، Agent، X11 و TTY نداشته باشد و فقط `127.0.0.1:2222` را Listen کند.

۶. `ControlMaster` را فعال کنید، زمان پنج اتصال متوالی را قبل و بعد مقایسه و Permission سوکت کنترل را بررسی کنید.

۷. یک Threat Model کوتاه برای انتشار Admin Panel از طریق `-R` بنویسید: Asset، مهاجم، Trust Boundary، Abuse Case و Control.

۸. تصمیم بگیرید برای این نیاز کدام مناسب است: دسترسی TCP به یک DB، دسترسی کامل به سه Subnet، Proxy مرورگر، یا پشتیبانی Device پشت NAT. انتخاب SSH Forward/SOCKS/VPN را توجیه کنید.

## جمع‌بندی

- جهت Forward را از محل Listen تشخیص دهید: `-L` روی Client، `-R` روی Server و `-D` SOCKS روی Client.
- Bind Address تعیین می‌کند چه کسانی می‌توانند وارد Tunnel شوند؛ Loopback امن‌ترین نقطه‌ی شروع است.
- `GatewayPorts` سمت سرور Exposure Remote Forward را کنترل می‌کند.
- `ProxyJump` مسیر استاندارد Bastion است؛ برای آن معمولاً Agent Forwarding لازم نیست.
- SSH Tunnel جای VPN را در دسترسی شبکه‌ای کامل نمی‌گیرد.
- Reverse Tunnel باید با حساب اختصاصی، `PermitListen`، Firewall و Authentication محدود شود.
- StreamLocal برای Unix Socket و ControlMaster برای کاهش Setup مفیدند، اما پشتیبانی نسخه و مجوز Socket مهم است.
- Encryption کانال، Authentication سرویس مقصد و TLS سرتاسری را حذف نمی‌کند.
- محدودیت‌های `AllowTcpForwarding`، `PermitOpen`، `PermitListen` و `DisableForwarding` را از روی Threat Model تنظیم کنید.
- برای انتقال امن داده روی همین مسیرها، فصل [انتقال فایل و Mount روی SSH](./09-file-transfer-and-mounting.md) را ببینید.
