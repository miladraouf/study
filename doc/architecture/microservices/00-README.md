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

# راهنمای جامع Microservices؛ از صفر تا سطح Expert

این مجموعه، **Microservices Architecture (معماری ریزسرویس‌ها)** را از پیش‌نیازهای توزیع‌شده و مقایسه با Monolith (یک‌پارچه) تا طراحی مرز سرویس، Consistency (سازگاری داده)، امنیت، Observability (مشاهده‌پذیری)، استقرار و الگوهای سطح Expert آموزش می‌دهد. هر فصل یک سند مستقل است؛ بااین‌حال، ترتیب پیشنهادی فصل‌ها یک مسیر یادگیری پیوسته می‌سازد.

> Microservices فقط «تقسیم کردن کد به پروژه‌های کوچک» نیست. Microservices یک سبک معماری برای ساخت سیستم‌هایی است که به‌صورت مستقل Deploy (استقرار) می‌شوند، حول Domain (دامنهٔ کسب‌وکار) مرزبندی می‌شوند، از طریق شبکه با هم صحبت می‌کنند و هزینهٔ پیچیدگی عملیاتی را در ازای مقیاس‌پذیری تیمی و فنی می‌پذیرند.

## ۱. Microservices در یک نگاه

در یک سیستم مبتنی بر Microservices معمولاً:

1. هر **Service (سرویس)** یک قابلیت کسب‌وکار مشخص را مالک است و API (رابط برنامه‌نویسی) خودش را منتشر می‌کند.
2. هر سرویس ترجیحاً **Database (پایگاه‌داده)** یا مدل دادهٔ خودش را دارد و به جداول سرویس دیگر دسترسی مستقیم ندارد.
3. ارتباط بین سرویس‌ها یا **Synchronous (هم‌زمان)** مثل HTTP/gRPC است یا **Asynchronous (ناهم‌زمان)** مثل Message Broker (میان‌افزار پیام).
4. Client (کلاینت) معمولاً از طریق **API Gateway (دروازهٔ API)** یا BFF (Backend for Frontend) به سیستم وصل می‌شود، نه مستقیم به همهٔ سرویس‌ها.
5. Deployment، Scaling (مقیاس‌دهی)، Monitoring (پایش) و Failure (خرابی) در سطح سرویس مدیریت می‌شوند.

سه پرسش اصلی قبل از انتخاب این معماری:

- آیا مرز Domain را می‌شناسیم یا فقط کد را بر اساس لایهٔ فنی می‌شکنیم؟
- آیا تیم و Platform (سکو) عملیاتی آمادگی پیچیدگی شبکه، دادهٔ توزیع‌شده و Observability را دارند؟
- آیا مشکل فعلی واقعاً با استقلال Deploy و مقیاس تیمی حل می‌شود، یا Modular Monolith (یک‌پارچهٔ پیمانه‌ای) کافی است؟

پاسخ حرفه‌ای به هر سه پرسش ضروری است. داشتن Kubernetes یا چند Repository به‌تنهایی سیستم را Microservice نمی‌کند.

## ۲. مرز دامنهٔ این مجموعه

**داخل دامنه:**

- مدل ذهنی، واژگان و Trade-off (موازنه) معماری؛
- تجزیهٔ Domain، ارتباط سرویس‌ها، قرارداد API، داده و Consistency؛
- Resilience (تاب‌آوری)، امنیت، Observability، Testing (آزمون)، Deployment و تکامل معماری؛
- Anti-Pattern (الگوی اشتباه)ها، Failure Mode (حالت خرابی)ها و پروژه‌های عملی.

**عمداً خارج یا سطحی:**

- آموزش کامل یک زبان برنامه‌نویسی خاص؛
- مرجع کامل Kubernetes، Kafka یا یک Cloud Vendor (فروشندهٔ ابری)؛
- طراحی UI/Frontend به‌جز نقش BFF و قرارداد Client؛
- جزئیات عمیق Database Internals مگر جایی که روی مرز سرویس اثر دارد.

برای ابزارهای خاص، فصل‌ها مدل ذهنی و الگوی تصمیم می‌دهند؛ جزئیات نسخه و محصول را باید از مستند رسمی همان ابزار تکمیل کنید.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها و مبانی سیستم‌های توزیع‌شده](01-prerequisites-and-distributed-foundations.md)
2. [منظرهٔ معماری: Monolith، SOA و Microservices](02-monolith-soa-and-microservices-landscape.md)
3. [چه زمانی استفاده کنیم؛ Trade-off و سازمان](03-when-to-use-tradeoffs-and-organization.md)
4. [DDD، Bounded Context و زبان مشترک](04-ddd-bounded-contexts-and-ubiquitous-language.md)
5. [استراتژی‌های تجزیه و مرز سرویس](05-decomposition-strategies-and-service-boundaries.md)

خروجی این سطح: تشخیص تفاوت Microservice با «چند پروژهٔ کوچک»، فهم هزینهٔ توزیع‌شدگی، نقش تیم و Domain، و ترسیم اولین نقشهٔ مرزهای منطقی.

### سطح دوم: Communication and Contracts (ارتباط و قرارداد)

6. [ارتباط هم‌زمان: REST، gRPC و GraphQL](06-synchronous-communication-rest-grpc-graphql.md)
7. [پیام‌رسانی ناهم‌زمان، Event و Broker](07-asynchronous-messaging-events-and-brokers.md)
8. [قرارداد API، Versioning و API Gateway](08-api-contracts-versioning-and-gateway.md)

خروجی این سطح: انتخاب سبک ارتباط مناسب، طراحی قرارداد پایدار و مسیر ورود Client بدون Coupling (جفت‌شدگی) افراطی.

### سطح سوم: Data and Resilience (داده و تاب‌آوری)

9. [دادهٔ هر سرویس، Consistency و Saga](09-data-per-service-consistency-and-saga.md)
10. [الگوهای Resilience و Fault Tolerance](10-resilience-patterns-and-fault-tolerance.md)
11. [Service Discovery، Config و Service Mesh](11-service-discovery-config-and-mesh.md)

خروجی این سطح: مالکیت داده، طراحی تراکنش توزیع‌شده بدون توهم ACID سراسری، و کنترل Timeout، Retry و کشف سرویس.

### سطح چهارم: Security and Operations (امنیت و عملیات)

12. [امنیت، Identity و Zero Trust](12-security-identity-and-zero-trust.md)
13. [Observability، SLO و عیب‌یابی](13-observability-slo-and-troubleshooting.md)
14. [Container، Orchestration و Deployment](14-containers-orchestration-and-deployment.md)
15. [Testing، Contract Test و کیفیت](15-testing-contracts-and-quality.md)

خروجی این سطح: احراز هویت بین‌سرویسی، ردگیری درخواست سراسری، استقرار مستقل و آزمون بدون اتکا به محیط یکپارچهٔ شکننده.

### سطح پنجم: Expert Architecture (معماری تخصصی)

16. [Event-Driven، CQRS و معماری‌های پیشرفته](16-event-driven-cqrs-and-advanced-architectures.md)
17. [عملیات، Platform، هزینه و تکامل سیستم](17-operations-platform-cost-and-evolution.md)
18. [مدل تهدید، رخداد و Anti-Patternها](18-threat-model-incidents-and-anti-patterns.md)

خروجی این سطح: طراحی معماری رویدادمبنا، مدیریت هزینه و پیچیدگی Platform، و تشخیص زودهنگام Distributed Monolith.

### سطح ششم: Practice and Reference (تمرین و مرجع)

19. [آزمایشگاه‌های عملی و پروژه‌های سطح Expert](19-hands-on-labs-and-expert-projects.md)
20. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](20-reference-glossary-and-checklists.md)

فصل ۱۹ مسیر اجرای آموخته‌ها در محیط ایزوله است. فصل ۲۰ برای مراجعهٔ سریع طراحی شده و جای مطالعهٔ مفهومی فصل‌های قبل را نمی‌گیرد.

## ۴. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۲۰ را به‌ترتیب بخوانید. پس از فصل‌های ۵، ۹، ۱۳ و ۱۶ آزمایش متناظر فصل ۱۹ را اجرا کنید. معماری را Copy/Paste نکنید؛ پیش از انتخاب الگو بتوانید مرز Domain، Failure Mode، مالکیت داده و هزینهٔ عملیاتی را توضیح دهید.

### مسیر Backend Developer

`01 → 02 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 15 → 19 → 20`

سپس برای امنیت و Observability فصل‌های ۱۲ و ۱۳ را اضافه کنید.

### مسیر Software Architect

`01 → 02 → 03 → 04 → 05 → 08 → 09 → 11 → 16 → 17 → 18 → 19`

تمرکز روی مرز سرویس، Consistency، تکامل و Anti-Pattern است.

### مسیر DevOps / Platform Engineer

`01 → 02 → 06 → 07 → 10 → 11 → 12 → 13 → 14 → 17 → 19 → 20`

پیش از ساخت Platform مشترک، فصل‌های ۳ و ۱۸ را بخوانید تا ابزار راه‌حلِ مشکل سازمانی اشتباه نشود.

### مسیر عیب‌یابی سریع

ابتدا فصل ۱۳ و چک‌لیست‌های فصل ۲۰ را ببینید؛ سپس بر اساس نشانه:

- Latency (تأخیر) یا Timeout زنجیره‌ای: فصل‌های ۶، ۱۰ و ۱۳؛
- ناسازگاری داده بین سرویس‌ها: فصل‌های ۹ و ۱۶؛
- خطای Discovery یا Config: فصل ۱۱؛
- خطای Auth بین سرویس‌ها: فصل ۱۲؛
- شکست Deploy یا Rollback: فصل ۱۴؛
- تست شکننده یا Contract شکسته: فصل ۱۵؛
- مشکوک به Distributed Monolith: فصل‌های ۵، ۱۸ و ۱۷.

## ۵. اصولی که در تمام فصل‌ها ثابت‌اند

- استقلال Deploy مهم‌تر از تعداد Repository است.
- مرز سرویس باید از Domain بیاید، نه از لایهٔ Controller/Service/Repository.
- شبکه Fail می‌شود؛ Timeout، Retry و Idempotency (یک‌بار‌اجرایی منطقی) پیش‌فرض طراحی‌اند، نه بهینه‌سازی بعدی.
- Database مشترک بین چند سرویس معمولاً شروع Distributed Monolith است.
- Eventual Consistency (سازگاری نهایی) را به کاربر و تیم عملیات توضیح دهید؛ پنهان‌کردنش Bug می‌سازد.
- Observability بخشی از معماری است، نه افزونهٔ بعد از Production.
- هر الگوی جدید باید Trade-off صریح داشته باشد: چه چیزی می‌خرید و چه چیزی از دست می‌دهید.
- Modular Monolith اغلب پلهٔ درست قبل از استخراج سرویس است.
- امنیت بین‌سرویسی را به Perimeter (مرز بیرونی) شبکه واگذار نکنید.
- پیچیدگی Platform باید با تعداد تیم‌ها و نرخ تغییر توجیه شود.

## ۶. معیار رسیدن به سطح Expert

پس از پایان این مجموعه، فرد باید بتواند:

- تفاوت Microservice، SOA، Modular Monolith و Distributed Monolith را با مثال توضیح دهد؛
- Bounded Context را به مرز سرویس قابل Deploy نگاشت کند؛
- برای یک Use Case، ارتباط Sync در برابر Async را با دلیل انتخاب کند؛
- Saga، Outbox و Idempotency را طراحی و Failure را تحلیل کند؛
- قرارداد API را Version کند بدون شکستن Clientهای قدیمی؛
- Circuit Breaker، Bulkhead و Deadline Propagation را در مسیر درخواست جای دهد؛
- مدل Identity بین User، Service و Workload را تفکیک کند؛
- Trace یک درخواست را از Gateway تا چند سرویس دنبال کند؛
- استراتژی Test شامل Unit، Contract و End-to-End را متوازن کند؛
- Strangler Fig و استخراج تدریجی از Monolith را برنامه‌ریزی کند؛
- هزینهٔ عملیاتی، Cognitive Load (بار شناختی) تیم و ریسک Incident را در تصمیم معماری وارد کند؛
- Anti-Patternهای رایج را قبل از Production تشخیص دهد.

Expert بودن به معنی حفظ‌کردن نام الگوها نیست؛ یعنی توانایی ساخت مدل ذهنی، سنجش Trade-off، طراحی Failure Mode و انتخاب حداقل پیچیدگی کافی.

## ۷. محیط آزمایش پیشنهادی

حداقل این اجزا را در یک شبکهٔ ایزوله در نظر بگیرید:

- دو یا سه سرویس کوچک با API مشخص؛
- یک API Gateway یا Reverse Proxy؛
- یک Message Broker (مثلاً RabbitMQ یا Kafka در حالت آزمایشی)؛
- یک سیستم Observability حداقلی (Log متمرکز + Metrics + Tracing)؛
- Container Runtime و در صورت نیاز یک Cluster محلی؛
- داده و Credential غیرواقعی؛
- اسکریپت بازسازی سریع محیط.

برای شروع عملی به [فصل ۱۹](19-hands-on-labs-and-expert-projects.md) بروید. سیستم آزمایشی را پیش از سخت‌سازی امنیتی و کنترل Secret به اینترنت عمومی متصل نکنید.

## ۸. قرارداد نگارشی مجموعه

- اصطلاح انگلیسی در نخستین کاربردهای مهم با توضیح فارسی آمده است.
- بلوک فرمان‌ها، JSON، YAML و کد چپ‌به‌راست است.
- مثال‌ها ممکن است نیازمند جایگزینی نام سرویس، URL، Topic و Credential باشند.
- نام الگوها استاندارد صنعت‌اند؛ پیاده‌سازی دقیق به Stack (پشتهٔ فناوری) شما وابسته است.
- ادعاهای عملکردی و ظرفیتی بدون اندازه‌گیری در محیط خودتان قطعی فرض نشوند.

## ۹. نقطهٔ شروع

اگر با HTTP، API، Database Transaction و مفهوم Process/Network آشنا نیستید، از [فصل ۱](01-prerequisites-and-distributed-foundations.md) آغاز کنید.

اگر همین امروز باید تصمیم بگیرید Monolith بماند یا بشکند، [فصل ۲](02-monolith-soa-and-microservices-landscape.md) و [فصل ۳](03-when-to-use-tradeoffs-and-organization.md) را بخوانید؛ سپس با [فصل ۴](04-ddd-bounded-contexts-and-ubiquitous-language.md) مرز Domain را قبل از برش کد مشخص کنید.
