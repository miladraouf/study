<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# نصب Docker روی Linux، macOS و Windows

این فصل نصب **Docker Engine** و **Docker Desktop** را روی سکوهای رایج پوشش می‌دهد.

**پیش‌نیاز:** [فصل ۲](02-what-is-docker-history-and-landscape.md)

**خروجی پایان فصل:** Docker نصب، Daemon در حال اجرا، و اولین `docker run hello-world` موفق.

---

**قبلی:** [Docker چیست؟](02-what-is-docker-history-and-landscape.md) | **بعدی:** [مفاهیم هسته](04-core-concepts-images-containers-layers.md)

## ۱. اهداف یادگیری

- Docker را روی Linux، macOS و Windows نصب کنید؛
- نسخه Engine و Context (بافت) را بررسی کنید؛
- مشکلات رایج Permission و WSL2 را حل کنید؛
- Post-install (پس از نصب) امن را اعمال کنید.

## ۲. پیش‌نیاز سخت‌افزاری

- 64-bit CPU با Virtualization (مجازی‌سازی) فعال در BIOS؛
- حداقل ۴ GB RAM (۸ GB برای Compose چندسرویسه توصیه می‌شود)؛
- فضای دیسک برای Imageها (چند GB تا ده‌ها GB).

## ۳. نصب روی Linux (Ubuntu/Debian نمونه)

```bash
# حذف نسخه‌های قدیمی (در صورت وجود)
sudo apt remove docker docker-engine docker.io containerd runc 2>/dev/null

# وابستگی‌ها
sudo apt update
sudo apt install -y ca-certificates curl gnupg

# GPG و Repository رسمی
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
  sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

### Post-install

```bash
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
# خروج و ورود مجدد برای اعمال گروه docker
docker run hello-world
```

> اجرای Docker بدون `sudo` با عضو کردن User در گروه `docker` ممکن است؛ این User عملاً دسترسی Root-equivalent روی Daemon دارد — در Production با دقت.

## ۴. نصب Docker Desktop (Windows)

1. WSL2 را فعال کنید (`wsl --install` در Windows 10/11).
2. Docker Desktop را از سایت رسمی نصب کنید.
3. Settings → General → **Use the WSL 2 based engine** را فعال کنید.
4. Integration با Distro (توزیع) WSL موردنظر (مثلاً Ubuntu) را روشن کنید.

```powershell
wsl -l -v
docker version
docker run hello-world
```

### نکات Windows

- پروژه را داخل File System WSL (`\\wsl$\Ubuntu\home\...`) نگه دارید تا Bind Mount سریع‌تر باشد.
- Line Ending (`CRLF` vs `LF`) در Dockerfile و Shell Script ممکن است مشکل بسازد.

## ۵. نصب Docker Desktop (macOS)

- Apple Silicon (ARM): نسخهٔ ARM64 نصب کنید.
- Intel: نسخهٔ amd64.
- پس از نصب: `docker run hello-world`.

Resource Limits در Settings → Resources (CPU/RAM/Swap) را برای Compose تنظیم کنید.

## ۶. بررسی نصب

```bash
docker version
docker info
docker context ls
docker compose version
```

| خروجی | معنی |
|-------|------|
| `Client` و `Server` | CLI و Daemon |
| `Storage Driver` | معمولاً overlay2 |
| `Cgroup Driver` | systemd یا cgroupfs |

## ۷. Rootless Docker (اختیاری پیشرفته)

Rootless Mode Daemon را بدون Root اجرا می‌کند — برای Workstation (ایستگاه کاری) امن‌تر است. نصب جداگانه دارد؛ مستند رسمی Rootless را ببینید.

## ۸. عیب‌یابی نصب

| مشکل | راه‌حل |
|------|--------|
| `Cannot connect to the Docker daemon` | سرویس docker/start Docker Desktop |
| `permission denied` | گروه docker یا sudo |
| WSL integration کار نمی‌کند | به‌روز WSL2، Restart Desktop |
| `exec format error` | Image معماری اشتباه (ARM vs AMD) |

## ۹. به‌روزرسانی و حذف

```bash
# Linux
sudo apt update && sudo apt upgrade docker-ce docker-ce-cli containerd.io

# پاک‌سازی کامل (Linux) — دادهٔ Image از بین می‌رود
sudo apt purge docker-ce docker-ce-cli containerd.io
sudo rm -rf /var/lib/docker
```

## ۱۰. جمع‌بندی

Linux مستقیم بهترین Performance را دارد؛ Windows/macOS از Desktop + VM/WSL2 استفاده می‌کنند. پس از `hello-world`، فصل ۴ مفاهیم Image و Container را formal می‌کند.

---

**قبلی:** [Docker چیست؟](02-what-is-docker-history-and-landscape.md) | **بعدی:** [مفاهیم هسته](04-core-concepts-images-containers-layers.md)
