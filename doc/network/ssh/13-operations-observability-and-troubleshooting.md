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

# ۱۳. عملیات، مشاهده‌پذیری و عیب‌یابی SSH

## اهداف

پس از این فصل می‌توانید:

- خرابی SSH را به‌صورت لایه‌ای و بدون آزمون‌وخطای کور تشخیص دهید.
- خروجی `ssh -vvv`، پیکربندی مؤثر `sshd` و رخدادهای سیستم‌عامل را با هم تطبیق دهید.
- خطاهای شبکه، نام، کلید، مجوز، الگوریتم، PAM و SELinux را تفکیک کنید.
- راه بازیابی امن از قفل‌شدن، و پایش مبتنی بر SLO و ممیزی را طراحی کنید.

> **قاعدهٔ عملیاتی:** تا وقتی شواهد ثبت نشده‌اند، سرویس را restart نکنید و فایل‌های کلید یا `known_hosts` را حذف نکنید. این کار هم علت را پنهان می‌کند و هم ممکن است کنترل امنیتی را دور بزند.

## مدل ذهنی و روش سیستماتیک

اتصال را به این مراحل بشکنید:

1. **Name resolution (تفکیک نام):** نام به IP درست تبدیل می‌شود؟
2. **Route and transport (مسیر و انتقال):** مسیر، TCP و پورت قابل دسترس‌اند؟
3. **Identification:** دو طرف banner نسخهٔ پروتکل را مبادله می‌کنند؟
4. **KEX (تبادل کلید):** الگوریتم مشترک و host key معتبر وجود دارد؟
5. **Authentication (احراز هویت):** کاربر، کلید/گواهی، PAM و policy پذیرفته می‌شوند؟
6. **Session (نشست):** shell/command، PTY، environment و subsystem مثل SFTP اجرا می‌شوند؟

در هر مرحله چهار پرسش ثابت داشته باشید:

- **چه چیزی تغییر کرده است؟** نسخه، policy، کلید، DNS، firewall، account یا زمان سیستم.
- **خرابی کجا دیده می‌شود؟** یک کاربر، یک کلاینت، یک subnet یا همه.
- **اولین پیام قطعی چیست؟** پیام‌های بعدی معمولاً پیامدند.
- **شاهد سمت مقابل چیست؟** log کلاینت به‌تنهایی برای نتیجه‌گیری کافی نیست.

### ثبت پروندهٔ رخداد

حداقل این داده‌ها را ثبت کنید: زمان دقیق و timezone، مبدأ/مقصد، نام کاربری، hostname و IP، فرمان بدون secret، نسخهٔ کلاینت/سرور، اولین خطای قطعی، correlation با log سرور و تغییرات اخیر. کلید خصوصی، passphrase، token و محتوای کامل agent را ثبت نکنید.

## ابزار اصلی کلاینت: `ssh -vvv`

Verbose logging (ثبت مشروح) در سه سطح `-v` تا `-vvv` است:

```bash
ssh -vvv -o ConnectTimeout=10 -o ConnectionAttempts=1 user@app.example.com
ssh -G user@app.example.com | sort
ssh -Q key
ssh -Q kex
ssh -Q cipher
ssh -Q mac
```

`ssh -G` پیکربندی مؤثر کلاینت را پس از اعمال `Host`ها چاپ می‌کند. `ssh -Q` قابلیت‌های binary را نشان می‌دهد، نه الزاماً policy فعال را.

PowerShell:

```powershell
ssh.exe -vvv -o ConnectTimeout=10 -o ConnectionAttempts=1 user@app.example.com 2>&1 |
  Tee-Object -FilePath .\ssh-debug.txt
ssh.exe -G user@app.example.com
ssh.exe -V
```

### نقاط راهنما در trace

- `Connecting to ... port 22`: DNS تمام شده و تلاش TCP آغاز شده است.
- `Connection established`: TCP برقرار است؛ firewall پایه و route تا حدی درست‌اند.
- `Remote protocol version 2.0`: banner دریافت شده است.
- `kex: algorithm` و `Server host key`: مذاکره انجام شده است.
- `Host ... is known and matches`: تطبیق host key موفق است.
- `Authentications that can continue`: روش‌هایی که سرور هنوز اجازه می‌دهد.
- `Offering public key`: فقط ارائهٔ کلید؛ به معنی قبول‌شدن نیست.
- `Server accepts key`: کلید پذیرفته شده، اما امضا/PAM/session هنوز ممکن است شکست بخورد.
- `Authenticated to ...`: احراز هویت کامل شده است.
- `Entering interactive session`: کانال session باز شده است.

برای حذف اثر agent و config در یک تست کنترل‌شده:

```bash
ssh -F /dev/null -o IdentitiesOnly=yes -i ~/.ssh/id_ed25519 -vvv user@host
```

در Windows از `-F NUL` استفاده نکنید مگر رفتار نسخه را آزموده باشید؛ ساده‌تر است یک فایل config خالی موقت بسازید و مسیرش را بدهید.

## بررسی سرور: `sshd -t` و `sshd -T`

- `sshd -t`: syntax، دسترسی به host keyها و صحت پایهٔ config را بررسی می‌کند؛ daemon را تغییر نمی‌دهد.
- `sshd -T`: پیکربندی مؤثر پیش‌فرض را چاپ می‌کند.
- برای ارزیابی `Match` باید context بدهید:

```bash
sudo sshd -t
sudo sshd -T -C user=alice,host=client.example,addr=192.0.2.10 |
  grep -E '^(authenticationmethods|pubkeyauthentication|passwordauthentication|allowusers|denyusers|authorizedkeysfile|trustedusercakeys|permitrootlogin)'
sudo systemctl reload sshd
```

نام unit ممکن است در Debian/Ubuntu برابر `ssh` و در RHEL/Fedora برابر `sshd` باشد. قبل از reload:

```bash
systemctl status sshd --no-pager || systemctl status ssh --no-pager
sudo sshd -t && sudo systemctl reload sshd
```

> `reload` معمولاً نشست‌های موجود را حفظ می‌کند. با این حال همیشه یک نشست root/admin دوم و مسیر out-of-band (کنسول hypervisor/cloud/serial) نگه دارید.

## رخدادها و logها

### Linux و Unix

```bash
sudo journalctl -u sshd --since "15 min ago" --no-pager
sudo journalctl -u ssh --since "15 min ago" --no-pager
sudo journalctl _COMM=sshd -S today
sudo tail -f /var/log/auth.log      # Debian/Ubuntu در برخی پیکربندی‌ها
sudo tail -f /var/log/secure        # RHEL-family در برخی پیکربندی‌ها
```

فایل دقیق تابع syslog/journald و توزیع است. برای رخداد دشوار می‌توان موقتاً `LogLevel VERBOSE` را فعال کرد؛ `DEBUG*` ممکن است دادهٔ حساس و حجم زیاد تولید کند و برای تولید دائمی مناسب نیست.

### Windows OpenSSH Server

```powershell
Get-WinEvent -LogName "OpenSSH/Operational" -MaxEvents 100 |
  Select-Object TimeCreated, Id, LevelDisplayName, Message
Get-Service sshd
Get-Content "$env:ProgramData\ssh\sshd_config"
sshd.exe -t
```

بسته به نسخه و نصب، log می‌تواند در Event Log یا فایل‌های `%ProgramData%\ssh\logs` باشد. تنظیم `SyslogFacility LOCAL0` و `LogLevel` را با مستندات همان نسخه تطبیق دهید.

## تشخیص شبکه

### DNS، route و TCP

```bash
getent ahosts app.example.com
dig +short A app.example.com
dig +short AAAA app.example.com
ip route get 203.0.113.20
nc -vz -w 5 app.example.com 22
traceroute app.example.com
tracepath app.example.com
```

```powershell
Resolve-DnsName app.example.com
Test-NetConnection app.example.com -Port 22 -InformationLevel Detailed
tracert app.example.com
Get-NetRoute -AddressFamily IPv4
```

موارد مهم:

- پاسخ A و AAAA را جدا بررسی کنید؛ خرابی IPv6 ممکن است به تأخیر یا fail متفاوت منجر شود. برای تشخیص موقت `ssh -4` یا `ssh -6`، نه به‌عنوان درمان دائمی.
- split-horizon DNS، search suffix، VPN و proxy را لحاظ کنید.
- `ping` معیار دسترسی SSH نیست؛ ICMP ممکن است بسته باشد و TCP باز.
- packet capture را فقط با مجوز انجام دهید:

```bash
sudo tcpdump -ni any 'host 203.0.113.20 and tcp port 22'
```

سه‌راهی TCP: SYN، SYN/ACK، ACK. SYN تکراری یعنی پاسخ نمی‌رسد؛ RST فوری معمولاً رد فعال است.

## تفسیر خطاهای متداول

### `Connection timed out`

هیچ پاسخ TCP در مهلت نرسیده است. علل رایج: firewall drop، route اشتباه، IP قدیمی، security group/NACL، سرویس روی پورت دیگر یا مسیر برگشت نامتقارن.

Runbook کوتاه:

1. IPهای DNS و `ssh -4/-6` را مقایسه کنید.
2. TCP port را از همان مبدأ تست کنید.
3. route و firewall هر دو سمت و cloud controls را بررسی کنید.
4. capture دو سمت مشخص می‌کند packet کجا ناپدید می‌شود.

### `Connection refused`

مقصد یا تجهیز میانی RST داده است: listener وجود ندارد، سرویس پایین است یا firewall در حالت reject است.

```bash
sudo ss -lntp | grep ':22'
sudo systemctl status sshd
sudo sshd -t
```

### `Connection reset by peer`

TCP پس از برقراری با RST بسته شده است. علل: IDS/IPS، `MaxStartups`، fail2ban، crash، policy شبکه، banner/KEX نامعتبر یا middlebox. زمان reset را با log سرور و capture تطبیق دهید.

### `Permission denied (publickey,...)`

به معنی قابل‌دسترس نبودن شبکه نیست؛ مرحلهٔ authentication شکست خورده است:

1. username و `ssh -G host` را بررسی کنید.
2. ببینید کدام identity واقعاً offer شده است.
3. public key یا certificate سمت سرور و principal را بررسی کنید.
4. ownership/mode و policyهای `AllowUsers`، `DenyUsers`، `Match`، PAM و account expiry را بررسی کنید.

### مجوزهای فایل

در OpenSSH با `StrictModes yes`، مسیر و فایل‌های قابل نوشتن توسط دیگران رد می‌شوند. نمونهٔ رایج Linux:

```bash
chmod go-w "$HOME"
chmod 700 "$HOME/.ssh"
chmod 600 "$HOME/.ssh/authorized_keys"
chown -R "$USER":"$(id -gn)" "$HOME/.ssh"
namei -l "$HOME/.ssh/authorized_keys"
```

mode دقیق home وابسته به policy است؛ `700` همیشه الزام نیست، اما writable بودن برای group/others خطرناک است. روی NFS، ACL، root-squash و label را هم بررسی کنید:

```bash
getfacl ~/.ssh ~/.ssh/authorized_keys
ls -lZ ~/.ssh ~/.ssh/authorized_keys
restorecon -RFv ~/.ssh
```

در Windows ACL مهم است، نه POSIX mode:

```powershell
icacls "$env:USERPROFILE\.ssh"
icacls "$env:ProgramData\ssh\administrators_authorized_keys"
```

قواعد خاص گروه Administrators و مسیر فایل در Win32-OpenSSH تابع نسخه و `Match Group administrators` است.

### `Too many authentication failures`

agent کلیدهای زیادی پیش از identity درست ارائه کرده و `MaxAuthTries` تمام شده است:

```bash
ssh-add -l
ssh -o IdentitiesOnly=yes -i ~/.ssh/id_ed25519 user@host
```

`IdentitiesOnly=yes` را برای آن Host در config بگذارید. افزایش کور `MaxAuthTries` سطح حمله را بالا می‌برد.

### `REMOTE HOST IDENTIFICATION HAS CHANGED`

ممکن است rotation مشروع، نصب مجدد، تغییر backend یا حملهٔ ماشین میانی باشد. **هرگز کورکورانه حذف نکنید.**

1. fingerprint جدید را از کانال مستقل/CMDB/کنسول بگیرید.
2. علت تغییر و scope نام/آدرس را تأیید کنید.
3. فقط entry دقیق را پس از تأیید عوض کنید:

```bash
ssh-keygen -F app.example.com
ssh-keygen -R app.example.com
ssh-keyscan -t ed25519 app.example.com > candidate.keys
ssh-keygen -lf candidate.keys
```

`ssh-keyscan` اصالت را ثابت نمی‌کند؛ فقط داده جمع می‌کند. برای fleet از host certificate یا SSHFP همراه DNSSEC معتبر استفاده کنید.

### Algorithm mismatch (عدم تطابق الگوریتم)

پیام‌هایی مثل `no matching key exchange method`, `no matching host key type` یا `no matching cipher` یعنی مجموعهٔ مجاز دو طرف اشتراک ندارد.

```bash
ssh -Q kex
ssh -G legacy-host | grep -E '^(kexalgorithms|hostkeyalgorithms|ciphers|macs)'
```

استثنای موقت و محدود:

```sshconfig
Host legacy-device
    HostName 192.0.2.50
    KexAlgorithms +diffie-hellman-group14-sha256
    HostKeyAlgorithms +ssh-rsa
```

`ssh-rsa` نام الگوریتم امضای RSA/SHA-1 است، نه نوع فایل کلید RSA. OpenSSH جدید می‌تواند همان کلید RSA را با `rsa-sha2-256/512` امن‌تر استفاده کند. الگوریتم‌های قدیمی را global فعال نکنید؛ نسخه، استثنا، مالک و تاریخ حذف را ثبت کنید.

### PAM، SELinux و account policy

PAM (ماژول‌های قابل اتصال احراز هویت) می‌تواند پس از قبول کلید، account را به علت expiry، access rule، MFA یا limits رد کند:

```bash
sudo passwd -S alice
sudo chage -l alice
sudo faillock --user alice
sudo pam_tally2 --user alice 2>/dev/null
sudo ausearch -m AVC,USER_AUTH,USER_ACCT -ts recent
sudo sealert -a /var/log/audit/audit.log
```

ابزار lockout بین توزیع/نسخه فرق دارد (`pam_faillock` در سیستم‌های جدیدتر، ابزارهای قدیمی در legacy). SELinux را برای «تست» خاموش نکنید؛ AVC را تحلیل، context را با `restorecon` اصلاح و policy لازم را حداقلی کنید. `UsePAM` و semantics آن سیستم‌عامل‌محور است.

### ورود موفق ولی session شکست می‌خورد

موارد زیر را بررسی کنید:

- shell در `/etc/shells` و executable بودن آن؛ home و quota/free space.
- `ForceCommand`، `ChrootDirectory` و ownership سخت‌گیرانهٔ chroot.
- `PermitTTY`، `DisableForwarding` و options داخل `authorized_keys`.
- subsystem مربوط به SFTP.
- startup files که خروجی ناخواسته چاپ یا exit می‌کنند.

```bash
ssh user@host 'id; pwd; printf "%s\n" "$SHELL"'
sftp -vvv user@host
df -h
getent passwd user
```

## بازیابی از lockout

Runbook امن:

1. نشست فعال را باز نگه دارید؛ terminal دوم برای آزمون.
2. از کنسول cloud/hypervisor، serial، IPMI/iLO یا rescue path تأییدشده وارد شوید.
3. backup زمان‌دار config و fingerprint بگیرید.
4. `sshd -t` و سپس `sshd -T -C ...` اجرا کنید.
5. کوچک‌ترین تغییر برگشت‌پذیر را اعمال و `reload` کنید.
6. از مبدأ واقعی و با کاربر غیر root آزمایش کنید.
7. کنترل موقت را حذف، رخداد و علت ریشه‌ای را ثبت کنید.

هرگز برای بازیابی عجولانه firewall، SELinux، MFA یا host verification را global خاموش نکنید. در fleet، canary و rollback خودکار داشته باشید.

## مشاهده‌پذیری، SLO و ممیزی

Observability (مشاهده‌پذیری) یعنی بتوان از خروجی‌های سیستم وضعیت درونی را استنتاج کرد. سه منبع:

- **Metrics:** نرخ موفقیت، latency اتصال/authentication، sessionهای فعال، failure بر علت، saturation و `MaxStartups` drops.
- **Logs:** user، source IP، method، key fingerprint/certificate serial، نتیجه و علت؛ بدون secret.
- **Traces/correlation:** اتصال SSH معمولاً trace توزیع‌شدهٔ استاندارد ندارد؛ timestamp، bastion log و session ID را correlate کنید.

نمونهٔ SLI/SLO:

- SLI دسترس‌پذیری: نسبت تلاش‌های مجاز که طی ۱۰ ثانیه به authentication موفق می‌رسند.
- SLO: حداقل `99.9%` در پنجرهٔ ۳۰ روزه، با حذف maintenance مصوب.
- SLI امنیتی: درصد loginهای privileged که principal انسانی/ماشینی قابل انتساب و MFA/CA policy معتبر دارند.

Alertها باید action-oriented باشند: جهش `Failed password/publickey`، تغییر host key خارج از پنجره، افزایش latency، افت موفقیت بر ASN/subnet، نزدیک‌شدن certificate به expiry، رشد session و connection churn. scan اینترنت را از failure کاربران مجاز تفکیک کنید تا alert fatigue ایجاد نشود.

برای audit:

- `LogLevel VERBOSE` می‌تواند fingerprint کلید را ثبت کند؛ قابلیت دقیق تابع نسخه است.
- command logging با shell history قابل اتکا نیست. برای نیاز جدی از bastion/session recording، auditd یا ابزار PAM/TTY با اعلان حقوقی و کنترل دسترسی استفاده کنید.
- logها را به مقصد append-only، زمان‌همگام، دارای retention و دسترسی حداقلی ارسال کنید.
- ضبط session می‌تواند secret و دادهٔ شخصی جمع کند؛ masking، مجوز و سیاست retention لازم است.

## Runbook جامع ده‌دقیقه‌ای

1. دامنهٔ خرابی و آخرین تغییر را مشخص کنید.
2. `ssh -V` و `ssh -G host` را ثبت کنید.
3. DNS A/AAAA و IP واقعی را بررسی کنید.
4. TCP port را از مبدأ واقعی تست کنید.
5. یک بار `ssh -vvv` اجرا و اولین شکست مرحله‌ای را علامت بزنید.
6. همان timestamp/user/source را در log سرور بیابید.
7. `sshd -t` و context مربوط در `sshd -T -C` را ببینید.
8. اگر auth است: identity، permission/ACL، principal و PAM/SELinux.
9. اگر session است: shell، command، chroot، quota و subsystem.
10. fix حداقلی، تست دوم، rollback plan و post-incident ثبت شود.

## خطاهای رایج تیم‌ها

- پاک‌کردن کل `known_hosts` به‌جای اعتبارسنجی fingerprint.
- اشتباه گرفتن `Offering public key` با پذیرش کلید.
- restart پیش از جمع‌آوری log و validation.
- تست از شبکه‌ای متفاوت با مبدأ واقعی.
- اصلاح config بدون توجه به `Include` و `Match`.
- فعال‌کردن global الگوریتم legacy.
- تکیه بر ping یا port-open و نتیجه‌گیری اینکه SSH سالم است.
- تغییر هم‌زمان firewall، PAM و sshd؛ علت دیگر قابل اثبات نیست.

## تمرین

1. یک lab بسازید که `IdentitiesOnly` خاموش و agent دارای کلیدهای زیاد باشد؛ خطای `Too many authentication failures` را بازتولید و اصلاح کنید.
2. با یک `Match User`، `PasswordAuthentication` را تغییر دهید و تفاوت `sshd -T` با `sshd -T -C` را توضیح دهید.
3. host key آزمایشگاه را rotate کنید؛ runbook اعتبارسنجی out-of-band و به‌روزرسانی entry را اجرا کنید.
4. برای سه خطای timeout، refused و reset، الگوی packet و log مورد انتظار را بنویسید.
5. یک SLO و دو alert کم‌نویز برای bastion سازمان خود طراحی کنید.

## جمع‌بندی

عیب‌یابی حرفه‌ای SSH از تفکیک لایه‌ها، مقایسهٔ trace دو سمت و تغییر حداقلی ساخته می‌شود. `ssh -vvv` محل شکست را نشان می‌دهد، `sshd -t/-T` policy واقعی را روشن می‌کند و network/log/permission/PAM/SELinux علت را اثبات می‌کنند. عملیات امن نیز به مسیر بازیابی out-of-band، host verification، telemetry قابل انتساب و SLO نیاز دارد.

## ادامهٔ مسیر

- [۱۴. خودکارسازی، Git و CI/CD](14-automation-git-and-ci-cd.md)
- [۱۵. گواهی‌های OpenSSH، CA و Bastion](15-openssh-certificates-ca-and-bastions.md)
- [۱۶. کارایی، سازگاری و درون‌سازوکار پروتکل](16-performance-compatibility-and-protocol-internals.md)
