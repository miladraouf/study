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

# ۲۵. تست: از Unit تا E2E و چرخهٔ Testcontext

**هدف یادگیری:** هرم تست بک‌اند را با چرخهٔ حیات Context تست بفهمید؛ بدانید هر سطح چه چیزی را واقعاً اثبات می‌کند.

**پیش‌نیاز:** فصل‌های ۱۴ و ۲۰. Sliceها → [spring-boot](../spring-boot/00-README.md).

**خروجی پایان فصل:** برای یک باگ انتخاب می‌کنید Unit، `@WebMvcTest`، `@DataJpaTest` یا `@SpringBootTest` کدام مناسب است.

---

## ۲۵.۱ هرم و ادعای هر سطح

| سطح | چه چیزی بالا می‌آید | چه را اثبات می‌کند |
|------|---------------------|---------------------|
| Unit | تقریباً هیچ Container | منطق خالص با Mock |
| Slice (`@WebMvcTest`) | MVC نازک | Mapping/Validation/JSON |
| Slice (`@DataJpaTest`) | JPA نازک | Mapping/Query روی DB تست |
| Integration (`@SpringBootTest`) | Context بزرگ | سیم‌کشی واقعی‌تر |
| E2E | سیستم + وابستگی‌ها | جریان کاربر واقعی |

---

## ۲۵.۲ چرخهٔ Spring Testcontext

```text
شروع تست
  → ساخت/Reuse ApplicationContext (کش بین تست‌ها)
  → آماده‌سازی داده / Transaction تست
  → اجرای تست
  → Rollback تراکنش تست (اگر @Transactional روی تست)
  → در صورت Dirty Context: بازسازی
```

Reuse Context تست را سریع می‌کند؛ تغییر Global Static یا Mock Bean نادرست کش را مسموم می‌کند.

---

## ۲۵.۳ MockMvc و چرخهٔ HTTP جعلی

```text
mockMvc.perform(post("/orders").content(...))
  → Filter+DispatcherServlet در حافظه
  → Assertion روی Status/Body
```

سرور واقعی TCP لازم نیست؛ برای قرارداد API عالی است، برای Timeout شبکه نه.

---

## ۲۵.۴ چه چیزی را تست نکنیم؟

- Framework را دوباره تست نکنید
- فقط Snapshot JSON شکننده بدون معنی
- تست‌هایی که به ترتیب یکدیگر وابسته‌اند بدون ایزولهٔ داده

---

## ۲۵.۵ جمع‌بندی سطح Intermediate

داده، Thread، Cache، Messaging و تست روی مسیر اصلی سوار شدند. از فصل ۲۶ امنیت و موضوعات Expert.

---

[← قبلی](24-messaging-publish-and-consume.md) | [فهرست](00-README.md) | [بعدی →](26-spring-security-filter-chain-and-request-identity.md)
