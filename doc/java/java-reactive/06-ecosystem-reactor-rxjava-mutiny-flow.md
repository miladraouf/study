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


# ۶. اکوسystem: Reactor، RxJava، Mutiny و Flow

**هدف یادگیری:** کتابخانه‌های اصلی Java Reactive را بشناسید؛ بدانید Spring WebFlux پیش‌فرض **Project Reactor** است؛ Quarkus با **Mutiny**؛ و همه از **Reactive Streams** برای interop استفاده می‌کنند؛ دلیل تمرکز این دوره روی Reactor را بفهمید.

**پیش‌نیاز:** [فصل ۵](05-reactive-streams-specification.md) — Publisher/Subscriber/Subscription.

**خروجی پایان فصل:** می‌توانید برای stack خود انتخاب اولیه کنید و adapter بین `Flow.Publisher` و `Flux` را در سطح مفهوم توضیح دهید.

---

## ۶.۱ لایه‌ها

```text
┌─────────────────────────────────────┐
│  Spring WebFlux / R2DBC / Gateway     │
├─────────────────────────────────────┤
│  Project Reactor (Mono / Flux)        │  ← این دوره
├─────────────────────────────────────┤
│  Reactive Streams API (RS spec)       │
├─────────────────────────────────────┤
│  JDK Flow (java.util.concurrent.Flow)│
└─────────────────────────────────────┘
```

---

## ۶.۲ Project Reactor

- **`Mono<T>`:** ۰..۱ عنصر (+ complete/error).
- **`Flux<T>`:** ۰..N عنصر.
- backpressure، scheduler، operator غنی.
- **Spring** (WebFlux، Security reactive، Data R2DBC) native Reactor است.

```java
// وابستگی (Maven) — فصل ۷ جزئیات
// io.projectreactor:reactor-core
```

---

## ۶.۳ RxJava 3

- مدل **Observable** / **Flowable** (Flowable = backpressure-aware).
- اکوسystem Android و بسیاری از کتابخانه‌های JVM قدیمی‌تر.
- با Reactor via **`ReactiveStreams`** bridge قابل اتصال است (تبدیل Publisher).

| | Reactor | RxJava 3 |
|---|---------|----------|
| Spring integration | عالی | غیررسمی / adapter |
| نام type | Mono/Flux | Single/Maybe/Observable/Flowable |
| یادگیری در enterprise Java | پیش‌فرض جدید | legacy + Android |

---

## ۶.۴ Mutiny (Quarkus)

- API دوگانه: **`Uni`** (۰..۱) و **`Multi`** (۰..N).
- برای **Quarkus** ergonomic طراحی شده؛ subscribe ساده‌تر برای مبتدی.
- زیر hood Reactive Streams؛ interop با Reactor ممکن است.

---

## ۶.۵ JDK Flow

- فقط **interface**های spec؛ operator و runtime ندارد.
- برای API library که نمی‌خواهد Reactor را force کند (مثلاً driver سطح پایین).

```java
Flow.Publisher<T> jdkPub = ...;
Flux.from(jdkPub).map(...).subscribe(...);
```

---

## ۶.۶ Interoperability

هر implementation که `org.reactivestreams.Publisher` (یا Flow) را implement کند:

```java
// Reactor
Flux.from(publisherFromRxOrKafka)
   .flatMap(this::process)
   .subscribe();
```

**قانون طلایی:** در یک pipeline یک مدل mental (ترجیحاً Reactor در Spring) نگه دارید؛ bridge فقط در مرزها.

---

## ۶.۷ چرا این دوره Reactor-centric است

1. مسیر رسمی **Spring Boot 3+** reactive.
2. مستندات و **StepVerifier** برای آموزش.
3. **Micrometer / Reactor Netty** یکپارچگی observability.
4. مفاهیم `Mono`/`Flux` مستقیم به WebClient و R2DBC map می‌شوند.

RxJava/Mutiny را «هم‌معنا در سطح spec» بدانید؛ syntax را هنگام نیاز از جدول migration می‌خواند.

---

## ۶.۸ اشتباهات رایج

- مخلوط کردن **`block()`** RxJava/Reactor در runtime بدون scheduler مشخص.
- دو stack reactive در یک microservice بدون guideline.
- نادیده گرفتن **Flowable** در RxJava وقتی source سریع است (backpressure).

---

## ۶.۹ جمع‌بندی

Reactor انتخاب پیش‌فرض دوره است؛ spec مشترک وابستگی را کم می‌کند. فصل بعد setup و اولین pipeline را می‌سازیم.

---

## ۶.۱۰ نگاشت تقریبی نوع‌ها

| Reactor | RxJava 3 | Mutiny |
|---------|----------|--------|
| `Mono` | `Single` / `Maybe` | `Uni` |
| `Flux` | `Observable` / `Flowable` | `Multi` |

فقط analog است — semantics دقیقاً یکی نیست (مثلاً `Maybe` empty vs error).

---

## ۶.۱۱ وابستگی transitive

`spring-boot-starter-webflux` خود **`reactor-core`** و **reactor-netty** را می‌آورد. در پروژهٔ pure Java بدون Spring فقط `reactor-core` کافی است (فصل ۷).

---

## ۶.۱۲ چک‌لیست

- [ ] می‌دانم Spring WebFlux روی Reactor است.
- [ ] تفاوت Flow (JDK) و Flux (Reactor) را بیان می‌کنم.
- [ ] bridge Publisher را در مرز سرویس توجیه می‌کنم.

---

[← قبلی](05-reactive-streams-specification.md) | [فهرست](00-README.md) | [بعدی →](07-reactor-setup-mono-and-flux.md)
