# grader-explainer-v2: çıktı sınırı + açıklayıcı kuralları (harita)

> Paket: `grader-explainer-v2` · Dal: `f4/grader-explainer-v2` · Tek yazar, tek grader `VERSION` artışı (1 → 2).
> Bu dosya koddan önce yazıldı (PR'ın ilk commit'i). Ana plan (`docs/00`, `docs/05`) ve `content/concepts.toml` entegratöre aittir; bu paket onlara dokunmaz.

## 0. Ne ve neden

Üç iş, hepsi `packages/grader` içinde kalır; `packages/core`, `LessonFlow.svelte`, `tools/content/pipeline.py` değişmez.

1. **`name.typo` yanlış öneri veriyor.** Bugün `_closest` adayları "öğrencinin adları + **bütün** builtin'ler". Yayındaki içerikte görünen sonuç: `planet = "Mars"` / `print(Mars)` → *"Python doesn't know Mars. Did you mean vars?"* (`content/build/exercises.json`, `vars.name-error`, `Mars` karosu). Aynı sınıf: `print(num)` → `sum`, `print(Done)` → `None`. Yeni başlayan için yanlış öneri, öneri olmamasından kötüdür (docs/05 §16.7).
2. **Notlandırmada çıktı sınırsız.** `run()` çıktıyı sınırsız bir `io.StringIO`'ya yazıyor. `while True: print("x")` yazan öğrenci 10 sn'lik zaman aşımına kadar bekliyor, bellek büyüyor ve sonunda "This didn't count as a try" görüyor; neyin yanlış olduğunu öğrenmiyor.
3. **Dört sık hata bugün `runtime.generic`/`syntax.generic`'e düşüyor**: metin + sayı (`TypeError`), sıfıra bölme, `int()`/`float()` dönüşümü (`ValueError`), `:` sonrası girintisiz satır. M3–M6 içeriği (sayılar, girdi, koşul, döngü) bunları her derste üretecek.

## 1. `VERSION` artışının saklanan `exercise.attempt` olaylarına etkisi (ilk madde)

Doğrulandı (kod okundu, tahmin değil):

- **Olayda grader sürümü yok.** `exercise.attempt` yükü (`apps/web/src/components/LessonFlow.svelte:150`): `exerciseId, contentHash, lessonId, step, difficulty, correct, attempt, hints, revealRatio, problem?, misconceptionId?, seed?, durationMs`. `VERSION` yalnız paket alanında (`Bundle.grader`, `packages/core/src/content.ts:100`) ve grader sonucunun `grader` alanında durur; uygulama ikisini de okumaz (`parseGrade` almaz).
- **Saklanan olay yeniden yazılmaz, yeniden yorumlanmaz.** XP/hedef/seri yalnız `correct, exerciseId, difficulty, hints, revealRatio` okur (`packages/gamification/src/rules.ts`, kural kümesi 1). `problem` ve `seed` yazılır ama hiçbir türetme okumaz. Yeni kod `problem` alanına **yeni değer eklemez**: çıktı sınırı da `"runtime"` altındadır. Yani upcast gerekmez, `v: 1` kalır, kural kümesi değişmez.
- **"Kaldığın yerden devam" etkilenmez.** `resumePoint` yalnız `lesson.started` içindeki **dersin** `contentHash`'ine bakar; ders özeti yalnız adım metinleri + alıştırma kimliklerinden hesaplanır (`build_lessons`), grader'a bağlı değildir. → Yarım kalmış dersler sıfırlanmaz. Kanıt: yeniden üretimden sonra `lessons[*].contentHash` farkı **boş** olmalı (§6 kontrolü).
- **Alıştırma `contentHash`'i** yalnız `fill-gap` alıştırmalarında değişebilir: özet, üretilen `tile_feedback[...].explanation`'ı içerir ve açıklayıcı değişince o metin değişir (beklenen: `Mars → vars` karosu). Bu alan olaya yazılır ama hiçbir yerde okunmaz → etkisiz. Değişen alıştırma listesi PR açıklamasına yazılır.
- **Aynı tohum, aynı testler.** `make_tests`/`make_value` değişmez; saklanan `seed` ile yeniden koşulan bir deneme aynı girdileri üretir.
- **Dağıtım kayması** (iki ayrı worker: `python-educrs-run` grader'ı, `python-educrs` `en.json`'u taşır; ayrıca çevrimdışı önbellek): yeni bir `explain.<id>` eski uygulamaya ulaşırsa `LessonFlow.explainText` bilinmeyen anahtarda `lesson.generic.wrong`'a, `CodeWorkspace.words` ise kutusuz traceback'e düşer. Kırılma yok; en kötü durum bugünkü genel mesaj.

## 2. Tasarım: çıktı sınırı (`educrs_grader.py`)

```
OUTPUT_LIMIT = 20_000            # bir koşunun stdout'u, karakter
class OutputLimitExceeded(BaseException)   # .limit; __module__ = "builtins"
class _CappedOutput(io.StringIO)           # write(): sığanı yazar, taşarsa istisna atar
run(): buf = _CappedOutput(OUTPUT_LIMIT)
error_info(): isinstance(exc, OutputLimitExceeded) → info["limit"] = exc.limit
```

- **Birim: karakter** (`len(str)`): CPython ve Pyodide'de aynı, kodlamadan bağımsız. Satır sayısı değil, çünkü `print("x", end="")` satır üretmez.
- **Sınır 20 000.** Bir ekran ~2 000 karakterdir; "1'den 1000'e kadar yaz" 3 893 karakter. 10 testte sonsuz döngü = 10 × ~10 000 `print` çağrısı; telefonda da 10 sn'lik `CHECK_TIMEOUT_MS`'in çok altında. Run modundaki 100 000 karakterlik *gösterim* sınırından (`CodeWorkspace.svelte`) bilerek küçük: orada çıktı akar ve Stop vardır, burada her test ayrı koşar.
- **Tam sınır serbest, bir fazlası hata**: `len(text) > kalan` ise sığan kısım yazılır, sonra istisna. `stdout` tam olarak ilk 20 000 karakteri tutar.
- **`BaseException`**: öğrencinin `except Exception:` bloğu sınırı yutamasın. (`run()` zaten `BaseException` yakalıyor.)
- **Referans da aynı sınıra tabi** (`run()` tek yol): sınırı aşan çözüm `reference_outcomes`'ta hata olur → içerik hattı `solution-raises` der. Sonuç: geçen bir çözüm asla sınıra takılmaz; yazar da sınırı aşan alıştırma yazamaz.
- **Sonuç biçimi** (yeni alan yok, `packages/core` değişmez): `problem: "runtime"`, `error.type: "OutputLimitExceeded"`, `error.lineno` = taşıran `print` satırı, `explanation: {id: "runtime.too-much-output", params: {limit}, lineno}`.
- `sys.stdout.writelines` de `write()`'tan geçer (iki Python'da denendi), ayrı önlem gerekmez.
- `VERSION = 2`.

## 3. Tasarım: `name.typo` (`_closest`)

Adaylar üç sınıf, her biri kendi şartıyla:

| Aday | Ne zaman önerilir |
|---|---|
| Öğrencinin kendi adları (`_assigned_names`) | Her zaman (bugünkü gibi; eşitlikte önce bunlar) |
| Sık kullanılan **çağrılabilir** builtin'ler: `print input len range int float str bool list dict set tuple sum min max abs round sorted type` | Yalnız bilinmeyen ad programda **çağrılıyorsa** (`ast.Call.func`): `pritn("x")`, `lne(name)`. `print(num)` içindeki `num` çağrılmıyor → `sum` önerilmez |
| `True False None` | Yalnız harfler aynı, sırası farklıysa (`Ture`, `Flase`, `Noen`). Harf değişimi sayılmaz: `Done`, `Nine`, `Tree` gerçek kelimelerdir |

Uzaklık ölçüsü ve sınırı (kısa adda 1, 8+ harfte 2) değişmez. Diğer builtin'ler (`vars`, `hex`, `help`, `id`, istisna sınıfları…) artık aday değildir. `name.case` kuralına dokunulmuyor.

## 4. Tasarım: yeni kurallar (`educrs_explain.py`)

İlke aynı: **tür + satır + kaynak + atanan adlar**; istisna mesajı hiç okunmaz. Emin olunamayan her durumda mevcut genel kurala düşülür (yanlış açıklama, genel açıklamadan kötüdür).

Ortak yardımcılar:
- `_kind(node)` → `"text"` / `"number"` / `None`: sabitler, f-string, `str()/input()` ve `int()/float()/len()/abs()/round()` çağrıları (ad gölgelenmemişse), birkaç `str` metodu, sayı/metin `BinOp`'ları ve **adlar**: ad yalnız düz `ad = değer` (ya da `for ad in range(...)`) ile bağlanmışsa ve bütün atamaları aynı türü veriyorsa o tür; fonksiyon parametresi, demet açma, `for x in liste` vb. → bilinmiyor. Kendine atıf (`x = x + 1`, `x += 1`) türü değiştirmez sayılır.
- "Hata satırındaki düğümler": `node.lineno == error.lineno` (çok satırlı ifadede CPython ifadenin ilk satırını verir; iki Python'da denendi).
- Parametreler kaynak parçasıdır (`ast.get_source_segment`, boşluklar teke indirilir).

| id | Yapısal tespit | Parametre |
|---|---|---|
| `runtime.too-much-output` | `type == "OutputLimitExceeded"` ve `error["limit"]` tam sayı | `limit` |
| `type.text-plus-number` | `TypeError` + satırda `+` (ya da `+=`), bir yanı `text`, öbür yanı `number` | `text`, `number` |
| `runtime.zero-division` | `ZeroDivisionError` + satırdaki `/ // %` (ve `/= //= %=`) işlemlerinin sağ yanları **tek** bir kaynak; sıfır olmayan sayı sabiti ve `"metin" % x` aday değil | `divisor` |
| `value.not-an-int` | `ValueError` + satırda tek argümanlı, gölgelenmemiş `int(...)`; argüman `number` değil; satırda başka `int`/`float` adayı yok | `value` |
| `value.not-a-float` | aynısı, `float(...)` | `value` |
| `indent.expected` | `IndentationError` + (a) önceki kod satırı (boş/yorum satırları atlanır, satır sonu yorumu `_lex` ile düşer) `:` ile bitiyor; ya da (b) hata satırının kendisi `:` ile bitiyor ve `offset` satırın sonunu geçiyor (blok hiç yok, dosya bitti) | `line` (başlık satırı) |

> Uygulamada değişen (§7): (a) şıkkındaki "hata satırı başlıktan daha girintili değil" karşılaştırması kaldırıldı (ölü kod); `_kind` sayı listesine `sum()` ile `.count()/.find()/.index()` eklendi.

`indent.expected` mevcut `indent.unexpected` denetiminden **önce** çalışır: bugün `if b:  # not` altındaki girintili satıra yanlışlıkla "boşlukları sil" deniyor (satır sonu yorumu yüzünden `endswith(":")` tutmuyor).

İngilizce metinler (`packages/i18n/locales/en.json`, yalnız `explain.*` bloğunun içine):

- `explain.runtime.too-much-output`: "Your program printed more than {limit} characters, so it was stopped. A loop probably never ends. Look at the loop around the marked line: what makes it stop?"
- `explain.type.text-plus-number`: "Python can't use + between text and a number. Here {text} is text and {number} is a number. To join them as text, write str({number}). To add them as numbers, change the text with int()."
- `explain.runtime.zero-division`: "This line divides by {divisor}, which is zero here. Nothing can be divided by zero, so Python stops. Check that value before you divide."
- `explain.value.not-an-int`: "int() could not turn {value} into a whole number. It only works on text made of digits, such as \"42\". For text like \"3.5\", use float()."
- `explain.value.not-a-float`: "float() could not turn {value} into a number. It only works on text that looks like a number, such as \"3.5\"."
- `explain.indent.expected`: "Line {line} ends with a colon, so the line after it must start further to the right. Add 4 spaces at the start of that line."

## 5. Bilerek dışarıda

- **Sessiz sonsuz döngü** (`while True: pass`): çıktı yok, sınır tetiklenmez → zaman aşımı yolu (`host.js`, `lesson.check.unavailable`) → `timeout-feedback` paketi.
- **Run modunun çıktısı**: zaten `worker.js` (450 000 bayt) + uygulama (100 000 karakter) keser; orada istisna atılmaz, dokunulmuyor.
- **Sınırı yutan kod** (çıplak `except:` / `except BaseException:`): program bittiyse sonuç zaten `wrong-output` (referans sınıra sığar); döngüdeyse zaman aşımı. Kasıtlı hile hedef değil (grader ilkesi).
- **`input()` metni + sayı için ayrı kural** (`age = input()` → "önce `int()`"): tek metin iki çözümü de söylüyor. Ayrı kural, M4 (girdi) içerik listesiyle birlikte karar verilir.
- **Kural listesi dondurulmadı**: content-m3 / content-m5'in "beklenen hata sınıfları" listeleri gelince eklenecekler yine bu yazara gelir; içerik hattı onaylanmazsa bu liste dondurulur.
- `name.case`'in bütün builtin'lere bakması (`ID` → `id`), `TabError`, "unindent does not match" için özel metin, `stderr` sınırı, sütun konumu (`colno`) ile tam düğüm bulma: yok.
- `docs/05 §4` tablosu ve `CLAUDE.md`: entegratörün (bkz. PR'daki `needs_integrator`).

## 6. Testler ve her birinin yakalaması gereken kasıtlı bozma

Hepsi `tools/tests/test_grader.py` ve `tools/tests/test_explain.py` içinde; CPython **ve** Pyodide 3.14'te koşar (`node tools/tests/run-unittests-pyodide.mjs`). Testler sonlu ama büyük döngü kullanır (`for i in range(100000)`): sınır bozulursa test **asılı kalmaz, kırmızı olur**.

| Test | Kasıtlı bozma → kırmızı olmalı |
|---|---|
| çok çıktı: `problem == "runtime"`, tür, satır, `explanation.id`, `stdout` tam `OUTPUT_LIMIT` karakter | `run()`'da `_CappedOutput` yerine düz `io.StringIO` |
| tam sınırdaki çıktı geçer, bir karakter fazlası kalır | `write()`'ta `>` yerine `>=` |
| `except Exception:` sınırı yutamaz | `OutputLimitExceeded(BaseException)` → `(Exception)` |
| sınırı aşan referans `reference_outcomes`'ta hata verir | (ilk bozma ile aynı; ayrı iddia) |
| traceback'te modül adı yok, sonuç JSON'a çevrilebilir | `__module__ = "builtins"` satırını sil |
| `print(num)`, `print(Mars)`, `x = hep` → `name.typo` **değil** | `_closest`'i eski hâline (bütün builtin'ler) döndür |
| `lne("abc")` → `len`; `lne` çağrılmıyorsa öneri yok | "çağrılıyor mu" şartını kaldır |
| `Ture` → `True`; `Done` → `None` **değil** | sabitlerde "aynı harfler" şartını kaldır |
| her yeni kural için tetikleyici program (`CASES`), `IDS == CASES` kimlikleri, her kimliğin `en.json` metni, metnin yer tutucuları ⊆ parametreler (mevcut testler zorlar) | `explain()`'deki ilgili dalı sil; `en.json`'dan anahtarı sil |
| karışık atamalı ad (`age = 5`, `age = "five"`) → `type.text-plus-number` **değil** | `_kind`'da "bütün atamalar aynı türü vermeli" yerine ilk atamayı al |
| bir satırda iki farklı bölen → `runtime.zero-division` **değil**; `10 / 2` + `divmod(1, 0)` → değil | "tek kaynak" şartını / sıfır olmayan sabit elemesini kaldır |
| `int("zz", 16)` ve `[1, 2].index(5)` → `value.*` **değil** | tek argüman şartını kaldır |
| `if b:  # not` altındaki satır → `indent.expected` (eskiden `indent.unexpected`); dosya sonundaki `if True:` → `indent.expected`; `x = 1` / `  if y:` → hâlâ `indent.unexpected` | yeni denetimi eskisinin arkasına al; `offset` şartını kaldır |

Üretilen dosyalar: `corepack pnpm content` (Pyodide) ile yeniden üretilir, elle düzenlenmez. Sonra bakılacaklar: (a) `lessons[*].contentHash` farkı boş, (b) değişen `tile_feedback`/golden açıklamaları tek tek okunur (§16.7), (c) `pnpm test:content` yeşil.

Yerelde koşulmayanlar (ortak portlar / sürüm): e2e (tarayıcı golden taraması CI'da), `pnpm run check`, `a11y:stories`, `lighthouse`; CPython–Pyodide çıktı karşılaştırması yerelde atlanır (yerel CPython 3.15, Pyodide 3.14) → kanıt CI'daki "Types, unit tests, content…" işidir.

## 7. Uygulama bulguları (koddan sonra eklendi)

1. **Kasıtlı bozma 39 değişiklikle yapıldı; ilk turda 6'sı yeşil kaldı.** Hepsi kapatıldı, son turda 39/39 kırmızı:
   - *Tam sınır testi hiçbir şey kanıtlamıyordu*: `>` → `>=` olunca referans da aynı yerde duruyor ve `grade()` "referans kendine eşit" diye geçiriyordu. Test artık `reference_outcomes` ile referansın kendisine soruyor.
   - *`except Exception` testi*: yakalayıcı `print` yapıyordu; o `print` de sınırda durduğu için yutulan sınır görünmüyordu. Yakalayıcı artık `pass`. Yan bulgu (ayrı testi var): sınırdan sonra her `print` yeniden durdurulur.
   - *Parametre / `for` / `*=` ile bağlanan adlar*: eski test programlarında `_kind` zaten "bilinmiyor" diyordu; bozma etkisizdi. Programlar, bozulunca yanlış kural tetikleyecek şekilde yeniden yazıldı.
   - *Yalnız hata satırına bakma*: hiçbir test başka satırdaki bölmeyi/toplamayı içermiyordu; iki test eklendi.
   - *Ölü kod*: `:` ile biten satırın altında "daha az girintili mi" karşılaştırması hiçbir zaman yanlış olamıyor (daha derin her girinti geçerli bloktur). Test yazılamayan koşul silindi.
2. **Üretilen dosyalar** (`pnpm content`, Pyodide 3.14.2): 98 golden + paket yalnız `grader: 1 → 2` değişti; **tek** içerik farkı `ex:vars.name-error/pick-the-name` → `Mars` karosu: `name.typo` (öneri `vars`) → `name.missing-quotes`; o alıştırmanın `contentHash`'i değişti (`d127c59140073c53` → `47521602256d8eba`). **Hiçbir dersin `contentHash`'i değişmedi** (§1 öngörüsü doğrulandı). Not: o karoda yazılmış yanılgı metni (`mc.missing-quotes`) öncelikli olduğu için öğrenci "vars" önerisini bu alıştırmada görmüyordu; hata editörde (Run/Check) her bilinmeyen adda görünürdü.
3. **Gerçek sonsuz döngü, Pyodide'de** (Node, bu makine): `while True: print("x")` → 8 ms; 8 testli alıştırma → 18 ms; sonuç JSON'u 20–30 KB. 10 sn'lik zaman aşımından çok uzak.
4. **Sayılar**: açıklayıcı 18 → 24 kural; `CASES` 23 → 52 tetikleyici program; grader testleri 19 → 29, açıklayıcı testleri 9 → 23 (CPython 3.15 ve Pyodide 3.14.2'de yeşil).
5. **Tarayıcıda çıktı sınırı için e2e yok**: `e2e/protocol.spec.ts` bu paketin dosyası değil (timeout-feedback / check-stdin). Öneri: o pakette "sonsuz yazdıran Check zaman aşımına düşmez, `runtime.too-much-output` döner" testi.
