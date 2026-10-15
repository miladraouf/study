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

# ۰۸ — مدیریت کلید و ssh-agent

کلید SSH یک فایل «یک‌بار بساز و فراموش کن» نیست؛ یک credential با چرخهٔ عمر کامل است: تولید، ثبت مالکیت، ذخیره، استفاده، چرخش، ابطال و حذف. این فصل مدیریت امن کلیدهای نرم‌افزاری، سخت‌افزاری و `ssh-agent` را در Linux، macOS و Windows PowerShell پوشش می‌دهد.

## اهداف یادگیری

- الگوریتم و پارامتر مناسب برای تولید کلید انتخاب کنید.
- permission، ACL، passphrase و backup را درست مدیریت کنید.
- کلیدها را بدون outage بچرخانید و در رخداد امنیتی باطل کنید.
- `ssh-agent` و `ssh-add` را با timeout و confirmation به‌کار ببرید.
- خطر agent forwarding را تحلیل و جایگزین امن انتخاب کنید.
- PKCS#11، FIDO2 و keychainهای سیستم‌عامل را از هم تفکیک کنید.

## فهرست

1. [دارایی‌ها و انتخاب الگوریتم](#دارایی‌ها-و-انتخاب-الگوریتم)
2. [تولید کلید](#تولید-کلید)
3. [ذخیره، permission و passphrase](#ذخیره-permission-و-passphrase)
4. [توزیع کلید عمومی](#توزیع-کلید-عمومی)
5. [ssh-agent و ssh-add](#ssh-agent-و-ssh-add)
6. [خطر agent forwarding](#خطر-agent-forwarding)
7. [PKCS11 و کلیدهای سخت‌افزاری](#pkcs11-و-کلیدهای-سخت‌افزاری)
8. [keychainهای سیستم‌عامل](#keychainهای-سیستم‌عامل)
9. [rotation، revocation و backup](#rotation-revocation-و-backup)
10. [سناریوی عملی](#سناریوی-عملی)
11. [خطاهای رایج](#خطاهای-رایج)
12. [چک‌لیست](#چک‌لیست)
13. [تمرین](#تمرین)
14. [جمع‌بندی](#جمع‌بندی)

## دارایی‌ها و انتخاب الگوریتم

سه جزء را جدا نگه دارید:

- **Private key (کلید خصوصی):** توان امضا؛ باید محرمانه بماند.
- **Public key (کلید عمومی):** برای ثبت روی سرور یا CA؛ افشای آن معمولاً محرمانگی را نمی‌شکند.
- **Passphrase (عبارت عبور):** private key فایل‌محور را در حالت سکون رمز می‌کند.

الگوریتم‌های متداول:

- Ed25519: انتخاب عمومی مدرن، کوچک و سریع.
- ECDSA: سازگار، اما در برخی سیاست‌ها/پیاده‌سازی‌ها ترجیح کمتری دارد.
- RSA: برای compatibility؛ حداقل 3072 بیت و امضای RSA-SHA2، نه `ssh-rsa` مبتنی بر SHA-1.
- DSA: منسوخ و ناامن؛ استفاده نشود.
- `ed25519-sk` و `ecdsa-sk`: کلیدهای FIDO2 hardware-backed با حضور فیزیکی.

سیاست FIPS، نسخهٔ OpenSSH یا سامانهٔ قدیمی ممکن است Ed25519 را نپذیرد. انتخاب را با policy و `ssh -Q key`/`ssh -Q key-sig` نسخهٔ نصب‌شده بررسی کنید:

```bash
ssh -Q key
ssh -Q key-sig
```

هرگز یک private key را برای چند شخص یا چند محیط با سطح حساسیت متفاوت مشترک نکنید. نام فایل و comment باید مالک، دستگاه، هدف و تاریخ را قابل‌ردیابی کند، ولی secret در comment نگذارید.

## تولید کلید

### Linux و macOS

کلید Ed25519 با KDF قوی‌تر برای رمزگذاری فایل:

```bash
umask 077
ssh-keygen -t ed25519 -a 64 \
  -C "alice@workstation-prod-2026-08" \
  -f ~/.ssh/id_ed25519_prod
```

گزینهٔ `-a` تعداد roundهای **KDF (تابع مشتق‌سازی کلید)** در قالب private key را تعیین می‌کند و حدس passphrase را پرهزینه‌تر می‌سازد؛ به تعداد بیت کلید عمومی مربوط نیست.

RSA برای مقصد سازگار:

```bash
ssh-keygen -t rsa -b 3072 -a 64 \
  -C "alice@legacy-2026-08" \
  -f ~/.ssh/id_rsa_legacy
```

### Windows PowerShell

```powershell
$key = "$HOME\.ssh\id_ed25519_prod"
New-Item -ItemType Directory -Force "$HOME\.ssh" | Out-Null
ssh-keygen -t ed25519 -a 64 `
  -C "alice@windows-prod-2026-08" `
  -f $key
```

در prompt یک passphrase قوی و یکتا وارد کنید. passphrase را در command line نگذارید؛ آرگومان‌ها و history ممکن است آن را افشا کنند.

### اثرانگشت و بررسی

```bash
ssh-keygen -lf ~/.ssh/id_ed25519_prod.pub
ssh-keygen -y -f ~/.ssh/id_ed25519_prod | ssh-keygen -lf -
```

فرمان دوم public key را از private key استخراج و fingerprint آن را نشان می‌دهد. برای مشاهدهٔ قالب:

```bash
ssh-keygen -l -E sha256 -f ~/.ssh/id_ed25519_prod.pub
```

کلید را با مسیر صریح پیکربندی کنید:

```sshconfig
Host prod
    HostName prod.example.com
    User deploy
    IdentityFile ~/.ssh/id_ed25519_prod
    IdentitiesOnly yes
```

## ذخیره، permission و passphrase

### Linux/macOS

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519_prod
chmod 644 ~/.ssh/id_ed25519_prod.pub
chmod 600 ~/.ssh/config
```

بررسی:

```bash
ls -ld ~/.ssh
ls -l ~/.ssh/id_ed25519_prod*
```

مالک فایل باید همان کاربر باشد. full-disk encryption از دیسک خاموش محافظت می‌کند، ولی پس از login یا در برابر malware کاربر کافی نیست.

### Windows

NTFS ACL باید دسترسی private key را به حساب مالک و در صورت نیاز `SYSTEM` محدود کند:

```powershell
$key = "$HOME\.ssh\id_ed25519_prod"
icacls $key /inheritance:r
icacls $key /grant:r "${env:USERNAME}:(R,W)"
icacls $key
```

در محیط domain، نام principal ممکن است `DOMAIN\User` باشد. ACL را پس از تغییر بازبینی کنید؛ حذف اشتباه `SYSTEM` یا accountهای مدیریتی ممکن است با policy سازمان تعارض داشته باشد.

### انتخاب passphrase

عبارت طولانی و یکتا انتخاب کنید، نه password حساب. passphrase:

- فایل دزدیده‌شده را فوراً قابل‌استفاده نمی‌گذارد.
- در برابر keylogger یا compromise نشست باز دفاع کامل ندارد.
- با agent می‌تواند یک‌بار وارد شود، ولی agent خودش دارایی حساس است.

تغییر passphrase بدون تغییر public key:

```bash
ssh-keygen -p -a 64 -f ~/.ssh/id_ed25519_prod
```

نبود passphrase فقط برای automation کنترل‌شده و پس از threat model قابل قبول است: runner ایزوله، secret store، کلید تک‌منظوره، محدودیت `authorized_keys`، عمر کوتاه و rotation سریع. قرار دادن private key بدون passphrase در repository ممنوع است.

## توزیع کلید عمومی

با دسترسی موجود:

```bash
ssh-copy-id -i ~/.ssh/id_ed25519_prod.pub deploy@prod.example.com
```

`ssh-copy-id` در همهٔ Windowsها موجود نیست. روش قابل‌کنترل:

```powershell
$pub = Get-Content "$HOME\.ssh\id_ed25519_prod.pub" -Raw
$pub | ssh deploy@prod.example.com 'umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys'
```

این مثال برای پوستهٔ Unix سمت سرور است. پیش از append، fingerprint را با مدیر مقصد تطبیق و از duplicate جلوگیری کنید. برای سازمان، configuration management یا سامانهٔ صدور certificate بهتر از ویرایش دستی است.

پس از نصب:

```bash
ssh -o IdentitiesOnly=yes \
  -i ~/.ssh/id_ed25519_prod \
  deploy@prod.example.com
```

فقط فایل `.pub` را توزیع کنید. private key را به سرور مقصد، bastion یا workstation دیگر کپی نکنید. برای دستگاه جدید، جفت کلید جدید بسازید و public key جدید را ثبت کنید.

## ssh-agent و ssh-add

**ssh-agent (عامل نگهداری کلید SSH)** فرایندی است که کلید unlockشده را در حافظه نگه می‌دارد و درخواست امضا را از طریق socket می‌پذیرد. برنامهٔ درخواست‌کننده private key را دریافت نمی‌کند، ولی ممکن است بتواند تا زمان مجاز از آن امضا بگیرد.

### Linux

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519_prod
ssh-add -l
```

برای lifetime یک‌ساعته:

```bash
ssh-add -t 1h ~/.ssh/id_ed25519_prod
```

درخواست confirmation برای هر استفاده، در صورت داشتن askpass مناسب:

```bash
ssh-add -c ~/.ssh/id_ed25519_prod
```

ترکیب:

```bash
ssh-add -c -t 1h ~/.ssh/id_ed25519_prod
```

حذف:

```bash
ssh-add -d ~/.ssh/id_ed25519_prod
ssh-add -D
```

قفل agent:

```bash
ssh-add -x
ssh-add -X
```

قفل جایگزین خروج یا حذف کلیدها نیست و همهٔ پیاده‌سازی‌ها UX یکسان ندارند.

### macOS

macOS یک agent یکپارچه دارد. افزودن:

```bash
ssh-add --apple-use-keychain ~/.ssh/id_ed25519_prod
```

در نسخه‌های قدیمی‌تر گزینهٔ `-K` استفاده می‌شد. تنظیم محدود:

```sshconfig
Host prod
    HostName prod.example.com
    User deploy
    IdentityFile ~/.ssh/id_ed25519_prod
    AddKeysToAgent yes
    UseKeychain yes
```

`UseKeychain` افزونهٔ Apple است. برای سازگاری config میان سیستم‌ها:

```sshconfig
IgnoreUnknown UseKeychain
```

ذخیرهٔ passphrase در login keychain راحت است، اما هر compromise نشست loginشده می‌تواند از agent استفاده کند؛ timeout، screen lock و hardware-backed key همچنان مهم‌اند.

### Windows PowerShell

OpenSSH Authentication Agent را در PowerShell مدیریتی فعال کنید:

```powershell
Get-Service ssh-agent
Set-Service -Name ssh-agent -StartupType Automatic
Start-Service ssh-agent
```

سپس در نشست کاربر:

```powershell
ssh-add "$HOME\.ssh\id_ed25519_prod"
ssh-add -l
ssh-add -d "$HOME\.ssh\id_ed25519_prod"
ssh-add -D
```

Service agent و ابزارهای third-party مانند Pageant یا agent داخلی IDE ممکن است socket/protocol و محل نگهداری متفاوتی داشته باشند. مشخص کنید کدام `ssh.exe` و agent واقعاً استفاده می‌شوند:

```powershell
Get-Command ssh
Get-Command ssh-add
ssh -V
```

### رفتار انتخاب کلید

Agent ممکن است کلیدهای زیادی ارائه کند و سرور پیش از رسیدن به کلید درست `MaxAuthTries` را تمام کند:

```text
Received disconnect: Too many authentication failures
```

راه‌حل:

```bash
ssh -o IdentitiesOnly=yes -i ~/.ssh/id_ed25519_prod prod.example.com
```

یا همان تنظیم در `~/.ssh/config`. `ssh-add -l` فقط fingerprintها را نشان می‌دهد؛ `ssh-add -L` public keyها را چاپ می‌کند.

## خطر agent forwarding

**Agent forwarding (ارسال دسترسی agent به میزبان واسط)** با `ssh -A` یا `ForwardAgent yes` socket agent محلی را روی سرور راه‌دور در دسترس می‌گذارد.

```bash
ssh -A bastion.example.com
```

private key کپی نمی‌شود، اما root یا مهاجمی که روی bastion به socket forwarded دسترسی دارد، می‌تواند هنگام بازبودن نشست از agent شما برای امضای ورود به مقصدهای دیگر سوءاستفاده کند. confirmation ممکن است ریسک را کم کند، ولی prompt همیشه مقصد نهایی را به‌طور قابل‌اعتماد برای کاربر روشن نمی‌کند.

پیش‌فرض:

```sshconfig
Host *
    ForwardAgent no
```

جایگزین‌ها:

- `ProxyJump` یا `ssh -J`؛ authentication هر hop روی کلاینت انجام می‌شود.
- کلید جدا و محدود برای مقصد خاص.
- certificate کوتاه‌عمر.
- اجرای `git` یا deployment از workstation/runner مورد اعتماد.

```bash
ssh -J alice@bastion.example.com deploy@app.internal
```

اگر forwarding اجتناب‌ناپذیر است، آن را فقط برای alias مشخص، زمان کوتاه، bastion سخت‌سازی‌شده و کلید constrained فعال کنید:

```sshconfig
Host emergency-bastion
    HostName bastion.example.com
    ForwardAgent yes
```

OpenSSH جدید destination constraints را هنگام افزودن کلید پشتیبانی می‌کند:

```bash
ssh-add -h 'bastion.example.com>app.internal' ~/.ssh/id_ed25519_prod
```

پشتیبانی و semantics به نسخهٔ agent و host-keyهای شناخته‌شده وابسته است؛ قبل از اتکا آزمایش کنید. این کنترل مجوز دسترسی به bastion آلوده را بی‌خطر نمی‌کند.

## PKCS11 و کلیدهای سخت‌افزاری

**PKCS#11 (رابط استاندارد توکن رمزنگاری)** به OpenSSH اجازه می‌دهد public key و عملیات امضای smart card یا HSM را از provider بگیرد.

افزودن provider:

```bash
ssh-add -s /usr/local/lib/opensc-pkcs11.so
ssh-add -l
```

حذف:

```bash
ssh-add -e /usr/local/lib/opensc-pkcs11.so
```

استفادهٔ مستقیم:

```bash
ssh -I /usr/local/lib/opensc-pkcs11.so user@host
```

در config:

```sshconfig
Host secure-admin
    PKCS11Provider /usr/local/lib/opensc-pkcs11.so
```

مسیر provider در Linux، macOS و Windows و بین vendorها متفاوت است. DLL/shared library کد native داخل فرایند بار می‌کند؛ فقط provider امضاشده و مورد اعتماد vendor را نصب و permission مسیر را محدود کنید.

FIDO2 `*-sk` با PKCS#11 یکی نیست. OpenSSH از middleware FIDO استفاده می‌کند:

```bash
ssh-keygen -t ed25519-sk -O verify-required \
  -f ~/.ssh/id_ed25519_sk_admin
```

مزیت hardware-backed:

- private key قابل‌استخراج نیست یا به‌سختی استخراج می‌شود.
- حضور فیزیکی و PIN/biometric قابل‌الزام است.
- malware هنوز می‌تواند در نشست آلوده درخواست امضا کند؛ confirmation و محدودیت مقصد مهم‌اند.

برای redundancy، به‌جای cloneکردن secret یک token، دو token مستقل را با دو public key ثبت کنید. token یدکی را inventory و در محل امن جداگانه نگه دارید.

## keychainهای سیستم‌عامل

**OS keychain (مخزن امن سیستم‌عامل)** passphrase یا credential را با حساب login و محافظت سیستم پیوند می‌دهد:

- macOS Keychain با `UseKeychain` و `--apple-use-keychain`
- Windows OpenSSH agent به‌صورت service؛ رفتار persistence به نسخهٔ Windows/OpenSSH وابسته است
- Linux keyringها مانند GNOME Keyring یا KWallet که گاهی نقش agent را می‌گیرند

این سه مفهوم را یکی ندانید:

1. فایل private key روی دیسک
2. passphrase ذخیره‌شده در keychain
3. کلید unlockشده در agent

full-disk encryption، keychain و agent هر کدام مرز دفاعی متفاوتی دارند. بعد از unlock شدن نشست کاربر، بدافزار هم‌سطح کاربر ممکن است از agent استفاده کند. راهکارهای مناسب:

- قفل خودکار صفحه و logout
- timeout در agent
- confirmation برای کلید حساس
- hardware-backed key با touch/PIN
- جداسازی حساب روزمره و حساب مدیریتی
- به‌روزرسانی و EDR سازمانی

از ذخیرهٔ passphrase در فایل shell، environment variable، script یا CI log خودداری کنید.

## rotation، revocation و backup

### inventory

برای هر public key این metadata را نگه دارید:

```text
Fingerprint, owner, device, purpose, environments,
created-at, expires/review-at, authorized locations, status
```

private key یا passphrase را در inventory عمومی نگذارید.

### rotation بدون outage

1. روی همان دستگاه یا hardware token جدید، جفت کلید تازه بسازید.
2. public key جدید را از کانال تأییدشده کنار کلید قبلی ثبت کنید.
3. fingerprint و محدودیت‌های هر دو خط را بررسی کنید.
4. با `IdentitiesOnly=yes` و `-i new_key` ورود جدید را آزمایش کنید.
5. همهٔ مقصدها و automationها را migrate کنید.
6. public key قدیمی را از `authorized_keys`، directory، CA policy یا سامانهٔ مدیریت حذف کنید.
7. cacheهای agent و نسخه‌های backup را پاک/منقضی کنید.
8. log و inventory را به‌روزرسانی و عدم استفادهٔ کلید قدیمی را پایش کنید.

کلیدها صرفاً به‌خاطر سن نباید کورکورانه و پرریسک تعویض شوند؛ rotation دوره‌ای با فرایند خودکار و credential کوتاه‌عمر مفید است، اما eventهای اصلی عبارت‌اند از compromise، خروج فرد، تغییر نقش، گم‌شدن دستگاه و ضعف الگوریتم.

### revocation

برای public key ساده، حذف همهٔ خطوط متناظر از تمام `authorized_keys`ها روش اصلی است. بر اساس comment حذف نکنید؛ fingerprint را مقایسه کنید:

```bash
ssh-keygen -lf suspected_key.pub
```

برای certificate یا کلید در مقیاس بزرگ از KRL استفاده کنید:

```bash
# ساخت KRL جدید؛ این فرمان فایل مقصد موجود را بازنویسی می‌کند
ssh-keygen -k -f /etc/ssh/revoked.krl compromised.pub

# افزودن ابطال جدید به KRL موجود
ssh-keygen -u -k -f /etc/ssh/revoked.krl another_compromised.pub

# آزمون عضویت کلید در KRL
ssh-keygen -Q -f /etc/ssh/revoked.krl compromised.pub
```

گزینهٔ `-k` بدون `-u` برای ساخت KRL تازه است و می‌تواند ابطال‌های قبلی فایل مقصد را از بین ببرد. برای Update (به‌روزرسانی) فایل موجود از `-u -k` استفاده کنید؛ در فرایندهای حساس، KRL کامل را در فایل موقت بسازید، اعتبارسنجی کنید و سپس به‌صورت Atomic (اتمیک) جایگزین کنید.

```sshdconfig
RevokedKeys /etc/ssh/revoked.krl
```

پس از compromise:

1. دسترسی را فوراً revoke کنید.
2. token/agent/sessionهای فعال را ببندید.
3. logها را با fingerprint جست‌وجو کنید.
4. فرض کنید مقصدهایی که کلید به آن‌ها دسترسی داشته بررسی لازم دارند.
5. credential جدید روی دستگاه پاک یا token جدید بسازید.
6. علت رخداد و blast radius را ثبت کنید.

تغییر passphrase، public key افشاشده یا private key کپی‌شده را revoke نمی‌کند؛ همان جفت کلید باقی می‌ماند.

### backup

برای کلید انسانی نرم‌افزاری دو رویکرد دارید:

- backup رمزگذاری‌شده، آفلاین، محدود و دوره‌ای آزموده
- عدم backup private key و صدور کلید جدید هنگام خرابی

رویکرد دوم اغلب revocation و accountability روشن‌تری دارد. اگر backup لازم است:

- passphrase قوی و encryption مستقل backup
- محل فیزیکی/حساب جدا
- ثبت recovery و آزمون restore
- حذف امن backup پس از revocation
- عدم sync خودکار به فضای ابری عمومی

از private key روی server مقصد backup نگیرید و آن را برای «راحتی» کپی نکنید. برای hardware token، دو credential مستقل یا CA recovery طراحی کنید؛ export secret ممکن نیست و نباید هدف باشد.

## سناریوی عملی

هدف: مهاجرت مدیر `alice` از کلید نرم‌افزاری قدیمی به دو security key، بدون downtime.

1. token اصلی و یدکی مستقل تولید می‌شوند:

```bash
ssh-keygen -t ed25519-sk -O verify-required \
  -f ~/.ssh/id_ed25519_sk_admin_primary
ssh-keygen -t ed25519-sk -O verify-required \
  -f ~/.ssh/id_ed25519_sk_admin_spare
```

2. fingerprintها در inventory ثبت می‌شوند:

```bash
ssh-keygen -lf ~/.ssh/id_ed25519_sk_admin_primary.pub
ssh-keygen -lf ~/.ssh/id_ed25519_sk_admin_spare.pub
```

3. هر دو public key از فرایند configuration management به حساب نام‌دار اضافه می‌شوند.
4. config کلاینت:

```sshconfig
Host prod-admin
    HostName prod.example.com
    User alice
    IdentityFile ~/.ssh/id_ed25519_sk_admin_primary
    IdentitiesOnly yes
    ForwardAgent no
```

5. ورود با token اصلی و یدکی در نشست‌های جدا آزموده می‌شود.
6. token یدکی در محل امن و جدا، همراه runbook recovery نگهداری می‌شود.
7. کلید نرم‌افزاری قدیمی با fingerprint از همهٔ مقصدها حذف و از agent پاک می‌شود:

```bash
ssh-add -d ~/.ssh/id_ed25519_old
```

8. logها برای استفادهٔ بعدی از fingerprint قدیمی monitor و inventory به `revoked` تغییر می‌کند.

در Windows، مسیرها به شکل `$HOME\.ssh\...` هستند و همان مراحل با PowerShell و `ssh-keygen.exe` انجام می‌شود.

## خطاهای رایج

- **کپی private key به مقصد یا bastion:** مرز اعتماد را گسترش می‌دهد؛ `ProxyJump` یا کلید جدید استفاده کنید.
- **یک کلید برای همه‌چیز:** revocation کوچک را به outage بزرگ تبدیل می‌کند.
- **passphrase در script:** به history، process list یا log نشت می‌کند.
- **agent بدون timeout روی workstation مشترک:** فرصت سوءاستفاده را طولانی می‌کند.
- **`ForwardAgent yes` در `Host *`:** همهٔ مقصدها به oracle امضای agent نزدیک می‌شوند.
- **حذف کلید قدیمی پیش از تست جدید:** lockout ایجاد می‌کند؛ overlap کنترل‌شده لازم است.
- **rotation فقط با rename فایل:** material رمزنگاری عوض نشده است.
- **تکیه بر comment برای revocation:** comment identity رمزنگاری‌شده نیست؛ fingerprint معیار است.
- **backup بدون restore test:** در حادثه ممکن است خراب یا passphrase نامعلوم باشد.
- **اعتماد به permission Unix روی filesystem نامناسب:** FAT، mount شبکه یا container volume ممکن است semantics لازم را نداشته باشد.
- **بارگذاری provider PKCS#11 ناشناس:** اجرای کد native با سطح دسترسی کاربر است.
- **فرض اینکه touch token همهٔ malwareها را خنثی می‌کند:** کاربر ممکن است درخواست فریبنده را تأیید کند.

## چک‌لیست

- [ ] برای هر فرد، دستگاه و هدف کلید مستقل دارم.
- [ ] الگوریتم با policy و نسخهٔ مقصد سازگار و مدرن است.
- [ ] private key passphrase و permission/ACL مناسب دارد.
- [ ] private key هرگز به سرور یا دستگاه دیگر کپی نشده است.
- [ ] fingerprint، مالک، هدف و محل‌های مجاز inventory شده‌اند.
- [ ] agent timeout/confirmation متناسب دارد.
- [ ] `ForwardAgent` پیش‌فرض خاموش است و `ProxyJump` ترجیح داده شده.
- [ ] token اصلی و recovery مستقل و جدا هستند.
- [ ] rotation با overlap، تست و حذف کامل کلید قبلی انجام می‌شود.
- [ ] revocation و جست‌وجوی log با fingerprint تمرین شده است.
- [ ] backup رمزگذاری‌شده، محدود و restoreشده است یا آگاهانه کلید backup نمی‌شود.

## تمرین

1. یک کلید Ed25519 با نام هدفمند و passphrase بسازید؛ fingerprint و permission آن را ثبت کنید.
2. آن را با timeout ده‌دقیقه و confirmation به agent اضافه، فهرست و سپس حذف کنید.
3. با `IdentitiesOnly yes` ثابت کنید فقط کلید مورد نظر ارائه می‌شود.
4. یک migration دوکلیدی در آزمایشگاه انجام دهید: add، test، remove و log review.
5. تفاوت فایل private key، passphrase در keychain و کلید unlockشده در agent را با سه مرز تهدید توضیح دهید.
6. `ProxyJump` را جایگزین agent forwarding کنید و با `ssh -vv` مسیر اتصال را بررسی کنید.
7. runbook گم‌شدن لپ‌تاپ بنویسید: revoke، session termination، log hunt، reissue و inventory.

## جمع‌بندی

مدیریت امن کلید یعنی private key از مبدأ خود خارج نشود، هر credential کمترین دامنه و عمر لازم را داشته باشد و agent به oracle دائمی امضا تبدیل نشود. hardware-backed key خطر استخراج را کم می‌کند، اما inventory، recovery، revocation و امنیت endpoint همچنان ضروری‌اند. روش‌های احراز هویت در [فصل ۰۷](07-authentication-methods.md)، تنظیم agent و identity در [فصل ۰۶](06-client-and-server-configuration.md) و رفتار اتصال در [فصل ۰۵](05-first-connection-and-daily-usage.md) شرح داده شده‌اند.
