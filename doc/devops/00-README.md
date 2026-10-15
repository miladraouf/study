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

# دستهٔ DevOps و استقرار

از کنترل نسخه تا Image، Pipeline، Cloud و Config در Kubernetes.

بازگشت به [فهرست کل](../00-README.md).

| مجموعه | خلاصه |
|--------|--------|
| [git](git/00-README.md) | تاریخچه، Branch، Undo و کار تیمی |
| [docker](docker/00-README.md) | Image، Container، شبکه و امنیت پایه |
| [ci-cd](ci-cd/00-README.md) | Pipeline، Artifact و Release |
| [cloud](cloud/00-README.md) | مدل ابری، سرویس‌ها و عملیات |
| [app-to-image-and-k8s-config](app-to-image-and-k8s-config/00-README.md) | از JAR تا Image و خواندن Config در K8s |

## ترتیب پیشنهادی داخل دسته

1. `git` → `docker`
2. `ci-cd` با اتصال به Image و Registry
3. `app-to-image-and-k8s-config` برای مسیر واقعی Spring/Java به کلاستر
4. `cloud` برای دید گسترده‌تر زیرساخت
