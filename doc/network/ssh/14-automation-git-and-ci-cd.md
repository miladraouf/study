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

# ۱۴. خودکارسازی، Git و CI/CD با SSH

## اهداف

در پایان می‌توانید:

- اتصال noninteractive (غیرتعاملی) را fail-fast، قابل تکرار و قابل ممیزی بسازید.
- exit status، stdin و quoting چندلایه را درست مدیریت کنید.
- Git over SSH، deploy key و machine user را با کمترین اختیار طراحی کنید.
- host verification و secret lifecycle را در CI/CD ایمن پیاده کنید.
- Ansible، multiplexing و idempotency را آگاهانه به‌کار ببرید و از `sshpass` دوری کنید.

## قرارداد یک job غیرتعاملی

job نباید منتظر prompt بماند. ورودی، هویت، اعتماد به host، timeout و خروجی باید صریح باشند:

```bash
ssh \
  -o BatchMode=yes \
  -o ConnectTimeout=10 \
  -o ConnectionAttempts=1 \
  -o ServerAliveInterval=15 \
  -o ServerAliveCountMax=2 \
  -o IdentitiesOnly=yes \
  -i "$SSH_KEY_FILE" \
  deploy@app.example.com \
  'sudo -n /opt/app/bin/health-check'
```

`BatchMode=yes` پرسش passphrase/password و برخی promptها را غیرفعال می‌کند؛ host key ناشناخته همچنان باید با policy مشخص مدیریت شود. `sudo -n` نیز prompt رمز را به failure تبدیل می‌کند.

برای shell script:

```bash
set -euo pipefail

if output=$(ssh -o BatchMode=yes deploy@app.example.com \
  '/opt/app/bin/health-check' 2>&1); then
  printf '%s\n' "$output"
else
  rc=$?
  printf 'deployment failed: %s\n' "$output" >&2
  exit "$rc"
fi
```

قرار دادن assignment در شرط `if` اجازه می‌دهد status واقعی `ssh` در شاخهٔ `else` از `$?` خوانده شود. الگوی `if ! output=$(...); then rc=$?` نادرست است، چون `!` status را معکوس می‌کند و `$?` داخل شاخه معمولاً صفر خواهد بود. انتقال داده و argument به مقصد نیز باید با stdin یا quoting ساختاریافته انجام شود که در ادامه می‌آید.

## exit status و مرزهای خطا

`ssh host command` در حالت عادی exit status فرمان remote را برمی‌گرداند. اگر transport/session ایجاد نشود، OpenSSH معمولاً `255` می‌دهد. اما:

- برنامهٔ remote نیز می‌تواند عمداً `255` برگرداند؛ برای تمایز log لازم است.
- pipeline محلی بدون `pipefail` ممکن است شکست SSH را پنهان کند.
- قطع اتصال پس از اجرای فرمان می‌تواند نتیجه را مبهم کند: شاید side effect انجام شده ولی ACK نرسیده باشد.

```bash
set -o pipefail
ssh -o BatchMode=yes app 'do-work' 2>&1 | tee ssh.log
rc=${PIPESTATUS[0]}
case "$rc" in
  0)   echo "success" ;;
  255) echo "transport/auth/session failure or remote 255" >&2 ;;
  *)   echo "remote command failed: $rc" >&2 ;;
esac
exit "$rc"
```

PowerShell:

```powershell
$output = & ssh.exe -o BatchMode=yes deploy@app.example.com `
  "/opt/app/bin/health-check" 2>&1
$rc = $LASTEXITCODE
if ($rc -ne 0) {
    $output | Write-Error
    throw "SSH command failed with exit code $rc"
}
```

PowerShell 7 می‌تواند native stderr را متفاوت از Windows PowerShell 5.1 مدیریت کند؛ رفتار pipeline و `$PSNativeCommandUseErrorActionPreference` وابسته به نسخه است. همیشه `$LASTEXITCODE` را فوراً ذخیره کنید.

## stdin، TTY و quoting

سه parser ممکن است درگیر باشند:

1. shell محلی؛
2. پردازش argument توسط `ssh`؛
3. shell remote که رشتهٔ command را تفسیر می‌کند.

SSH argv ساختاریافته مانند API اجرا منتقل نمی‌کند؛ command معمولاً به‌صورت رشته به shell کاربر داده می‌شود. بنابراین concatenate کردن دادهٔ untrusted خطر command injection دارد.

### الگوی امن‌تر: داده از stdin

```bash
printf '%s' "$RELEASE_JSON" |
  ssh -T -o BatchMode=yes deploy@app.example.com \
  '/opt/app/bin/deploy-from-json'
```

`-T` تخصیص PTY را غیرفعال می‌کند. برای automation معمولاً درست است. `-n` stdin محلی را از `/dev/null` می‌گیرد و وقتی loop روی ورودی دارید مفید است:

```bash
while IFS= read -r host; do
  ssh -n -o BatchMode=yes "$host" 'uptime'
done < hosts.txt
```

بدون `-n`، فرمان remote ممکن است ادامهٔ `hosts.txt` را بخواند.

### انتقال argument با escaping کنترل‌شده

اگر Bash در remote قطعی است:

```bash
printf -v q_release '%q' "$RELEASE_ID"
ssh deploy@app.example.com "/opt/app/bin/deploy --release $q_release"
```

`%q` Bash-specific است و برای `/bin/sh` یا PowerShell remote قابل حمل نیست. برای دادهٔ پیچیده JSON/base64 از stdin و parser معتبر بهتر است.

### Heredoc و خطر expansion

این heredoc در **سمت محلی** expand می‌شود:

```bash
ssh app.example.com 'bash -s' <<EOF
echo "local value: $TOKEN"
EOF
```

این کار ممکن است secret را به متن command/script، log یا process tooling وارد کند. delimiter نقل‌قول‌شده expansion محلی را متوقف می‌کند:

```bash
ssh app.example.com 'bash -se' <<'REMOTE_SCRIPT'
set -euo pipefail
hostname
systemctl is-active myapp
REMOTE_SCRIPT
```

اما متغیرهای local دیگر منتقل نمی‌شوند. داده را جدا و با قرارداد روشن منتقل کنید. همچنین heredoc از stdin استفاده می‌کند؛ برنامهٔ remote که خودش stdin می‌خواهد نیاز به channel/file دیگری دارد.

PowerShell here-string:

```powershell
$script = @'
set -euo pipefail
hostname
systemctl is-active myapp
'@
$script | ssh.exe -T -o BatchMode=yes deploy@app.example.com "bash -se"
if ($LASTEXITCODE -ne 0) { throw "Remote script failed" }
```

در here-string تک‌نقل‌قولی PowerShell interpolation محلی انجام نمی‌شود.

## Idempotency و ambiguity

Idempotency (تکرارپذیری بدون اثر مضاعف) برای retry ضروری است. فرمان‌هایی مثل «افزایش شمارنده»، `append` یا «ایجاد کاربر بدون بررسی» idempotent نیستند.

الگوها:

- desired state را اعلام و state فعلی را مقایسه کنید.
- releaseها immutable و با checksum باشند.
- از temporary file + atomic rename استفاده کنید.
- operation ID یکتا و جدول deduplication داشته باشید.
- retry را فقط برای خطاهای مشخص transport و با backoff محدود انجام دهید.
- اگر نتیجه مبهم است ابتدا state را query کنید، نه اینکه کور retry کنید.

```bash
ssh deploy@app 'bash -se' <<'EOF'
set -euo pipefail
want='sha256:abc...'
have=$(cat /opt/app/current.digest 2>/dev/null || true)
if [[ "$have" != "$want" ]]; then
  /opt/app/bin/activate-release "$want"
fi
EOF
```

## Git over SSH

Git commandهایی مانند clone/fetch/push، `ssh` را به‌عنوان transport اجرا می‌کنند:

```bash
git clone git@github.com:org/repo.git
GIT_SSH_COMMAND='ssh -o BatchMode=yes -o IdentitiesOnly=yes -i /run/secrets/git_key' \
  git fetch --prune origin
git config --local core.sshCommand \
  'ssh -o BatchMode=yes -o IdentitiesOnly=yes -i /run/secrets/git_key'
```

`GIT_SSH_COMMAND` برای همان process و `core.sshCommand` برای repository است؛ مسیر secret را در config قابل commit ذخیره نکنید. برای تشخیص:

```bash
GIT_TRACE=1 GIT_SSH_COMMAND='ssh -vvv' git ls-remote origin
```

trace ممکن است URL، username یا metadata حساس را ثبت کند؛ log را محدود کنید.

### Deploy key یا machine user؟

**Deploy key (کلید استقرار):**

- معمولاً به یک repository متصل است.
- برای read-only clone مناسب است.
- کلید جدا برای هر repo/job blast radius را کم می‌کند.
- بعضی providerها reuse یک deploy key یا scopeهای آن را محدود می‌کنند.

**Machine user/service account (کاربر ماشینی):**

- وقتی چند repository یا audit identity مشترک لازم است.
- باید least privilege، owner، expiry/rotation و MFA/interactive-login policy روشن داشته باشد.
- token/app integration ممکن است از SSH key بهتر باشد، مخصوصاً برای دسترسی کوتاه‌عمر و granular.

کلید write را فقط وقتی job واقعاً push می‌کند بدهید. کلید build untrusted یا pull request خارجی نباید به secret production دسترسی داشته باشد.

## تأیید host در CI

`StrictHostKeyChecking=no` و `UserKnownHostsFile=/dev/null` اعتماد را حذف می‌کنند و MITM (مرد میانی) را ممکن می‌سازند. راه درست:

1. `known_hosts` را از منبع کنترل‌شده و fingerprint تأییدشده بسازید.
2. آن را به‌صورت artifact/config versioned یا secret protected وارد runner کنید.
3. permission و hostname/port syntax را درست کنید.

```bash
install -d -m 700 ~/.ssh
install -m 600 ci/known_hosts ~/.ssh/known_hosts
ssh-keygen -F git.example.com -f ~/.ssh/known_hosts
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes git@git.example.com
```

برای پورت غیر ۲۲ entry به شکل `[host]:port` است. `ssh-keyscan` داخل همان job، بدون مقایسه با fingerprint مستقل، در برابر MITM حفاظت نمی‌کند:

```bash
ssh-keyscan -p 2222 git.example.com > candidate
ssh-keygen -lf candidate
# fingerprint را با منبع مستقل مقایسه، سپس publish کنید.
```

در OpenSSH جدید، `StrictHostKeyChecking=accept-new` host جدید را می‌پذیرد ولی تغییر را رد می‌کند؛ برای bootstrap کنترل‌شده مفید است، اما اولین اتصال همچنان TOFU (اعتماد در اولین استفاده) است. availability و رفتار نسخهٔ کلاینت را بررسی کنید.

برای fleet داخلی، host certificate امضاشده توسط CA مدیریت known_hosts را ساده می‌کند؛ فصل [۱۵](15-openssh-certificates-ca-and-bastions.md).

## مدیریت secret و کلید در CI/CD

- کلید جدا برای محیط و pipeline؛ هرگز کلید شخصی توسعه‌دهنده.
- ترجیح secret manager و credential کوتاه‌عمر بر secret ثابت.
- فایل موقت با mode `600`، پاک‌سازی قطعی و runner ephemeral.
- secret را در argv، command echo، artifact، cache و Docker layer قرار ندهید.
- secret masking دفاع کامل نیست؛ variantهای encoding یا stderr ممکن است نشت کنند.
- branch/environment protection مانع دسترسی PRهای untrusted به production شود.
- public-key fingerprint، owner، scope، last-used و موعد rotation را inventory کنید.

نمونهٔ Bash:

```bash
umask 077
keyfile=$(mktemp)
cleanup() { rm -f "$keyfile"; }
trap cleanup EXIT HUP INT TERM
printf '%s\n' "$DEPLOY_SSH_KEY" > "$keyfile"
ssh-keygen -y -f "$keyfile" >/dev/null
ssh -o BatchMode=yes -o IdentitiesOnly=yes -i "$keyfile" deploy@app 'true'
```

متغیر چندخطی در CI ممکن است newline یا CRLF را تغییر دهد؛ ترجیحاً secret manager فایل‌محور یا encoding مستند استفاده کنید. passphrase بدون agent/KMS قابل استفاده دوباره secret دیگری ایجاد می‌کند؛ طراحی کوتاه‌عمر یا certificate بهتر است.

### `ssh-agent`

```bash
eval "$(ssh-agent -s)"
trap 'ssh-agent -k >/dev/null' EXIT
ssh-add /run/secrets/deploy_key
ssh-add -l
```

agent socket را بین jobهای نامطمئن share نکنید. agent forwarding (`ssh -A`) به host واسط اجازه می‌دهد تا در طول اتصال از agent شما درخواست امضا کند؛ به‌جای آن ProxyJump یا credential مقصد روی runner را ترجیح دهید.

## چرا `sshpass` نه؟

`sshpass` password automation را ممکن می‌کند، اما معمولاً:

- password بلندعمر و مشترک ایجاد می‌کند؛
- ممکن است از argv/environment/file نشت کند؛
- host/user attribution و rotation ضعیف‌تر است؛
- prompt parsing شکننده است؛
- teams را به خاموش‌کردن verification سوق می‌دهد.

جایگزین: public key محدود، OpenSSH certificate کوتاه‌عمر، secret manager/KMS، API بومی یا configuration management. اگر legacy اجتناب‌ناپذیر است، scope حداقلی، secret file descriptor، host verification سخت‌گیرانه، runner isolated و برنامهٔ حذف تاریخ‌دار لازم است.

## Ansible

Ansible معمولاً SSH را transport قرار می‌دهد و ماژول‌ها desired state را پیاده می‌کنند:

```ini
# inventory.ini
[web]
web01 ansible_host=203.0.113.11

[web:vars]
ansible_user=automation
ansible_ssh_private_key_file=/run/secrets/ansible_key
ansible_ssh_common_args=-o BatchMode=yes -o StrictHostKeyChecking=yes
```

```yaml
- name: Deploy configuration safely
  hosts: web
  become: true
  serial: 1
  tasks:
    - name: Install validated config
      ansible.builtin.template:
        src: myapp.conf.j2
        dest: /etc/myapp.conf
        owner: root
        group: root
        mode: "0644"
        validate: "/usr/bin/myapp --check-config %s"
      notify: Reload myapp
  handlers:
    - name: Reload myapp
      ansible.builtin.service:
        name: myapp
        state: reloaded
```

نکات:

- به‌جای `shell`/`command` تا حد ممکن module idempotent استفاده کنید.
- `changed_when` و `failed_when` را واقع‌بینانه تعریف کنید.
- `--check --diff` مفید است ولی همهٔ moduleها check mode کامل ندارند و diff ممکن است secret نشان دهد.
- `host_key_checking=False` را راه‌حل onboarding ندانید.
- نسخه‌های جدید Ansible ممکن است transport/plugin و گزینه‌های متفاوت داشته باشند؛ `ansible-config dump --only-changed` را ثبت کنید.

## ControlMaster و multiplexing

Connection multiplexing (چندگانه‌سازی اتصال) چند session را روی یک TCP/SSH connection می‌فرستد و latency authentication را کم می‌کند:

```sshconfig
Host app-*
    ControlMaster auto
    ControlPersist 60s
    ControlPath ~/.ssh/cm-%C
```

```bash
ssh -O check app-01
ssh -O exit app-01
```

ملاحظات:

- socket directory باید private باشد؛ از مسیر shared یا قابل پیش‌بینی ناامن دوری کنید.
- `%C` hash مقصد/کاربر/پارامترهاست و مشکل طول path را کم می‌کند.
- تغییر config/identity روی master موجود ممکن است اعمال نشود؛ برای تست master را ببندید.
- قطع master همهٔ channelها را متاثر می‌کند.
- در runnerهای ephemeral سود محدود، در Ansible fleet سود زیاد است.
- `MaxSessions` سرور تعداد channelهای session روی یک connection را محدود می‌کند.

## الگوهای طراحی

### اجرای فرمان محدود

در `authorized_keys`:

```text
restrict,command="/usr/local/sbin/deploy-wrapper" ssh-ed25519 AAAA...
```

`restrict` در OpenSSHهای جدید مجموعه‌ای از محدودیت‌ها را فعال می‌کند؛ availability تابع نسخه است. wrapper باید `SSH_ORIGINAL_COMMAND` را allowlist کند، environment را پاک، pathها را ثابت، ورودی را validate و audit کند. string را با `eval` اجرا نکنید.

### Pull به‌جای Push

agent مقصد artifact امضاشده را از registry می‌کشد. مزایا: inbound SSH کمتر و credential کوتاه‌تر؛ معایب: نیاز به agent/control plane. انتخاب تابع threat model است.

### Certificate کوتاه‌عمر

CI با OIDC به broker احراز هویت و گواهی SSH چنددقیقه‌ای با principal و critical option محدود می‌گیرد. کلید ثابت حذف یا کم‌اهمیت می‌شود؛ CA availability، audit و clock sync حیاتی‌اند.

## Runbook شکست pipeline

1. مشخص کنید failure در Git، SSH transport، auth یا remote command است.
2. نسخه‌های `ssh -V` و `git --version` و config مؤثر را ثبت کنید.
3. secret presence را بدون چاپ محتوا و fingerprint public key را کنترل کنید.
4. `known_hosts` و hostname/port واقعی را بررسی کنید.
5. یک تست `ssh -vvv -o BatchMode=yes ... true` در runner امن اجرا کنید.
6. exit code SSH را پیش از pipelineها ذخیره کنید.
7. log سرور را با timestamp/source/job correlation دهید.
8. اگر نتیجهٔ deploy مبهم است، state مقصد را query کنید؛ کور retry نکنید.
9. secret نشت‌کرده یا مشکوک را revoke/rotate کنید.
10. fix را canary و سپس rollout کنید.

## خطاهای رایج

- استفاده از `StrictHostKeyChecking=no`.
- `ssh-keyscan` و اعتماد فوری به همان خروجی.
- قرار دادن private key در repository، image یا cache.
- یک کلید write مشترک برای همهٔ پروژه‌ها.
- فرض اینکه `set -e` همهٔ خطاهای pipeline/subshell را می‌گیرد.
- استفاده از PTY برای job و تغییر semantics خروجی/سیگنال.
- interpolation دادهٔ untrusted در command remote.
- retry فرمان غیر idempotent پس از قطع مبهم.
- agent forwarding از طریق bastion نامطمئن.
- باقی‌ماندن ControlMaster با policy قدیمی.

## تمرین

1. scriptی بنویسید که timeout، `255` و exit status remote را جدا log کند.
2. JSON شامل quote و newline را بدون interpolation از stdin منتقل و validate کنید.
3. pipeline آزمایشی را از `StrictHostKeyChecking=no` به known_hosts pinned مهاجرت دهید.
4. deploy key read-only و machine user را برای سه repository از نظر blast radius مقایسه کنید.
5. یک playbook غیر idempotent را به moduleهای idempotent و handler تبدیل کنید.
6. ambiguity ناشی از قطع شبکه پس از deploy را با operation ID حل کنید.

## جمع‌بندی

خودکارسازی امن فقط «اجرای ssh در script» نیست؛ قرارداد noninteractive، trust anchor، least privilege، secret lifecycle، exit-status صحیح و عملیات idempotent لازم است. Git و CI باید host را واقعاً اعتبارسنجی کنند، identity اختصاصی و کوتاه‌عمر داشته باشند و شکست مبهم را کور retry نکنند. Ansible و ControlMaster ابزار کارایی‌اند، نه جایگزین طراحی امنیتی.

## پیوندهای این مجموعه

- [۱۳. عملیات، مشاهده‌پذیری و عیب‌یابی](13-operations-observability-and-troubleshooting.md)
- [۱۵. گواهی‌های OpenSSH، CA و Bastion](15-openssh-certificates-ca-and-bastions.md)
- [۱۶. کارایی، سازگاری و درون‌سازوکار پروتکل](16-performance-compatibility-and-protocol-internals.md)
