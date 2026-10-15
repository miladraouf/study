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


# ۲۰. WebClient — HTTP خروجی (outbound)

**هدف یادگیری:** `WebClient` را جای `RestTemplate` blocking در stack Reactive به‌کار ببرید؛ `retrieve` و `exchangeToMono` را تفکیک کنید؛ status handler (مدیر وضعیت)، codec (کدک)، timeout (مهلت) و connection pool (استخر اتصال) را پیکربندی کنید؛ و فراخوانی‌های موازی را با `zip` / `flatMap` ترکیب کنید.

**پیش‌نیاز:** [فصل ۱۹](19-spring-webflux-nonblocking-request.md) — WebFlux؛ [فصل ۹](09-transforming-operators.md) — `flatMap` و `zip`.

**خروجی پایان فصل:** کلاینت HTTP reactive با خطای قابل‌کنترل، timeout و چند درخواست parallel (موازی) برای aggregation (تجمیع) می‌نویسید.

---

## ۲۰.۱ WebClient در برابر RestTemplate

| | RestTemplate | WebClient |
|--|--------------|-----------|
| API | sync — block تا پاسخ | `Mono` / `Flux` |
| Thread | مصرف Thread در انتظار I/O | Netty async |
| در WebFlux | anti-pattern روی event loop | پیش‌فرض توصیه‌شده |

```java
@Bean
WebClient webClient(WebClient.Builder builder) {
    return builder
        .baseUrl("https://api.example.com")
        .defaultHeader(HttpHeaders.ACCEPT, MediaType.APPLICATION_JSON_VALUE)
        .build();
}
```

---

## ۲۰.۲ `retrieve` — مسیر ساده

```java
public Mono<UserDto> fetchUser(UUID id) {
    return webClient.get()
        .uri("/users/{id}", id)
        .retrieve()
        .bodyToMono(UserDto.class);
}
```

`retrieve()` برای 4xx/5xx به‌صورت پیش‌فرض `WebClientResponseException` پرتاب می‌کند؛ با `onStatus` سفارشی کنید:

```java
.retrieve()
.onStatus(HttpStatusCode::is4xxClientError,
    resp -> resp.bodyToMono(String.class)
        .flatMap(body -> Mono.error(new ClientApiException(body))))
.bodyToMono(UserDto.class);
```

---

## ۲۰.۳ `exchangeToMono` — کنترل کامل Response

وقتی باید header بخوانید، body را شرطی consume کنید، یا stream را دست بگیرید:

```java
return webClient.get()
    .uri("/reports/{id}/export", id)
    .exchangeToMono(response -> {
        if (response.statusCode().equals(HttpStatus.OK)) {
            return response.bodyToMono(ReportMeta.class);
        }
        if (response.statusCode().equals(HttpStatus.ACCEPTED)) {
            return response.bodyToMono(AsyncJob.class);
        }
        return response.createException().flatMap(Mono::error);
    });
```

> **`exchange` قدیمی:** resource leak (نشت منبع) اگر body consume نشود — `exchangeToMono`/`exchangeToFlux` safe‌تر هستند.

---

## ۲۰.۴ Codec و body

```java
webClient.post()
    .uri("/users")
    .contentType(MediaType.APPLICATION_JSON)
    .bodyValue(new CreateUserRequest("a@b.com"))
    .retrieve()
    .bodyToMono(UserDto.class);
```

برای `Flux` ورودی/خروجی:

```java
.body(BodyInserters.fromPublisher(fluxOfParts, Part.class))
```

`ExchangeStrategies` برای limit اندازهٔ buffer (حافظه):

```java
ExchangeStrategies.builder()
    .codecs(c -> c.defaultCodecs().maxInMemorySize(16 * 1024 * 1024))
    .build();
```

---

## ۲۰.۵ Timeout و connection pool

```java
HttpClient httpClient = HttpClient.create()
    .responseTimeout(Duration.ofSeconds(5))
    .option(ChannelOption.CONNECT_TIMEOUT_MILLIS, 3000);

WebClient client = WebClient.builder()
    .clientConnector(new ReactorClientHttpConnector(httpClient))
    .build();
```

| تنظیم | نقش |
|--------|-----|
| `responseTimeout` | حداکثر انتظار پاسخ |
| `CONNECT_TIMEOUT` | برقراری TCP |
| Pool (پیش‌فرض Netty) | reuse connection — `maxConnections` برای fan-out |

در Pipeline:

```java
return webClient.get().uri("/slow").retrieve()
    .bodyToMono(String.class)
    .timeout(Duration.ofSeconds(2));
```

---

## ۲۰.۶ ترکیب موازی: `zip` و `flatMap`

**دو منبع مستقل — `zip`:**

```java
Mono<UserDto> user = webClient.get().uri("/users/{id}", id)
    .retrieve().bodyToMono(UserDto.class);
Mono<List<OrderDto>> orders = webClient.get().uri("/users/{id}/orders", id)
    .retrieve().bodyToFlux(OrderDto.class).collectList();

return Mono.zip(user, orders, UserWithOrders::new);
```

**N id — `flatMap` با concurrency:**

```java
Flux.fromIterable(userIds)
    .flatMap(id -> webClient.get()
        .uri("/users/{id}", id)
        .retrieve()
        .bodyToMono(UserDto.class), 32)
    .collectList();
```

| نیاز | Operator |
|------|----------|
| همه باید complete شوند | `zip` / `zipWith` |
| N درخواست dynamic | `flatMap` + concurrency |
| اولین پاسخ کافی است | `flatMap` + `next()` یا `switchMap` |

---

## ۲۰.۷ خطا و resilience (پیش‌نمایش)

```java
return fetchUser(id)
    .retryWhen(Retry.backoff(3, Duration.ofMillis(200))
        .filter(ex -> ex instanceof WebClientRequestException))
    .onErrorResume(WebClientResponseException.NotFound.class,
        e -> Mono.empty());
```

جزئیات retry و circuit breaker در [فصل ۲۲](22-resilience-timeout-retry-circuit-breaker.md).

---

## ۲۰.۸ تست با `MockWebServer` یا WireMock

```java
@BeforeEach
void setup() {
    mockServer = new MockWebServer();
    mockServer.start();
    webClient = WebClient.create(mockServer.url("/").toString());
}
```

`StepVerifier` روی `Mono` برگشتی سرویس wrapper.

---

## ۲۰.۹ جمع‌بندی

- `retrieve` برای CRUD ساده؛ `exchangeToMono` برای branching روی status/header.
- timeout در **هر دو** سطح HttpClient و `Mono.timeout`.
- موازی‌سازی را محدود کنید تا downstream و سرویس مقصد overload نشوند.

---

[← قبلی](19-spring-webflux-nonblocking-request.md) | [فهرست](00-README.md) | [بعدی →](21-reactive-data-r2dbc-and-messaging.md)
