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

# ۱۷. تست: `@SpringBootTest`، MockMvc و Sliceها

**هدف یادگیری:** هر Annotation تست را به «چه بخشی از چرخهٔ واقعی بالا می‌آید» نگاشت کنید و MockMvc را شبیه‌سازی DispatcherServlet بدانید نه فراخوانی مستقیم متد.

**پیش‌نیاز:** فصل ۳، ۱۲ و ۱۶. نقشهٔ کلی تست در [java-backend](../java-backend/00-README.md) (فصل ۲۵). Slice داده در [java-persistence](../java-persistence/00-README.md). تست امنیت در [spring-security](../spring-security/00-README.md) (فصل ۲۰).

**خروجی پایان فصل:** برای باگ سفارش ۴۲، ارزان‌ترین تستی را انتخاب می‌کنید که همان لایه را واقعاً اثبات کند، نه اینکه فقط متد جاوا را صدا بزند.

---

## ۱۷.۱ هزینهٔ Context باید با ادعای تست یکی باشد

`new` سرویس و JUnit هیچ Contextی بالا نمی‌آورد و فقط منطق خالص همان کلاس را ثابت می‌کند. شاخهٔ «تعداد فنجان منفی است» اینجا ارزان است. `@WebMvcTest` لایهٔ MVC را بدون سرور و بدون DataSource کامل می‌آورد و Mapping و Binding و Advice و Status را ثابت می‌کند. `@SpringBootTest` کل `run` را تا Context آماده می‌آورد و سیم‌کشی Auto-Config را ثابت می‌کند. `webEnvironment = RANDOM_PORT` علاوه بر آن تامکت واقعی را بالا می‌آورد و پورت و فیلتر سرور و سریال‌سازی روی سوکت را می‌سنجد.

هر چه Context کامل‌تر باشد، شکست کندتر است و علت از خط تست دورتر. منطق `if` دامنه را با `@SpringBootTest` ننویسید. آن تست باید سیم‌کشی را نگه دارد، نه همهٔ شاخه‌ها را. TestContext فریم‌ورک، Context را بین تست‌های هم‌پیکربندی کش می‌کند.

تغییر ایستا یا Bean قابل‌تغییر، تست بعدی را آلوده می‌کند. سفارش ۴۲ در تست اول موجودی را عوض می‌کند و تست دوم عدد دروغ می‌بیند. `@DirtiesContext` کش را دور می‌ریزد و هزینه را برمی‌گرداند. درمان بهتر، تست بدون وضعیت مشترک است.

## ۱۷.۲ MockMvc از Servlet می‌گذرد و صدا زدن متد این کار را نمی‌کند

`perform` یک درخواست ساختگی می‌سازد و آن را از DispatcherServlet و Advice عبور می‌دهد. متد جاوا را مستقیم صدا نمی‌زند. پس `@Valid` و Converter و Status واقعی را می‌بینید. `post("/orders")` با JSON بدون `sku` باید چهارصد بدهد و سرویس را، اگر Mock شده، اصلاً برای ایجاد سفارش نبیند. صدا زدن `controller.create(body)` داخل تست MVC همان Converter و چهارصد را دور می‌زند. سبزِ دروغین است.

فیلترهایی که فقط در تامکت ثبت شده‌اند ممکن است در این Slice نباشند. امنیت را با `@AutoConfigureMockMvc` و تنظیم صریح اضافه کنید. وگرنه یا ۴۰۱ غیرمنتظره می‌گیرید یا اصلاً زنجیره را تست نکرده‌اید. خاموش کردن امنیت در تست و روشن گذاشتن در تولید همان دروغ است. حداقل یک تست با زنجیرهٔ واقعی لازم است.

`@MockitoBean`، و نام قدیمی `@MockBean`، جایگزین Bean در Context تست می‌شود. اگر سرویس واقعی بالا بیاید، تست به پایگاه وصل می‌شود و دیگر Slice نیست. اگر فراموش کنید متد را Stub کنید، مقدار پیش‌فرض Mockito یعنی `null` یا `0` وارد کنترلر می‌شود و ۵۰۰ گمراه‌کننده می‌گیرید. خیال می‌کنید اعتبارسنجی شکسته، در حالی که بدنه گذشته و سرویس تهی برگردانده است.断言 روی پیام انگلیسی استثنا قرارداد API نیست. قرارداد Status و ProblemDetail فصل ۱۰ است.

## ۱۷.۳ پورت تصادفی و Slice مرز را نگه می‌دارند

`RANDOM_PORT` یعنی `server.port=0` مؤثر و یک تامکت واقعی. `local.server.port` بعد از Bind پر می‌شود. این تست کند است و برای یک سفر بحرانی مناسب است، نه برای هر قاعدهٔ فیلد. پیش‌فرض `MOCK` سرور گوش نمی‌دهد. MockMvc را با `@AutoConfigureMockMvc` می‌آورید و اگر `@SpringBootTest` کامل باشد، DataSource را هم دارید. برای CI معمولاً گران است.

`@ActiveProfiles("test")` فایل `application-test.yaml` را وارد همان اولویت فصل ۵ می‌کند. H2 به‌جای PostgreSQL یعنی گویش SQL را کامل اثبات نکرده‌اید. برای مخزن، تست یکپارچه با همان موتور تولید ارزش بیشتری دارد. `@WebMvcTest` فقط پیکربندی MVC را Import می‌کند.

`@DataJpaTest` مخزن و پایگاه در حافظه را. سرویس شما در Slice وب نیست مگر `@Import` کنید. این محدودیت فضیلت است. اگر تست وب به EntityManager نیاز پیدا کرد، مرز لایه‌ها نشت کرده است.

کامپوننتی که فقط با شرط ویژگی در تست دیده می‌شود را با `@TestPropertySource` روشن کنید. همان کلید در YAML تولید نباید تصادفی عوض شود بی‌آنکه این تست بشکند. `ApplicationContextRunner` برای Auto-Config سفارشی فصل ۲۰ از `@SpringBootTest` سبک‌تر است. Context کوچک، بدون وب، و می‌توان دید Bean حاضر است یا شرط منفی شده. `@SpringBootTest` که همهٔ همکارها را Mock کرده فقط Annotation کلاس را بار کرده، با هزینهٔ Context.

## ۱۷.۴ جمع‌بندی

تست خوب همان بخش از چرخه را بالا می‌آورد که ادعایش را دارد. منطق خالص بدون ظرف است. MockMvc مسیر DispatcherServlet است. Slice وقتی مرز لایه مهم است از Context کامل ارزان‌تر و صادق‌تر است. پورت تصادفی برای سفر کم‌تعداد شبکه می‌ماند.

با این فصل سطح میانی تمام می‌شود. از فصل ۱۸ سرور توکار را که در refresh بالا می‌آید باز می‌کنیم، همان شنونده‌ای که تست پورت تصادفی واقعاً Bind می‌کند.

---

[← قبلی](16-conditional-and-autoconfiguration-mechanism.md) | [فهرست](00-README.md) | [بعدی →](18-embedded-server-tomcat-connector-lifecycle.md)
