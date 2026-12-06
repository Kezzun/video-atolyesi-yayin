# Silüet stili: üretim rehberi (Video Atölyesi)

Kanalın ikinci formatı: siyah silüet çöp adamlar, sıcak kenar ışığı, düz boyalı setler, güçlü alan derinliği, kapanıp açılan
sinema bantları, parlayan başlık kartı. Konu: **özel güçler** ("Ya … yapabilseydin?" / What If).
Kaynak motor: github.com/kodlaciz/siluet-stili (MIT, `LICENSE`). Bu klasör onun kopyası + bizim eklerimiz:
- **Dikey kadraj**: story.js `export const VERTICAL = true` → 1080×1920 (Shorts/Reels). Overlay mantıksal 1080×1920 koordinatla
  çizilir (`ctx.BW`, `ctx.BH`). Bantlar 62/128 px (1080 genişliğe göre).
- `engine/src/captions.js` (yumurtadan): tek kelimelik altyazı. `tools/` (yumurtadan): hizala.py, bosluk_kes.py, zarf.py.
Kural kitabı: `SKILL.md` (önce oku: "Rules learned the hard way"), `STIL_KITABI.md`, `analiz/`. Örnek (16:9): `stories/uykusuz/`.

## Takvim
- Yayın 2 günde bir, İstanbul 10:00; sırayla yumurta ↔ silüet. d = (tarih − 2026-12-06) gün:
  d çift → yayın günü; (d/2) çift → yumurta, tek → silüet. d tek → ertesi günün metni (yarın d+1).
  İlk silüet yayını: 8 Aralık 2026. Panel işi: `jobs/siluet-<tarih>`; ayarlar `auto/state.siluet`.
- Yayından 1 gün önce metin kullanıcıya verilir; kullanıcı AI Studio'da TEK anlatıcı sesle seslendirip WAV yükler.

## Metin (70-90 kelime, 30-40 sn)
Hook formülü (`analiz/script.md`), dikey Shorts için sıkıştırılmış:
1. **Güç iş başında** — ikinci tekil şahıs, şimdiki zaman ("Saat sabah sekiz. Herkes otobüse koşuyor. Sen ise… parmaklarını şıklatıyorsun.")
2. **Bir tanık şaşırıyor** — anlatıcı aktarır ya da ekranda yazı ("Arkadaşın gözlerine inanamıyor.")
3. **Sayı karşılaştırması** — GERÇEK, doğrulanmış bir sayı (ör. "İnsan ömrünün yaklaşık 3 yılı kuyrukta geçer.") ekranda da yazar
4. **Başlık sorusu** — "Peki ya … yapabilseydin?"
5. **Kural + bedel** — gerçek bilimle bir sorun/bedel (ör. görünmez olsan ışık retinandan geçer, kör olurdun). 1-2 cümle.
6. **Son** — izleyiciye soru ("Sen bu gücü ister miydin? Yorumlara yaz.") ya da "2. bölüm için takip et".
- Her bilimsel iddia/rakam WebSearch ile en az 2 güvenilir kaynaktan doğrulanır; `SCRIPT.md`'ye olgu tablosu + kaynaklar.
- Telifli kahraman (Marvel/DC vb.), marka, bilinen karakter YOK. Kahraman: "sen" (kapüşonlu çöp adam).
- AI Studio stil talimatı (metinle ver): "Türkçe oku. Sakin, sinematik, gizemli bir belgesel anlatıcısı gibi konuş; saniyede
  yaklaşık iki kelime. Başlık sorusunu yavaşlatarak, vurguyla söyle. Son soruyu samimi ve gülümseyerek söyle." Tek konuşmacı,
  kullanıcının her zamanki sesi.

## Kurulum (her yeni oturumda)
```bash
cd /home/claude/video-atolyesi-yayin/siluet/engine && npm install --no-audit --no-fund
export CHROME_PATH=$(ls /opt/pw-browsers/chromium-*/chrome-linux64/chrome | head -1)   # render.mjs --no-sandbox ile açar
```
Yazı tipleri (Linux'ta Segoe/Bahnschrift YOK): başlık `'Inter'` 900 (Inter Black) ya da `'Archivo Black'`, etiket `'Fira Sans'` 700.
Hepsinde ğ, ş, ı, İ var. setup'ta `await document.fonts.load("900 64px Inter")`.

## Ses → satır ve kelime saatleri
```bash
S=stories/<ad>/voice ; mkdir -p $S/satir ; cp <yüklenen.wav> $S/raw.wav ; metni $S/script.txt'ye yaz (seslendirilenin AYNISI)
python3 tools/hizala.py $S/raw.wav $S/script.txt $S/raw_words.json
python3 tools/bosluk_kes.py $S/raw.wav $S/raw_words.json $S/satir/L01.wav <tempo>   # hedef ~2,2-2,5 kelime/sn (sakin)
python3 tools/hizala.py $S/satir/L01.wav $S/script.txt $S/words.json 0.07
```
Tek anlatıcı = tek satır: `voice/satirlar.json` → `[{"id":"L01","kim":"anlatici","text":"<tam metin>"}]`,
`voice/ses.json` → `{"ayri_sesler": true}` (pitch kaydırma yok), story.js `LINES = [['L01', 0.4]]`.
Kelime saatlerine `words.json`'dan bağlan (yumurtadaki gibi `W('kelime')` yardımcısı yaz: saat = LINES başlangıcı + word.start).
Hook'un ~üçte biri sözsüz olmalı: gerekirse plan aralarına boşluk koymak için L01'i 2-3 parçaya böl (bosluk_kes sonrası
cümle sınırlarından kes: L01, L02, L03) ve aralarına 0,5-1 sn nefes bırak.

## Hikâye dosyası (`stories/<ad>/story.js`)
`stories/uykusuz/` dosyalarını kopyala (story.js, sokak.js, props.js, paint.js, room.js) ve konuya göre setleri değiştir.
Dikey için dersler (6 Aralık deneme render'ı):
- `export const VERTICAL = true;` ekle. three.js fov DİKEY açıdır: 16:9 için yazılmış bir planı dikeye taşırken yatay görüş
  daralır. Yatay kapsamı korumak için hf = tan(fov/2)·16/9·0,62; yeni fov = 2·atan(hf·16/9). Pratikte: geniş planlarda fov 60-75,
  yakın planlarda 45-55; özne kadrajın ortasında, kafa yüksekliğin %35-55'inde.
- Dikeyde geniş sokak planı dar bir dilim gösterir: TEK binaya/pencereye odaklan, gökyüzü bandını üstte büyük bırak (başlık
  kartı oraya). Sokak eşyası (lamba, ağaç) ön planda kadrajın alt yarısında.
- Overlay (başlık, sayı kartı, HUD) 1080 genişliğe göre yeniden yerleşir: başlık ortalanmış, iki satır, üst satır ~44 px krem,
  alt satır ~96-120 px turuncu; metin genişliği ≤ 960 px (uzunsa üç satıra böl). Altyazı y = .70 (bant + Shorts arayüzü güvenli).
- Bilgi kartı (figür ızgarası) 8-10 sütun × daha çok satır; sayaç ve yazı ızgaranın üstünde/altında.
- Tek kelimelik altyazı: `import { groupWords, drawCaption } from '/engine/src/captions.js'`; overlay'de
  `drawCaption(g, groups, t, 1080, 1920, { font: "'Inter', sans-serif", size: 78, y: .70 })`; renk `tightColor` ile soğusun.
- Dar bant (TIGHT) yalnız gücün iş başında olduğu planlarda; toplamın %10-22'si. Tanık, sayı ve başlık planlarında bant açık.
- SKILL.md'deki kurallar aynen geçerli (renderOrder, set'i boya karakteri değil, mor payı ≤ %36, eşya→el `armTo`, vb.).
- Kontrol: `node render.mjs <ad> --stills=<her plandan bir sn> --scale=0.5 --cols=6` → `out/stills.jpg`'ye Read ile bak, düzelt.

## Ses miksi — her videoda FARKLI müzik
`engine/audio/mix.py`'yi `stories/<ad>/audio/mix_<ad>.py` olarak kopyala; `story = pathlib.Path(sys.argv[1])` aynı kalsın.
PARTİSYONU değiştir (ton, tempo, ana enstrüman, ritim, bitiş) ve efektleri story'nin CUES türleriyle eşle. Sinematik, yumuşak
kalsın; başlıkta "boom", bant kapanışında alçak kabarma ('dar'). Kullanılanlar panelde `auto/state.siluet.musicUsed`
(ve yumurtanınkiler `auto/state.yumurta.musicUsed`); İKİ listenin son 5'inden farklı olmalı.
```bash
cd engine && node render.mjs <ad> --cues && python3 ../stories/<ad>/audio/mix_<ad>.py ../stories/<ad>
ls -l ../stories/<ad>/audio/mix.wav   # saati kontrol et (pipe'la gizlenen hata dersi)
```

## Render ve teslim
```bash
# Tam çözünürlükte ~2,5-4 sn/kare (GPU yok, tek süreç ~1 çekirdek). 2 çekirdek var: İKİ PARÇA paralel render et, sonra birleştir.
nohup node render.mjs <ad> --from=0 --to=<DUR/2> --name=part1 > /tmp/r1.log 2>&1 &
nohup node render.mjs <ad> --from=<DUR/2> --to=<DUR> --name=part2 > /tmp/r2.log 2>&1 &     # 42 sn ≈ 35 dk
printf "file 'part1.mp4'\nfile 'part2.mp4'\n" > out/list.txt && ffmpeg -f concat -safe 0 -i out/list.txt -c copy out/<ad>.mp4
ffmpeg -i stories/<ad>/out/<ad>.mp4 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -movflags +faststart \
  -af "alimiter=limit=0.85:level=false" -c:a aac -b:a 192k stories/<ad>/out/<Ad>.mp4
```
Kontrol: 15 karelik kolaj + bir bant kapanışının 8 ardışık karesi (Read ile), ffprobe süre (≤ 60 sn) ve 1080×1920.
Sonra: panel asset + `videos/<tarih>-<ad>.mp4` olarak depoya push (yayın adımı bu dosyayı kullanır).

## Işınlanma'dan dersler (ilk dikey silüet, 8 Aralık 2026)
- AI Studio sesi (Charon) ham hâlde ~1,5 kelime/sn: `bosluk_kes.py ... 1.05` → ~2 kelime/sn; sonra vurgulu yerlere (güç anı,
  "Sıfır", başlık sorusu, son) numpy ile 0,35-0,8 sn sessizlik eklendi (hook'un nefesi). Sonra hizala.py tekrar.
- Overlay yazıları altyazı bandından (y ≈ %73 = 1400 px) uzak tut: üst blok 300-480 px, büyük sayı 900-1200 ya da 1630-1750 px.
- Üs gösterimi: `10^16` değil üst simge karakterleri (`10¹⁶`).
- SFX'i de sesin altında duckla (`sfx * (1 - .6 * vo_env)`); 'boom' gibi büyük efektleri kelimenin üstüne değil boşluğa koy.
- Açılış geniş planı: dikeyde insanlar küçük kalıyor; kamera ~7 m, fov ~58, bakış ~2,3 m.
- Karakter ışık efekti: `mesh.material.opacity` ile kaybolma + additive glow kartı + THREE.Points "veri akışı" iyi çalıştı.
