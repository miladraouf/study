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

# ۱۱. Servlet Container و چرخهٔ Servlet/Filter

**هدف یادگیری:** نقش Servlet Container (مثل Tomcat توکار Boot) را بفهمید؛ چرخهٔ Servlet و Filter را از init تا destroy ببینید؛ و جایگاه DispatcherServlet را در این مدل قرار دهید.

**پیش‌نیاز:** فصل‌های ۲ و ۱۰.

**خروجی پایان فصل:** ترتیب Filter → Servlet را می‌کشید و می‌گویید چرا Security قبل از Controller اجرا می‌شود.

---

## ۱۱.۱ Container چه کاری می‌کند؟

1. گوش‌دادن روی Port و مدیریت اتصال
2. پارس HTTP به `HttpServletRequest` / `HttpServletResponse`
3. یافتن زنجیرهٔ Filter + Servlet برای URL
4. اجرای زنجیره روی Worker Thread
5. مدیریت Session، Multipart، و منابع وب

در Spring Boot معمولاً Tomcat Embedded همین نقش را دارد ([spring-boot](../spring-boot/00-README.md) فصل Embedded Server).

---

## ۱۱.۲ چرخهٔ Servlet

```text
Container استارت
  → instantiate Servlet
  → init(config)   // یک‌بار
  → service(req,res) بارها  // برای HTTP به doGet/doPost…
  → destroy() هنگام Shutdown
```

`DispatcherServlet` یک Servlet خاص است که به‌جای منطق دامنه، به Handlerهای Spring تفویض می‌کند.

---

## ۱۱.۳ چرخهٔ Filter

```text
init → doFilter (به‌ازای درخواست) → destroy
```

الگوی زنجیره:

```java
public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
    throws IOException, ServletException {
    // قبل
    chain.doFilter(req, res);
    // بعد (در برگشت)
}
```

ترتیب ثبت مهم است: Authentication قبل از Authorization قبل از منطق کسب‌وکار.

---

## ۱۱.۴ Listener و رویداد Container

`ServletContextListener` برای Startup/Shutdown زمینهٔ وب؛ در Boot بیشتر با Application Event و Bean Lifecycle جایگزین مفهومی می‌شود، اما زیر hood هنوز مدل Servlet زنده است.

---

## ۱۱.۵ Thread مدل

کلاسیک: یک Platform Thread به ازای درخواست (با Pool محدود). اگر همه Block شوند، صف پر می‌شود. Virtual Thread این مدل را سبک‌تر می‌کند اما Blocking روی Connection Pool را حذف نمی‌کند (فصل ۲۲ و ۳۱).

---

## ۱۱.۶ جمع‌بندی

بدون فهم Filter/Servlet، Spring MVC مثل جادو دیده می‌شود. فصل بعد Bootstrap اسپرینگ را از `main` تا Ready می‌کشیم.

---

[← قبلی](10-http-and-client-server-contract.md) | [فهرست](00-README.md) | [بعدی →](12-spring-boot-bootstrap-main-to-ready.md)
