# Editör: "Start over" düğmesi ve görünür Run kısayol ipucu

> Paket: `editor-start-over` · Dal: `f4/editor-start-over` (PR #14 `f3/first-card` üstünde) · 29.11.2026
> Kaynak: docs/05-f3-mvp0.md §17.15 "Sonraya bırakılanlar"ın karar gerektirmeyen iki maddesi.
> Üçüncü madde (yazı boyutu ayarı) bu pakette **yok**: sahip kararı bekliyor (`editor-font-size`).

## 1. Ne ve neden

**Start over.** Bir kod adımında öğrenci başlangıç kodunu bozabilir: satırı siler, yanlış yere yazar,
"ilk hali neydi?" diye takılır. Bugün tek çıkış sayfayı yenilemek. Yeni düğme editördeki kodu o
adımın başlangıç koduna döndürür. Ana sayfadaki "Try it now" kutusunda da aynısı: örnek programa
döner.

**Run kısayol ipucu.** `Ctrl/⌘ + Enter` ilk günden beri çalışıyor ama hiçbir yerde yazmıyor. Klavyesi
olan öğrenci bunu ancak tesadüfen bulur. Editörün altına tek satırlık, görünür bir ipucu gelir.

İkisi de küçük iş: olay yok, ayar yok, `localStorage` yok, yeni bağımlılık yok.

## 2. Tasarım

### 2.1 Start over

**Nerede.** `CodeWorkspace.svelte` içindeki düğme satırının sonunda, tam ekran düğmesinin solunda,
aynı "sessiz" görünümle (ikon + ≥ 640 px'de yazı). Editörün altına ayrı bir satır açılmadı: telefonda
klavye açıkken her 44 px değerli, düğme satırının sonunda zaten yer var. Tam ekran modunda da
görünür (tam ekran düğmesi orada gizli, bu düğme kalır).

**Başlangıç kodu nereden gelir.** `CodeWorkspace` yeni bir `starter?: string` özelliği alır.
- `LessonFlow.svelte`: `starter={ex.starter}` (yalnız `code` ve `verbatim` adımları buraya düşer).
- `Runner.svelte`: örnek program tek bir sabitte durur; hem ilk değer hem `starter` odur.
- `starter` verilmezse düğme hiç çizilmez.
- Başlangıç kodu boş olan adımda (`starter === ""`) düğme yine vardır: "başa dön" orada boş editör
  demektir ve aynı şekilde geri alınır.

İlk `code` değerini bileşenin içinde "hatırlamak" seçilmedi: dersin ilk kartı önizleme iken (§17.19)
`code` daha sonra atanıyor; açık özellik kırılgan değil.

**Davranış (durum makinesi, tek değişken: `undo: string | null`).**

| Durum | Düğme | Basınca |
|---|---|---|
| `code === starter`, `undo === null` | "Start over", **devre dışı** (basacak bir şey yok) | — |
| `code !== starter`, `undo === null` | "Start over" | `undo = code; code = starter` |
| `undo !== null` (az önce sıfırlandı) | "Undo" (yazısı her genişlikte görünür) | `code = undo; undo = null` |

- Sıfırladıktan sonra öğrenci editöre yazarsa (ya da editörde geri alırsa) `code !== starter` olur;
  bir `$effect` `undo`'yu siler ve düğme yeniden "Start over" olur.
- **Onay kutusu yok.** Onay sormak yerine geri alınabilir yapıldı: telefonda `Ctrl+Z` yok, bu yüzden
  geri alma aynı düğmede duruyor (odak da zaten onun üstünde). Klavyede `Ctrl/⌘+Z` de çalışır.
- Yalnız **kod** sıfırlanır. Çıktı kutusu ve "What went wrong" kartı kalır (kodu elle
  değiştirdiğinde de kalıyorlar; Run ikisini de temizler). Hata satırı vurgusu CodeMirror'da
  düzenlemeyle zaten silinir.
- Çalışan program ve süren Check etkilenmez (kodlarını çoktan almışlardır); düğme o sırada da açık.
- Ekran okuyucu: görünmeyen bir `role="status"` bölgesi "The code is back to how it started. Press
  Undo to get your code back." / "Your code is back." der. Düğmenin adı görünen yazısıyla aynıdır.
  Öneri bittiğinde (öğrenci yazdı ya da editörde geri aldı) bölge boşaltılır: durum bölgesi yalnız
  metni değişince okunur, bir sonraki "Start over" yeniden duyulmalı.
- `{#key view.step}` her adımda `CodeWorkspace`'i yeniden kurduğu için `undo` adıma özeldir.

**Editör yeniden yaratılmaz.** Sıfırlama, `bind:code` → `CodeEditor`'ın `value`'su → var olan
`$effect` → `editor.setValue()` yolundan geçer: aynı `EditorView`, tek bir işlem. Editör yüklenmeden
önce (düz `textarea`) aynı bağ `textarea`'yı günceller.

**Geri alma geçmişi (tek satır, `codemirror-setup.ts`).** CodeMirror 500 ms içinde gelen bitişik
değişiklikleri tek geri alma adımında birleştirir (`@codemirror/commands` `addChanges`; kaynakta
doğrulandı). Dışarıdan gelen "hepsini değiştir" işlemi `userEvent` taşımadığı için, öğrenci yazdıktan
hemen sonra düğmeye basarsa sıfırlama son yazdıklarıyla **aynı adıma** girer ve `Ctrl+Z` öğrencinin
kodunu değil, o yazma öbeğinden önceki hali getirir. Bu yüzden `setValue` işlemi
`isolateHistory.of("full")` ile işaretlenir: dışarıdan gelen her değişiklik kendi geri alma adımıdır.
Bu dosya paketin "sahip olunan" listesinde değil; değişiklik iki satır (bir `import`, bir işaret) ve
onsuz "geri alma geçmişi korunur" sözü yarım kalıyor. PR'da ve sonuçta açıkça bildirilir.

### 2.2 Run kısayol ipucu

**Nerede.** `CodeEditor.svelte` içinde, editörün hemen altında (kısayolu dinleyen bileşen o:
CodeMirror `Mod-Enter`, `textarea` `Ctrl/⌘+Enter`). `onRun` verilmişse ve `readonly` değilse çizilir.
Tam ekranda editörle birlikte sol sütunda kalır.

**Metin.** `While you type, you can run your code with` + tuşlar. "While you type": kısayol yalnız
imleç editördeyken çalışır; ipucu bunu söyler. Tuşlar cümlenin **sonunda**: Mac'te `Ctrl` → `⌘`
değişince arkasından kayacak yazı kalmaz.

**Hangi tuş.** CodeMirror'ın kendi kuralıyla birebir aynı (`@codemirror/view`:
`mac = ios || /Mac/.test(navigator.platform)`, `ios` = Apple tarayıcı motoru + `Mobile/` ya da > 2
dokunma noktası). Kural `packages/ui/src/run-shortcut.ts` `bindsCommand` içinde, birim testiyle
(Mac, iPhone, kendini Mac sanan iPad, Windows, Linux, Android, Linux'ta WebKit). İlk taslaktaki
`/Mac|iPhone|iPad/` düzenli ifadesi CodeMirror'dan ayrılıyordu: Apple ise `⌘` + `Return` (Apple klavyesinde tuşun adı "return"), değilse `Ctrl` + `Enter`. Statik HTML'de
(ana sayfa kutusu sunucuda çizilir) `Ctrl + Enter` vardır; Mac'te bileşen bağlanınca değişir. Satır
yüksekliği aynı kalır: sayfa oynamaz. `⌘` ekran okuyucu için `aria-hidden`, yanında görünmeyen
"Command" yazısı var.

**Kime görünür.** Yalnız faresi/klavyesi olan cihazda: CSS `@media (hover: hover) and (pointer: fine)`.
Telefonda satır hiç yer kaplamaz (JS beklemeden, ilk boyamada da). Klavyeli iPad'de görünmez:
bilerek, yanlış pozitif yerine eksik ipucu.

**Görünüm.** `--text-sm`, `--color-text-muted`; tuşlar `<kbd>`: `--color-text` üstüne
`--color-code-bg`, `--color-border` kenar. Üç çift de `contrast.ts` `REQUIRED_PAIRS` içinde
(üç temada birim testle ölçülüyor). Yeni renk token'ı yok.

### 2.3 Metinler (`packages/i18n/locales/en.json`, yalnız `runner.*` bloğu, satır 9–21 arası)

| Anahtar | Metin |
|---|---|
| `runner.startOver` | Start over |
| `runner.startOverUndo` | Undo |
| `runner.startedOver` | The code is back to how it started. Press Undo to get your code back. |
| `runner.startOverUndone` | Your code is back. |
| `runner.shortcut` | While you type, you can run your code with {keys} |
| `runner.keyCtrl` / `runner.keyEnter` / `runner.keyCommand` / `runner.keyReturn` | Ctrl / Enter / Command / Return |

### 2.4 Dokunulan dosyalar

- `apps/web/src/components/CodeWorkspace.svelte`: `starter`, `undo`, düğme, durum bölgesi, stil.
- `packages/ui/src/CodeEditor.svelte`: ipucu satırı. `CodeEditor.stories.ts`: "With the Run shortcut hint".
- `packages/ui/src/codemirror-setup.ts`: `setValue` → `isolateHistory` (§2.1; liste dışı, 2 satır).
- `packages/ui/src/run-shortcut.ts` + `run-shortcut.test.ts`: Mod tuşu kuralı (§2.2).
- `CodeWorkspace.svelte` tam ekran ızgarası: `grid-template-columns: minmax(0, 1fr)`. Yeni e2e testi
  buldu (bu pakette ortaya çıkan, önceden var olan hata): telefonda sembol çubuğunun tuş sırası örtük
  sütunu kendi genişliğine (393 px ekranda 537 px) büyütüyordu; düğme satırının sonu, "Start over"
  dahil, ekranın dışında kalıyordu.
- `apps/web/src/components/Runner.svelte`, `LessonFlow.svelte` (yalnız `CodeWorkspace` çağrısı).
- `packages/i18n/locales/en.json` (`runner.*`), `e2e/craft.spec.ts` (sona eklenen testler).

## 3. Bilerek dışarıda bırakılanlar

- **Yazı boyutu ayarı**: sahip kararı (`editor-font-size`).
- **Onay kutusu / "emin misin?"**: geri alınabilirlik seçildi (§2.1).
- **Olay kaydı** ("öğrenci baştan başladı"): ödül ya da öğrenen modeli bunu kullanmıyor; olay şeması
  riskli sınıf. Gerekirse ayrı karar.
- **Çıktıyı da temizlemek**: Run zaten temizliyor; "kodu geri al" ile "çıktıyı sil" ayrı işler.
- **Kısayolu editör dışında da çalıştırmak** (odak bir düğmedeyken `Ctrl+Enter`): bazı tarayıcılarda
  aynı tuş düğmeyi de tetikler, çift çalıştırma riski. İpucu metni kapsamı söylüyor. Aynı sebeple
  Run düğmesine `aria-keyshortcuts` konmadı (genel bir kısayol sanılırdı).
- **Kısayol listesi / yardım penceresi, başka kısayollar.**
- **`CodeWorkspace` için Storybook hikâyesi**: uygulama bileşeni, korumalı alan istemcisi ister;
  bugün de hikâyesi yok. Yeni düğme, var olan tam ekran düğmesinin stilini kullanır; erişilebilirlik
  taraması e2e'de (axe, açık + koyu). İpucu `packages/ui`'de olduğu için hikâyesiyle gelir ve üç
  temada taranır (CI "Design-system stories × 3 themes").
- **Ders önizlemesinde (`fs === null`) düğmeyi kilitlemek**: hiçbir dersin ilk kartı kod adımı değil;
  `CodeWorkspace`'in bugün de böyle bir kilidi yok.

## 4. Testler ve her birinin yakalaması gereken bozma

Hepsi `e2e/craft.spec.ts` sonunda, dört projede (chromium, firefox, webkit, mobile-webkit).
`load` olayı beklenmez; `openLesson`, `editorReady`, `setCode`, `editorText`, `modKey` kullanılır.

| # | Test | Bilerek bozma → kırmızı olmalı |
|---|---|---|
| 1 | Ders, başlangıç kodu olan adım: düğme önce devre dışı; kod değişince açık; basınca editörde başlangıç kodu, düğme "Undo", duyuru metni; "Undo" öğrencinin kodunu getirir; **aynı** `.cm-editor` elemanı (işaretli) | `reset()` hiçbir şey yapmıyor; `starter` derse geçirilmiyor; `undo` saklanmıyor; editör `{#key}` ile yeniden kuruluyor |
| 2 | Aynı test: sıfırla → editörde `Mod+Z` → öğrencinin kodu (sıfırlama **tek** geri alma adımı) ve düğme yeniden "Start over" | `isolateHistory` kaldırılır (yapıştırmadan hemen sonra basılınca adımlar birleşir) |
| 3 | Aynı test: sıfırladıktan sonra yazınca "Undo" kaybolur (yazılanın üstüne eski kod yazılamaz) | `undo`'yu silen `$effect` kaldırılır |
| 3b | Aynı test: Run'dan sonra Start over yalnız kodu döndürür, çıktı kalır; Undo öğrencinin kodunu getirir | `reset()` hiçbir şey yapmıyor |
| 4 | Aynı test: tam ekranda da düğme görünür ve çalışır; mod açık kalır; tam ekranda hiçbir sütun pencereden geniş değil | düğme `{#if !expanded}` içine alınır; ızgaradaki `minmax(0, 1fr)` kaldırılır (mobile-webkit) |
| 5 | Ana sayfa kutusu: kod değiştir → Start over → örnek program | `Runner` `starter` vermiyor |
| 6 | İpucu, iki klavye (test `navigator.platform`'u `MacIntel` / `Win32` yapar; mobilde atlanır): doğru tuş adları görünür **ve o tuşlar kodu çalıştırır** (ipucu doğruyu söylüyor) | Mac algısı ters çevrilir; ipucu satırı silinir |
| 7 | Telefon (mobile-webkit): ipucu yer kaplamaz; Start over ikon olarak durur, adı "Start over", dokunma hedefi ≥ 44 px, yana kayma yok | `@media` kuralı kaldırılır (ipucu telefonda görünür) |
| 8 | axe: "Undo" durumunda ciddi ihlal yok (açık + koyu); var olan tam ekran taraması yeni düğmeyi de kapsar | — (tarama; ayrı bozma yok) |

Değişmemesi gerekenler (var olan testler): "the editor takes the textarea's place without moving the
page" (ipucu iki durumda da var: yükseklik farkı ≤ 1 px), "Python cannot start…", tam ekran testleri,
"no sideways scrolling at 375 px".

## 5. Kontroller

Yazar (bu worktree): `pnpm typecheck`, `pnpm test`, `pnpm lint:deps`, `pnpm build && pnpm budget`,
`pnpm build:e2e` + yalnız `e2e/craft.spec.ts` dört projede. Koşulmayanlar (sabit portlar, entegratör
yuvası): tam `pnpm run check`, `pnpm a11y:stories`, `pnpm lighthouse`; yeni hikâyenin üç tema
taraması CI'da.
