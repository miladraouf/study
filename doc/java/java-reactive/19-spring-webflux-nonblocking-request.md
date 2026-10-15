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


# ۱۹. Spring WebFlux — درخواست non-blocking (غیرمسدودکننده)

**هدف یادگیری:** تفاوت WebFlux با Spring MVC را در مدل Thread و I/O توضیح دهید؛ Controller (کنترلر) که `Mono` / `Flux` برمی‌گرداند بنویسید؛ `RouterFunction` (مسیریابی تابعی) را در حد sketch (طرح) بشناسید؛ و بدانید چرا `block()` مقیاس‌پذیری را از بین می‌برد.

**پیش‌نیاز:** [فصل ۱۸](18-context-propagation.md) — Context؛ آشنایی با HTTP و Spring Boot.

**خروجی پایان فصل:** یک endpoint (نقطهٔ پایانی) WebFlux با `Mono<ResponseEntity<...>>` طراحی می‌کنید که روی Netty event loop بدون block منتظر I/O می‌ماند.

---

## ۱۹.۱ WebFlux در برابر MVC

| | Spring MVC | Spring WebFlux |
|--|------------|----------------|
| مدل پیش‌فرض | Servlet (معمولاً Tomcat) — یک request ≈ یک Thread | Reactive stack — Netty، Undertow reactive |
| Controller return | `Object`، `ResponseEntity` | `Mono<T>`، `Flux<T>`، `Mono<ResponseEntity<T>>` |
| I/O | blocking JDBC، RestTemplate رایج | R2DBC، WebClient |
| مقیاس | Thread pool محدود | event loop + backpressure |

WebFlux **جایگزین اجباری MVC نیست**؛ وقتی pipeline واقعاً non-blocking است ارزش دارد (فصل ۴).

---

## ۱۹.۲ Netty event loop — Thread کجا کار می‌کند؟

Spring WebFlux روی Reactor Netty:

- **Event loop threads** تعداد کم (معمولاً ≈ تعداد هسته CPU)؛ هر Thread هزاران connection را multiplex (هم‌زمان) می‌کند.
- کار CPU سبک و I/O async روی همان loop؛ **هرگز** نباید روی loop block شود.

```text
Client ──► Netty Channel ──► WebFilter chain ──► Controller ──► Service ──► WebClient/R2DBC
                ▲                                                              │
                └────────────── Mono/Flux signals (non-blocking) ──────────────┘
```

> اگر در این مسیر `block()` یا JDBC sync بزنید، event loop قفل می‌شود → latency (تأخیر) کل سرور بالا می‌رود.

---

## ۱۹.۳ Controller با `Mono` و `Flux`

```java
@RestController
@RequestMapping("/api/users")
public class UserController {

    private final UserService userService;

    public UserController(UserService userService) {
        this.userService = userService;
    }

    @GetMapping("/{id}")
    public Mono<UserDto> getById(@PathVariable UUID id) {
        return userService.findById(id);
    }

    @GetMapping
    public Flux<UserDto> list() {
        return userService.findAll();
    }

    @PostMapping
    public Mono<ResponseEntity<UserDto>> create(@RequestBody Mono<CreateUserRequest> body) {
        return body.flatMap(userService::create)
            .map(dto -> ResponseEntity.status(HttpStatus.CREATED).body(dto));
    }
}
```

| الگو | توضیح |
|------|--------|
| `Mono<User>` | ۰ یا ۱ نتیجه |
| `Flux<User>` | stream (جریان) — برای SSE یا لیست بزرگ |
| `@RequestBody Mono<T>` | parse (تجزیه) بدنه به‌صورت reactive |

---

## ۱۹.۴ چرا `block()` مقیاس را می‌کشد؟

```java
// ضدالگو در WebFlux
@GetMapping("/bad")
public User bad() {
    return userService.findById(id).block(); // Thread event loop یا worker گیر می‌کند
}
```

- در MVC با thread pool بزرگ «کار می‌کند» ولی منابع زیاد می‌خواهد.
- در WebFlux همان Threadهای محدود loop را مصرف می‌کنید → **starvation (گرسنگی Thread)**.

جایگزین: کل chain را `Mono` نگه دارید؛ تست integration با `WebTestClient` بدون block.

---

## ۱۹.۵ `RouterFunction` — routing تابعی (sketch)

جایگزین annotation-based:

```java
@Configuration
public class UserRoutes {

    @Bean
    public RouterFunction<ServerResponse> routes(UserHandler handler) {
        return RouterFunctions.route()
            .GET("/api/users/{id}", handler::getUser)
            .GET("/api/users", handler::listUsers)
            .POST("/api/users", handler::createUser)
            .build();
    }
}

@Component
public class UserHandler {

    public Mono<ServerResponse> getUser(ServerRequest req) {
        UUID id = UUID.fromString(req.pathVariable("id"));
        return userService.findById(id)
            .flatMap(dto -> ServerResponse.ok().bodyValue(dto))
            .switchIfEmpty(ServerResponse.notFound().build());
    }
}
```

`ServerRequest` / `ServerResponse` API سطح پایین‌تر با کنترل کامل header و status.

---

## ۱۹.۶ `ServerRequest` و `ServerResponse`

```java
public Mono<ServerResponse> create(ServerRequest request) {
    return request.bodyToMono(CreateUserRequest.class)
        .flatMap(userService::create)
        .flatMap(dto -> ServerResponse.created(
                URI.create("/api/users/" + dto.getId())).bodyValue(dto))
        .onErrorResume(ValidationException.class,
            e -> ServerResponse.badRequest().bodyValue(e.getMessage()));
}
```

- `bodyToMono` / `bodyToFlux` برای ورودی.
- `ServerResponse.ok().contentType(MediaType.APPLICATION_NDJSON).body(flux, ...)` برای streaming.

---

## ۱۹.۷ منابع static (استاتیک)

`ResourceHandlerRegistry` یا `WebFluxConfigurer`:

```java
@Override
public void addResourceHandlers(ResourceHandlerRegistry registry) {
    registry.addResourceHandler("/static/**")
        .addResourceLocations("classpath:/static/");
}
```

Serving فایل static معمولاً non-blocking از disk/cache است؛ ولی فایل‌های بزرگ را با `Resource` reactive stream کنید تا Thread اشغال نشود. SPA routing ممکن است `RouterFunction` با fallback به `index.html` بخواهد.

---

## ۱۹.۸ Exception handling

`@ControllerAdvice` با متدهای برگردانندهٔ `Mono<ResponseEntity<ProblemDetail>>`:

```java
@ExceptionHandler(NotFoundException.class)
public Mono<ResponseEntity<ProblemDetail>> notFound(NotFoundException ex) {
    return Mono.just(ResponseEntity.status(HttpStatus.NOT_FOUND)
        .body(ProblemDetail.forStatusAndDetail(NOT_FOUND, ex.getMessage())));
}
```

---

## ۱۹.۹ جمع‌بندی

- WebFlux = Reactive I/O end-to-end؛ نیمهٔ blocking (JDBC روی loop) architecture را خراب می‌کند.
- Controller همیشه Publisher برگرداند؛ subscribe را framework انجام می‌دهد.
- RouterFunction برای API functional و gateway-style مفید است.

---

[← قبلی](18-context-propagation.md) | [فهرست](00-README.md) | [بعدی →](20-webclient-outbound-http.md)
