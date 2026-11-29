# M3 · Numbers and operators: içerik planı (content-m3)

> Kodlamadan önce yazıldı. İçerik İngilizce, B1 sade dil. Her kavram için bir ders, her derste ≥ 5 alıştırma.
> Kurallar: docs/05-f3-mvp0.md §13.2–13.4, §16 (özellikle §16.4 kapıları ve §16.7 geri bildirim okuma kuralı).
> Öğrenci yalnızca M0–M2 kavramlarını ve M3'te katalog sırasına göre önceki dersleri biliyor.
> Bu yüzden şunlar **kullanılmıyor**: `input()` (notlanamıyor), `int()`/`str()`/`float()` dönüşümü (M4 `types.convert`),
> f-string (M4), `==` ve `if` (M5), döngüler (M6).

Sütunlar: P = predict-output, F = fill-gap, V = verbatim, C = code (`stdout` ya da `inputs` = program-with-inputs).
Kod alıştırmalarında sabit kodlanmış cevap geçmesin diye `inputs` + birden çok test (rastgele int ya da elle verilmiş testler) var.
Bölen bir girdi olduğunda rastgele test kullanılmıyor: rastgele int −20..100 arası, 0 gelirse çözüm `ZeroDivisionError` verir (`solution-raises`).

## Dersler

| # | Kavram | Açıklama fikri | Alıştırmalar | Yanılgı |
|---|---|---|---|---|
| 1 | `numbers.int` Whole numbers | Tam sayılar tırnaksız yazılır; `+ - *`; büyük sayılarda virgül yok (`1_000` olur). | P `3 * 4` · P `5 - 8` (eksi sonuç) · P `print(1,000)` → `1 0` · F `6 ____ 7` = 42 (`*` / `+` / `-`) · C inputs yumurta kutusu (`rows * per_row`, rastgele int) · C inputs alışveriş toplamı | — (katalogda bağlı yanılgı yok) |
| 2 | `numbers.float` Decimal numbers and `/` | Ondalık sayı noktalı yazılır; `/` her zaman float verir (`6 / 2` → `3.0`); int ile float karışınca float; sıfıra bölme `ZeroDivisionError`. | P `7 / 2` · P `6 / 2` → `3.0` · P `2.5 * 2` → `5.0` · F `10 / ____` (`4` / `0` / `5`) · C inputs iki sayının ortalaması (`total / 2`) · C inputs hesabı bölüştür (elle testler) | `mc.int-division` (P `6 / 2` ve `7 / 2`'de `3` şıkkı) |
| 3 | `numbers.floor-mod` `//` and `%` | `//` bölmenin tam kısmı, `%` kalan; dakika → saat; `//` aşağı yuvarlar: `-7 // 2` → `-4`. | P `17 // 5` · P `17 % 5` · F `minutes ____ 60` (`//` / `/` / `%`) · P `-7 // 2` (zor) · C inputs saat ve dakika (elle testler) · C inputs çift/tek: `number % 2` (rastgele int) | `mc.int-division` (F'de `/` kutucuğu) |
| 4 | `numbers.power` Powers | `2 ** 3` = 2·2·2; `^` üs değil; `9 ** 0.5` karekök, float. | P `2 ** 3` · P `2 ^ 3` → `1` · F `10 ____ 2` = 100 (`**` / `*` / `^`) · P `9 ** 0.5` → `3.0` · C inputs karenin alanı (rastgele int) · C inputs taban ve üs (elle testler: negatif üs 0 tabanda hata verir) | — |
| 5 | `numbers.precedence` Which operator goes first | `**`, sonra `* / // %`, sonra `+ -`; aynı seviyede soldan sağa; parantez önce. `-3 ** 2` → `-9`. | P `2 + 3 * 4` · P `(2 + 3) * 4` · P `10 - 4 - 3` · F ortalama `____ / 2` (`(a + b)` / `a + b` / `a * b`) · P `-3 ** 2` (zor) · C inputs düzelt: Fahrenheit → Celsius, başlangıçta parantez eksik (elle testler, 9'un katı) | — |
| 6 | `numbers.float-precision` Floats are not exact | Float ikili sistemde saklanır, `0.1` tam saklanamaz; `round(x, 2)` ile göster. | P `0.1 + 0.2` · P `1.1 * 3` · P `round(0.1 + 0.2, 2)` · F `____(0.1 + 0.2, 2)` (`round` / `Round` / `rond`) · C inputs iki fiyatı topla ve yuvarla (elle float testler) + yanılgı programı (`round` yok) | `mc.float-exact` (iki P şıkkı + C yanılgı programı) |
| 7 | `numbers.builtins` abs, min, max, round | `abs` sıfıra uzaklık; `min`/`max` birçok değer alır; `round` en yakın tam sayıya, tam ortada çift sayıya (`round(2.5)` → `2`). | P `abs(-7)` · P `max(...)`, `min(...)` · P `round(3.7), round(2.5)` (zor) · F `____(12, -3, 7)` = -3 (`min` / `max` / `Min`) · C inputs iki sayı arasındaki uzaklık `abs(a - b)` · C inputs en yüksek ve en düşük puan | — |
| 8 | `vars.augmented` Shortcuts like `+=` | `score += 5` = `score = score + 5`; `-= *= /=`; değişkenin önce bir değeri olmalı; `=+` başka bir şey. | P `+= 5` · P `=+ 3` → `3` · P `*=` sonra `-=` · P `b = a`, sonra `a += 1`, `b` ne? · F `lives ____ 1` (`-=` / `=-` / `+=`) · C inputs puan ekle ve iki katına çıkar (rastgele int) | `mc.vars-auto-update` (P `b = a` şıkkı) |
| 9 | `strings.concat` Joining and repeating text | `+` metinleri boşluksuz yapıştırır; `*` tekrarlar; `"5" + "5"` → `55`. | P `"sun" + "flower"` · P `"ha" * 3` · P `"5" + "5"` · F `first ____ last` (`+ " " +` / `+` / `*`) · C inputs çizgi `"-" * width` (rastgele int) · C inputs `"Hello, " + name + "!"` + yanılgı programı (virgüllerle) | `mc.comma-vs-plus` (P şıkkı, F kutucuğu, C yanılgı programı) |
| 10 | `types.type-fn` Types and `type()` | Her değerin bir türü var: `int`, `float`, `str`; `type(x)` → `<class 'int'>`; tırnaklı rakam `str`. | P `type(7)` · P `type("7")` · P `type(6 / 2)` · P `type(2 + 3.5)` · F `type(____)` = float (`4.5` / `45` / `"4.5"`) · C inputs bir değerin türü (elle testler: int, str, float) | `mc.int-division` (P `type(6 / 2)`'de `<class 'int'>`) |
| 11 | `types.type-error` TypeError | Python metinle sayıyı `+` ile toplamaz → `TypeError`; çözüm: `print`'te virgül ya da sayıyı metin olarak yazmak; `"3" * 3` çalışır, int + float çalışır. | P `"Age: " + 30` → Error · P `"3" * 3` · P `4 + 2.5` · F `"I am " + ____ + " years old"` (`"30"` / `30` / `30.0`) · C inputs düzelt: `"Apples: " + apples` → virgül (rastgele int) · P `"Age:", 30` | — |

Sıra her derste tahmin → düzeltme/boşluk → yazma (PRIMM, §16.1). Kod adımları her zaman en az bir tane `code`.

## Öğrencinin karşılaşacağı hata sınıfları

- **ZeroDivisionError** (`numbers.float` F kutucuğu `0`): bugün açıklayıcıda kuralı yok, `runtime.generic` ("Your program stopped with a ZeroDivisionError...") geliyor. Yanıltıcı değil ama genel.
  İstenen kural: `runtime.zero-division` — "You can't divide by zero. Check the number after `/`, `//` or `%`."
- **TypeError**:
  - `str + int` (`"Age: " + 30`): `types.type-error` dersinin konusu. Bugün `runtime.generic`. İstenen kural: `type.str-plus-number` (yapı: satırda `+` ve iki yanında biri metin, biri sayı) — "You can't add text and a number. Use a comma in print, or put the number in quotes."
  - `str * str` (`first * last`, `strings.concat` F kutucuğu): `runtime.generic`. İstenen kural: `type.repeat-needs-int`.
  - `str * float`: içerikte yok.
- **NameError**: `Round`, `Min` kutucukları → `name.case` (doğru ve yararlı).
- **SyntaxError**: `print(6 x 7)` gibi bir kutucuk `syntax.missing-comma` ("Put a comma between them") verirdi; bu yanıltıcı olduğu için böyle kutucuk kullanılmıyor (§16.7 kuralı).
- `x += 1` önce tanımsız `x` ile: açıklayıcı `name.before-assign` "It gets its value on line 1" der, çünkü `+=` hedefi bir atama sayılıyor. Yanıltıcı; bu yüzden böyle bir başlangıç kodu yok. Açıklayıcı için açık iş: `AugAssign` hedefini "değer veren satır" saymamak.
- **OverflowError** (`2.0 ** 10000`): içerikte bilerek yok.

## Yeni yanılgı istekleri (concepts.toml'a EKLENMEDİ)

Bugün yalnızca mevcut yanılgılar kullanılıyor. İleride eklenmesi önerilenler:

- `mc.caret-power` — "`2 ^ 3` 2'nin küpüdür." (predict) → `numbers.power`
- `mc.augmented-reversed` — "`x =+ 1` ile `x += 1` aynıdır." (predict) → `vars.augmented`
- `mc.floor-div-truncates` — "`-7 // 2` sonucu `-3`'tür (sıfıra doğru keser)." (predict) → `numbers.floor-mod`
- `mc.round-half-up` — "`round(2.5)` her zaman `3` verir." (predict) → `numbers.builtins`
- `mc.left-to-right-maths` — "`2 + 3 * 4` soldan sağa hesaplanır, `20` olur." (predict) → `numbers.precedence`
- `mc.str-plus-number` — "Metinle sayı `+` ile birleşir: `"Age: " + 30`." (exception) → `types.type-error`
- `mc.number-commas` — "Büyük sayılar virgülle yazılır: `1,000`." (predict) → `numbers.int`
- `mc.digits-in-quotes-are-numbers` — "`"5" + "5"` `10` verir." (predict) → `strings.concat`, `types.type-fn`

## Bulgular (yazım sırasında)

- 11 dersin hepsi geçti: Flesch 91,6–100,8, en uzun cümle 23 kelime. Toplam 66 yeni alıştırma (her derste 6), şimdi 164 alıştırma.
- Üretilen geri bildirim tek tek okundu (§16.7). Bir değişiklik: `numbers.float-precision/pick-round` dersindeki `print` kutucuğu
  `0.30000000000000004 2` ve `None` yazdırıyordu (`None` henüz öğretilmedi). Yerine `rond` kutucuğu kondu: "Did you mean round?".
- `ZeroDivisionError` ve `TypeError` kutucukları/başlangıç kodları `runtime.generic` mesajını alıyor. Yanıltıcı değil, ama genel;
  yukarıdaki kural istekleri grader PR'ından sonra ele alınabilir.
- Ayrıntılar planlanandan biraz farklı: `numbers.floor-mod` negatif örneği `-9 // 4` (açıklama kartı `-7 // 2`'yi zaten gösteriyor),
  `numbers.builtins` yarım örneği `round(4.5), round(5.5)`.

## İnceleme bulguları (iki bağımsız inceleme, düzeltildi)

- **Kart örneği = tahmin alıştırması**: kartın örneği çıktısıyla gösterildiği için hemen ardından gelen aynı program tahmin değil, kopyaydı.
  Kart örnekleri değişti: `9 / 2`, `8 / 4` (float); 14 şeker / 4 çocuk, `14 // 4`, `14 % 4` (floor-mod); `4 ** 3`, `16 ** 0.5` (power);
  `1 + 2 * 5`, `(1 + 2) * 5` (precedence); `type(12)` (type-fn); `score = 20` (augmented); `"Lives:"` (type-error). `tenths` bilerek tekrar ediyor.
- **`//` tanımı**: "bölmenin tam kısmı" kesme (truncation) gibi okunuyordu (`mc.floor-div-truncates`). Artık ilk kartta "bölüp aşağı yuvarlar";
  `whole-part` başlığı "How many fives?", `round-down` başlığı "Rounding down a negative" (`numbers.int/below-zero` ile aynı başlık olmasın).
- **Öncelik kartı**: `**` sağdan sola gider (`2 ** 3 ** 2` = `2 ** 9`); sayının önündeki eksi yalnız `**`'yi bekler, `* / // %`'den önce gelir.
  `minus-squared` açıklaması `-7 // 2` = `(-7) // 2` = `-4` ile floor-mod dersine bağlanıyor.
- **`9 ** 0.5`**: karta "0.5 kuvveti karekök, float" cümlesi ve `16 ** 0.5` eklendi (planın açıklama fikrindeydi, karta girmemişti).
- **Fahrenheit**: `(fahrenheit - 32) * (5 / 9)` ve `(fahrenheit - 32) / 9 * 5` rastgele testlerde son basamakta farklıydı (float hassasiyeti bir sonraki ders).
  Rastgele test kaldırıldı; elle testler `fahrenheit - 32` 9'un katı (68, 212, 32, 50, 14, −40, 104, 95), bu sıralamaların hepsi tam sonuç veriyor.
- **add-prices**: tüm toplamlar tek ondalıklıydı, `round(…, 1)` ve `round(…, 3)` da geçiyordu. Testler eklendi: `0.15 + 0.3`, `3.3 + 1.15`, `1.234 + 1.0`.
- **count-apples**: başlangıç `"Apples: " + apples` idi; `+` yerine virgül koyan öğrenci iki boşluk görüyordu. Başlangıç artık `"Apples:" + apples`.
- **Kontrol edilemeyen talimat**: `square-area` "`**` kullan", `level-up` "`+=`/`*=` kullan" diyordu ama çıktı kontrolü bunu ölçmüyor.
  İstem artık öneri olarak yazılı (yapı kontrolü grader'da yok).
- **`full-name` `*` kutucuğu**: henüz öğretilmemiş `TypeError` ve "sequence / non-int" jargonu. Yerine `* 2 +` (→ `AdaAdaLovelace`, `*` tekrarını sınar).
- `numbers.int/shopping-bill` ipucu dört ders sonra öğretilen önceliğe dayanıyordu; artık yalnız "önce çarp, sonra torbayı ekle".
- **Açık (bu PR'da değil, packages/** grader'ın işi)**: `point += 10` (yazım hatası) açıklayıcıda `name.before-assign` "line 2'yi bunun üstüne taşı" diyor;
  `AugAssign` hedefi atama sayılmamalı. `strings.concat/divider`'da `"-" + width` hâlâ `runtime.generic` TypeError alıyor (`type.str-plus-number` kuralı bekleniyor).

## Doğrulama

Her ders: `python3 tools/content/pipeline.py --check --readability` (yerel CPython 3.15 sadece doğrular, dosya yazmaz).
Hepsi geçince `pnpm content` (Pyodide 3.14) üretilen dosyaları yazar; sonra `pnpm test:content`, `pnpm test:concepts`, `pnpm test`.
Son adımda her yanlış kutucuğun ve başlangıç kodunun üretilmiş geri bildirimi tek tek okunur (§16.7).
