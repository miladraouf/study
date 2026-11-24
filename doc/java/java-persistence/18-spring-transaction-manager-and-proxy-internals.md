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

# ۱۸. داخل Spring Transaction Manager و Proxy

**هدف یادگیری:** مسیر `@Transactional` را از Proxy تا `PlatformTransactionManager` ببینید.

**پیش‌نیاز:** فصل‌های ۸ و ۱۲. AOP: [spring-boot فصل ۱۹](../spring-boot/19-spring-aop-proxy-and-advice.md).

**خروجی پایان فصل:** می‌گویید چرا فراخوانی `this` تراکنش را شروع نمی‌کند و Manager چه چیزی Commit می‌کند.

---

## ۱۸.۱ زنجیره

```text
Caller → Proxy → TransactionInterceptor
  → TransactionManager.getTransaction
  → Target method
  → commit / rollback
```

برای JPA معمولاً `JpaTransactionManager` هم EntityManager و هم Connection JDBC را هم‌تراز می‌کند.

---

## ۱۸.۲ وضعیت Thread-bound

Transaction به Thread فعلی bind می‌شود (منابع کلاسیک). رفتن به `@Async` بدون تمهید = Tx جدا/هیچ.

---

## ۱۸.۳ جمع‌بندی

Annotation فقط علامت است؛ Proxy+Manager اجرا می‌کنند. فصل بعد Cache سطح ۱ و ۲.

---

[← قبلی](17-optimistic-and-pessimistic-locking.md) | [فهرست](00-README.md) | [بعدی →](19-first-and-second-level-cache.md)
