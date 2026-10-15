<style>
* { direction: rtl; text-align: right; }
h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote,
table, thead, tbody, tr, th, td, hr, strong, em, a, span, div {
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

# ۱۶. کارایی، سازگاری و درون‌سازوکار پروتکل SSH

## اهداف

پس از این فصل می‌توانید:

- مذاکرهٔ SSH-2 را از banner تا KEX، NEWKEYS، authentication و channel تحلیل کنید.
- rekey، window و flow control را به latency/throughput مرتبط کنید.
- تفاوت cipher، MAC و AEAD و اثر compression را توضیح دهید.
- keepalive، ControlMaster و QoS را بدون برداشت نادرست تنظیم کنید.
- ناسازگاری OpenSSH، PuTTY، Dropbear و تجهیزات شبکه را مهار و legacy را مهاجرت دهید.
- trace پروتکل، packet capture و محدودیت Wireshark را درست تفسیر کنید.

## لایه‌های پروتکل SSH-2

SSH-2 عملاً سه لایهٔ منطقی روی TCP دارد:

1. **Transport Layer Protocol:** شناسایی نسخه، KEX، server authentication، رمزنگاری و integrity.
2. **User Authentication Protocol:** احراز هویت کاربر با public key، password، keyboard-interactive و روش‌های دیگر.
3. **Connection Protocol:** multiplex کردن channelهای session، forwarding و subsystem.

SSH-1 منسوخ و ناامن است و نباید فعال شود. OpenSSH مدرن فقط SSH-2 را پشتیبانی می‌کند.

## از TCP تا نشست: قدم‌به‌قدم

### ۱. TCP و identification string

پس از TCP handshake، دو طرف رشته‌ای مانند زیر مبادله می‌کنند:

```text
SSH-2.0-OpenSSH_9.x
```

banner نسخهٔ نرم‌افزار الزاماً capability دقیق را ثابت نمی‌کند و ممکن است vendor patch داشته باشد. قبل از identification، برخی خطوط توضیحی طبق محدودیت RFC ممکن‌اند، ولی middleboxها ممکن است ناسازگار باشند.

### ۲. `SSH_MSG_KEXINIT`

هر طرف فهرست‌های مرتب preference برای موارد زیر می‌فرستد:

- KEX algorithm (الگوریتم تبادل کلید)؛
- server host key/signature algorithm؛
- cipher هر جهت؛
- MAC هر جهت؛
- compression هر جهت؛
- language fields.

انتخاب معمولاً اولین الگوریتم فهرست client است که در فهرست server وجود دارد؛ جزئیات negotiation را RFC و extensionها تعیین می‌کنند. ترتیب و policy نسخه‌های OpenSSH تغییر می‌کند.

```bash
ssh -Q kex
ssh -Q key
ssh -Q key-sig
ssh -Q cipher
ssh -Q mac
ssh -G host | grep -E '^(kexalgorithms|hostkeyalgorithms|ciphers|macs|compression)'
```

`ssh -Q` supported-by-binary و `ssh -G` effective client config را نشان می‌دهد.

### ۳. KEX و host authentication

KEX یک shared secret می‌سازد و exchange hash را به handshake و host identity متصل می‌کند. نمونه خانواده‌ها:

- Curve25519/ECDH؛
- finite-field Diffie-Hellman با گروه امن؛
- hybrid post-quantum KEX در OpenSSHهای جدید.

نام‌هایی مانند `sntrup761x25519-sha512@openssh.com` یا الگوریتم‌های ML-KEM hybrid بر حسب نسخه تغییر کرده‌اند. برای نام و default دقیق، release notes و `ssh -Q kex` همان binary مرجع است.

سرور exchange را با host key امضا می‌کند و کلاینت host key/certificate را با `known_hosts`، CA یا روش معتبر دیگر بررسی می‌کند. محرمانگی بدون host verification در برابر MITM کافی نیست.

### ۴. `SSH_MSG_NEWKEYS`

پس از محاسبهٔ کلیدها، هر طرف `NEWKEYS` می‌فرستد؛ از آن نقطه packetهای جهت مربوط با keyهای جدید محافظت می‌شوند. keyهای مستقل برای هر جهت مشتق می‌شوند.

### ۵. service و user authentication

کلاینت سرویس `ssh-userauth` را درخواست می‌کند. سرور روش‌های باقی‌مانده را اعلام می‌کند. در public-key auth ممکن است ابتدا probe بدون امضا و سپس درخواست امضاشده ارسال شود؛ trace `Offering public key` به‌تنهایی موفقیت نیست.

### ۶. connection و channel

پس از authentication، سرویس connection channelهایی برای این موارد ایجاد می‌کند:

- shell/exec/subsystem؛
- PTY و environment requests؛
- local/remote/dynamic forwarding؛
- agent/X11 forwarding.

یک TCP connection می‌تواند چند channel مستقل داشته باشد.

## Rekey

Rekey (تعویض مجدد کلید نشست) پس از حجم داده یا زمان مشخص KEX تازه روی همان اتصال انجام می‌دهد:

```sshconfig
Host *
    RekeyLimit 1G 1h
```

syntax، default و امکان time limit وابسته به نسخه است. مقدار خیلی کم CPU/latency و وقفه‌های موقت را زیاد می‌کند؛ مقدار خیلی بزرگ exposure کلید را افزایش می‌دهد و ممکن است limit الگوریتم را نقض کند. OpenSSH limits امن داخلی هم دارد.

در trace:

```bash
ssh -vvv host 'dd if=/dev/zero bs=1M count=2048 2>/dev/null' >/dev/null
```

عبارت‌های `rekeying in/out after ... blocks` و KEX جدید دیده می‌شوند. rekey با reconnect فرق دارد؛ channelها باقی می‌مانند، هرچند داده ممکن است کوتاه مکث کند.

## packet، sequence و integrity

SSH داده را در binary packetها با length، padding و payload حمل می‌کند. جزئیات framing با cipher mode و extensionهایی مثل encrypt-then-MAC تغییر می‌کند. sequence number برای integrity محاسباتی مهم است و روی wire به‌صورت field ساده ارسال نمی‌شود.

سه مدل:

1. **Encrypt-and-MAC قدیمی:** ساختار legacy؛ برخی ترکیب‌ها تاریخچهٔ ضعف دارند.
2. **EtM (رمزگذاری سپس MAC):** نام‌های `*-etm@openssh.com`؛ verify قبل از decrypt را بهتر می‌کند.
3. **AEAD (رمزگذاری احراز‌شده با دادهٔ وابسته):** cipher و integrity یکپارچه، مانند `chacha20-poly1305@openssh.com` یا AES-GCM.

در AEAD، فهرست MAC مذاکره‌شده عملاً برای آن cipher استفاده نمی‌شود. «AES همیشه سریع‌تر» یا «ChaCha همیشه سریع‌تر» درست نیست: AES-NI/ARM crypto acceleration، CPU، packet size و implementation تعیین‌کننده‌اند.

```bash
ssh -G host | grep -E '^(ciphers|macs)'
ssh -vv host true 2>&1 | grep -E 'kex: (server->client|client->server)'
```

FIPS یا policy سازمانی ممکن است الگوریتم‌های default را محدود کند. compliance مساوی امنیت مطلق نیست؛ benchmark و threat model هر دو لازم‌اند.

## Channel، window و flow control

هر channel یک شناسهٔ محلی، maximum packet size و receive window دارد. Receiver با `SSH_MSG_CHANNEL_WINDOW_ADJUST` اعلام می‌کند چه مقدار دادهٔ بیشتر می‌پذیرد.

این flow control (کنترل جریان) روی TCP flow control سوار است:

- TCP window کل connection را کنترل می‌کند.
- SSH channel window هر stream منطقی را کنترل می‌کند.
- application backpressure ممکن است window channel را پر کند.

اگر مصرف‌کنندهٔ یک channel داده را نخواند، همان channel متوقف می‌شود؛ implementation باید مانع اثر نامتناسب بر channelهای دیگر شود، اما همه هنوز TCP congestion و head-of-line blocking مشترک دارند.

در مسیر high bandwidth-delay product، window کوچک throughput را محدود می‌کند:

```text
required in-flight bytes ≈ bandwidth × RTT
```

مثلاً ۱ گیگابیت‌برثانیه با RTT برابر ۸۰ ms تقریباً ۱۰ MB دادهٔ در پرواز می‌خواهد. فقط تغییر SSH کافی نیست؛ TCP buffers، congestion control، CPU crypto و disk نیز اثر دارند. OpenSSH knobs عمومی محدودی برای channel window ارائه می‌دهد و patchهای vendor متفاوت‌اند؛ ابتدا اندازه‌گیری کنید.

## Multiplexing در دو سطح

### protocol channels

روی یک SSH transport چند channel باز می‌شود؛ مثلاً shell و forwarding.

### ControlMaster

OpenSSH client می‌تواند processهای بعدی را از Unix-domain control socket به connection اصلی متصل کند:

```sshconfig
Host build-*
    ControlMaster auto
    ControlPersist 2m
    ControlPath ~/.ssh/cm-%C
```

مزایا: حذف TCP/KEX/auth مجدد و بهبود شدید commandهای کوتاه در RTT بالا. هزینه‌ها:

- failure domain مشترک؛
- policy/credential قدیمی تا عمر master؛
- محدودیت `MaxSessions`؛
- socket security و طول path؛
- congestion مشترک بین transfer بزرگ و shell تعاملی.

```bash
ssh -O check build-01
ssh -O stop build-01
ssh -O exit build-01
```

`stop` معمولاً پذیرش session جدید را متوقف و `exit` master را خاتمه می‌دهد؛ semantics دقیق را با نسخه بررسی کنید.

## Compression

```sshconfig
Host slow-text-link
    Compression yes
```

compression برای متن تکراری روی لینک کم‌سرعت مفید است، اما:

- JPEG/ZIP/video و artifactهای فشرده سود ندارند و CPU را هدر می‌دهند.
- روی LAN سریع، CPU/latency ممکن است بدتر شود.
- فشرده‌سازی داده‌ای که secret و input قابل‌کنترل مهاجم را کنار هم دارد می‌تواند side-channel بسازد؛ سناریوی SSH معمولاً با وب متفاوت است ولی threat model لازم است.
- OpenSSH مدرن delayed compression را بعد از authentication به‌کار می‌گیرد؛ نام‌ها/defaultها نسخه‌محورند.

با workload واقعی A/B کنید:

```bash
time ssh -o Compression=no host 'cat /var/log/large-text' >/dev/null
time ssh -o Compression=yes host 'cat /var/log/large-text' >/dev/null
```

cache، disk و network variability را کنترل و چند بار اجرا کنید.

## Latency و throughput

### هزینه‌های latency

- DNS و reverse DNS؛
- TCP handshake؛
- KEX و host verification؛
- authentication، PAM، directory و MFA؛
- channel open و startup shell؛
- ProxyJumpهای چندگانه.

راهکارها:

- ControlMaster برای commandهای کوتاه trusted.
- DNS سالم و اجتناب از lookupهای blockشونده.
- crypto دارای acceleration و الگوریتم modern مشترک.
- cache کنترل‌شده برای directory، نه خاموش‌کردن policy.
- کاهش hop فقط با حفظ segmentation.

`UseDNS` در نسخه‌های مختلف OpenSSH default متفاوت داشته و اثر آن به auth/logging نیز وابسته است؛ قبل از تغییر `sshd -T` و trace DNS بگیرید.

### گلوگاه throughput

```bash
# تقریب شبکه/crypto بدون disk مقصد
dd if=/dev/zero bs=1M count=1024 2>/dev/null |
  time ssh host 'cat >/dev/null'

# جهت معکوس
time ssh host 'dd if=/dev/zero bs=1M count=1024 2>/dev/null' >/dev/null
```

`/dev/zero` بسیار compressible است؛ `Compression=no` بگذارید یا دادهٔ نماینده استفاده کنید. CPU هر دو سمت، single-core saturation، RTT/loss، TCP buffer، cipher، rekey، hypervisor و packet loss را اندازه بگیرید. `scp` جدید در OpenSSH به‌طور پیش‌فرض ممکن است SFTP protocol را استفاده کند؛ از نسخه 9.0 این تغییر default رخ داد و `-O` legacy SCP را درخواست می‌کند. semantics glob/path و performance می‌تواند فرق کند.

## QoS و `IPQoS`

`IPQoS` علامت DSCP/Traffic Class را برای packetهای SSH تعیین می‌کند:

```sshconfig
Host *
    IPQoS lowdelay throughput
```

دو مقدار می‌توانند برای interactive و bulk باشند، اما names، defaults و mapping نسخه‌محور است. شبکه ممکن است DSCP را remark/drop کند؛ برخی مسیرهای قدیمی با DSCP خاص مشکل داشته‌اند.

قاعده:

1. قبل/بعد packet capture و network telemetry بگیرید.
2. با تیم شبکه class policy را هماهنگ کنید.
3. انتظار پهنای‌باند جادویی نداشته باشید؛ QoS در congestion اولویت می‌دهد.
4. تغییر global برای حل timeout بدون evidence ندهید.

```bash
sudo tcpdump -vv -ni eth0 'tcp port 22'
```

## Keepalive: سه مفهوم متفاوت

### TCP keepalive

`TCPKeepAlive yes` از socket keepalive سیستم‌عامل استفاده می‌کند. interval/retry عمدتاً kernel-level و طولانی است. packet آن spoofable است و برای تشخیص سریع همیشه مناسب نیست.

### SSH application keepalive

```sshconfig
Host *
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

کلاینت پیام رمزگذاری‌شده در کانال transport می‌فرستد؛ اگر پاسخ‌ها نیایند اتصال را قطع می‌کند. زمان قطع دقیق تقریب سادهٔ `interval × count` است، ولی scheduling و state اثر دارد.

سمت سرور:

```text
ClientAliveInterval 60
ClientAliveCountMax 3
```

این‌ها idle timeout مطلق نیستند؛ اتصال سالم و بیکار پاسخ keepalive می‌دهد و باقی می‌ماند. برای محدودیت زمان session باید policy دیگری مانند shell/PAM/gateway داشته باشید.

### `ConnectTimeout`

محدود به برقراری و مراحل اولیه است، نه runtime command:

```bash
ssh -o ConnectTimeout=10 -o ConnectionAttempts=1 host true
```

برای command timeout از ابزار orchestration یا `timeout` محلی با handling نتیجه استفاده کنید:

```bash
timeout --signal=TERM --kill-after=5s 60s ssh host 'long-command'
```

قطع local تضمین نمی‌کند process remote کشته شده باشد؛ برای jobهای مهم cancellation protocol و operation ID طراحی کنید.

## سازگاری implementationها

### OpenSSH

مرجع غالب در Unix/Linux و موجود در Windows است. default الگوریتم، `scp`، optionها و certificate featureها با release تغییر می‌کنند. vendor backport یعنی banner/version به‌تنهایی کافی نیست.

```bash
ssh -V
sshd -T
ssh -Q kex
```

### PuTTY

PuTTY مجموعه‌ای مستقل از OpenSSH است:

- فایل private key معمولاً PPK است؛ PuTTYgen import/export انجام می‌دهد.
- Pageant نقش agent را دارد.
- registry/saved sessions جای `~/.ssh/config` را می‌گیرد، هرچند ابزارهای command-line مثل `plink` optionهای خود را دارند.
- نام‌گذاری و ترتیب الگوریتم‌ها در UI نسخه‌محور است.

```powershell
plink.exe -batch -v user@host "hostname"
pscp.exe -batch file.txt user@host:/tmp/
```

`-batch` prompt تعاملی را رد می‌کند. host key را از قبل pin کنید؛ پیام cache جدید را کور نپذیرید. PuTTY جدید OpenSSH certificate support محدودی/در حال تحول داشته است؛ compatibility دقیق نسخه و component را آزمایش کنید.

### Dropbear

در embedded systems سبک است، اما:

- optionها و featureها محدودترند؛
- فرمت private key ممکن است به `dropbearconvert` نیاز داشته باشد؛
- algorithm/certificate/forwarding support تابع build flags و نسخه است؛
- entropy و clock دستگاه‌های قدیمی خطر عملی‌اند.

```bash
dropbear -V
dbclient -v user@device
```

برای firmware vendor فقط شمارهٔ upstream کافی نیست؛ build options و patchها را inventory کنید.

### تجهیزات شبکه

switch/router/firewallها ممکن است:

- فقط الگوریتم‌های legacy داشته باشند؛
- کلید RSA کوچک یا DH group ضعیف بسازند؛
- subsystem/SFTP نداشته باشند؛
- CLI شبه-shell و exit status نامطمئن ارائه دهند؛
- تعداد session/KEX کم و CPU ضعیف داشته باشند؛
- config commit semantics اختصاصی داشته باشند.

از profile مقصد-محور استفاده کنید، نه downgrade global:

```sshconfig
Host legacy-switch-01
    HostName 192.0.2.40
    User netops
    IdentitiesOnly yes
    KexAlgorithms +diffie-hellman-group14-sha256
    HostKeyAlgorithms +rsa-sha2-256
```

اگر دستگاه فقط `ssh-rsa` (RSA/SHA-1)، `diffie-hellman-group1-sha1` یا cipherهای منسوخ دارد، استثنا باید network-isolated، monitored، time-bound و دارای مالک migration باشد.

## برنامهٔ مهاجرت legacy

1. **Inventory:** client/server/version/build، الگوریتم negotiated و business owner.
2. **Observe:** با log/scan مجاز، استفادهٔ واقعی را پیدا کنید؛ scanning فعال ممکن است دستگاه ضعیف را مختل کند.
3. **Classify:** lack of modern KEX، host key، user signature، cipher یا MAC را جدا کنید.
4. **Upgrade first:** firmware/OS/SSH implementation و host/user key را به‌روز کنید.
5. **Scoped bridge:** config اختصاصی host یا jump gateway محصور؛ هرگز policy global.
6. **Compensate:** segmentation، source allowlist، MFA در gateway، read-only و monitoring.
7. **Deadline:** owner، exception ID، expiry و تست حذف.
8. **Remove:** الگوریتم legacy را حذف و regression test کنید.

تفاوت مهم:

- `HostKeyAlgorithms` الگوریتم host identity/signature قابل قبول را کنترل می‌کند.
- `PubkeyAcceptedAlgorithms` یا نام قدیمی `PubkeyAcceptedKeyTypes` الگوریتم امضای user auth را کنترل می‌کند.
- `ssh-rsa` الگوریتم امضای SHA-1 است؛ یک key از نوع RSA می‌تواند `rsa-sha2-256/512` استفاده کند.

نام optionها در OpenSSH تغییر کرده است؛ config مشترک برای چند نسخه را با `ssh -G`/`sshd -T` روی هر matrix تست کنید.

## tracing و packet capture

### trace کلاینت و سرور

```bash
ssh -vvv -E ssh-debug.log user@host
sudo /usr/sbin/sshd -ddd -p 2222 -f /tmp/sshd_config_test
```

`sshd -ddd` foreground و تک‌اتصالی/آزمایشگاهی است؛ روی port جدا و با firewall مناسب اجرا کنید. log debug ممکن است metadata حساس داشته باشد.

### Wireshark/tcpdump چه می‌بیند؟

قبل از NEWKEYS:

- TCP handshake؛
- identification strings؛
- طول و timing packetها؛
- بخشی از negotiation/KEX packetها بسته به dissector.

پس از NEWKEYS، payload رمز است. برخلاف TLS رایج، صرف داشتن host private key معمولاً امکان decrypt capture با forward secrecy را نمی‌دهد. OpenSSH استاندارد key log قابل مصرف عمومی مثل `SSLKEYLOGFILE` برای Wireshark ارائه نمی‌کند.

حتی بدون decrypt می‌توان دید:

- retransmission، loss، zero window و RTT؛
- reset/FIN و idle timeout؛
- packet size/timing و rekey boundaries تقریبی؛
- DSCP و مسیر.

محدودیت‌ها:

- capture یک سمت ممکن است offload artifact مثل checksum نادرست ظاهری داشته باشد.
- clock دو capture باید sync باشد.
- snaplen و ring buffer کافی لازم است.
- metadata خود حساس است؛ access/retention را محدود کنید.
- Wireshark ممکن است extension جدید را نشناسد؛ dissector/version را ثبت کنید.

```bash
sudo tcpdump -ni any -s 0 -w ssh.pcap 'host 203.0.113.20 and tcp port 22'
```

## نقشهٔ RFC

- **RFC 4250:** شماره‌ها و نام‌های اختصاص‌یافتهٔ SSH.
- **RFC 4251:** معماری کلی SSH.
- **RFC 4252:** پروتکل user authentication.
- **RFC 4253:** transport؛ packet، KEX و encryption.
- **RFC 4254:** connection؛ channel، session و forwarding.
- **RFC 4255:** SSHFP در DNS.
- **RFC 4256:** keyboard-interactive authentication.
- **RFC 4335:** channel break extension.
- **RFC 4344:** modes CTR برای AES و دیگر cipherها.
- **RFC 4419:** Diffie-Hellman group exchange؛ بخش‌هایی با RFCهای جدید update شده‌اند.
- **RFC 4432:** RSA key exchange؛ استفادهٔ امروزی محدود/legacy.
- **RFC 4462:** GSS-API authentication و key exchange؛ updateها را بررسی کنید.
- **RFC 4716:** فرمت فایل public key.
- **RFC 4819:** Secure Shell Public Key Subsystem.
- **RFC 5647:** AES-GCM برای SSH.
- **RFC 5656:** ECDSA/ECDH.
- **RFC 6187:** X.509v3 certificates برای SSH؛ با certificate بومی OpenSSH یکی نیست.
- **RFC 6594:** اثر انگشت ECDSA و SHA-256 در رکوردهای SSHFP.
- **RFC 6668:** SHA-2 برای HMAC.
- **RFC 7479:** اثر انگشت Ed25519 در رکوردهای SSHFP.
- **RFC 8270:** افزایش minimum modulus برای DH group exchange.
- **RFC 8308:** extension negotiation با `SSH_MSG_EXT_INFO`.
- **RFC 8332:** الگوریتم‌های امضای RSA/SHA-2.
- **RFC 8709:** کلیدها و امضاهای Ed25519 و Ed448 برای SSH.
- **RFC 8731:** Curve25519/Curve448 KEX.
- **RFC 9142:** توصیه‌های الگوریتمی به‌روزتر برای SSH؛ status و updateهای بعدی IETF را نیز بررسی کنید.

الگوریتم‌های `@openssh.com` و فرمت certificate/KRL بومی ممکن است در `PROTOCOL*` مستندات OpenSSH باشند، نه RFC استاندارد. IANA registry و RFCهای obsoleting/updating را در زمان طراحی بررسی کنید.

## Runbook مشکل performance/compatibility

1. نسخه و build واقعی هر دو طرف را ثبت کنید.
2. RTT، loss، DNS و TCP establishment را جدا اندازه بگیرید.
3. با `ssh -vvv` الگوریتم negotiated و زمان هر phase را پیدا کنید.
4. auth/PAM latency را از transfer throughput جدا کنید.
5. CPU، network و disk هر دو سمت را هم‌زمان پایش کنید.
6. multiplexing/compression را A/B و workload واقعی را تکرار کنید.
7. در mismatch، دقیقاً یک category را با `ssh -Q` و config مؤثر بررسی کنید.
8. استثنای legacy فقط برای Host مشخص و با expiry.
9. capture را برای retransmission/reset/QoS بگیرید، نه انتظار decrypt payload.
10. نتیجه، baseline و rollback را ثبت کنید.

## خطاهای رایج

- یکی دانستن supported algorithms با enabled algorithms.
- benchmark با `/dev/zero` و compression روشن.
- افزایش keepalive با تصور افزایش سرعت.
- استفاده از `ClientAlive*` به‌عنوان idle session timeout.
- انتخاب cipher بر اساس شهرت بدون سنجش CPU واقعی.
- downgrade global برای یک تجهیز legacy.
- فرض decrypt شدن SSH در Wireshark با host private key.
- اشتباه گرفتن channel multiplexing با چند TCP connection.
- نادیده‌گرفتن master موجود هنگام تست config جدید.
- تمرکز بر crypto در حالی که DNS/PAM/disk گلوگاه است.

## تمرین

1. trace یک login را به TCP، KEXINIT، NEWKEYS، userauth و channel تقسیم کنید.
2. سه cipher مجاز محیط خود را با compression خاموش و workload واقعی benchmark کنید.
3. ControlMaster را روی RTT مصنوعی بالا آزمایش و latency ده فرمان کوتاه را مقایسه کنید.
4. `ServerAlive*` را تنظیم و با drop خاموش و reset تفاوت رفتار را ثبت کنید.
5. یک profile legacy محدود بسازید و migration deadline تعریف کنید.
6. capture بگیرید و retransmission، DSCP و identification را بدون decrypt تحلیل کنید.
7. برای implementationهای موجود سازمان یک compatibility matrix نسخه/الگوریتم/feature بسازید.

## جمع‌بندی

SSH یک کانال واحد ساده نیست: transport امن، authentication و channelهای multiplex روی TCP با flow control چندلایه کار می‌کنند. کارایی از RTT، KEX، CPU، window، loss، application و reuse اتصال حاصل می‌شود؛ یک knob جادویی وجود ندارد. سازگاری نیز باید با capability واقعی نسخه‌ها، استثنای محدود و مهاجرت تاریخ‌دار مدیریت شود. trace و packet capture محل و زمان خرابی را نشان می‌دهند، اما پس از NEWKEYS محتوای نشست عمداً پنهان است.

## پیوندهای این مجموعه

- [۱۳. عملیات، مشاهده‌پذیری و عیب‌یابی](13-operations-observability-and-troubleshooting.md)
- [۱۴. خودکارسازی، Git و CI/CD](14-automation-git-and-ci-cd.md)
- [۱۵. گواهی‌های OpenSSH، CA و Bastion](15-openssh-certificates-ca-and-bastions.md)
