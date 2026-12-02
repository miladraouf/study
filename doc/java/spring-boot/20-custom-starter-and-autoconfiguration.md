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

# ۲۰. ساخت Starter و Auto-Configuration سفارشی

**هدف یادگیری:** یک قابلیت کتابخانه‌ای را طوری بسته کنید که با آمدن JAR روی Classpath، شرطی و قابل‌بازنویسی توسط برنامهٔ میزبان فعال شود.

**پیش‌نیاز:** فصل ۲ و ۱۶. تست سبک با `ApplicationContextRunner` در فصل ۱۷ معرفی شد. بسته‌بندی Maven در [build-and-maven](../build-and-maven/00-README.md). مدل چرخه در [java-backend](../java-backend/00-README.md) (فصل ۱۲).

**خروجی پایان فصل:** دو ماژول می‌سازید که کلاینت فروشگاه را پیش‌فرض می‌سازند، با Bean کاربر کنار می‌روند، و بدون فایل imports اصلاً بیدار نمی‌شوند.

---

## ۲۰.۱ اسکن میزبان پکیج کتابخانه را حدس نمی‌زند

اگر کلاس کتابخانه `@Component` باشد، فقط وقتی ساخته می‌شود که پکیجش زیر اسکن میزبان باشد. فصل ۶ این مرز را گفت. کتابخانه نباید پکیج مشتری را حدس بزند. مسیر رسمی این است که میزبان `@EnableAutoConfiguration` دارد و شما نام کلاس را در `AutoConfiguration.imports` می‌گذارید.

دو Artifact رسم رایج است. ماژول `autoconfigure` کلاس `@AutoConfiguration` و Properties و فایل imports را دارد و وابستگی‌اش به کتابخانهٔ واقعی `optional` است. ماژول `starter` تقریباً فقط POM است و به autoconfigure و کتابخانه وابسته است. Starter خالی از منطق، مشتری را از فهرست بلند وابستگی نجات می‌دهد. autoconfigure را می‌شود بدون Starter هم آورد اگر کسی وابستگی را دستی کنترل کند.

اگر فایل `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` در JAR نهایی نباشد، شرط‌ها هرگز ارزیابی نمی‌شوند. شایع‌ترین «Starter من هیچ کاری نمی‌کند» همین است. سفارش بدون `ShopClient` بالا می‌آید و در اولین تماس بیرونی می‌میرد، یا اگر سازنده اجباری باشد اصلاً Ready نمی‌شود. در تست، `jar tf` یا نگاه به `target/classes/META-INF/spring` را عادت کنید. یک خط داخل فایل، نام کامل کلاس پیکربندی است.

## ۲۰.۲ شرط کلاس خطا را خاموش می‌کند و MissingBean نمونهٔ دوم را

`@ConditionalOnClass(ShopClient.class)` اگر کسی ماژول پیاده‌سازی را کنار بگذارد، پیکربندی را بی‌صدا کنار می‌گذارد و وسط refresh `ClassNotFoundException` نمی‌دهد. `@EnableConfigurationProperties` رکورد `shop.client` را Bind می‌کند. مهلت اگر null باشد در سازندهٔ فشرده به دو ثانیه می‌رسد. `@Bean` با `@ConditionalOnMissingBean` فقط وقتی کلاینت می‌سازد که کاربر خودش یکی نداده باشد.

کاربر می‌تواند `@Bean ShopClient` با نشانی localhost و مهلت کوتاه تست بنویسد و نمونهٔ دوم ساخته نمی‌شود، به شرطی که Auto-Config بعد از پیکربندی کاربر دیده شود. `@AutoConfiguration` در Boot ۳ این ترتیب را نسبت به کامپوننت کاربر بهتر از `@Configuration` خام مدیریت می‌کند. جایگزینی با `@Configuration` ساده فقط با دلیل نسخه‌ای معنی دارد.

`@ComponentScan` روی Auto-Config پکیج کتابخانه را ناخواسته وارد Context میزبان می‌کند. کار سنگین شبکه را در `@Bean` هنگام Startup انجام ندهید. ساخت شیء کلاینت کافی است. اتصال را تنبل یا در اولین فراخوانی بگیرید، وگرنه هر برنامه‌ای که Starter دارد، حتی تست، به شبکهٔ شما وابسته می‌شود و سفارش ۴۲ در CI پشت نشانی واقعی می‌ماند.

راز پیش‌فرض داخل JAR نگذارید. نسخهٔ Boot را در کتابخانه سخت قفل نکنید. BOM میزبان نسخه را مدیریت می‌کند. وابستگی `optional` باشد و نسخهٔ تکراری ناسازگار نگذارید.

فراداده در `additional-spring-configuration-metadata.json` تکمیل IDE را می‌دهد. پردازندهٔ `spring-boot-configuration-processor` این فایل را از روی رکورد می‌سازد. به چرخهٔ اجرا ربط ندارد. به تجربهٔ پیکربندی ربط دارد.

## ۲۰.۳ تست باید فایل imports را بسنجد نه اسکن com.shop

`ApplicationContextRunner` با `AutoConfigurations.of` فقط همان کلاس را می‌آورد و کل وب را بالا نمی‌آورد. سناریوی اول این است که کاربر Bean داده و Context فقط یک `ShopClient` دارد. سناریوی دوم نبود کلاس روی Classpath است و شرط منفی است. سناریوی سوم Bind شدن `shop.client.base-url` از PropertySource تست است. اگر تست را به اسکن پکیج میزبان گره بزنید، Component Scan را تست می‌کنید نه فایل imports را. سبز می‌شود در حالی که JAR بدون آن فایل در تولید هیچ کلاینتی نمی‌سازد.

## ۲۰.۴ جمع‌بندی

Starter سفارشی همان مکانیزم فصل ۱۶ است که شما نویسنده‌اش هستید. Import مشروط، پیش‌فرض قابل جایگزینی، و تست روی Context کوچک. کشف با فایل imports است، نه با امید به اسکن میزبان.

فصل بعد مشاهدهٔ فرآیندی را می‌گوید که این Bean داخلش کار می‌کند. شمارندهٔ سفارش پذیرفته‌شده و نقطه‌ای که راز را لو ندهد.

---

[← قبلی](19-spring-aop-proxy-and-advice.md) | [فهرست](00-README.md) | [بعدی →](21-observability-micrometer-and-ops-endpoints.md)
