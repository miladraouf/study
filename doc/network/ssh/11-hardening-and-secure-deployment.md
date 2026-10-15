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

# ۱۱. سخت‌سازی و استقرار امن SSH

این فصل یک Baseline (خط‌مبنای) عملی برای سخت‌سازی **OpenSSH (پیاده‌سازی متن‌باز SSH)** ارائه می‌کند؛ از مدیریت وصله تا معماری Bastion (میزبان واسط). هدف، کاهش سطح حمله بدون ایجاد قطع دسترسی یا تنظیمات Cargo-cult (تقلید کورکورانه) است.

> **اصل نسخه‌آگاهی:** نام گزینه‌ها، مقدار پیش‌فرض، الگوریتم‌های در دسترس و ترتیب اعمال فایل‌های `Include` میان نسخه‌های OpenSSH و بسته‌های توزیع‌ها متفاوت است. پیش از هر تغییر، مستندات همان میزبان (`man sshd_config` و `sshd -T`) و یادداشت انتشار فروشنده را مرجع قرار دهید. وجود یک گزینه در این فصل به معنی پشتیبانی نسخهٔ شما نیست.

## اهداف یادگیری

پس از این فصل می‌توانید:

- دارایی‌ها و سطح اعتماد سرویس SSH را به یک خط‌مبنای قابل ممیزی تبدیل کنید.
- احراز هویت، مجوزدهی، الگوریتم‌ها و قابلیت‌های تونل‌سازی را بر اساس نیاز واقعی محدود کنید.
- تنظیمات `sshd`، کلیدهای کاربران و SFTP (انتقال امن فایل) را با کمترین سطح دسترسی بسازید.
- کنترل‌های شبکه، سامانه‌عامل، ثبت رویداد و Bastion را به‌صورت لایه‌ای به کار ببرید.
- تغییرات را بدون Lockout (قفل‌شدن دسترسی مدیریتی) آزمایش و مرحله‌ای منتشر کنید.

## ۱. دامنه و پیش‌نیاز خط‌مبنا

ابتدا این موارد را ثبت کنید:

1. نقش میزبان: سرور تعاملی، Git، اتوماسیون، SFTP، Bastion یا تجهیز قدیمی.
2. کاربران انسانی، حساب‌های سرویس و منبع هویت هر کدام.
3. مسیرهای مدیریتی اضطراری: کنسول ابری، KVM، iLO/iDRAC یا دسترسی فیزیکی.
4. مبدأهای مجاز، نیاز به Forwarding (هدایت اتصال)، و سامانهٔ جمع‌آوری لاگ.
5. نسخهٔ واقعی daemon (سرویس پس‌زمینه)، بسته، سیستم رمزنگاری و سیاست FIPS در صورت وجود.

فرمان‌های شناسایی، با توجه به سیستم‌عامل و مجوز، می‌توانند چنین باشند:

```bash
ssh -V
sshd -T
sshd -T -C user=alice,host=server.example,addr=192.0.2.10
sshd -t
systemctl status sshd   # برخی توزیع‌ها: ssh
```

`ssh -V` نسخهٔ Client (کارخواه) را نشان می‌دهد و الزاماً نسخه یا تنظیم مؤثر سرور نیست. `sshd -T` خروجی Effective configuration (پیکربندی مؤثر) را پس از پردازش پیش‌فرض‌ها و Includeها نشان می‌دهد؛ برای بلوک‌های `Match` از `-C` استفاده کنید.

## ۲. Patching و چرخهٔ عمر

Patching (وصله‌کردن) کنترل بنیادی است؛ سخت‌سازی جای آن را نمی‌گیرد.

- بسته را از مخزن پشتیبانی‌شدهٔ فروشنده بگیرید و فهرست موجودی نسخه‌ها را نگه دارید.
- اعلان‌های امنیتی OpenSSH، توزیع، کتابخانهٔ رمزنگاری و PAM (ماژول احراز هویت قابل اتصال) را رصد کنید.
- Backport (انتقال وصله به نسخهٔ قدیمی) در توزیع‌ها رایج است؛ تنها با مقایسهٔ شمارهٔ نسخه دربارهٔ آسیب‌پذیری قضاوت نکنید.
- برای نقص بحرانی، SLA (توافق سطح خدمت) وصله، مالک، استثنا و کنترل جبرانی تعریف کنید.
- ابتدا Canary (نمونهٔ آزمایشی)، سپس هر گروه میزبان و در پایان کل ناوگان را به‌روزرسانی کنید.
- بعد از ارتقا، `sshd -t`، ورود کلیدی، MFA، SFTP و مسیر اضطراری را دوباره آزمایش کنید.
- نسخه‌های خارج از پشتیبانی را ایزوله یا جایگزین کنید؛ نگه‌داشتن الگوریتم قدیمی راه‌حل بلندمدت نیست.

## ۳. مرزبندی شبکه و Allowlist

Allowlist (فهرست مجاز) را تا حد امکان نزدیک به منبع اعمال کنید:

- SSH مدیریتی را فقط از VPN، شبکهٔ مدیریت یا Bastion بپذیرید.
- Security Group، ACL شبکه و Firewall میزبان را لایه‌ای نگه دارید.
- IPv4 و IPv6 را هر دو پوشش دهید؛ رها کردن یکی دورزدن سیاست است.
- باز کردن پورت غیرمعمول تنها نویز اسکن را کم می‌کند و کنترل امنیتی اصلی نیست.
- اگر IP مدیران متغیر است، به‌جای فهرست‌های شکننده از VPN هویت‌محور یا Bastion استفاده کنید.

نمونهٔ مفهومی `nftables`، نه نسخهٔ آمادهٔ کپی:

```nft
tcp dport 22 ip saddr { 192.0.2.0/24, 198.51.100.10 } ct state new accept
tcp dport 22 ip6 saddr { 2001:db8:100::/64 } ct state new accept
tcp dport 22 drop
```

پیش از اعمال، سینتکس، ترتیب ruleها، دسترسی کنسول و سازگاری با ابزار مدیریت Firewall توزیع را بررسی کنید.

## ۴. Least Privilege و تفکیک هویت

Least privilege (حداقل سطح دسترسی) یعنی هر هویت فقط مجوز و قابلیت لازم را داشته باشد:

- برای هر فرد حساب جداگانه بسازید؛ حساب مشترک ممیزی را از بین می‌برد.
- ورود به حساب ممتاز را ممنوع و ارتقا را با `sudo` یا سامانهٔ PAM ثبت‌شونده انجام دهید.
- حساب سرویس را غیرتعاملی، محدود به فرمان و بدون Forwarding بسازید.
- مالکیت و مجوزهای home، `.ssh` و `authorized_keys` را کنترل کنید؛ `StrictModes yes` معمولاً باید فعال بماند.
- کلید انسانی را میان افراد یا محیط‌ها به اشتراک نگذارید.
- دسترسی موقت را تاریخ‌دار و قابل لغو طراحی کنید.

نمونهٔ معمول مجوزها:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
chown -R "$USER":"$(id -gn)" ~/.ssh
```

مقادیر دقیق برای homeهای اشتراکی، ACL یا `AuthorizedKeysCommand` متفاوت است. خروجی لاگ `sshd` در صورت رد شدن کلید، علت مالکیت نامطمئن را روشن می‌کند.

## ۵. سیاست root، گذرواژه و MFA

### ۵.۱ ورود root

برای سرورهای عمومی:

```text
PermitRootLogin no
```

اگر ابزار بازیابی واقعاً به root مستقیم نیاز دارد، `prohibit-password` فقط ورود کلیدی را مجاز می‌کند، اما همچنان حسابی پرارزش و قابل هدف‌گیری باقی می‌ماند. راه بهتر معمولاً حساب نام‌دار + `sudo` + دسترسی اضطراری کنترل‌شده است. پیش از ممنوعیت، اتوماسیون و Break-glass (دسترسی اضطراری) را اصلاح کنید.

### ۵.۲ گذرواژه

پس از اثبات ورود کلیدی یا MFA:

```text
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
```

نام قدیمی `ChallengeResponseAuthentication` در برخی نسخه‌ها دیده می‌شود. `KbdInteractiveAuthentication no` می‌تواند OTP یا PAM لازم برای MFA را نیز خاموش کند؛ بنابراین در طراحی MFA آن را کورکورانه غیرفعال نکنید.

### ۵.۳ MFA

MFA (احراز هویت چندعاملی) باید دو عامل واقعاً مستقل داشته باشد. نمونهٔ مفهومی:

```text
UsePAM yes
KbdInteractiveAuthentication yes
AuthenticationMethods publickey,keyboard-interactive:pam
```

این تنظیم به تنهایی MFA را ایجاد نمی‌کند؛ پشتهٔ PAM باید OTP، Push، WebAuthn/FIDO2 یا عامل مناسب را درست اعمال کند. برای حساب‌های سرویس، automation و مسیر بازیابی، بلوک‌های `Match` کنترل‌شده تعریف کنید. Push fatigue (خستگی تأیید اعلان) و دسترس‌پذیری سرویس هویت را در Threat model (مدل تهدید) لحاظ کنید.

کلیدهای سخت‌افزاری FIDO با نوع‌هایی مانند `sk-ssh-ed25519@openssh.com` می‌توانند حضور کاربر و حفاظت سخت‌افزاری فراهم کنند، مشروط به پشتیبانی نسخهٔ Client/Server، middleware و سیاست سازمان.

## ۶. الگوریتم‌های مدرن، بدون حذف تقلیدی

الگوریتم‌های SSH سه حوزهٔ جدا دارند: KEX (تبادل کلید)، Host key (کلید هویت میزبان) و Cipher/MAC (رمز و کد اصالت پیام).

اصول:

- ابتدا پیش‌فرض نسخهٔ پشتیبانی‌شدهٔ OpenSSH را بررسی کنید؛ پیش‌فرض‌های جدید معمولاً الگوریتم‌های ناامن را حذف یا غیرفعال کرده‌اند.
- خروجی `ssh -Q cipher`، `ssh -Q kex` و `ssh -Q key` قابلیت Client محلی را نشان می‌دهد، نه لزوماً سیاست سرور.
- `sshd -T | grep -E 'ciphers|macs|kexalgorithms|hostkeyalgorithms'` سیاست مؤثر سرور را بررسی می‌کند.
- الگوریتمی را تنها به دلیل یک فهرست اینترنتی حذف نکنید؛ حذف بی‌دلیل agility (چابکی رمزنگاری)، سازگاری یا حالت FIPS را مختل می‌کند.
- الگوریتم قدیمی را سراسری فعال نکنید. برای تجهیز موروثی، شبکهٔ ایزوله، Bastion ویژه و استثنای زمان‌دار بسازید.
- `ssh-rsa` در متن تنظیمات معمولاً به امضای RSA/SHA-1 اشاره دارد، نه خود کلید RSA؛ RSA/SHA-2 ممکن است با همان کلید قابل استفاده باشد.
- اندازه و نوع کلید، امنیت پیاده‌سازی، حفاظت کلید خصوصی و قابلیت‌های نسخه را با هم ارزیابی کنید.

نمونهٔ بررسی، نه خط‌مبنای ثابت:

```bash
sshd -T | grep -E '^(ciphers|macs|kexalgorithms|hostkeyalgorithms) '
ssh -Q cipher
ssh -Q kex
ssh -Q key
```

اگر الزام compliance فهرست صریح می‌خواهد، آن را از استاندارد مصوب سازمان و قابلیت نسخه تولید و با هر ارتقا بازآزمایی کنید. فهرست صریح قدیمی ممکن است الگوریتم جدید و امن را ناخواسته مسدود کند.

## ۷. کنترل تلاش و فشار اتصال

```text
MaxAuthTries 3
LoginGraceTime 30
MaxStartups 10:30:60
PerSourceMaxStartups 3
```

- `MaxAuthTries` تعداد تلاش در هر اتصال است؛ Client دارای agent با کلیدهای زیاد ممکن است پیش از کلید درست به حد برسد. کاربران می‌توانند `IdentitiesOnly yes` تنظیم کنند.
- `LoginGraceTime` زمان تکمیل ورود است؛ مقدار بسیار کم برای MFA، شبکهٔ کند یا کاربران دارای نیاز دسترس‌پذیری مشکل می‌سازد.
- `MaxStartups start:rate:full` اتصال‌های احرازنشده را به‌صورت احتمالی drop می‌کند؛ ظرفیت، NAT مشترک و موج اتوماسیون را در نظر بگیرید.
- `PerSourceMaxStartups` در نسخه‌های قدیمی وجود ندارد و کاربران پشت NAT را یک منبع می‌بیند. پشتیبانی و گزینه‌های مرتبط مانند `PerSourceNetBlockSize` را در man page همان نسخه بررسی کنید.
- این محدودیت‌ها جایگزین MFA، حذف گذرواژه، Allowlist یا ظرفیت‌سنجی نیستند.

## ۸. AllowUsers، AllowGroups و Match

به‌جای مجاز دانستن تمام حساب‌های سیستم:

```text
AllowGroups ssh-users ssh-admins
```

یا در محیط کوچک:

```text
AllowUsers alice bob deploy@192.0.2.*
```

ملاحظات:

- ترتیب `DenyUsers`، `AllowUsers`، `DenyGroups` و `AllowGroups` و الگوی نام/مبدأ را از man page بررسی کنید.
- الگوی hostname می‌تواند به DNS وابسته شود؛ CIDR یا کنترل شبکه معمولاً قابل پیش‌بینی‌تر است.
- گروه‌های دایرکتوری مرکزی، کش NSS و outage سرویس هویت را آزمایش کنید.
- برای تفاوت نقش‌ها از `Match User`، `Match Group`، `Match Address` یا ترکیب آن‌ها استفاده کنید.
- پایان ضمنی بلوک `Match` را اشتباه نگیرید؛ برای بازگشت به دامنهٔ عمومی در نسخه‌های پشتیبان از `Match all` طبق مستندات استفاده کنید.

## ۹. محدودسازی authorized_keys

هر خط `authorized_keys` می‌تواند خود کلید را به قابلیت‌های حداقلی محدود کند:

```text
from="192.0.2.10",restrict,command="/usr/local/libexec/backup-receive" ssh-ed25519 AAAA... backup@controller
```

`restrict` در نسخه‌های پشتیبان مجموعه‌ای از محدودیت‌ها مانند منع PTY و Forwarding را فعال می‌کند؛ قابلیت نسخه را بررسی کنید. شکل صریح و سازگارتر ممکن است چنین باشد:

```text
from="192.0.2.10",no-agent-forwarding,no-port-forwarding,no-X11-forwarding,no-pty,command="/usr/local/libexec/backup-receive" ssh-ed25519 AAAA... backup
```

نکات حیاتی:

- `command=` ورودی Client را نادیده می‌گیرد، اما فرمان درخواستی ممکن است در `SSH_ORIGINAL_COMMAND` قرار گیرد؛ wrapper باید آن را allowlist و بدون shell injection پردازش کند.
- `from=` دفاع تکمیلی است و در برابر جعل مسیر یا مبدأ مورد اعتمادِ آلوده کافی نیست.
- `environment=` را فقط با نیاز روشن و همراه `PermitUserEnvironment` بررسی کنید؛ متغیرهای محیطی می‌توانند مسیر اجرای کد را تغییر دهند.
- `expiry-time=` یا SSH certificates (گواهی‌های SSH) برای دسترسی موقت، بسته به نسخه، بهتر از حذف دستی است.
- Comment انتهای کلید هویت امنیتی نیست؛ fingerprint (اثر انگشت) و مالک را در inventory ثبت کنید.

## ۱۰. ForceCommand و حساب‌های سرویس

`ForceCommand` یک فرمان یا wrapper ثابت را تحمیل می‌کند:

```text
Match Group backup-only
    AuthenticationMethods publickey
    ForceCommand /usr/local/libexec/backup-receive
    DisableForwarding yes
    PermitTTY no
    X11Forwarding no
```

`DisableForwarding` در همهٔ نسخه‌ها موجود نیست؛ در غیر این صورت قابلیت‌ها را جداگانه خاموش کنید. wrapper باید:

- مسیر مطلق و محیط حداقلی داشته باشد.
- ورودی، آرگومان و `SSH_ORIGINAL_COMMAND` را parse امن کند، نه `eval`.
- مجوز فایل و مالکیت root داشته باشد و برای کاربر قابل ویرایش نباشد.
- timeout، اندازهٔ ورودی، ثبت رویداد و کد خروج مشخص داشته باشد.
- بدون shell تعاملی و با سطح دسترسی اختصاصی اجرا شود.

## ۱۱. chroot امن برای SFTP

Chroot (محدودسازی ریشهٔ فایل‌سیستم فرایند) با `internal-sftp` سطح ابزارهای داخل محیط را کم می‌کند:

```text
Subsystem sftp internal-sftp

Match Group sftp-only
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    DisableForwarding yes
    PermitTTY no
```

ساختار پیشنهادی:

```bash
chown root:root /srv/sftp/alice
chmod 755 /srv/sftp/alice
mkdir /srv/sftp/alice/upload
chown alice:sftp-only /srv/sftp/alice/upload
chmod 750 /srv/sftp/alice/upload
```

دایرکتوری chroot و اجزای مسیر باید طبق الزامات OpenSSH تحت مالکیت root و غیرقابل‌نوشتن برای کاربر باشند؛ پوشهٔ قابل‌نوشتن را داخل آن بسازید. chroot sandbox کامل در برابر آسیب‌پذیری kernel نیست. mountها، quota، اسکن بدافزار، جلوگیری از symlinkهای نامطلوب و سیاست نگه‌داری فایل را جداگانه طراحی کنید.

## ۱۲. Firewall و Fail2ban: نقش و محدودیت

Fail2ban (ابزار مسدودسازی واکنشی بر اساس لاگ) می‌تواند نویز brute force را کم کند، اما:

- حملهٔ توزیع‌شده یا password spraying کم‌سرعت را متوقف نمی‌کند.
- پشت NAT ممکن است کاربران سالم را هم مسدود کند.
- مهاجم می‌تواند با جعل یا دست‌کاری ورودی لاگ، در برخی معماری‌ها DoS ایجاد کند.
- اگر log backend، timezone یا regex تغییر کند، ban ممکن است بی‌اثر شود.
- انباشت ruleها و هماهنگی در cluster نیازمند پایش است.

MFA، کلید، Allowlist و حذف گذرواژه کنترل‌های اصلی‌اند. Fail2ban را با jail آزمایش‌شده، مدت ban متناسب، allowlist مدیریتی محدود و هشداردهی استفاده کنید؛ نه به‌عنوان درمان ریشه‌ای.

## ۱۳. SELinux و AppArmor

MAC (کنترل دسترسی اجباری) مانند SELinux یا AppArmor خسارت compromise را محدود می‌کند:

- حالت enforcing را حفظ کنید و denialها را تحلیل کنید.
- به‌جای خاموش‌کردن policy، label، boolean یا profile حداقلی درست بسازید.
- برای پورت سفارشی SSH، home غیرمعمول، SFTP chroot و wrapper، مجوز policy لازم است.
- rule تولیدشدهٔ خودکار را بدون بازبینی اضافه نکنید؛ ممکن است بیش‌ازحد وسیع باشد.

نمونهٔ تشخیصی وابسته به توزیع:

```bash
journalctl -u sshd
ausearch -m AVC -ts recent
aa-status
```

نام service و ابزارها ممکن است متفاوت یا نصب‌نشده باشند.

## ۱۴. Logging، ممیزی و زمان

حداقل رویدادهای لازم:

- ورود موفق/ناموفق، کاربر، مبدأ، روش احراز هویت و fingerprint کلید در صورت ثبت.
- تغییر `sshd_config`، `authorized_keys`، گروه‌ها، sudo و policyهای MAC.
- شروع session، SFTP، Forwarding و استفادهٔ Break-glass متناسب با حریم خصوصی.
- restart/reload سرویس، خطای parse و تغییر Host key.

تنظیم متعارف:

```text
SyslogFacility AUTHPRIV
LogLevel VERBOSE
```

`VERBOSE` در بسیاری نسخه‌ها fingerprint کلید را بهتر ثبت می‌کند، اما حجم و دادهٔ شخصی را افزایش می‌دهد. `DEBUG` برای تولید دائمی مناسب نیست و ممکن است اطلاعات حساس بیشتری ثبت کند. لاگ‌ها را به سامانهٔ مرکزی append-resistant (مقاوم در برابر تغییر)، با NTP امن، retention، کنترل دسترسی و هشدار منتقل کنید.

ثبت کامل keystroke معمولاً پرریسک و ناقض حریم خصوصی است و ممکن است secret را ذخیره کند. برای فرمان‌های ممتاز، auditd، sudo I/O logging یا session recording کنترل‌شده را با تأیید حقوقی و امنیت مخزن بررسی کنید.

## ۱۵. Bastion و معماری دسترسی

Bastion نقطهٔ کنترل مرکزی است، اما نقطهٔ تمرکز ریسک هم هست:

- ورود مستقیم workloadها را از اینترنت ببندید و فقط Bastion/شبکهٔ مدیریت را مجاز کنید.
- MFA، دستگاه مدیریت‌شده، دسترسی کوتاه‌عمر و ثبت نشست را در درگاه اعمال کنید.
- Bastion را کوچک، وصله‌شده، بدون سرویس اضافی و جدا از workload نگه دارید.
- از `ProxyJump` به‌جای Agent forwarding عمومی استفاده کنید؛ کلید خصوصی روی Client می‌ماند.
- دسترسی Bastion به مقصدها را با هویت و شبکه محدود کنید؛ «دسترسی به Bastion» نباید معادل «دسترسی به همه‌چیز» باشد.
- چند Bastion برای availability بسازید، اما policy و log را یکپارچه نگه دارید.

نمونهٔ Client:

```sshconfig
Host app-prod-*
    User alice
    ProxyJump bastion.example.com
    IdentitiesOnly yes
    IdentityFile ~/.ssh/id_ed25519_prod
```

## ۱۶. مدیریت secret، کلید و گواهی

Secret (راز امنیتی) شامل کلید خصوصی، passphrase، کلید Host و کلید CA است:

- کلید خصوصی انسانی را در hardware token یا agent محلی محافظت‌شده نگه دارید و passphrase قوی بگذارید.
- کلید deploy را در image، repository، ticket یا log قرار ندهید؛ از secret manager و تزریق کوتاه‌عمر استفاده کنید.
- برای مقیاس بالا، SSH certificate کوتاه‌عمر با CA آفلاین/محافظت‌شده و principal محدود، لغو و ممیزی را ساده‌تر می‌کند.
- CA کاربر و CA میزبان را تفکیک کنید؛ کلید امضا را در HSM یا سامانهٔ امضای کنترل‌شده نگه دارید.
- Host key باید مختص میزبان باشد؛ clone کردن image همراه کلید Host اعتماد را مخدوش می‌کند.
- inventory شامل مالک، هدف، fingerprint، تاریخ صدور/انقضا و آخرین استفاده نگه دارید.
- rotation (چرخش کلید) را پیش از حادثه تمرین کنید؛ برای Host key دورهٔ overlap کنترل‌شده لازم است.

## ۱۷. Compliance و شواهد

Compliance (انطباق با الزام) نتیجهٔ قابل اثبات است، نه صرفاً فایل تنظیم:

- کنترل را به الزام سازمانی/قانونی، مالک و ریسک نگاشت کنید.
- خروجی `sshd -T`، نسخهٔ بسته و هش تنظیمات را دوره‌ای جمع کنید.
- استثنا برای تجهیز قدیمی باید دلیل، کنترل جبرانی، مالک و تاریخ انقضا داشته باشد.
- اسکن پیکربندی را با تست عملکردی ترکیب کنید؛ scanner ممکن است backport یا `Match` را اشتباه تفسیر کند.
- CIS/STIG/FIPS یا استاندارد مشابه را با نسخه و نقش میزبان تطبیق دهید؛ ترکیب کورکورانهٔ چند benchmark ممکن است ناسازگار باشد.
- حفظ لاگ، تفکیک وظایف و بازبینی دسترسی را به‌صورت دوره‌ای اثبات کنید.

## ۱۸. نمونهٔ توضیح‌دار sshd_config

این نمونه نقطهٔ شروع است، نه فایل قابل‌کپی برای همهٔ محیط‌ها:

```text
# فایل‌های vendor و local را با ترتیب واقعی توزیع بررسی کنید.
Include /etc/ssh/sshd_config.d/*.conf

Port 22
Protocol 2

# کلیدهای موجود را با مجوز صحیح نگه دارید؛ نوع دقیق وابسته به نسخه/سیاست است.
HostKey /etc/ssh/ssh_host_ed25519_key
HostKey /etc/ssh/ssh_host_rsa_key

PermitRootLogin no
PermitEmptyPasswords no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM yes

MaxAuthTries 3
LoginGraceTime 30
MaxStartups 10:30:60

StrictModes yes
AllowGroups ssh-users ssh-admins

X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
PermitTunnel no
PermitUserEnvironment no

ClientAliveInterval 300
ClientAliveCountMax 2

SyslogFacility AUTHPRIV
LogLevel VERBOSE

Subsystem sftp internal-sftp

Match Group ssh-admins
    AllowTcpForwarding local

Match Group sftp-only
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    DisableForwarding yes
    PermitTTY no
```

توضیح caveatها:

- `Protocol 2` در نسخه‌های جدید ممکن است منسوخ یا بی‌اثر باشد چون پروتکل ۱ حذف شده؛ اگر `sshd -t` آن را رد کرد، حذف کنید.
- تعریف صریح Host key بدون ساخت فایل مربوط، daemon را دچار خطا می‌کند. RSA می‌تواند برای RSA/SHA-2 لازم باشد و به معنی فعال‌بودن SHA-1 نیست.
- `UsePAM yes` حتی با گذرواژهٔ SSH خاموش، برای account/session policy یا MFA ممکن است لازم باشد.
- خاموش‌کردن Forwarding باید بر اساس نقش باشد. مدیران شاید به local forwarding نیاز داشته باشند؛ remote forwarding پرریسک‌تر است.
- `ClientAlive*` liveness را از کانال رمز‌شده می‌سنجد و کنترل قطعی idle فعالیت کاربر نیست.
- گروه `sftp-only` اگر در `AllowGroups` نباشد، اصلاً وارد نمی‌شود؛ خط‌مبنا باید نام آن را اضافه کند یا سیاست مجزا بسازد.
- گزینه‌های داخل `Match` و امکان بازنشانی آن‌ها نسخه‌وابسته است؛ خروجی `sshd -T -C` را ملاک بگیرید.

## ۱۹. Rollout بدون Lockout

### مرحلهٔ ۱: آماده‌سازی

- دسترسی Out-of-band (خارج از مسیر SSH) را واقعاً آزمایش کنید.
- حداقل دو نشست root/sudo موجود را باز نگه دارید.
- یک حساب Canary نام‌دار با کلید و MFA معتبر آماده کنید.
- نسخهٔ پشتیبان تنظیم و فهرست dependencyها، Includeها و policyهای PAM/MAC را ثبت کنید.
- تغییر را در پنجرهٔ کنترل‌شده و با rollback روشن انجام دهید.

### مرحلهٔ ۲: اعتبارسنجی آفلاین

فایل drop-in را با نامی که ترتیبش مشخص است ایجاد کنید و سپس:

```bash
sudo sshd -t
sudo sshd -T
sudo sshd -T -C user=alice,host=server.example,addr=192.0.2.10
```

در برخی سیستم‌ها مسیر باینری `/usr/sbin/sshd` است. پیش از reload، هر خطا باید برطرف شود.

### مرحلهٔ ۳: اجرای daemon آزمایشی

در محیط آزمایش یا با رعایت Firewall و SELinux/AppArmor، daemon دوم را روی پورت موقت و config صریح اجرا کنید:

```bash
sudo /usr/sbin/sshd -D -e -f /etc/ssh/sshd_config.candidate -p 2222
ssh -vv -p 2222 alice@server.example
```

این روش ممکن است به Host key، privilege separation، policy MAC و پورت Firewall اضافی نیاز داشته باشد. پورت آزمایشی را عمومی باز نکنید.

### مرحلهٔ ۴: reload و آزمون

```bash
sudo systemctl reload sshd
```

نام unit ممکن است `ssh` باشد. Reload معمولاً نشست‌های موجود را نگه می‌دارد، ولی این رفتار را برای بستهٔ خود تأیید کنید. **نشست فعلی را نبندید.** از یک ترمینال مستقل موارد زیر را امتحان کنید:

1. ورود کاربر مجاز با روش مورد انتظار.
2. رد شدن root، گذرواژه و کاربر غیرمجاز.
3. `sudo`، MFA، SFTP و ProxyJump.
4. رد شدن Forwarding برای نقش محدود.
5. ثبت صحیح رویداد در مخزن مرکزی.

### مرحلهٔ ۵: انتشار مرحله‌ای و rollback

- ابتدا Canary، سپس درصد کوچکی از هر نقش و در پایان کل ناوگان.
- نرخ خطای ورود، latency، بار CPU، `MaxStartups` drop و ticketهای کاربران را پایش کنید.
- اگر خطا رخ داد، از نشست باز یا کنسول، drop-in را به نسخهٔ قبلی برگردانید، `sshd -t` بزنید و reload کنید.
- تغییر اضطراری را بعداً به configuration management بازگردانید تا drift ایجاد نشود.

## ۲۰. چک‌لیست عملیاتی

- [ ] نسخه، پشتیبانی فروشنده و وضعیت وصله ثبت شده است.
- [ ] SSH فقط از مسیرها و مبدأهای لازم قابل دسترسی است.
- [ ] حساب مشترک و ورود مستقیم root حذف یا استثنای آن مستند شده است.
- [ ] ورود کلیدی/MFA پیش از خاموشی گذرواژه آزمایش شده است.
- [ ] `AllowGroups`/`AllowUsers` با هویت مرکزی و حالت outage آزموده شده است.
- [ ] Forwarding، PTY و فرمان برای هر نقش حداقلی است.
- [ ] کلیدهای سرویس با `authorized_keys` restrictions محدود شده‌اند.
- [ ] SFTP chroot مالکیت امن و پوشهٔ write جدا دارد.
- [ ] الگوریتم‌ها بر اساس نسخه و policy ارزیابی شده‌اند، نه فهرست قدیمی.
- [ ] `MaxAuthTries`، `LoginGraceTime` و `MaxStartups` ظرفیت‌سنجی شده‌اند.
- [ ] SELinux/AppArmor enforcing است و استثناها حداقلی‌اند.
- [ ] لاگ مرکزی، زمان هماهنگ و هشدار رفتار غیرعادی فعال است.
- [ ] کلیدها، CA و secretها inventory، انقضا و برنامهٔ rotation دارند.
- [ ] `sshd -t` و `sshd -T -C` در CI/CD یا کنترل تغییر اجرا می‌شود.
- [ ] Rollback و دسترسی Out-of-band آزمایش شده است.

## ۲۱. Anti-patternها

- کپی‌کردن یک `sshd_config` قدیمی بدون بررسی نسخه و نقش.
- حذف همهٔ الگوریتم‌ها جز یک مورد و از دست دادن crypto agility.
- اتکا به پورت غیرمعمول یا Fail2ban به‌جای MFA و Allowlist.
- فعال‌کردن مجدد الگوریتم قدیمی به‌صورت سراسری برای یک دستگاه legacy.
- خاموش‌کردن SELinux/AppArmor برای رفع سریع خطا.
- استفاده از یک کلید deploy روی صدها میزبان بدون انقضا یا محدودیت فرمان.
- Agent forwarding به زنجیره‌ای از میزبان‌های کم‌اعتماد.
- ذخیرهٔ کلید خصوصی در image، repository یا متغیر log‌شوندهٔ CI.
- reload بدون `sshd -t`، کنسول اضطراری و نشست باز.
- فرض اینکه «ورود موفق» تمام تست است؛ باید ممنوعیت‌ها نیز تست شوند.

## ۲۲. مثال طراحی نقش‌ها

سازمانی سه نقش دارد:

- مدیر انسانی: فقط از VPN، با کلید سخت‌افزاری + MFA، از طریق Bastion، مجاز به `sudo`.
- عامل backup: فقط از IP کنترلر، کلید اختصاصی، `ForceCommand`، بدون PTY و Forwarding.
- شریک تبادل فایل: گروه `sftp-only`، chroot اختصاصی، quota و اسکن فایل.

به‌جای یک policy عمومی، شبکه، `Match Group`، محدودیت کلید و logging برای هر نقش مستقل تعریف می‌شود. استثناهای legacy به Bastion جدا و تاریخ حذف متصل می‌شوند.

## ۲۳. سناریو و تمرین

### سناریو

پس از تنظیم `MaxAuthTries 3`، برخی مدیران با پیام `Too many authentication failures` مواجه می‌شوند، در حالی که کلید درست دارند.

### تحلیل مورد انتظار

Agent کاربر کلیدهای زیادی عرضه می‌کند و هر کدام یک تلاش محسوب می‌شود. افزایش کورکورانهٔ `MaxAuthTries` سطح دفاع را ضعیف می‌کند.

### تمرین

1. با `ssh -vv` ترتیب کلیدهای عرضه‌شده را مشاهده کنید.
2. برای Host مربوط `IdentitiesOnly yes` و `IdentityFile` دقیق تنظیم کنید.
3. خروجی `sshd -T -C` را برای کاربر و مبدأ بررسی کنید.
4. اثر تغییر را روی کاربران، automation و MFA مستند کنید.
5. یک تست منفی برای گذرواژه و Forwarding بنویسید.

### تمرین پیشرفته

برای چهار نقش «مدیر»، «CI»، «backup» و «SFTP شریک» یک ماتریس نیاز بسازید: روش احراز هویت، مبدأ، فرمان، PTY، نوع Forwarding، مدت اعتبار، log و مسیر revoke. سپس کمترین مجموعهٔ `Match` و restrictions را طراحی و با daemon آزمایشی اعتبارسنجی کنید.

## جمع‌بندی

سخت‌سازی SSH یک فهرست ثابت از گزینه‌ها نیست؛ چرخه‌ای از شناخت نقش، وصله، حداقل‌سازی دسترسی، احراز هویت مقاوم، محدودسازی قابلیت، مشاهده‌پذیری و rollout قابل بازگشت است. پیش‌فرض‌های OpenSSH و سیاست‌های توزیع با زمان تغییر می‌کنند، پس خروجی مؤثر همان نسخه و تست‌های مثبت و منفی باید مرجع تصمیم باشند. کنترل شبکه، MFA، کلید کوتاه‌عمر، Bastion و MAC دفاع‌های مکمل‌اند و هیچ‌کدام به‌تنهایی جای طراحی اعتماد و پاسخ‌گویی عملیاتی را نمی‌گیرد.
