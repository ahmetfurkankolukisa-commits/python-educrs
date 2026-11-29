# content-m6-core: M6 · Loops, girdi gerektirmeyen 9 kavram (harita)

> Paket: `content-m6-core` · Dal: `f4/content-m6-core` · Bu dosya içerikten önce yazıldı (dalın ilk commit'i).
> `content/concepts.toml`, `docs/00`, `docs/05`, `CLAUDE.md`, `packages/**`, `tools/**`, `e2e/**` entegratöre ya da başka paketlere ait; bu paket onlara dokunmaz.
> Biçim: docs/05-f3-mvp0.md §13.2–13.4 ve §16. Kapılar §16.4: her kavramda ≥ 5 alıştırma, katalog yanılgıları öğretiliyor, Flesch ≥ 70, cümle ≤ 25 kelime.
> Bu pakette yok: `loops.sentinel`, `modules.random-intro`, `proj.guess-number`, `gfx.turtle-loops`.

## 0. Sınırlar

- **Öğrencinin bildiği:** M0–M3 (print, `sep=`/`end=`, metin, değişken, sayılar ve işleçler, `+=` ve arkadaşları, metin `+` ve `*`) ve M5 (True/False, karşılaştırma, `if/elif/else`, `and/or/not`, girinti ve bloklar). M6'da yalnız kendinden önceki dersler (katalog sırası: while → infinite → for-string → range → accumulator → break-continue → loop-condition → nested → while-vs-for).
- **M4 yok:** `input()`, `int()/str()/float()`, f-string kullanılmıyor. Sayı ile metni birlikte göstermek için `print(..., ...)` virgülleri. `len()` de kullanılmıyor (M4 `funcs.call`); harf saymak zaten bir biriktirici alıştırması.
- **Her program biter.** İçerik hattı çözümü, başlangıç kodunu, her yanılgı programını, her kutucuğu, her predict programını ve her `example`'ı CPython/Pyodide içinde **zaman aşımı olmadan** çalıştırıyor. Bu yüzden:
  - Hiçbir dosyada sonsuz döngü yok. Sonsuz döngü (a) açıklama metninde okunacak kod olarak (çit içinde, çalıştırılmıyor), (b) bir **güvenlik durağıyla** (`rounds` sayacı + `and` ya da `break`) ya da (c) seçenekleri davranışı anlatan bir predict olarak gösteriliyor.
  - Fill-gap kutucuklarının **hepsi** biten programlar veriyor (`count -= 1` gibi sonsuz bir kutucuk yok).
  - Çözümler **her** tam sayı için biter (öğrencinin kendi başlangıç değeri de ilk test olarak çözümle koşuyor): yukarı sayan `while count <= n`, aşağı sayan `while n > 0: n -= 1`, ikiye katlama hep 1'den başlıyor, yarılama `while n > 1`.
- **Çıktı kısa:** rastgele `int` −20…100. En büyük çıktı `staircase` (100 basamak ≈ 5 150 karakter), sınır 20 000. `rectangle` iki sayıyla büyüdüğü için yalnız elle verilen testlerle (rastgele yok): yanlış ama biten bir öğrenci programı 100 × 100'de "çok fazla çıktı" mesajına düşmesin.
- **Ezber cevabı geçmez:** kod alıştırmaları `program-with-inputs` (rastgele `int`/`str` + sınır değerleri `tests` içinde). Çıktı her zaman çözümden geliyor.
- **Tür dağılımı:** her derste ≥ 1 predict-output ve ≥ 1 kod yazma adımı; sıra tahmin → doldurma/düzeltme → yazma.
- Kısaltmalar: P = predict-output, F = fill-gap, C = code (`inputs` = program-with-inputs).

## 1. Ders planı

| # | Kavram | Açıklama fikri | Alıştırmalar (tür: ne denetliyor) | Öğretilen yanılgı |
|---|---|---|---|---|
| 1 | `loops.while` while loops | `while koşul:` bloğu koşul True kaldıkça tekrarlar. Her turun **başında** koşul denenir; blok bitince Python yukarı döner. Bloktaki bir satır (`count += 1`) koşulu sonunda False yapmalı. Örnek: 1, 2, 3, `Done` | P `count-to-three` (`n < 4`: 1 2 3; "1 2 3 4" ve "1" yanlış) · P `checked-at-the-top` (`n += 1` sonra `print`: 2 3; "blok ortada durur" sanısı) · P `never-runs` (koşul baştan False: yalnız `done`) · P `forgot-the-step` (güvenlik sınırı `and rounds < 5`; `count` hiç değişmiyor → 5 kez `count is 1`) · F `stop-condition` (`lives > 0` / `lives > 3` / `lives >= 0`) · C inputs `count-up` (1'den `n`'e) · C inputs `countdown` (`start`'tan 1'e, sonra `Liftoff!`) | `mc.loop-update-missing` (P) |
| 2 | `loops.infinite` Infinite loops | Koşul hiç False olmazsa döngü bitmez: güncelleme yok, ters yönde, ya da `!=` hedefin üstünden atlıyor. Okunacak kod (çalıştırılmıyor). Böyle bir programda Check "your program did not finish" der. Kasıtlı sonsuz döngü: `while True:` + `break` (`break` döngüyü hemen bitirir). Güvenlik durağı: `rounds` sayacı + `if rounds == 100: break` | P `safety-stop` (`count` değişmiyor; güvenlik durağı 100 turda keser → `count is 1 after 100 rounds`) · P `jumps-over` (`while n != 10: n += 3` → 15; "10" sanısı) · P `true-and-break` (`while True` + `break` → 1 2 3 Done; "never stops" seçeneği) · F `exit-test` (`if count ____ 3: break` → `==` / `<` / `>`) · C inputs `fix-the-countdown` (başlangıç: güvenlik duraklı, `n -= 1` eksik) · C inputs `wrong-way` (başlangıç: `n += 2`, olması gereken `n -= 2`) | `mc.loop-update-missing` (P + C) |
| 3 | `loops.for-string` for over a string | `for letter in word:` blok her karakter için bir kez, sırayla. Döngü değişkeni her turda sıradaki karakteri alır. Boşluk ve `!` de karakterdir. Bloğun dışındaki satır döngüden sonra bir kez çalışır | P `letters` (`"hi!"` → h, i, !) · P `space-counts` (`"[" + c + "]"`: `[ ]` de var) · P `inside-or-after` (girintili/girintisiz ikinci `print`) · F `loop-over-name` (`name` / `"name"` / `Name`) · C inputs `spell-it` (her harf ayrı satırda) · C inputs `dotted` (`end="."` ile tek satır, sonra `print()`) | `mc.quoted-name` (F), `mc.indentation-cosmetic` (P) |
| 4 | `loops.range` range() | `range(5)` 0, 1, 2, 3, 4 verir: 0'dan başlar, **durma sayısı dahil değil**. `range(1, 5)` → 1…4. `range(2, 11, 2)` → adım. Döngü değişkenini blokta değiştirmek sonraki turu değiştirmez: her tur `range`'den sıradaki sayıyı alır | P `range-five` (`range(5)`: "0…5" ve "1…5" yanlış) · P `change-the-loop-var` (`n += 2` blokta; "1 4" sanısı) · F `fill-stop` (`range(1, ____)` 1–10: `11` / `10` / `9`) · F `count-by-twos` (adım `2` / `1` / `3`) · C inputs `count-to-n` · C inputs `times-table` (`number x i = …`) | `mc.range-inclusive` (P + F + C×2), `mc.loop-var-control` (P) |
| 5 | `loops.accumulator` Accumulator pattern | Toplam **döngüden önce** 0'la başlar, döngüde `+=` ile büyür, döngüden **sonra** yazdırılır. Aynı kalıp sayma (`count += 1`) ve metin kurma (`text = ""`, `text += letter`) için | P `running-total` (blokta `print`: 1 3 6) · P `reset-inside` (`total = 0` blokta → 3; "6" sanısı) · F `add-each` (`total += n` / `total = n` / `total + n`) · C inputs `sum-to-n` · C inputs `count-the-letters` (`len()` olmadan) · C inputs `double-letters` (`"Ada"` → `AAddaa`) | `mc.accumulator-reset` (P + C×3), `mc.range-inclusive` (C, ek) |
| 6 | `loops.break-continue` break and continue | `break` döngüyü hemen bitirir, program döngüden sonra devam eder. `continue` bu turun geri kalanını atlar, sıradaki tura geçer. `while` içinde güncellemeden önce `continue` → sonsuz döngü (okunacak kod) | P `break-stops` (`"python"`, `h`'de `break` → p y t) · P `continue-skips` (3 atlanır → 1 2 4 5; "1 2" sanısı) · F `skip-or-stop` (`continue` / `break` / `print("skip")`) · C inputs `first-word` (ilk boşlukta dur) · C inputs `no-spaces` (`continue` ile boşlukları atla, tek satır) | — (katalogda yok) |
| 7 | `loops.loop-condition` Loops with conditions | Döngünün içine `if`: yalnız bazı turlarda bir şey yap. Sayaç döngüden önce 0, `+= 1` yalnız `if`'in **içinde** (4 boşluk daha). Toplama da aynı | P `count-the-as` (`"banana"` → 3) · P `count-outside-if` (`count += 1` `if`'in dışında → 6; "2" sanısı) · F `even-only` (`n % 2 == 0` / `n % 2 == 1` / `n == 2`) · C inputs `count-a` (yalnız küçük `a`) · C inputs `fizz` (3'e bölünende `Fizz`) · C inputs `add-multiples` (3'ün katlarının toplamı) | `mc.indentation-cosmetic` (P + C), `mc.accumulator-reset` (C), `mc.range-inclusive` (C) |
| 8 | `loops.nested` Nested loops | Döngü içinde döngü: dış döngünün **her** turunda iç döngü bütün turlarını yapar (2 × 3 = 6). Farklı değişken adları. İç döngüden sonra `print()` yeni satır başlatır. `break` yalnız içinde bulunduğu döngüyü bitirir | P `how-many-times` (sayaç → 6) · P `pairs` (`"ab"` × `"12"` → a1 a2 b1 b2) · P `break-inner` (`break` yalnız içte; "0 0 / end" sanısı) · F `end-the-row` (`print()` / `print("*")` / `print(end="")`) · C inputs `rectangle` (genişlik × yükseklik `#`, yalnız elle testler) · C inputs `staircase` (1, 2, … `steps` yıldız) | `mc.range-inclusive` (C) |
| 9 | `loops.while-vs-for` Choosing while or for | Kaç tur olacağını biliyorsan `for` (her harf, bir aralık). Bilmiyorsan, "şu olana kadar" diyorsan `while`. Her `for … range` bir sayaçlı `while` olarak yazılabilir; `for` daha kısa ve güncellemeyi unutamazsın | P `doubling` (1'den 100'ü geçene kadar ikiye katla → `7 128`) · F `repeat-until` (`while` / `if` / `for` aynı satırda) · F `same-numbers` (`while` 1 3 5 7 → `range(1, 8, 2)` / `range(1, 7, 2)` / `range(7)`) · C inputs `halve` (`while n > 1: n //= 2`) · C inputs `repeat-word` (`for … range(times)`) | `mc.range-inclusive` (F), `mc.loop-update-missing` (açıklamada) |

Toplam 55 alıştırma (5–7 / ders). Zorunlu yanılgılar: `mc.loop-update-missing` (loops.while **ve** loops.infinite), `mc.range-inclusive` ve `mc.loop-var-control` (loops.range), `mc.accumulator-reset` (loops.accumulator).

### Yanılgıların nasıl yakalandığı

- **`mc.loop-update-missing` davranışla yakalanamaz**: güncellemesi eksik bir öğrenci programı bitmez, grader'ın yanılgı eşleştirmesi biten bir yanılgı programının çıktısıyla karşılaştırır. Bu yüzden:
  - predict'te güvenlik sınırı olan programlar (`and rounds < 5`, `if rounds == 100: break`): güncelleme eksik, ama program biter ve gerçek davranışı (aynı değer tekrar tekrar) gösterir. Yanlış seçenek "kendiliğinden durdu" sanısıdır.
  - `loops.infinite/fix-the-countdown`: başlangıç kodu güvenlik duraklı hatalı döngünün kendisi, yanılgı programı da o. Öğrenci ilk Check'te yanılgı mesajını görür. Güvenlik durağını silip güncellemeyi eklemeden Check'lerse program bitmez → zaman aşımı mesajı (`timeout-feedback` paketi).
- **`mc.range-inclusive`**: predict seçeneği, fill-gap kutucuğu ve `range(1, n)` yanılgı programları (her çıktı farklı, çözümle karışmıyor).
- **`mc.loop-var-control`**: yalnız predict (tespit türü `predict`).
- **`mc.accumulator-reset`**: `total = 0` / `count = 0` / `result = ""` bloğun içinde olan yanılgı programları. Boş aralıkta (n ≤ 0) bu programlar `NameError` verir; aynı hata türü + aynı çıktı = aynı sonuç, eşleşme yine tutar.

## 2. Öğrencinin karşılaşacağı hata sınıfları (açıklayıcı için)

Yerelde v1 (`main`) ve v2 (`f4/grader-explainer-v2`) açıklayıcısıyla denenecek; sonuçlar §5'e yazılacak.

| Hata | Örnek | Beklenen kural (v1 / v2) | Not / önerilen kural |
|---|---|---|---|
| Sessiz sonsuz döngü | `while n > 0:` güncellemesiz, `print` yok | zaman aşımı | `timeout-feedback` paketi: "your program did not finish". |
| Çok yazdıran sonsuz döngü | `while True: print(n)` | `runtime.generic` / `runtime.too-much-output` | v2 yeterli. |
| `:` eksik | `while n < 5` / `for c in word` | `syntax.generic` | Önerilen `syntax.missing-colon` (M5 paketinin önerisiyle aynı, `while/for` de kapsasın). |
| Blok yok | `for c in word:` altında girintisiz satır | `syntax.generic` / `indent.expected` | v2 yeterli. |
| Biriktirici tanımsız | `total += n` öncesinde `total = 0` yok | `name.undefined`? `name.before-assign`? | **Denenecek**: `+=` atanan ad sayılırsa "satır X'te değer alıyor, yukarı taşı" yanıltıcı olur. Önerilen `name.augmented-before-assign` ("give total a starting value before the loop: total = 0"). |
| Boş aralıkta blokta sıfırlanan toplam | `for … range(1, 0): total = 0` → `print(total)` | `name.*` | Yanılgı mesajı önce gelir. |
| `range` metin alır | `range("5")` / `range(word)` | `runtime.generic` | Önerilen `type.range-needs-int`. M4'ten önce nadir. |
| Sayının üstünde `for` | `for n in 5:` | `runtime.generic` | Önerilen `type.not-iterable` ("use `range(5)` to repeat 5 times"). |
| `range` adımı 0 | `range(1, 10, 0)` | `runtime.generic` | Nadir; genel metin yeterli. Kutucuk olarak kullanılmıyor. |
| Döngü dışında `break` | girintisi kaybolmuş `break` | `syntax.generic` | Önerilen `syntax.break-outside-loop`. |
| Metin + sayı | `result += n` (`result = ""`) | `runtime.generic` / `type.text-plus-number` | v2 metni `str()` öneriyor (M4); M6'da bu duruma düşen alıştırma yok. |

Yeni açıklayıcı kuralı **bu pakette yazılmıyor**; gerekenler grader yazarına istek olarak gider (§5'te sonuç).

## 3. İstenen yeni yanılgı kimlikleri (concepts.toml'a EKLENMEDİ)

- `mc.while-stops-mid-block` — "Koşul False olduğu anda döngü bloğun ortasında durur." (loops.while; predict) → `checked-at-the-top` bugün etiketsiz.
- `mc.while-runs-once` — "`while` bloğu `if` gibi bir kez çalışır." (loops.while; predict)
- `mc.loop-update-wrong-way` — "Değişkeni değiştirmek yeter; yönü ve hedefi (`!=` ile atlamak) önemli değil." (loops.infinite; predict/behavioral) → `jumps-over`, `wrong-way` bugün etiketsiz.
- `mc.for-string-words` — "`for` bir metinde kelime kelime gezer / boşlukları atlar." (loops.for-string; predict)
- `mc.range-starts-at-1` — "`range(5)` 1'den başlar." (loops.range; behavioral)
- `mc.continue-is-break` — "`continue` da döngüyü bitirir." (loops.break-continue; predict)
- `mc.break-all-loops` — "`break` iç içe döngülerin hepsini bitirir." (loops.nested; predict)
- `mc.print-inside-accumulator` — "Toplamı blokta yazdırmak sonucu bir kez yazdırır." (loops.accumulator; behavioral)

Bu ders setinde bu durumlar yanılgı etiketi olmadan, açıklama metni ve çıktı karşılaştırmasıyla öğretiliyor.

## 4. İş sırası

1. Bu plan (ilk commit).
2. Her ders: ders + alıştırmalar → `python3 tools/content/pipeline.py --check --readability` → düzelt → yalnız o dersi commit. Her 2–3 derste `git push`.
3. Hepsi geçince `pnpm content` (Pyodide), üretilen dosyaları commit; `pnpm test:content`, `pnpm test:concepts`, `pnpm test`.
4. Üretilen her kutucuk / başlangıç / yanılgı geri bildirimi okunur (§16.7); yanıltıcıysa alıştırma değişir.
5. Push. PR açılmıyor (entegratör, M3 ve M5 indikten sonra açar).

## 5. Uygulama bulguları

(İçerik yazıldıktan sonra doldurulacak.)
