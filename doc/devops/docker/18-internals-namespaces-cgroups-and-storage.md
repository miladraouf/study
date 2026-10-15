<style>
 * { direction: rtl; text-align: right; }
 h1, h2, h3, h4, h5, h6, p, li, ul, ol, blockquote, table, thead, tbody, tr, th, td, hr, strong, em, a, span, div { direction: rtl; text-align: right; }
 code, pre, kbd, samp { direction: ltr; text-align: left; unicode-bidi: isolate; }
 blockquote { border-right: 4px solid #ccc; border-left: none; padding-right: 1em; padding-left: 0; }
</style>

# جزئیات داخلی: Namespace، Cgroup، OverlayFS و runc

**پیش‌نیاز:** [فصل ۱](01-prerequisites-linux-and-container-foundations.md)، [فصل ۲](02-what-is-docker-history-and-landscape.md)

**خروجی:** درک لایه Kernel تا Docker CLI.

---

**قبلی:** [Production](17-production-patterns-and-operations.md) | **بعدی:** [Swarm و K8s](19-swarm-orchestration-and-kubernetes-bridge.md)

## ۱. Namespaceهای Linux

| Namespace | جداسازی |
|-----------|---------|
| PID | درخت Process |
| NET | Interface، Route، iptables |
| MNT | Mount point |
| UTS | hostname |
| IPC | shared memory |
| USER | UID/GID mapping |
| cgroup | (cgroup v2 namespace) |

```bash
ls -la /proc/SELF/ns/
```

## ۲. Cgroup v2

محدودیت Memory، CPU، pids:

```bash
docker run --memory=100m alpine sleep 3600
# /sys/fs/cgroup/... docker slice
```

OOM، throttling CPU از Kernel enforce می‌شود.

## ۳. OverlayFS

Storage driver پیش‌فرض **overlay2**:

- Lower layers: Image (read-only)
- Upper: Writable layer Container
- Merged: view واحد

Copy-on-Write هنگام modify فایل lower.

```bash
docker info | grep Storage
```

## ۴. runc و OCI bundle

```bash
# مفهومی — runc مستقیم
runc run mycontainer
```

Bundle شامل `config.json` (OCI spec) و `rootfs`.

## ۵. containerd

- Pull/Push Image
- Snapshotter (overlayfs)
- اجرای runc

```bash
ctr -n moby containers list   # نیاز root — فقط آموزشی
```

## ۶. Docker Daemon

API HTTP روی `/var/run/docker.sock` — Build، Network، Volume plugin.

## ۷. مقایسه با VM

Container Process معمولی Host با محدودیت View — Hypervisor و Guest Kernel ندارد.

## ۸. ابزار مطالعه

```bash
docker run --rm -it alpine
# در Host دیگر terminal:
ps aux | grep sleep
ls -la /proc/PID/root
```

## ۹. جمع‌بندی

Docker = UX روی Namespace + Cgroup + OverlayFS + runc. فصل ۱۹ Orchestration.

---

**قبلی:** [Production](17-production-patterns-and-operations.md) | **بعدی:** [Swarm و K8s](19-swarm-orchestration-and-kubernetes-bridge.md)
