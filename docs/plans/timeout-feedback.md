# Paket: timeout-feedback — bitmeyen programda doğru geri bildirim

**Sahip kararı (29.11.2026):** "Check" sırasında program zamanında bitmezse (ör. `while True: pass`)
öğrenci açık bir mesaj görür: program süre sınırında bitmedi, bir döngü hiç bitmiyor olabilir,
döngünün koşuluna ve içinde neyin değiştiğine bak. Bu **yanlış bir deneme sayılır**: iki yanlış
denemeden sonra "Show me" açılır, yanlış deneme hiçbir şeye mal olmaz, XP değişmez (XP yalnız doğru
cevaptan gelir, ödül kuralları 1 dondurulmuş). **Hiç başlamayan bir worker** (host.js
`CHECK_START_TIMEOUT_MS`) öğrencinin suçu değildir: "unavailable" kalır, bugünkü cümleyle ("This didn't
count as a try").

Bu karar docs/05-f3-mvp0.md §14 (satır 508: "zaman aşımı … deneme sayılmaz") ve §17.12'deki açık işi
değiştirir. O dosyalar entegratörün: ana plana karar satırını entegratör ekler.

**Entegratör adımı (birleştirmeden önce, bu PR'ın parçası sayılır):**
- `docs/00-MASTER-PLAN.md`: sürüm bir artar (v0.36), değişiklik satırı: Check'te bitmeyen program
  (süre sınırı, `reason: "time-limit"`) yanlış bir denemedir ve kendi mesajını alır; hiç başlamayan ya da
  notlandırırken çöken worker "unavailable" kalır, deneme sayılmaz.
- `docs/05-f3-mvp0.md` §14 satır 508: "zaman aşımı" yalnız "worker hiç başlamadı / sayfanın kendi süresi
  doldu" demek olur; süre sınırında bitmeyen program bu kuralın dışına çıkar (bu dosyaya bağlantı).
- `docs/05-f3-mvp0.md` §17.12'deki açık iş: sonsuz döngü kısmı bu paketle kapandı; sonsuz `print`
  döngüsü (notlandırıcı işi, §7) açık kalır.

## 1. Bugün ne oluyor

```
while True: pass
  → host.js: 10 s sonra finishCheck({status: "timeout", error: "no result after 10000 ms"})
  → sandbox.ts check(): yalnız m.extra'yı döndürür (undefined → null), status atılır
  → parseGrade(null) = null → checkFeedback(ex, null) → tone "unavailable"
  → "Python didn't answer in time. This didn't count as a try. Check again."
```

Worker hiç açılmadığında da (45 s) aynı `status: "timeout"` gider. Sayfa ikisini ayırt edemiyor; ayırt
etse bile `check()` status'u zaten atıyor.

## 2. İki zaman aşımı nasıl ayrılır

Host'un sonuç mesajına **yeni, isteğe bağlı bir alan** eklenir: `reason`. `status` aynı kalır
(`"timeout"`), protokol sürümü aynı kalır (`1`): alan eklemek geriye uyumludur.

| Durum | Zamanlayıcı | Sonuç mesajı |
|---|---|---|
| Program süre sınırında bitmedi | `CHECK_TIMEOUT_MS` (10 s, worker hazır olduktan sonra) | `{status: "timeout", reason: "time-limit", error, extra: yok}` |
| Notlandırma worker'ı hiç başlamadı | `CHECK_START_TIMEOUT_MS` (45 s) | `{status: "timeout", reason: "not-started", error, extra: yok}` |
| Worker açılırken hata | — | `{status: "error", error}` (değişmedi) |
| Notlandırma worker'ı hazır olduktan sonra çöktü (`onerror` ya da `fatal`) | — (hemen) | `{status: "error", error: "grading worker crashed: …"}` |
| Meşgul | — | `{status: "error", error: "busy"}` (değişmedi) |

- `reason` **yalnız host'un kendi zamanlayıcılarından** gelir. Worker'dan gelen sonuçta host yalnız
  `status`, `error`, `extra` alanlarını kopyalar (bugünkü gibi); öğrenci kodu `postMessage` ile
  `reason` uyduramaz. Uydursa bile kazancı yok: süre sınırı "yanlış" sayılır.
- **Çökme programın suçu sayılmaz.** Hazır worker ölürse (yakalanmamış hata, `fatal`) host 10 s
  beklemez: kontrolü hemen `status: "error"` ile bitirir, `reason` yok → sayfada "unavailable", deneme
  sayılmaz. Gerekçe: "kimseye yanlışlıkla 'wrong' denmez" kuralı; çökme bizim tarafımızın hatası
  olabilir (bellek, Pyodide). Öğrenci kodu `postMessage` ile `fatal` uydurursa kazancı yine yok:
  `status: "error"` sonucunu zaten uydurabiliyordu, ikisi de yalnız "deneme sayılmadı" verir.
- CSP, origin kilidi, `e.source` denetimi ve "notlandırma her zaman taze worker'da" kuralı **değişmez**.
  Değişiklik host.js'te iki `finishCheck(...)` çağrısına birer alan eklemekten ibaret.

### Ayrı dağıtım: eski/yeni eşleşmeleri

Uygulama ve sandbox ayrı Worker'lar, ayrı dağıtılır. Dört eşleşme de çalışır:

| Sayfa | Sandbox | Sonsuz döngü | Başlamayan worker |
|---|---|---|---|
| eski | eski | unavailable (bugünkü) | unavailable |
| eski | **yeni** | unavailable: eski sayfa `reason`'ı okumaz, `extra` yok → bugünkü davranış | unavailable |
| **yeni** | eski | unavailable: `reason` yok → sayfa "bilinmiyor" sayar, bugünkü davranış | unavailable |
| **yeni** | **yeni** | **wrong + yeni mesaj, deneme sayılır** | unavailable |

Kural: sayfa yalnız `status === "timeout"` **ve** `reason === "time-limit"` iken süre sınırı der.
Bilmediği her şey (alan yok, başka değer, tip yanlış) bugünkü "unavailable" yoluna düşer. Yani yeni
davranış yalnız iki taraf da yeniyken açılır; hiçbir eşleşmede öğrenci haksız yere "yanlış" görmez.

## 3. Sayfa tarafı (veri akışı)

```
sandbox.ts check()  → {status, reason, extra} | null        (null: sayfanın kendi 65 s'si doldu)
core parseCheckReply(reply) → Grade | "time-limit" | null     (güvenilmez girdi: her alan doğrulanır)
core checkFeedback(ex, outcome)
   "time-limit" → {tone: "wrong", message: lesson.check.time-limit, problem: "time-limit"}
   null         → {tone: "unavailable", message: lesson.check.unavailable}   (değişmedi)
   Grade        → bugünkü kurallar (değişmedi)
```

- `parseCheckReply` packages/core'da (saf, framework yok; sınır kuralları değişmez). `parseGrade` aynı kalır.
- `SandboxClient.check()` artık ham `extra` yerine doğrulanmış `{status, reason, extra}` döndürür.
  Tek çağıran LessonFlow.svelte.
- **LessonFlow.svelte:** yalnız `check()` içindeki tek satır (`parseGrade` → `parseCheckReply`) ve
  import. CodeWorkspace kısmına dokunulmaz (başka paket orada çalışıyor).

## 4. Geri bildirim

- **Ton:** `wrong` ("Not quite", Byte "oops"). Suçlama yok, ne yapılacağını söyler.
- **Anahtar:** `lesson.check.time-limit` (packages/i18n/locales/en.json, yalnız `lesson.check.*`):
  > Your program didn't finish within the time limit. Maybe a loop never ends. Look at the loop's
  > condition and at what changes inside the loop.
- Süre (10 s) cümlede yok: sayı host'ta tanımlı, sayfa bilmiyor; ikisini bağlamamak için.
- `lesson.check.unavailable` aynen kalır (başlamayan worker, sayfanın kendi zaman aşımı, meşgul, açılış hatası).

## 5. LessonFlow ne kaydeder ("Stored before shown")

Ton `wrong` olduğu için mevcut yol işler, yeni kod gerekmez:

- `exercise.attempt` **geri bildirimden önce** yazılır (`await record(...)`, sonra `dispatch`):
  `correct: false`, `attempt: n`, `problem: "time-limit"`, `hints`, `revealRatio`, `difficulty`, `durationMs`.
- `seed` yazılmaz: sonuç notlandırıcıdan gelmedi (bugün de `seed` yalnız not geldiğinde yazılıyor).
- Olay şeması değişmez: `problem` zaten isteğe bağlı bir metin alanı; yalnız yeni bir değer. Saklanan
  olaylar yeniden yazılmaz, upcast gerekmez. Ödül kuralları (ruleset 1) dokunulmaz: `correct: false`
  XP vermez, yanlış deneme XP almaz.
- Akış reducer'ı (lesson-flow.ts) değişmez: `wrong` bir deneme sayılır → 2 denemede `canReveal`.

## 6. Testler

Her yeni test kodu bilerek bozularak bir kez kırmızı görülür.

**Birim (vitest):**
- `packages/core/src/feedback.test.ts`
  - `parseCheckReply`: `time-limit` → `"time-limit"`; `not-started` → null; `reason`'sız eski sandbox
    zaman aşımı → null; `status: "ok"` + `reason: "time-limit"` → süre sınırı DEĞİL (katı eşleşme);
    `extra`'daki not → Grade; çöp girdi → null.
  - `checkFeedback(ex, "time-limit")`: code ve verbatim için `wrong`, anahtar, `problem`.
  - Reducer ile: süre sınırı bir deneme sayılır, ikincide "Show me" açılır; başlamayan worker sayılmaz.
- `apps/run/test/host.test.ts` (yeni; `src/` dışında, çünkü build `src/`'deki her dosyayı yayımlıyor):
  sahte `Worker`/`window` ile gerçek host.js: hazır worker 10 s içinde bitmezse `reason: "time-limit"`,
  worker 45 s içinde başlamazsa `reason: "not-started"`, worker'ın kendi gönderdiği `reason`
  iletilmez, hazır olduktan sonra çöken worker (`onerror`, `fatal`) kontrolü hemen `status: "error"` ile
  bitirir ve sonradan `time-limit` gelmez, notlanan worker her seferinde öldürülür. vitest `include`'a `apps/run/test/` eklenir.
- `apps/web/src/lib/sandbox.test.ts`: `check()` host'un `status`/`reason`/`extra`'sını doğrulayıp
  döndürür; `reason`'sız (eski sandbox) → `reason: null`; yanlış tipli `reason` atılır.
- `packages/i18n/src/core-keys.test.ts` (mevcut): yeni anahtar katalogda var mı, kendiliğinden denetler.

**E2E (CI, 4 motor; yerelde koşturulamıyor, portlar dolu):**
- `e2e/protocol.spec.ts` "a check that never ends times out and the next check still works":
  `status: "timeout"` **ve** `reason: "time-limit"`, `extra` yok; sonraki kontrol yine taze worker'da geçer.
- `e2e/lesson.spec.ts` yeni test: iş kartı projesinin kod adımında `while True: pass` → `wrong` tonu ve
  yeni mesaj, "Show me" yok; ikinci yanlış deneme (yanlış çıktı) → "Show me" açılır; "Download my data"
  dosyasında deneme `correct: false, problem: "time-limit"` ile kayıtlı. Yalnız Chromium'a özgü hile yok.

**Komutlar:** `pnpm typecheck`, `pnpm test`, `pnpm lint:deps`, `pnpm test:boundaries`,
`pnpm build && pnpm budget`, `pnpm build:e2e` (yalnız build).

## 7. Bu pakette olmayanlar

- Sonsuz `print` döngüsünün "Check"te verdiği yanıltıcı mesaj (§17.12: notlandırıcı çıktıyı sınırsız
  topluyor, worker belleği tükeniyor). O notlandırıcı işi (grader-explainer-v2); grader `VERSION` artmaz.
- Süre sınırının değeri (10 s) değişmez.
- Storybook'a yeni hikâye yok: yeni bileşen yok, `wrong` panelinin hikâyesi zaten var.
