# Yumurta stili: üretim rehberi (Video Atölyesi)

> **İPTAL (8 Aralık 2026):** Yumurta formatı artık üretilmiyor; yerine `kup/` (küp kafa) geldi.

Kanalın iki formatından biri (diğeri: `siluet/GUNLUK_AKIS.md`, özel güçler): yumurta kafalı karakterler, 3B dünya, Türkçe seslendirme (kullanıcının AI Studio sesi), tek kelimelik altyazılar.
Kaynak motor: github.com/kodlaciz/yumurta-stili (MIT, `LICENSE`). Bu klasör onun kopyası + bizim eklerimiz.
Örnek bizim videomuz: `stories/sadaka-tasi/` (33 sn). Kural kitabı: `SKILL.md`, `STIL_KITABI.md`, `analiz/`.

## Takvim
- Yayın: 2 günde bir, İstanbul saatiyle 10:00, sırayla yumurta ↔ silüet (7 Aralık 2026 kararı). Yumurta günleri: 6, 10, 14, 18 … Aralık;
  silüet günleri: 8, 12, 16 … Aralık. Panel işi: `jobs/yumurta-<tarih>`.
- Yayından 1 gün önce metin kullanıcıya verilir; kullanıcı AI Studio'da seslendirip wav'ı gönderir; video o gün üretilir.
- Konular: genel bilgi (Türkiye'nin en büyük gölleri/dağları, coğrafya, tarih, bilim) ve İslami bilgiler. Anlatım biçimi değişebilir
  (paradoks hikâye, "en büyük 5/10" listesi, "neden?" sorusu…).
- İslami konularda: peygamberler, sahabeler ve kutsal şahsiyetler ASLA karakter olarak çizilmez/canlandırılmaz; yerler, nesneler,
  sıradan insanlar kullanılır. Ayet/hadis yalnızca güvenilir kaynaktan, meali belirtilerek; tartışmalı fıkhi hüküm verilmez.
- Her iddia web'de doğrulanır; kaynaklar arasında tutarsız rakam verilmez. Kaynaklar `stories/<ad>/SCRIPT.md`'ye yazılır.

## Metin
- 80-100 kelime (Türkçe 2,4-2,9 kelime/sn → 30-40 sn). Kanca ilk cümlede; "Bakın," dönüşü; itiraz eden/gülen biri; 2-3 adım;
  gündelik benzetme; tek satırlık son. Liste videolarında: kanca + sırayla maddeler (her madde bir set/çekim) + sürpriz son madde.
- AI Studio stil talimatı (kullanıcıya metinle birlikte ver):
  "Türkçe oku. Merak uyandıran, sıcak bir hikâye anlatıcısı gibi, tempolu konuş. Tırnak içindeki cümleyi alaycı, gülen bir sesle
  söyle. Son cümleyi biraz yavaş ve vurgulu söyle." Ses: kullanıcının ilk seçtiği sesle aynı kalsın.

## Kurulum (her yeni oturumda)
```bash
cd /home/claude/video-atolyesi-yayin/yumurta/engine && npm install --no-audit --no-fund
export CHROME_PATH=$(ls /opt/pw-browsers/chromium-*/chrome-linux64/chrome | head -1)   # render.mjs/faces.mjs zaten --no-sandbox ile açar
```
Python: numpy yeterli (torch/whisper GEREKMEZ, indirilemiyor).

## Ses → kelime saatleri
```bash
S=stories/<ad>/voice ; cp <yüklenen.wav> $S/raw.wav ; metni $S/script.txt'ye yaz (seslendirilen metnin AYNISI)
python3 tools/hizala.py $S/raw.wav $S/script.txt $S/raw_words.json
python3 tools/bosluk_kes.py $S/raw.wav $S/raw_words.json /tmp/t.wav 1.0     # boşluksuz uzunluğu gör
python3 tools/bosluk_kes.py $S/raw.wav $S/raw_words.json $S/voice.wav <tempo> # tempo: kelime/2,7 sn'ye indirecek değer (1.05-1.3)
python3 tools/hizala.py $S/voice.wav $S/script.txt $S/words.json 0.07
python3 tools/zarf.py $S/voice.wav $S/env.json
```
`hizala.py` sessizlik + hece sayısıyla hizalar (Whisper yok). Çıktıdaki ifade blokları noktalama ile örtüşmeli; değilse metin
ile ses farklıdır (kullanıcı farklı okumuş olabilir) → script.txt'yi duyulan metne göre düzelt.

## Hikâye dosyası (`stories/<ad>/story.js`)
`stories/sadaka-tasi/story.js`'yi kopyala ve konuya göre setleri/karakterleri değiştir. Öğrenilen dersler:
- Dikey kadraj DAR: 3-4 m'deki karakter için yatay görüş ±1,5 m. İki karakter aynı karede ise aralarını ≤ 2,4 m tut; yürüyerek
  giren karakteri kadrajın kenarından başlat (kameranın dışından değil).
- Kafa kadrajın %35-60 yüksekliğinde olsun (altyazı %70'te): `look` hedefini kafa yüksekliğine (~1,45-1,55 m) koy.
- Yakın çekimde şapka/sarık kesilmesin: kamera kafadan ≥ 1,8 m uzakta, fov 44-50.
- 3B el (Arm3D) bir nesneye uzanıyorsa karakteri nesnenin YANINA koy (önüne değil), yoksa kol kartın arkasında kalır.
- Bir eylem (para bırakma/alma) yakın çekim geçişi sırasında olmasın; geçiş eylemden SONRA başlasın.
- Fener/kandil anahtar ışığı: `kandil({ light: 3-4, range: 8, decay: 1.5, halo: .3 })`; daha güçlüsü duvarı sarıya yakar.
- Kelime arama: `W('bir')` ilk "bir"i bulur; benzersiz komşu kelimeye bağlan (`W('yabancı')`). Tekrarlayan kelimede `W('veren', 2)`.
- Karakter eklemeleri (engine/src/toon.js): şapkalar `sarik`, `sarik-big`, `kulah`, `cook`, `sapka` (geniş kenarlı), `fes`;
  `patches: true` (yamalı giysi); eldeki eşyalar `kese`, `coins`, `bread`, `scroll`, `pen`, `spoon`, `brush`, `trowel`, `lantern`.
  Koyu sakal + bıyık yakın çekimde "ikinci ağız" gibi okunur; ya açık renk sakal ya yalnız bıyık.
- Kontrol: `node render.mjs <ad> --stills=<her vuruştan bir sn> --scale=0.5 --cols=5` → kareye Read ile bak, düzelt, tekrarla.

## Ses miksi — her videoda FARKLI müzik
`stories/sadaka-tasi/audio/mix_sadaka.py`'yi `stories/<ad>/audio/mix_<ad>.py` olarak kopyala ve PARTİSYONU değiştir:
ton/makam, tempo, ana enstrüman (sentez), ritim kalıbı, bitiş. Kullanılan müzikler panelde `auto/state.yumurta.musicUsed`
listesinde; son 5'inden farklı olmalı. Efekt türlerini (cue type) story.js'deki CUES ile eşle.
```bash
node render.mjs <ad> --cues && python3 ../stories/<ad>/audio/mix_<ad>.py ../stories/<ad>
```

## Render ve teslim
```bash
nohup node render.mjs <ad> > /tmp/render.log 2>&1 &      # 33 sn ≈ 35-40 dk (2 çekirdek, GPU yok)
ffmpeg -i stories/<ad>/out/<ad>.mp4 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -movflags +faststart \
  -af "alimiter=limit=0.85:level=false" -c:a aac -b:a 192k stories/<ad>/out/<Ad>.mp4
```
Kontrol: 15 karelik kolaj + bir geçişin 8 ardışık karesi (Read ile), ffprobe süre. Sonra: panel asset + `videos/<tarih>-<ad>.mp4`
olarak depoya push (yayın günü yayın adımı bu dosyayı kullanır).
