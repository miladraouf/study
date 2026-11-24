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

**خروجی پایان فصل:** برای یک باگ مشخص، ارزان‌ترین تستی را انتخاب می‌کنید که همان لایه را واقعاً اثبات کند.

---

## ۱۷.۱ سه هزینهٔ متفاوت

| تست | چه چیزی بالا می‌آید | چه چیزی را اثبات می‌کند |
|-----|---------------------|-------------------------|
| `new Service` و JUnit | هیچ Context | منطق خالص همان کلاس |
| `@WebMvcTest` | لایهٔ MVC، بدون سرور و بدون DataSource کامل | Mapping، Binding، Advice، Status |
| `@SpringBootTest` | کل `run` تا Context آماده | سیم‌کشی واقعی Auto-Config |
| `@SpringBootTest(webEnvironment = RANDOM_PORT)` | Context + Tomcat واقعی | پورت، Filter سرور، سریال‌سازی روی سوکت |

هر چه Context کامل‌تر باشد، شکست کندتر و علت دورتر از خط تست است. منطق `if` دامنه را با `@SpringBootTest` ننویسید. آن تست باید سیم‌کشی را حفظ کند، نه همهٔ شاخه‌ها را.

TestContext فریم‌ورک Context را بین تست‌های هم‌پیکربندی Cache می‌کند. تغییر Static یا Bean قابل‌تغییر داخل تست، تست بعدی را آلوده می‌کند. `@DirtiesContext` Cache را دور می‌ریزد و هزینه را برمی‌گرداند؛ درمان بهتر، تست بدون وضعیت مشترک است.

---

## ۱۷.۲ MockMvc مسیر Servlet را طی می‌کند

```java
@WebMvcTest(OrderController.class)
class OrderControllerTest {
    @Autowired MockMvc mvc;
    @MockitoBean OrderService orders;

    @Test
    void missingSkuIs400() throws Exception {
        mvc.perform(post("/orders")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"quantity\":1}"))
                .andExpect(status().isBadRequest());
    }
}
```

`perform` یک Request ساختگی می‌سازد و آن را از DispatcherServlet و Advice عبور می‌دهد. متد Java را مستقیم صدا نمی‌زند. پس `@Valid`، Converter و Status واقعی را می‌بینید. Filterهای سرور که فقط در Tomcat ثبت شده‌اند ممکن است در این Slice نباشند. امنیت را با `@AutoConfigureMockMvc` و تنظیم صریح اضافه کنید؛ وگرنه یا ۴۰۱ غیرمنتظره می‌گیرید یا اصلاً زنجیره را تست نکرده‌اید.

`@MockitoBean` (در نسخه‌های تازهٔ Boot؛ نام قدیمی `@MockBean`) جایگزین Bean در Context تست می‌شود. اگر سرویس واقعی بالا بیاید، تست به پایگاه وصل می‌شود و دیگر Slice نیست. اگر فراموش کنید متد را Stub کنید، مقدار پیش‌فرض Mockito (`null` یا `0`) وارد Controller می‌شود و خطای ۵۰۰ گمراه‌کننده می‌گیرید.

---

## ۱۷.۳ `@SpringBootTest` و پورت

```java
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class OrderFlowTest {
    @LocalServerPort int port;
}
```

`RANDOM_PORT` یعنی `server.port=0` مؤثر و یک Tomcat واقعی. `local.server.port` بعد از Bind پر می‌شود. این تست کند است و برای یک سفر بحرانی انتها‌به‌انتها مناسب است، نه برای هر قاعدهٔ فیلد.

`webEnvironment = MOCK` (پیش‌فرض) سرور گوش نمی‌دهد؛ MockMvc را خودتان با `@AutoConfigureMockMvc` می‌آورید و کل Context از جمله DataSource را هم دارید. برای CI معمولاً گران است.

`@ActiveProfiles("test")` فایل `application-test.yaml` را وارد همان اولویت فصل ۵ می‌کند. H2 در تست به‌جای PostgreSQL یعنی گویش SQL را کامل اثبات نکرده‌اید. برای مخزن، تست یکپارچهٔ جدا با همان موتور تولید ارزش بیشتری دارد ([java-persistence](../java-persistence/00-README.md)).

---

## ۱۷.۴ Slice یعنی Auto-Config محدود

`@WebMvcTest` فقط پیکربندی MVC را Import می‌کند. `@DataJpaTest` مخزن و یک پایگاه در حافظه را. Bean خدمت شما در Slice وب نیست مگر `@Import` کنید. این محدودیت فضیلت است: اگر تست وب به EntityManager نیاز پیدا کرد، مرز لایه‌ها نشت کرده است.

کامپوننتی که فقط با شرط Property در تست دیده می‌شود را با `@TestPropertySource` روشن کنید. همان کلید در YAML تولید نباید تصادفی تغییر کند بدون اینکه این تست شکست بخورد.

`ApplicationContextRunner` برای Auto-Config سفارشی (فصل ۲۰) از `@SpringBootTest` سبک‌تر است: Context کوچک، بدون وب، با امکان دیدن اینکه Bean حاضر است یا شرط منفی شده.

---

## ۱۷.۵ چه چیزی سبزِ دروغین است

- صدا زدن `controller.create(body)` داخل تست MVC. Converter و ۴۰۰ را دور زده‌اید.
- `@SpringBootTest` که همهٔ همکارها را Mock کرده. فقط Annotationهای کلاس را بار کرده‌اید؛ یک تست واحد با هزینهٔ Context.
- خاموش کردن امنیت در تست و روشن گذاشتن در تولید. حداقل یک تست با زنجیرهٔ واقعی لازم است ([spring-security](../spring-security/00-README.md)).
-断言 روی پیام انگلیسی استثنا به‌عنوان قرارداد API. قرارداد باید Status و ProblemDetail باشد (فصل ۱۰).

---

## ۱۷.۶ چک‌لیست

- [ ] منطق خالص را بدون Context تست می‌کنم.
- [ ] MockMvc را مسیر DispatcherServlet می‌دانم.
- [ ] Slice را وقتی مرز لایه مهم است به Context کامل ترجیح می‌دهم.
- [ ] RANDOM_PORT را برای سفر کم‌تعداد شبکه نگه می‌دارم.
- [ ] وضعیت مشترک Context را بین تست‌ها عوض نمی‌کنم.

---

## ۱۷.۷ جمع‌بندی

تست خوب همان بخش از چرخه را بالا می‌آورد که ادعایش را دارد. با این فصل سطح میانی تمام می‌شود. از فصل ۱۸ Embedded Server را که در refresh بالا می‌آید باز می‌کنیم.

---

[← قبلی](16-conditional-and-autoconfiguration-mechanism.md) | [فهرست](00-README.md) | [بعدی →](18-embedded-server-tomcat-connector-lifecycle.md)
