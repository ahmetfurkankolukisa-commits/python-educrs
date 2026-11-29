# content-m5: M5 · Booleans and conditions (harita)

> Paket: `content-m5` · Dal: `f4/content-m5` · Bu dosya içerikten önce yazıldı (dalın ilk commit'i).
> `content/concepts.toml`, `docs/00`, `docs/05`, `packages/**`, `tools/**`, `e2e/**` entegratöre ya da başka paketlere ait; bu paket onlara dokunmaz.
> Biçim: docs/05-f3-mvp0.md §13.2–13.4 ve §16. Kapılar §16.4: her kavramda ≥ 5 alıştırma, katalog yanılgıları öğretiliyor, Flesch ≥ 70, cümle ≤ 25 kelime.

## 0. Sınırlar

- **Öğrencinin bildiği:** M0–M3 (print, metin, değişken, sayılar ve işleçler, `type()`) ve M5'te kendinden önceki dersler (katalog sırası). `input()`, f-string, `int()/str()` dönüşümü, `len()` (M4) **kullanılmıyor**. `bool()` yalnız `bool.truthiness`'te, `type()` gibi "değerin neyi saydığını gösteren" bir araç olarak tanıtılıyor.
- **Kod alıştırmaları** çoğunlukla `program-with-inputs`: rastgele `int` (−20…100), `str` (grader'ın kelime listesi) ve `bool`. Sınır değerleri (`0`, `50`, `90`…) `tests` içinde elle veriliyor; çıktı yine çözümden geliyor. Böylece ezbere yazılmış cevap geçmiyor.
- **Tür dağılımı:** her derste ≥ 1 predict-output ve ≥ 1 kod yazma adımı; sıra tahmin → doldurma/düzeltme → yazma.
- Kısaltmalar: P = predict-output, F = fill-gap, C = code (`inputs` = program-with-inputs, `stdout`).

## 1. Ders planı

| # | Kavram | Açıklama fikri | Alıştırmalar (tür: ne denetliyor) | Öğretilen yanılgı |
|---|---|---|---|---|
| 1 | `bool.values` True and False | İki özel değer: `True`, `False`. Tırnak yok, ilk harf büyük, türü `bool`. Örnek: `print(sunny)`, `print(type(sunny))` | P `print-a-bool` (değişkenin değeri mi adı mı) · P `type-of-bool` (`<class 'bool'>`) · F `capital-t` (`True` / `true` / `"True"`, `type()` ile ayırt edilir) · P `not-text` (`"True"` → `<class 'str'>`) · C inputs `door-open` (bool değeri ve türünü yazdır) | `mc.case-insensitive` (`true`), `mc.quoted-name` |
| 2 | `bool.compare` Comparisons | Karşılaştırma `True`/`False` verir. `==` `!=` `<` `>` `<=` `>=`. Tek `=` değer verir, `==` karşılaştırır | P `greater-than` · P `at-least` (`>=` sınırda) · P `number-or-text` (`5 == "5"` → False) · F `two-equals` (`==` / `=` / `!=`) · C inputs `below-zero` (`temperature < 0`) · C inputs `fix-the-compare` (başlangıç `print(a = b)`, TypeError) | `mc.assign-vs-equals`, `mc.quoted-name` |
| 3 | `bool.compare-strings` Comparing strings | `==` metinde harfi harfine; büyük harf ve boşluk önemli. `<` alfabe sırası, harf harf; bütün büyük harfler küçüklerden önce | P `capital-matters` · P `alphabet-order` · P `capitals-first` (`"Zoo" < "apple"`) · F `same-text` (`"yes"` / `"Yes"` / `yes`) · C inputs `is-it-python` · C inputs `which-comes-first` (`first < second`) | `mc.case-insensitive`, `mc.missing-quotes`, `mc.quoted-name` |
| 4 | `cond.if` if | `if koşul:` bloğu yalnız koşul True ise çalışır; `:` ve 4 boşluk; bloktan sonra program devam eder. Karşılaştırmada `==`, asla `=` | P `skip-the-block` · P `one-equals` (`if x = 5:` → Error) · F `compare-in-if` (`==` / `=` / `<`) · C inputs `slow-down` (`speed > 50`) · C inputs `even-number` (`n % 2 == 0`) | `mc.assign-vs-equals` (P + F) |
| 5 | `blocks.indentation` Indentation and blocks | Satır başındaki boşluklar kodun parçası: 4 boşluklu satırlar bloğa ait, boşluksuz satır her zaman çalışır; bir bloktaki satırlar aynı girintide | P `inside-or-outside` · P `unexpected-indent` (→ Error) · P `same-spaces` (2 ve 4 boşluk → Error) · C inputs `pay-only-if` (girintisiz `coins = coins - 100`) · C inputs `always-show` (bloğun içinde kalmış satır) · C inputs `add-the-spaces` (girintisiz blok, IndentationError) | `mc.indentation-cosmetic` (P×2 + C×2) |
| 6 | `cond.else` else | `else:` ikinci blok; koşul False iken çalışır; iki bloktan tam biri çalışır; `else`'in koşulu yok, `if` ile aynı hizada | P `which-block` · P `else-has-no-condition` (→ Error) · F `fill-else` (`else:` / `else` / `if:`) · C inputs `pass-or-fail` (sınır 50) · C inputs `odd-or-even` | — (katalogda yok) |
| 7 | `cond.elif` elif chains | Koşullar yukarıdan aşağı denenir; **ilk** True blok çalışır, gerisi atlanır; sıra önemli; ayrı `if`'ler ayrı zincirdir | P `only-the-first` · P `order-matters` · P `two-ifs` (ayrı `if`'ler ikisi de çalışır) · F `fill-elif` (`elif` / `if` / `else`) · C inputs `grade-letters` · C inputs `weather-words` | `mc.elif-all-run` (P×2 + C) |
| 8 | `bool.and-or-not` and, or, not | `and` iki taraf da True; `or` en az biri; `not` çevirir. `or`'un iki yanı da tam karşılaştırma olmalı | P `and-or` · P `or-english` (`colour == "red" or "blue"`) · P `not-flips` · F `fill-or` (`or` / `and` / `or not`) · C inputs `bonus-round` (`and`) · C inputs `special-roll` (başlangıç `dice == 1 or 6`; yalnız 1–6 testleri, rastgele zar değeri anlamsız) | `mc.or-english` (P + C) |
| 9 | `bool.chained-compare` Chained comparisons | `1 <= x and x <= 10` = `1 <= x <= 10`; iki parça da True olmalı | P `in-range` · P `edge-of-range` (`<` ve `<=` sınırda) · P `tricky-chain` (`5 > 3 > 4`) · F `fill-between` (`<=` / `>=` / `=`) · C inputs `teen-check` · C inputs `water-state` (önce `0 <= temperature < 100`, sonra `elif temperature < 0`) | `mc.assign-vs-equals` (F, ek) |
| 10 | `bool.truthiness` Truthiness | `if` her değerle çalışır: `0`, `0.0`, `""`, `False` yanlış sayılır; geri kalan her şey doğru (`" "`, `-1`, `"False"` bile). `bool()` ne sayıldığını gösterir | P `zero-is-false` · P `space-is-text` · P `bool-of-values` (`bool(-1)`, `bool("False")`) · F `fill-empty` (`""` / `" "` / `"0"`) · C inputs `any-money` (`if balance:`) · C inputs `name-or-guest` (`""` testi) | — |
| 11 | `cond.nested` Nested conditions | Blok içinde `if`; iç `if` 4 boşluk daha içeride; dıştaki koşul True değilse içteki hiç denenmez; `else` hangi `if`'e ait, hizası söyler | P `inner-skipped` · P `which-else` · F `fill-inner` (`if` / `if not` / `if age > 18 and`) · C inputs `sign-and-parity` · C inputs `beach-day` (yanlış hizalı `else`) | `mc.indentation-cosmetic` (P + C, ek) |

Toplam 62 alıştırma (inceleme sonrası P 30 · F 10 · C 22) (5–6 / ders). Zorunlu dört yanılgı: `mc.assign-vs-equals` (cond.if), `mc.indentation-cosmetic` (blocks.indentation), `mc.elif-all-run` (cond.elif), `mc.or-english` (bool.and-or-not).

### Yanılgıların nasıl yakalandığı

- **Söz dizimi hatası kod yanılgısıyla yakalanamaz:** grader öğrencinin kodu derlenmezse yanılgı programlarına bakmadan döner. Bu yüzden `if x = 5:` (`mc.assign-vs-equals`) predict seçeneği ve fill-gap kutucuğuyla öğretiliyor; kutucuk mesajı açıklayıcıdan önce gelir.
- **Çalışan ama yanlış program** davranışla yakalanır: `dice == 1 or 6` (her zaman True), girintisi yanlış satır, ayrı `if`'ler. Bu "düzelt" alıştırmalarında başlangıç kodu yanılgı programının kendisidir, öğrenci ilk Check'te yanılgı mesajını görür.
- `print(a = b)` TypeError verir; aynı hata türü + aynı çıktı = aynı sonuç olduğundan yanılgı programı olarak yakalanır.

## 2. Öğrencinin karşılaşacağı hata sınıfları (açıklayıcı için)

Yerelde v1 (`main`) ve v2 (`f4/grader-explainer-v2`) açıklayıcısıyla denendi:

| Hata | Örnek | v1 | v2 | Not / gereken kural |
|---|---|---|---|---|
| SyntaxError: koşulda tek `=` | `if x = 5:` | `syntax.bad-name` ("if x can't be a variable name… Try if_x") | aynı | **Yanıltıcı.** Önerilen kural `syntax.assign-in-condition`: satır `if/elif/while` ile başlıyor ve `==` olmayan bir `=` içeriyor → "To compare, use `==`." Bu pakette kod başlangıcı olarak kullanılmadı, yalnız predict/fill ile (mesaj yazar metni). |
| SyntaxError: `:` eksik | `if x > 3` / `else` | `syntax.generic` | aynı | Kabul edilebilir ("işaretli yerde eksik karakter"). Önerilen: `syntax.missing-colon` (satır `if/elif/else/while/for/def` ile başlıyor, `:` ile bitmiyor). |
| SyntaxError: `else` koşullu | `else x < 5:` | `syntax.generic` | aynı | Önerilen: `syntax.else-condition` ("else has no condition; use elif"). |
| SyntaxError: `elif`/`else` önünde `if` yok | `elif` en üstte | `syntax.generic` | aynı | Nadir; genel metin yeterli. |
| IndentationError: blok yok | `if x:` altında girintisiz satır | `syntax.generic` | `indent.expected` | v2 yeterli. |
| IndentationError: beklenmeyen girinti | `print` başında boşluk | `indent.unexpected` | aynı | İyi. |
| IndentationError: girinti eşleşmiyor | blokta 4 ve 2 boşluk | `indent.unexpected` ("remove the spaces") | aynı | **Kısmen yanıltıcı**: çoğu zaman satır blokta kalmalı. Önerilen: `indent.mismatch` ("use the same number of spaces as the line above"). Bu pakette yalnız predict'te (yazar metni). |
| TypeError: metin ile sayı karşılaştırma | `"10" < 5` | `runtime.generic` | aynı | Önerilen: `type.compare-text-number`. M5'te alıştırma yok, M4 girdisiyle sıklaşır. |
| TypeError: `print(a = b)` | karşılaştırma yerine atama | `runtime.generic` | aynı | Alıştırmada yanılgı mesajı önce gelir. |
| NameError: küçük harf | `true` | `name.case` → `True` | aynı | İyi. |
| NameError: tırnaksız metin | `answer == yes` | `name.undefined` ("give it a value first") | aynı | Yanıltıcı olabilir; fill-gap'te `mc.missing-quotes` mesajıyla örtüldü. |

## 3. Yeni yanılgı kimlikleri

**Eklenenler** (entegratörün izniyle bu dalda `content/concepts.toml`'a, ilgili cond/bool yanılgılarının yanına; `docs/01-concept-graph.md` `pnpm docs:concepts` ile üretildi):

- `mc.else-needs-condition` — "`else` da bir koşul alır (`else x > 5:`)." (cond.else; exception) → `cond.else/no-condition` "B" seçeneği.
- `mc.separate-ifs-chain` — "Alt alta ayrı `if`'ler bir `elif` zinciri gibi yalnız birini çalıştırır." (cond.elif; behavioral) → `cond.elif/two-ifs` "big" seçeneği, `cond.elif/fill-elif` `if` kutucuğu, `cond.elif/grade-letters` yanılgı programı `wrong/separate-ifs.py` (önce `mc.elif-all-run` idi; ayrı `if` yazan öğrencinin inancı o değil). `mc.elif-all-run` derste `only-the-first` ve `order-matters` ile öğretilmeye devam ediyor.
- `mc.space-is-empty` — "`\" \"` (bir boşluk) boş metindir, `if` onu False sayar." (bool.truthiness; predict) → `bool.truthiness/space-is-text` "No name" seçeneği, `bool.truthiness/fill-empty` `" "` kutucuğu.
- `mc.zero-text-is-false` — "`\"0\"` metni de `0` sayısı gibi False sayılır." (bool.truthiness; predict; entegratör ekledi, doğrulamanın bulgusu üzerine) → `bool.truthiness/fill-empty` `"0"` kutucuğu.

Her etiketin mesajı doğruyu söylüyor (B1, cümle ≤ 25 kelime, işleçler backtick içinde); üretilen geri bildirim `content/build/exercises.json`'da okundu. `capitals-first` "False" değişmedi (`mc.case-insensitive`).

**Hâlâ istenen** (eklenmedi; bu durumlar yanılgı etiketi olmadan, açıklama metni ve çıktı karşılaştırmasıyla öğretiliyor):

- `mc.true-is-text` — "`True` ile `\"True\"` aynı şeydir." (bool.values; tespit: predict/behavioral)
- `mc.string-compare-numeric` — "`\"10\" < \"9\"` sayılar gibi karşılaştırılır." (bool.compare-strings; predict)
- `mc.capitals-sort-mixed` — "Büyük ve küçük harfli kelimeler sözlükteki gibi sıralanır." (bool.compare-strings; predict). `capitals-first` "False" şimdilik `mc.case-insensitive` ile etiketli (büyük harfi yok sayma inancı).
- `mc.and-or-swap` — "`and` en az birinin doğru olmasını yeter sayar." (bool.and-or-not; behavioral)

## 4. İş sırası

1. Bu plan (ilk commit).
2. Her ders: ders + alıştırmalar → `python3 tools/content/pipeline.py --check --readability` → düzelt → yalnız o dersi commit. Her 2–3 derste `git push`.
3. Hepsi geçince `pnpm content` (Pyodide), üretilen dosyaları commit; `pnpm test:content`, `pnpm test:concepts`, `pnpm test`.
4. Üretilen her kutucuk / başlangıç / yanılgı geri bildirimi okunur (§16.7); yanıltıcıysa alıştırma değişir.
5. Push. PR açılmıyor (entegratör, #15 grader PR'ından sonra yeniden üretir).

## 5. Bulgular (içerikten sonra eklendi)

1. **Sayılar:** 11 ders, 62 alıştırma (P 29 · F 10 · C 23). `pnpm content` (Pyodide 3.14.2) 160 alıştırma, 160 golden dosya yazdı; M0–M2'nin hiçbir alıştırma ya da ders kaydı değişmedi (paket karşılaştırıldı), yolda M5 artık 11 dersle var. `pnpm test:content`, `pnpm test:concepts`, `pnpm test` yeşil.
2. **Okunabilirlik:** bütün dersler 89–101 arası (en düşük `bool.compare-strings` 89,2), en uzun cümle 20 kelime.
3. **Markdown listesi yok:** `packages/ui/src/markdown.ts` `- ` maddelerini ayrı satır yapmıyor, tek paragrafa birleştiriyor. `bool.compare` açıklamasındaki işleç listesi bu yüzden ayrı paragraflara bölündü. (Not: mevcut `vars.naming` açıklamasında madde listesi var ve tek paragraf olarak görünüyor; entegratöre.)
4. **Geri bildirim okuması (§16.7):** her kutucuk, başlangıç ve yanılgı programının sonucu v1 ve v2 açıklayıcısıyla okundu.
   - Yanılgı etiketli bütün kutucuk ve başlangıçlar yazar metnini gösteriyor (`=`, `true`, `"Yes"`, `yes`, `dice == 1 or 6`, girinti hataları, `print(a = b)`).
   - `yes` kutucuğu etiketsizken `name.undefined` ("Give it a value first, for example: yes = ...") diyordu: yanıltıcı, `mc.missing-quotes` mesajı eklendi.
   - `add-the-spaces` başlangıcı v1'de `syntax.generic`, v2'de `indent.expected` ("Line 2 ends with a colon… Add 4 spaces"). Öğrenci yalnız ilk satırı girintilerse `mc.indentation-cosmetic` mesajı geliyor.
   - Kalan `syntax.generic` kutucukları: `else` (`:` eksik / koşullu `else`), `if:`, `not`, iç blokta `elif`. Metin doğru ("Python couldn't understand this line") ama "eksik ya da fazla karakter" kısmı kelime hatasında zayıf. §2'deki `syntax.missing-colon`, `syntax.else-condition` kuralları gelirse bunlar iyileşir; şimdilik yanıltıcı sayılmadı.
   - `bool.truthiness/bool-of-values` açıklaması "sayılar arasında yalnız `0`" diyordu; `0.0` da yanlış sayıldığı için "tam sayılar arasında" olarak düzeltildi.
5. Grader #15 birleşince entegratör `pnpm content` ile yeniden üretmeli; v2 ile değişecek tek M5 sonucu `add-the-spaces` başlangıç açıklaması (`syntax.generic` → `indent.expected`).
6. **İnceleme (iki okuyucu) sonrası düzeltmeler:**
   - `number-or-text`: "farklı türdeki değerler eşit olmaz" yanlıştı (`5 == 5.0`, `True == 1`); yalnız sayı–metin için söyleniyor.
   - `bool.and-or-not` dersi artık `x == 1 or 2`'nin hata olmadığını, `(x == 1) or 2` okunduğunu ve tek başına bir sayının ya da metnin `True` sayıldığını söylüyor (truthiness iki ders sonra). `or-english` açıklaması "boş olmayan metin"; "Error" seçeneği `mc.or-english` mesajıyla etiketli.
   - `bool.truthiness` dersi: "şimdiye kadar bildiğin değerler arasında"; `None` ve boş listeler sonraki modüllerde eklenir.
   - `cond.elif` dersi: sıranın önemi `else`'e değil "ilk `True` koşul kazanır"a bağlandı.
   - `bool.compare-strings` dersi ve `capitals-first`: kural A–Z / a–z ile sınırlı; işaretli harfler (`Ç`, `Ö`, `ë`, grader'ın kelime listesinde var) ikisinden de sonra gelir.
   - `blocks.indentation` dersi: bloğun `:` ile biten satırdan sonra başladığı ve başka yerde girintinin hata olduğu söyleniyor; `unexpected-indent` açıklaması buna göre.
   - `not-text` predict oldu: `stdout` denetimi ezbere `print("<class 'bool'>")`'ı geçiriyordu; `program-with-inputs` de olmazdı (öğrencinin kendi `is_ready = "True"` değeri ilk test olur ve geçer).
   - `water-state`: `elif 0 <= temperature < 100` önceki `if`'in sonucunu tekrar denetliyordu; zincir artık ilk koşul.
   - `fill-or` `not` ve `fill-inner` `elif` kutucukları söz dizimi hatasıydı ve `syntax.generic` ("eksik ya da fazla karakter") gösteriyordu; yerine çalışan çeldiriciler (`or not`, `if age > 18 and`).
   - `add-the-spaces` istemi artık hata metnini okumaya dayanmıyor (v1'de `syntax.generic`).
   - Yapılmayan: `fix-the-compare` yanılgısı grader'da hata türü + çıktıyla eşleşiyor (`same_outcome`), yani çıktısız her TypeError `print(a = b)` mesajını alır. İçerikten ayırt edilemiyor; grader'a (hata metni ya da AST'ye bakan eşleşme) entegratöre.
