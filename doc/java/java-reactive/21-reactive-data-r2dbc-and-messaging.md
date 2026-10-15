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


# ۲۱. دادهٔ Reactive — R2DBC و messaging (پیام‌رسانی)

**هدف یادگیری:** بدانید JDBC چرا Thread را block می‌کند؛ ایدهٔ R2DBC (Reactive Relational Database Connectivity) و repository (مخزن) Spring Data که `Flux` / `Mono` برمی‌گرداند را بشناسید؛ محدودیت transaction (تراکنش) reactive را درک کنید؛ و پل Kafka / Reactor Kafka را در سطح بالا ببینید — بدون JDBC روی event loop.

**پیش‌نیاز:** [فصل ۲۰](20-webclient-outbound-http.md) — WebClient؛ [فصل ۱۹](19-spring-webflux-nonblocking-request.md) — WebFlux.

**خروجی پایان فصل:** مسیر read/write دیتابیس را با R2DBC در Controller non-blocking طراحی می‌کنید و می‌دانید کجا `boundedElastic` برای JDBC legacy مجاز است.

---

## ۲۱.۱ چرا JDBC با Reactive جور نیست؟

JDBC API **blocking** است:

```java
// Thread تا پاسخ DB منتظر می‌ماند
try (Connection c = dataSource.getConnection()) {
    ResultSet rs = stmt.executeQuery("...");
}
```

Connection pool (استخر اتصال) Thread را نگه می‌دارد؛ روی Netty event loop این یعنی throughput (توان) ناگهان سقوط می‌کند.

| لایه | blocking | reactive |
|------|----------|----------|
| HTTP | WebFlux ✓ | |
| DB | JDBC ✗ روی loop | R2DBC ✓ |
| Cache | sync client | reactive Redis (Lettuce) |

---

## ۲۱.۲ R2DBC — ایده

R2DBC driver (درایور) پروتکل wire را **async** صحبت می‌کند؛ نتیجه به‌صورت Publisher stream می‌شود.

```xml
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-data-r2dbc</artifactId>
</dependency>
<dependency>
  <groupId>org.postgresql</groupId>
  <artifactId>r2dbc-postgresql</artifactId>
</dependency>
```

```yaml
spring:
  r2dbc:
    url: r2dbc:postgresql://localhost:5432/app
    username: app
    password: secret
```

---

## ۲۱.۳ Spring Data R2DBC Repository

```java
public interface UserRepository extends ReactiveCrudRepository<User, UUID> {

    Flux<User> findByStatus(UserStatus status);

    Mono<User> findByEmail(String email);
}
```

سرویس:

```java
public Flux<UserDto> activeUsers() {
    return userRepository.findByStatus(UserStatus.ACTIVE)
        .map(UserMapper::toDto);
}

public Mono<UserDto> get(UUID id) {
    return userRepository.findById(id)
        .map(UserMapper::toDto)
        .switchIfEmpty(Mono.error(new NotFoundException(id)));
}
```

Controller همان `Flux` / `Mono` را برمی‌گرداند — زنجیره end-to-end non-blocking.

---

## ۲۱.۴ `DatabaseClient` و SQL دستی

```java
return databaseClient.sql(
        "SELECT id, name FROM product WHERE category = :cat")
    .bind("cat", category)
    .map((row, meta) -> new Product(row.get("id", UUID.class), row.get("name", String.class)))
    .all();
```

برای batch و query پیچیده مناسب‌تر از derived query.

---

## ۲۱.۵ Transaction — محدودیت‌ها

`TransactionalOperator` یا `@Transactional` روی متدهای reactive (با proxy reactive):

```java
return transactionalOperator.transactional(
    userRepository.save(user)
        .flatMap(u -> auditRepository.save(auditFor(u)))
);
```

| موضوع | واقعیت |
|--------|--------|
| ACID | پشتیبانی driver/DB وابسته — PostgreSQL R2DBC transactional است |
| Propagation | مشابه JDBC ولی همهٔ کار در reactive chain |
| Mix JDBC + R2DBC | در یک transaction واحد **عملی نیست** |
| Read-only stream بزرگ | cursor / fetch size — memory را watch کنید |

> **دام:** فراخوانی blocking repository داخل `@Transactional` reactive — deadlock یا thread starvation.

---

## ۲۱.۶ Messaging — Kafka reactive (سطح بالا)

**Spring Kafka** سنتی `KafkaTemplate` blocking دارد. برای Reactive:

- **Reactor Kafka** (`reactor-kafka`): `KafkaSender`، `KafkaReceiver` با `Flux` / `Mono`.
- **Spring Cloud Stream** با binder reactive (بسته به نسخه).

Sketch مصرف:

```java
ReceiverOptions<String, OrderEvent> opts = ReceiverOptions.create(props);
opts.subscription(Collections.singleton("orders"));

return KafkaReceiver.create(opts)
    .receive()
    .concatMap(record -> process(record.value())
        .then(record.receiverOffset().commit()))
    .onErrorContinue((e, o) -> log.error("skip", e));
```

تولید:

```java
return sender.send(Mono.just(
    SenderRecord.create(new ProducerRecord<>("orders", key, value), correlation)))
    .then();
```

Bridge (پل) رایج: HTTP WebFlux → validate → publish به Kafka → پاسخ 202 با `Mono<Void>`.

---

## ۲۱.۷ JDBC روی event loop — فقط با `boundedElastic`

اگر **مجبور** به JDBC legacy هستید:

```java
return Mono.fromCallable(() -> jdbcTemplate.queryForObject(...))
    .subscribeOn(Schedulers.boundedElastic());
```

| | R2DBC | JDBC + boundedElastic |
|--|-------|------------------------|
| Thread | کم | pool elastic جدا |
| مقیاس | بهتر برای I/O DB زیاد | سقف pool محدود |
| توصیه | مسیر اصلی greenfield | migration تدریجی |

هرگز JDBC را بدون `subscribeOn` روی Netty thread صدا نزنید.

---

## ۲۱.۸ جمع‌بندی

- Reactive stack کامل = WebClient + R2DBC + (اختیاری) Reactor Kafka.
- Transaction reactive ممکن است ولی مدل ذهنی همان chain است.
- JDBC فقط isolated روی Scheduler blocking.

---

[← قبلی](20-webclient-outbound-http.md) | [فهرست](00-README.md) | [بعدی →](22-resilience-timeout-retry-circuit-breaker.md)
