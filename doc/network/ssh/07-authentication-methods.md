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

# ۰۷ — روش‌های احراز هویت SSH

**Authentication (احراز هویت)** پاسخ به این پرسش است که «این اتصال واقعاً متعلق به چه کاربر یا دستگاهی است؟» امنیت SSH به انتخاب یک روش قوی، محدودسازی حساب و اعتبارسنجی مستقل کلید میزبان وابسته است؛ رمزنگاری کانال به‌تنهایی هویت کاربر را ثابت نمی‌کند.

## اهداف یادگیری

- تفاوت password، public key و keyboard-interactive را توضیح دهید.
- نقش PAM را در account، session و MFA بشناسید.
- ورود چندعاملی را با `AuthenticationMethods` طراحی کنید.
- کلیدهای FIDO2 و گواهی‌های SSH را از کلید معمولی تفکیک کنید.
- گزینه‌های `authorized_keys` را برای کاهش دامنهٔ دسترسی به‌کار ببرید.
- migration احراز هویت را بدون lockout انجام دهید.

## فهرست

1. [مذاکره و مدل تهدید](#مذاکره-و-مدل-تهدید)
2. [گذرواژه](#گذرواژه)
3. [کلید عمومی](#کلید-عمومی)
4. [Keyboard-interactive، PAM و MFA](#keyboard-interactive-pam-و-mfa)
5. [FIDO2 و security key](#fido2-و-security-key)
6. [گواهی‌های SSH](#گواهی‌های-ssh)
7. [گزینه‌های authorized_keys](#گزینه‌های-authorized_keys)
8. [AuthenticationMethods](#authenticationmethods)
9. [سناریوی عملی](#سناریوی-عملی)
10. [خطاهای رایج](#خطاهای-رایج)
11. [چک‌لیست](#چک‌لیست)
12. [تمرین](#تمرین)
13. [جمع‌بندی](#جمع‌بندی)

## مذاکره و مدل تهدید

سرور با directiveهایی مانند این روش‌های مجاز را اعلام می‌کند:

```sshdconfig
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication yes
UsePAM yes
```

کلاینت می‌تواند ترتیب ترجیح را تعیین کند:

```bash
ssh -o PreferredAuthentications=publickey,keyboard-interactive user@host
```

اما کلاینت نمی‌تواند روشی را که سرور ممنوع کرده فعال کند. خروجی `ssh -vvv` فهرست روش‌های باقی‌مانده را نشان می‌دهد:

```text
Authentications that can continue: publickey,keyboard-interactive
```

پیش از انتخاب روش، تهدیدها را مشخص کنید: phishing، سرقت لپ‌تاپ، malware محلی، brute force، حساب مشترک، دسترسی ادمین سرور و نیاز به revocation. هیچ روش واحدی همهٔ این‌ها را حل نمی‌کند.

## گذرواژه

در **Password authentication (احراز هویت با گذرواژه)**، گذرواژه داخل کانال رمزگذاری‌شده به سرور فرستاده و آنجا اعتبارسنجی می‌شود.

مزایا:

- راه‌اندازی و بازیابی ساده
- سازگار با بسیاری از directoryها و policyهای موجود

ریسک‌ها:

- phishing، reuse و credential stuffing
- brute force روی سرویس اینترنتی
- افشای secret به سرور و اجزای احراز هویت
- دشواری استفادهٔ امن در automation

حداقل کنترل‌های امن:

```sshdconfig
PermitEmptyPasswords no
PermitRootLogin no
MaxAuthTries 3
LoginGraceTime 30
```

گذرواژهٔ قوی و یکتا، password manager، rate limiting بیرون SSH، log monitoring و MFA لازم‌اند. تغییر درگاه نویز اسکن را کم می‌کند ولی کنترل امنیتی اصلی نیست.

خاموش‌کردن password:

```sshdconfig
PasswordAuthentication no
```

این کار را فقط پس از ورود موفق با روش جایگزین در پنجرهٔ دوم، بررسی حساب‌های break-glass و داشتن کنسول recovery انجام دهید. `PasswordAuthentication no` لزوماً prompt شبیه گذرواژه از `keyboard-interactive` را نمی‌بندد.

## کلید عمومی

در **Public-key authentication (احراز هویت با کلید عمومی)**، کلاینت با private key یا **کلید خصوصی** امضا می‌کند و سرور امضا را با public key یا **کلید عمومی** ثبت‌شده می‌سنجد. کلید خصوصی از کلاینت خارج نمی‌شود.

جفت کلید:

```text
~/.ssh/id_ed25519          private key — محرمانه
~/.ssh/id_ed25519.pub      public key — قابل توزیع
```

سمت سرور کلید عمومی معمولاً در این فایل است:

```text
~/.ssh/authorized_keys
```

هر خط شامل نوع، دادهٔ base64 و comment اختیاری است:

```text
ssh-ed25519 AAAAC3... alice@workstation
```

نکات امنیتی:

- private key را به سرور، همکار، ایمیل یا cloud drive بدون طراحی امن کپی نکنید.
- public key secret نیست، اما باید انتساب و provenance آن کنترل شود.
- برای هر شخص/دستگاه/کاربرد کلید جدا بسازید تا revocation دقیق باشد.
- passphrase از فایل کلیدِ سرقت‌شده دفاع می‌کند؛ روش‌ها در [مدیریت کلید و agent](08-key-and-agent-management.md).

permissionهای رایج Linux/macOS:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
chmod 600 ~/.ssh/id_ed25519
chmod 644 ~/.ssh/id_ed25519.pub
```

مالکیت اشتباه یا مسیر قابل‌نوشتن برای دیگران با `StrictModes yes` باعث رد کلید می‌شود.

در Windows OpenSSH، ACL اهمیت دارد. برای حساب administrator ممکن است فایل `%PROGRAMDATA%\ssh\administrators_authorized_keys` و ACL ویژه استفاده شود؛ تنظیم مؤثر `AuthorizedKeysFile` را با `sshd -T` بررسی کنید.

کلید را هدفمند انتخاب کنید:

```sshconfig
Host prod
    HostName prod.example.com
    User deploy
    IdentityFile ~/.ssh/id_ed25519_prod
    IdentitiesOnly yes
```

## Keyboard-interactive، PAM و MFA

**Keyboard-interactive (پرسش‌وپاسخ تعاملی)** چارچوبی است که سرور یک یا چند prompt می‌فرستد؛ پاسخ می‌تواند گذرواژه، OTP یا **One-time password (گذرواژهٔ یک‌بارمصرف)**، push approval یا challenge دیگری باشد. ظاهر prompt تضمین نمی‌کند عامل واقعاً مستقل است.

```sshdconfig
KbdInteractiveAuthentication yes
```

نام قدیمی `ChallengeResponseAuthentication` در برخی نسخه‌ها alias است؛ از نام مستند نسخهٔ نصب‌شده استفاده کنید.

**PAM (ماژول‌های احراز هویت قابل‌اتصال)** در Linux زنجیره‌ای برای مراحل `auth`، `account`، `password` و `session` فراهم می‌کند. `UsePAM yes` ممکن است علاوه بر احراز هویت، این کارها را انجام دهد:

- محدودیت زمان یا حساب منقضی
- ایجاد session و resource limit
- ثبت login
- MFA با TOTP، push یا provider سازمانی

نمونهٔ مفهومی:

```sshdconfig
UsePAM yes
KbdInteractiveAuthentication yes
PasswordAuthentication no
AuthenticationMethods publickey,keyboard-interactive
```

زنجیرهٔ PAM در `/etc/pam.d/sshd` خاص توزیع است. ترتیب و control flagهایی مانند `required`، `requisite`، `sufficient` و `optional` معنای امنیتی دارند. تغییر اشتباه می‌تواند MFA را bypass یا همه را lockout کند؛ با مستند provider، حساب آزمایشی و کنسول recovery پیش بروید.

MFA یا **Multi-factor authentication (احراز هویت چندعاملی)** باید عامل‌های مستقل داشته باشد:

- چیزی که می‌دانید: PIN یا گذرواژه
- چیزی که دارید: security key یا گوشی
- چیزی که هستید: biometric، معمولاً برای unlock عامل محلی

کلید خصوصی ذخیره‌شده و OTP ذخیره‌شده روی همان لپ‌تاپ ممکن است استقلال عوامل را در برابر compromise کامل دستگاه کاهش دهد.

## FIDO2 و security key

**FIDO2 (استاندارد احراز هویت مقاوم در برابر فیشینگ)** در OpenSSH با نوع‌های `sk-ssh-ed25519@openssh.com` و `sk-ecdsa-sha2-nistp256@openssh.com` پشتیبانی می‌شود. `sk` به **Security key (کلید امنیتی سخت‌افزاری)** اشاره دارد.

تولید کلید معمولی hardware-backed:

```bash
ssh-keygen -t ed25519-sk -a 64 -f ~/.ssh/id_ed25519_sk
```

نسخهٔ resident یا **Resident key (کلید قابل‌بازیابی از authenticator)**:

```bash
ssh-keygen -t ed25519-sk -O resident -O verify-required -f ~/.ssh/id_ed25519_sk
```

گزینه‌ها:

- لمس فیزیکی معمولاً user presence را ثابت می‌کند.
- `verify-required` تأیید کاربر مانند PIN/biometric را الزام می‌کند.
- private key واقعی در authenticator می‌ماند؛ فایل محلی معمولاً handle و metadata لازم را دارد.
- resident key قابل‌بازیابی است، پس PIN قوی، inventory، ظرفیت token و فرایند گم‌شدن مهم‌اند.

بازیابی resident credentials:

```bash
ssh-keygen -K
```

این فرمان handleهای محلی تولید می‌کند؛ فایل‌های خروجی همچنان باید محافظت شوند. پشتیبانی FIDO2 به نسخهٔ OpenSSH، middleware و دسترسی USB/NFC وابسته است. در Windows PowerShell نیز اگر build OpenSSH و provider سازگار باشند همان دستورها کار می‌کنند:

```powershell
ssh-keygen -t ed25519-sk -O verify-required -f "$HOME\.ssh\id_ed25519_sk"
```

برای recovery، دو security key ثبت‌شده در مکان‌های جدا یا روش break-glass کنترل‌شده بهتر از کپی private key است.

## گواهی‌های SSH

**SSH certificate (گواهی SSH)** یک public key را با امضای **CA (مرجع صدور گواهی)**، principals، بازهٔ اعتبار و محدودیت‌ها پیوند می‌دهد. این گواهی X.509 نیست؛ قالب بومی OpenSSH دارد.

### صدور گواهی کاربر

CA در محیط امن نگهداری می‌شود:

```bash
ssh-keygen -t ed25519 -f user_ca
ssh-keygen -s user_ca \
  -I alice-2026-08-02 \
  -n alice,deploy \
  -V -5m:+8h \
  alice_id_ed25519.pub
```

خروجی `alice_id_ed25519-cert.pub` است. `-5m` skew ساعت را تحمل و `+8h` عمر را محدود می‌کند.

سرور CA مورد اعتماد را می‌شناسد:

```sshdconfig
TrustedUserCAKeys /etc/ssh/user_ca.pub
```

principalها را می‌توان با `AuthorizedPrincipalsFile` محدود کرد:

```sshdconfig
AuthorizedPrincipalsFile /etc/ssh/auth_principals/%u
```

### مزایا و محدودیت‌ها

- onboarding بدون افزودن کلید تک‌تک به همهٔ سرورها
- credential کوتاه‌عمر و policy مرکزی
- ثبت identity و serial برای audit
- trust گستردهٔ CA؛ compromise آن دامنهٔ بزرگی دارد
- OpenSSH به‌طور پیش‌فرض بررسی آنلاین revocation شبیه OCSP ندارد

برای revocation از **KRL (فهرست ابطال کلید)** استفاده کنید:

```bash
ssh-keygen -k -f revoked.krl compromised_key.pub
ssh-keygen -Q -f revoked.krl compromised_key.pub
```

و روی سرور:

```sshdconfig
RevokedKeys /etc/ssh/revoked.krl
```

KRL باید امن و سریع توزیع شود. credentialهای کوتاه‌عمر اثر تأخیر revocation را کم می‌کنند. کلید CA را روی سرورهای مقصد یا workstation روزمره نگه ندارید؛ HSM یا سامانهٔ signing محدود و auditشده ارجح است.

گواهی میزبان نیز می‌تواند prompt اعتماد اولیه را مقیاس‌پذیر کند؛ کلاینت CA میزبان را در `known_hosts` با marker زیر می‌شناسد:

```text
@cert-authority *.example.com ssh-ed25519 AAAAC3...
```

توزیع این خط باید از کانال مدیریت‌شده انجام شود. host certificate جایگزین کنترل احراز هویت کاربر نیست.

## گزینه‌های authorized_keys

قبل از نوع کلید می‌توان دامنهٔ دسترسی همان کلید را محدود کرد:

```text
restrict,from="192.0.2.0/24",command="/usr/local/sbin/receive-backup" ssh-ed25519 AAAAC3... backup@job
```

گزینه‌های مهم:

- `restrict`: مجموعه‌ای امن از محدودیت‌ها را فعال می‌کند؛ در نسخه‌های جدید OpenSSH.
- `command="..."`: فرمان اجباری؛ فرمان درخواستی ممکن است در `SSH_ORIGINAL_COMMAND` در دسترس باشد.
- `from="..."`: منبع را بر اساس IP/host pattern محدود می‌کند؛ DNS و NAT را با دقت لحاظ کنید.
- `no-agent-forwarding`: استفاده از agent forwarding را می‌بندد.
- `no-port-forwarding`: TCP forwarding را می‌بندد.
- `no-X11-forwarding`: X11 forwarding را می‌بندد.
- `no-pty`: PTY نمی‌دهد.
- `permitopen="host:port"`: مقصد local forwarding را محدود می‌کند.
- `permitlisten="host:port"`: محل remote forwarding را محدود می‌کند.
- `environment="NAME=value"`: فقط در صورت `PermitUserEnvironment` و با ریسک بالا؛ معمولاً اجتناب شود.
- `cert-authority`: خط را به CA قابل اعتماد برای user certificate تبدیل می‌کند.
- `principals="..."`: principalهای مجاز certificate را محدود می‌کند.

برای compatibility، محدودیت‌های صریح همراه `restrict` مفیدند:

```text
restrict,no-pty,no-agent-forwarding,no-port-forwarding,command="/usr/local/sbin/backup-entry" ssh-ed25519 AAAAC3... backup-2026
```

نکات عمیق:

- `command=` shell واقعی کاربر را فراخوانی می‌کند؛ wrapper باید quoting، PATH، symlink، ورودی و `SSH_ORIGINAL_COMMAND` را امن پردازش کند.
- `from=` دفاع لایه‌ای است، نه جایگزین کلید؛ IP می‌تواند پشت NAT مشترک یا پویا باشد.
- یک خط بسیار قدرتمند و یک خط محدود با همان کلید، در عمل مسیر قدرتمندتر را باز می‌گذارد.
- comment فقط metadata انسانی است و در cryptographic verification نقشی ندارد.

## AuthenticationMethods

این directive زنجیره‌های لازم را تعریف می‌کند:

```sshdconfig
AuthenticationMethods publickey,keyboard-interactive
```

ویرگول یعنی **AND**: ابتدا public key و سپس keyboard-interactive هر دو لازم‌اند.

فاصله یعنی **OR** میان زنجیره‌ها:

```sshdconfig
AuthenticationMethods publickey,keyboard-interactive publickey,password
```

یعنی یکی از دو زنجیره کافی است. وجود مسیر ضعیف‌تر می‌تواند هدف MFA را خنثی کند.

برای الزام دو کلید عمومی متفاوت:

```sshdconfig
AuthenticationMethods publickey,publickey
```

OpenSSH اجازه نمی‌دهد همان کلید دقیقاً دو بار مرحله را کامل کند. این طراحی می‌تواند یک کلید software و یک security key را ترکیب کند، اما مدیریت UX و recovery لازم است.

محدودکردن MFA به گروه:

```sshdconfig
PubkeyAuthentication yes
KbdInteractiveAuthentication yes
UsePAM yes

Match Group ssh-mfa
    AuthenticationMethods publickey,keyboard-interactive
```

تنظیمات واقعی را با `sshd -T -C` بررسی کنید. اگر keyboard-interactive به PAM وصل نیست یا PAM آن را بدون عامل دوم موفق می‌کند، صرف نام directive MFA واقعی نمی‌سازد.

## سناریوی عملی

هدف: ورود مدیران با کلید FIDO2 و OTP مبتنی بر PAM؛ حساب backup فقط با کلید محدودشده.

1. مدیر روی workstation خود کلید می‌سازد:

```bash
ssh-keygen -t ed25519-sk -O verify-required -f ~/.ssh/id_ed25519_sk_admin
```

2. فقط public key با فرایند تأییدشده ثبت می‌شود:

```text
~/.ssh/id_ed25519_sk_admin.pub -> admin account authorized_keys
```

3. سرور:

```sshdconfig
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication yes
UsePAM yes

Match Group ssh-admins
    AuthenticationMethods publickey,keyboard-interactive
    AllowAgentForwarding no
```

4. PAM provider طبق راهنمای vendor و با حساب آزمایشی تنظیم می‌شود.
5. `sshd -t` و `sshd -T -C user=alice,...` اجرا می‌شود.
6. نشست فعلی باز می‌ماند؛ در نشست دوم لمس token، PIN و OTP آزمایش می‌شوند.
7. حالت‌های failure شامل token مفقود، provider قطع و ساعت نامنطبق تمرین می‌شوند.
8. حساب backup خطی مانند زیر دارد:

```text
restrict,no-pty,command="/usr/local/sbin/backup-entry" ssh-ed25519 AAAAC3... backup-job
```

کلید خصوصی backup در secret store runner تولید/نگهداری می‌شود و به سرور مقصد کپی نمی‌شود.

## خطاهای رایج

- **برابر دانستن keyboard-interactive با MFA:** ممکن است فقط همان password را بپرسد.
- **خاموش‌کردن password و بازگذاشتن مسیر مشابه در PAM:** تنظیم مؤثر و flow واقعی را آزمایش کنید.
- **کپی private key روی چند میزبان:** blast radius و revocation را بدتر می‌کند؛ کلید جدا یا certificate کوتاه‌عمر بسازید.
- **استفاده از حساب مشترک:** attribution و offboarding از بین می‌رود.
- **اعتماد به comment کلید:** comment قابل تغییر است؛ fingerprint و inventory معیارند.
- **CA بسیار طولانی‌عمر روی لپ‌تاپ:** compromise آن همهٔ principalها را تهدید می‌کند.
- **MFA بدون recovery:** خرابی provider می‌تواند outage مدیریتی بسازد؛ break-glass باید محدود، monitor و آزموده باشد.
- **`from=` با hostname بدون شناخت DNS:** lookup و canonicalization می‌تواند رفتار غیرمنتظره بدهد.
- **wrapper اجباری قابل‌ویرایش برای کاربر:** کاربر محدودیت `command=` را دور می‌زند.
- **فرض اینکه biometric عامل راه‌دور مستقل است:** اغلب biometric فقط token محلی را unlock می‌کند.

## چک‌لیست

- [ ] روش‌ها با مدل تهدید و سطح حساسیت حساب متناسب‌اند.
- [ ] root و حساب مشترک برای ورود روزمره استفاده نمی‌شوند.
- [ ] کلید خصوصی هیچ‌گاه روی مقصد کپی نشده است.
- [ ] هر شخص، دستگاه و automation کلید یا credential جدا دارد.
- [ ] MFA واقعاً دو عامل مستقل و یک flow آزموده دارد.
- [ ] `AuthenticationMethods` مسیر ضعیف OR ایجاد نکرده است.
- [ ] `authorized_keys` برای حساب‌های ماشینی حداقل اختیار را اعمال می‌کند.
- [ ] CA، KRL، log و clock monitoring طراحی شده‌اند.
- [ ] recovery و break-glass محدود و دوره‌ای آزموده می‌شوند.
- [ ] تغییر با `sshd -t`، `sshd -T -C` و نشست دوم تأیید شده است.

## تمرین

1. خروجی `ssh -vvv` یک آزمایشگاه را بخوانید و ترتیب روش‌های امتحان‌شده را مشخص کنید.
2. یک کلید فقط برای اجرای `date` با `restrict` و `command=` بسازید و تلاش برای PTY/forwarding را بیازمایید.
3. سه عبارت `AuthenticationMethods` طراحی کنید: تک‌عاملی، دو عاملی و دو مسیر جایگزین؛ منطق AND/OR را توضیح دهید.
4. یک certificate با عمر ۱۰ دقیقه در آزمایشگاه صادر و قبل/بعد از انقضا تست کنید.
5. fingerprint یک کلید را به KRL اضافه و با `ssh-keygen -Q` وضعیتش را بررسی کنید.
6. برای گم‌شدن security key یک runbook بنویسید که revocation، کلید یدکی و audit را پوشش دهد.

## جمع‌بندی

روش امن احراز هویت فقط انتخاب «کلید به‌جای گذرواژه» نیست. هویت مستقل هر کاربر، عامل‌های واقعی MFA، محدودیت `authorized_keys`، credential کوتاه‌عمر، revocation سریع و recovery آزموده با هم امنیت را می‌سازند. تنظیم‌های سرور در [فصل ۰۶](06-client-and-server-configuration.md)، رفتار اتصال در [فصل ۰۵](05-first-connection-and-daily-usage.md) و چرخهٔ کامل کلید و agent در [فصل ۰۸](08-key-and-agent-management.md) تکمیل می‌شوند.
