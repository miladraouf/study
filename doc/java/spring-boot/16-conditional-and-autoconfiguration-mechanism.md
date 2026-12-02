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

# ۱۶. `@Conditional` و مکانیزم Auto-Configuration

**هدف یادگیری:** Auto-Configuration را به‌صورت مجموعه‌ای از `@Configuration` مشروط بخوانید و پیش‌بینی کنید یک Bean چرا ساخته شد یا با `@ConditionalOnMissingBean` کنار رفت.

**پیش‌نیاز:** فصل ۲، ۳ و ۸. اثر این مکانیزم روی DataSource در [java-persistence](../java-persistence/00-README.md) (فصل ۷) دیده می‌شود.

**خروجی پایان فصل:** برای فروشگاه می‌گویید DataSource سفارش چرا ساخته شد یا کنار رفت، و گزارش `--debug` را از حدس YAML جدا می‌کنید.

---

## ۱۶.۱ شرط در refresh تصمیم می‌گیرد و در هر درخواست دوباره پرسیده نمی‌شود

شرط‌ها هنگام پردازش پیکربندی در refresh ارزیابی می‌شوند، نه وقتی ۴۲ `POST` می‌زند. نتیجه این است که BeanDefinition یا ثبت می‌شود یا هرگز وجود ندارد. ارزان‌ترین شکست، شکست شرط است. نمونه‌ای ساخته نمی‌شود و `@PostConstruct`ای در کار نیست. پورت ممکن است بالا بیاید و سرویس داده غایب باشد، یا خود Startup بمیرد اگر چیز دیگری همان Bean را اجباری خواسته باشد.

`@ConditionalOnClass` می‌پرسد کلاس روی Classpath قابل Load است یا نه. `@ConditionalOnMissingClass` می‌پرسد آیا عمداً غایب است. `@ConditionalOnBean` می‌پرسد Bean دیگری همین حالا ثبت شده یا نه. `@ConditionalOnMissingBean` می‌پرسد کاربر خودش این نوع را تعریف نکرده.

`@ConditionalOnProperty` به Environment نگاه می‌کند. `@ConditionalOnWebApplication` می‌پرسد Context وب است یا نه. شرط روی `@Bean` فقط همان متد را فیلتر می‌کند. شرط روی کلاس اگر بشکند، هیچ متد `@Bean` آن کلاس پردازش نمی‌شود. یک پرچم `shop.ds.enabled` که true نباشد، کل پیکربندی اتصال را کنار می‌گذارد و سفارش به استخر نمی‌رسد.

## ۱۶.۲ فهرست imports اسکن پکیج شما نیست

در Boot ۳ کلاس‌ها از `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` کشف می‌شوند، نه از اسکن `com.shop`. هر خط یک نام کلاس است. `@EnableAutoConfiguration` این نام‌ها را Import می‌کند و شرط‌ها را اجرا می‌کند. به همین دلیل JAR روی Classpath ممکن است رفتار را عوض کند، حتی اگر پکیجش زیر ریشهٔ اسکن نباشد. فصل ۲ همین را از دید Starter گفت. اینجا مکانیزم است.

ترتیب نسبت به کامپوننت شما با `@AutoConfigureBefore` و `@AutoConfigureAfter` و `after` روی خود `@AutoConfiguration` کنترل می‌شود. این ترتیب برای `@ConditionalOnBean` حیاتی است. اگر شرط را پیش از ثبت Bean کاربر ارزیابی کنید، فکر می‌کنید Bean غایب است و یکی دیگر می‌سازید. سپس دو DataSource دارید و موجودی ممکن است از استخر دوم خوانده شود. کاربر باید برنده باشد. الگوی Boot این است که Auto-Config بعد از پیکربندی کاربر بنشیند و با `@ConditionalOnMissingBean` عقب بنشیند.

`spring.autoconfigure.exclude` یا `exclude` روی `@SpringBootApplication` یعنی آن کلاس Import مؤثر نمی‌شود. JAR هنوز هست. اگر کلاس را از Classpath حذف کنید، `@ConditionalOnClass` خودش می‌شکند و Exclude لازم نیست. Exclude وقتی لازم است که کلاس هست و نمی‌خواهید آن پیکربندی خاص اجرا شود. `--debug` گزارش مثبت و منفی شرط‌ها را در لاگ Startup چاپ می‌کند. برای «چرا DataSource ساخته نشد» اول آن گزارش را بخوانید، بعد YAML را.

## ۱۶.۳ الگوی اتصال، و دو استخر وقتی شرط نوع را عوضی می‌خواند

الگوی ذهنی `DataSourceAutoConfiguration` این است. کلاس‌های JDBC روی Classpath باشند. نوع Context اجازه بدهد. اگر کاربر DataSource نداده، از `spring.datasource` یکی بسازید.

اگر URL نباشد، در حالت غیر embedded شکست قابل‌فهم بدهید، نه یک اتصال پوچ. «Starter JPA را اضافه کردم و برنامه بالا نیامد» اغلب شرط ویژگی است، نه خراب بودن Hibernate. چرخهٔ اتصال بعد از ساخته شدن Bean شروع می‌شود و مال [java-persistence](../java-persistence/00-README.md) است، نه مال این شرط.

`@ConditionalOnBean` در کد خودتان شکننده است، چون به ترتیب ثبت تکیه دارد. برای اپ معمولی، `@Autowired` اجباری در سازنده صادق‌تر است. اگر Bean نباشد، همان Startup با نبود وابستگی می‌میرد و ۴۲ به فرآیند نیمه‌بالا نمی‌رسد.

اگر خودتان `@Bean DataSource` دارید و هنوز دو تا می‌بینید، سه احتمال هست. شرط MissingBean نوع دیگری را چک می‌کند و Bean شما نوع مورد انتظار نیست. Auto-Config پیش از `@Bean` کاربر ارزیابی شده. یا تست یک Context دوم با Auto-Config کامل بالا کرده. گزارش شرط و نام Beanها در `/actuator/beans`، فقط در محیط امن، از حدس سریع‌تر است.

## ۱۶.۴ جمع‌بندی

Auto-Configuration کد جادویی نیست. پیکربندی مشروط است که از یک فایل imports وارد می‌شود و در Startup یا Bean را ثبت می‌کند یا کنار می‌رود. Exclude با حذف JAR یکی نیست. تعریف کاربر، اگر ترتیب درست باشد، با MissingBean برنده می‌شود.

فصل بعد همین Context را در تست، کامل یا برش‌خورده، بالا می‌آورد تا شرط را بدون منتظر ماندن مشتری ببینید.

---

[← قبلی](15-scopes-singleton-request-session-proxy.md) | [فهرست](00-README.md) | [بعدی →](17-testing-springboottest-mockmvc-slices.md)
