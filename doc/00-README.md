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

# فهرست آموزش‌های `doc`؛ دسته‌بندی موضوعی

نقطهٔ ورود همهٔ مجموعه‌های آموزشی Zero → Expert در این مخزن.

هر مجموعه داخل یک پوشهٔ موضوعی است و خودش `00-README.md`، نقشهٔ فصل‌ها و مسیر یادگیری دارد. این فایل فقط **دسته‌بندی و ناوبری** است؛ جزئیات را داخل همان مجموعه بخوانید.

## ساختار پوشه‌ها

```text
doc/
├── 00-README.md          ← همین فهرست
├── java/                 ← جاوا، زبان و ابزار ساخت
├── network/              ← شبکه، پروتکل و پیام
├── architecture/         ← معماری و ظرفیت
├── devops/               ← استقرار، کانتینر و CI/CD
├── security/             ← امنیت و رمزنگاری
├── cursor-ai/            ← Cursor و ابزارهای Agent
└── foundations/          ← مبانی مشترک و مهارت‌های پایه
```

---

## ۱. جاوا و زبان — `java/`

| مجموعه | موضوع |
|--------|--------|
| [java-backend](java/java-backend/00-README.md) | ستون فقرات بک‌اند جاوا (چرخهٔ حیات) |
| [spring-boot](java/spring-boot/00-README.md) | Spring Boot، IoC و MVC |
| [java-persistence](java/java-persistence/00-README.md) | JDBC، JPA و Transaction |
| [spring-security](java/spring-security/00-README.md) | Spring Security و هویت Request |
| [java-internals](java/java-internals/00-README.md) | هسته و زیرساخت JVM |
| [java-threads](java/java-threads/00-README.md) | Thread و چندنخی |
| [java-concurrency](java/java-concurrency/00-README.md) | همزمانی، قفل و Race |
| [java-reactive](java/java-reactive/00-README.md) | Reactive Programming و Project Reactor |
| [java-functional](java/java-functional/00-README.md) | Lambda و `java.util.function` |
| [java-io-nio](java/java-io-nio/00-README.md) | `java.io` و `java.nio` |
| [exceptions](java/exceptions/00-README.md) | Exception و شکار Root Cause |
| [build-and-maven](java/build-and-maven/00-README.md) | Compile، Build و Maven |
| [big-o-complexity](java/big-o-complexity/00-README.md) | Big O و پیچیدگی پیمایش |

فهرست دسته: [java/00-README.md](java/00-README.md)

---

## ۲. شبکه و ارتباط — `network/`

| مجموعه | موضوع |
|--------|--------|
| [computers-networks](network/computers-networks/00-README.md) | کامپیوتر، شبکه و اینترنت |
| [communication-protocols](network/communication-protocols/00-README.md) | پروتکل‌های ارتباطی |
| [grpc](network/grpc/00-README.md) | gRPC از عادت REST تا Expert |
| [message-brokers](network/message-brokers/00-README.md) | Message Broker و Messaging |
| [ssh](network/ssh/00-README.md) | SSH از صفر تا Expert |

فهرست دسته: [network/00-README.md](network/00-README.md)

---

## ۳. معماری و سیستم‌های توزیع‌شده — `architecture/`

| مجموعه | موضوع |
|--------|--------|
| [microservices](architecture/microservices/00-README.md) | Microservices |
| [backend-capacity](architecture/backend-capacity/00-README.md) | سخت‌افزار، بک‌اند و Capacity Planning |

فهرست دسته: [architecture/00-README.md](architecture/00-README.md)

---

## ۴. DevOps و استقرار — `devops/`

| مجموعه | موضوع |
|--------|--------|
| [docker](devops/docker/00-README.md) | Docker |
| [ci-cd](devops/ci-cd/00-README.md) | CI/CD |
| [cloud](devops/cloud/00-README.md) | Cloud Computing |
| [app-to-image-and-k8s-config](devops/app-to-image-and-k8s-config/00-README.md) | از پروژه تا Image و Config در Kubernetes |
| [git](devops/git/00-README.md) | Git |

فهرست دسته: [devops/00-README.md](devops/00-README.md)

---

## ۵. امنیت و رمزنگاری — `security/`

| مجموعه | موضوع |
|--------|--------|
| [cryptography](security/cryptography/00-README.md) | رمزنگاری کاربردی |
| [base64](security/base64/00-README.md) | Base64 |

فهرست دسته: [security/00-README.md](security/00-README.md)

---

## ۶. Cursor و AI tooling — `cursor-ai/`

| مجموعه | موضوع |
|--------|--------|
| [cursor](cursor-ai/cursor/00-README.md) | راهنمای جامع Cursor |
| [cursor-mobile](cursor-ai/cursor-mobile/00-README.md) | Cursor روی موبایل و کار از راه دور |
| [skill-rule-hook](cursor-ai/skill-rule-hook/00-README.md) | نوشتن Skill، Rule و Hook |
| [parallel-agents](cursor-ai/parallel-agents/00-README.md) | چند Agent بدون تداخل |

فهرست دسته: [cursor-ai/00-README.md](cursor-ai/00-README.md)

---

## ۷. مبانی و مهارت‌های پایه — `foundations/`

| مجموعه | موضوع |
|--------|--------|
| [unicode](foundations/unicode/00-README.md) | Unicode |
| [english](foundations/english/00-README.md) | زبان انگلیسی |

فهرست دسته: [foundations/00-README.md](foundations/00-README.md)

---

## مسیرهای پیشنهادی مطالعه (بین‌دسته‌ای)

### Backend Developer (جاوا)
1. [java-backend](java/java-backend/00-README.md) به‌عنوان مسیر یکپارچهٔ چرخهٔ حیات
2. هم‌عمق با مسیر: [spring-boot](java/spring-boot/00-README.md) → [java-persistence](java/java-persistence/00-README.md) → [spring-security](java/spring-security/00-README.md)
3. [java-internals](java/java-internals/00-README.md) → [exceptions](java/exceptions/00-README.md)
4. [java-threads](java/java-threads/00-README.md) → [java-concurrency](java/java-concurrency/00-README.md)
5. [build-and-maven](java/build-and-maven/00-README.md) → [docker](devops/docker/00-README.md)
6. [communication-protocols](network/communication-protocols/00-README.md) → [microservices](architecture/microservices/00-README.md)

### DevOps / Platform
1. [git](devops/git/00-README.md) → [docker](devops/docker/00-README.md)
2. [ci-cd](devops/ci-cd/00-README.md) → [cloud](devops/cloud/00-README.md)
3. [app-to-image-and-k8s-config](devops/app-to-image-and-k8s-config/00-README.md)
4. [ssh](network/ssh/00-README.md) و [computers-networks](network/computers-networks/00-README.md)

### معماری توزیع‌شده
1. [communication-protocols](network/communication-protocols/00-README.md)
2. [message-brokers](network/message-brokers/00-README.md)
3. [microservices](architecture/microservices/00-README.md)
4. [backend-capacity](architecture/backend-capacity/00-README.md)

### کار روزمره با Cursor
1. [cursor](cursor-ai/cursor/00-README.md)
2. [skill-rule-hook](cursor-ai/skill-rule-hook/00-README.md)
3. [parallel-agents](cursor-ai/parallel-agents/00-README.md) یا [cursor-mobile](cursor-ai/cursor-mobile/00-README.md)

---

## قراردادها

- نام پوشه و فایل فصل‌ها: انگلیسی kebab-case و شماره‌دار (`01-topic-slug.md`).
- نقطهٔ شروع هر مجموعه: همان `00-README.md` داخل پوشهٔ موضوع.
- لینک بین مجموعه‌های هم‌دسته: `../other-topic/...`
- لینک بین دسته‌های مختلف: `../../other-category/other-topic/...`
- استاندارد نگارش فارسی و RTL: rule مربوط به Markdown فارسی در `.cursor/rules`.
