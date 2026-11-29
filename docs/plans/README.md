# İş paketi planları (`docs/plans/`)

> Proje sahibinin kararı 4a (29.11.2026, ana plan v0.36). Bu klasör, paralel yürüyen iş paketlerinin haritalarını tutar.

## Bir iş paketi nedir

**Bir iş paketi = bir git worktree + bir yazar + bir pull request.** Paketin haritası `docs/plans/<id>.md` dosyasıdır (Türkçe) ve PR'ın **ilk commit'i** odur: kod, haritadan sonra gelir.

`<id>` kısa ve kalıcıdır: `m3-numbers`, `f5-tracer`, `ui-path-progress` gibi. Branch adı da aynı id'yi taşır.

## Bir paket planında ne var

1. **Amaç:** tek cümle. Hangi fazın veya modülün parçası (ana plan §8).
2. **Kapsam ve kapsam dışı:** neye dokunuluyor, neye bilerek dokunulmuyor.
3. **Dokunulan dosyalar:** klasör düzeyinde liste. Sahibi entegratör olan bir dosyaya (aşağıda) ihtiyaç varsa burada yazılır; değişikliği entegratör yapar.
4. **Karar değişiyor mu:** değişiyorsa hangi karar ve neden. Bu satır, kod yazılmadan önce entegratör tarafından ana plana işlenir.
5. **Algoritma haritası:** gerekiyorsa diyagram veya adım listesi; değişmezler (invariant) açıkça.
6. **Doğrulama katmanı (a–d)** ve koşulacak komutlar (aşağıda).
7. **Test planı:** hangi test neyi kanıtlıyor; (d) katmanında hangi bozma denemesi hangi testi kırmızıya çevirecek.
8. **Sonuç (iş bitince):** bulgular, ölçümler, "bozup denendi" tablosu (gerekiyorsa).

İçerik paketinde (M3, M5, …) ayrıca: kavram listesi (`content/concepts.toml` id'leri), ders başına alıştırma sayısı (≥ 5), öğretilecek katalog yanılgıları, proje (varsa) ve okunabilirlik hedefi (Flesch ≥ 70, cümle ≤ 25 kelime; `docs/05-f3-mvp0.md` §16.4).

## Dosya sahipliği

Sadece **entegratör** (ana çalışma kopyasındaki oturum) şu dosyaları yazar:

- `docs/00-MASTER-PLAN.md`
- `docs/05-f3-mvp0.md`
- `CLAUDE.md`
- `CONTRIBUTING.md`
- `content/concepts.toml`

Yazar worktree'leri bunlara dokunmaz. Paket bir kararı değiştiriyorsa, kararın satırı **koddan önce** ana plana girer (entegratör yazar).

Üretilen dosyalar (`content/build/**`, `content/golden/**`, `docs/01-concept-graph.md`) hiçbir zaman elle yazılmaz ve elle birleştirilmez.

## Doğrulama katmanları

| Katman | Değişiklik | Yerelde |
|---|---|---|
| (a) | Sadece doküman | Kontrol yok |
| (b) | Sadece içerik (`content/en/**`) | `python3 tools/content/pipeline.py --check --readability`, `pnpm content`, `pnpm test:content`, `pnpm test:concepts`, `pnpm test`; üretilen yanlış kutucuk / başlangıç kodu geri bildirimini oku (§16.7) |
| (c) | Küçük arayüz / mantık | `pnpm typecheck && pnpm test && pnpm lint:deps` (+ `pnpm build && pnpm budget`); yeni veya değişen e2e dosyaları dört projede; tam e2e ve Storybook taraması CI'da |
| (d) | Riskli: `apps/run`, CSP/`_headers`, `packages/store`, olay şeması, ödül kuralları, grader/açıklayıcı, yeni bir kapı, ilk boyama | Hedefli testler + PR başına entegratörün koştuğu bir tam `pnpm run check` + bozup kanıtlama |

- **Bozup kanıtlama** sadece (d)'de ve property testlerinde zorunlu. Diğer katmanlarda yeni bir test, düzeltilmemiş koda karşı **en az bir kez kırmızı görülmüş** olmalı.
- **Lighthouse:** arayüz PR'ı başına bir kez, entegratör koşar (`--runs 3` sadece 90'a yakınsa).
- **Tam ekran görüntüsü turu** sadece "görsel geçiş" işlerinde.
- **Sabit portlar** (4321–4326, 4330, 9333): yazar worktree'leri tam e2e, `pnpm a11y:stories`, `pnpm lighthouse` veya `pnpm run check` koşmaz. Aynı anda en fazla bir worktree kendi e2e dosyalarını koşar.

## Entegratörün adımları

1. **Planı al:** paketin ilk commit'i olan `docs/plans/<id>.md`'yi oku. Karar değişiyorsa satırını ana plana yaz (sürüm + değişiklik satırı), sonra koda izin ver.
2. **İnceleme:** PR'ı gözden geçir (içerik modülünde iki bağımsız inceleme ajanı: pedagoji/doğruluk ve geri bildirim/testler; karar 3a). Öğrenciyi yanıltacak her bulgu düzeltilmeden birleştirme yok.
3. **Katmanın kontrolleri:** (d) ise bir tam `pnpm run check`; arayüz PR'ıysa bir Lighthouse ölçümü.
4. **Sıralı iniş:** PR'lar `main`'e **tek tek** iner. Önce ortak temeli değiştirenler (şema, grader, arayüz bileşenleri), sonra onlara dayanan içerik ve sayfalar. Aynı anda iki PR inmez.
5. **Üretilen dosyalar:** bir PR'ın `main`'e göre çakışması üretilen dosyalardaysa elle birleştirilmez. `main`, PR'ın branch'ine birleştirilir (merge), `pnpm content` yeniden koşulur, sonuç commit'lenir. (`docs/01-concept-graph.md` için `pnpm docs:concepts`.)
6. **Birleştirme (karar 1a):** başın bütün GitHub CI işleri yeşilse (bugün 6: `checks`, 4× E2E, stories; iki Cloudflare "Workers Builds" kontrolü panel kaynaklı bir sebeple her PR'da düşüyor ve sayılmıyor) ajan PR'ı kendisi birleştirir.
7. **Canlı kontrol:** birleştirmeden sonra canlı sitede değişikliği kontrol et ve proje sahibine raporla. İçerik modülünde proje sahibi canlı sitede (erken erişim, `noindex`) inceler.

## İçerik yazım kuralı

- **Metin içindeki operatörler (`*`, `**`, `//`, `%`) her zaman ters tırnak içinde yazılır.** `packages/ui/src/markdown.ts` `*…*`'ı vurgu (`<em>`), `**…**`'ı kalın (`<strong>`) olarak okur: `3 * 4 * 5` veya `3*4*5` ters tırnaksız yazılınca ekranda ya yıldız kalır ya da sayılar italik olur. `packages/ui/src/markdown.test.ts` gerçek içerikte bunu yakalıyor.
- Kod blokları (```` ``` ```` veya 4 boşluklu girinti) zaten güvenli; kural düz metin içindir.
