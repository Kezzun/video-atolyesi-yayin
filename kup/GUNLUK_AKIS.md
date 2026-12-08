# Küp kafa stili: üretim rehberi (Video Atölyesi)

8 Aralık 2026 kullanıcı kararı: **yumurta kafa İPTAL**, yerine bu stil. Kanal sırası: küp kafa ↔ silüet (2 günde bir).
Referans: kullanıcının beğendiği ilk video `videos/2026-12-03-balik-yagi.mp4` (kodu `stories/balik-yagi/`).
Örnek motorla yapılmış video: `stories/tahtaya-kalkmak/` (19 sn).

## Stil (değişmez)
- "Herkesin yaşadığı an" meme'i: üstte sabit 2 satırlık beyaz başlık, siyah kontur ("Annen zorla / balık yağı içirdiğinde").
  Başlık hep "… dediğinde / …-dığında / …-ken" kalıbında, Türkiye'de herkesin tanıdığı gündelik bir an.
- Düz 2B, blok (küp) kafalı yuvarlak köşeli karakterler. Ana karakter HER VİDEODA AYNI: kahverengi diken saç, turuncu
  kapüşonlu, lacivert pantolon (`kupkafa.HERO`). Yan karakterler (anne, öğretmen, kurye…) `char(..., hair=, top=, hair_style=,
  glasses=, mustache=)` ile; telifli/marka karakter YOK (Roblox vb. yok).
- 1-2 sn'lik kesmeler, her kesmede hafif zoom (motor yapar). Abartılı yüz ifadeleri (`EXPRS`), büyük konturlu efekt yazıları
  (EYVAH!, GÜM!, HAYIIR!), konuşma balonları. Şok/sevinç anlarında ışın arka planı (`burst_bg`) + hız çizgileri.
- **Dış ses / seslendirme YOK.** Yalnız müzik + efekt sesleri (sentez, `engine/ses.py`). Kullanıcıdan ses beklenmez.
- Kurgu: kurulum (an gelir) → şok → 2-3 komik deneme/çaba → kısa umut/rahatlama → TERS KÖŞE → final şok yüzü + dun-dun-dunnn
  (başa saran döngü hissi). Süre 15-25 sn. Dikey 1080×1920, 30 fps.

## Konu
- Panel `auto/state.kup.topicPool` (ya da aynı ruhta yeni bir an; `topicsUsed`'da olmayan). Aile, okul, iş, trafik, bayram,
  telefon, yemek… Kimseyi aşağılamayan, siyaset/din/milliyet şakası olmayan, çocuklara da uygun mizah.
- Yayından 1 gün önce (metin günü) video tamamen otomatik üretilir; kullanıcıya önizleme gönderilir.

## Üretim
```bash
cd /home/claude/video-atolyesi-yayin/kup/stories && mkdir <slug> && cp tahtaya-kalkmak/{render.py,music.py} <slug>/   # şablon
```
1. `render.py`: TOP (2 satır), setler (PIL ile düz renk arka planlar), prop sprite'ları (`sprite(w,h,k,draw)`), çekim fonksiyonları
   `shot_x(t, d) -> RGBA`, `SHOTS=[(süre, fn), ...]`. Setler/proplar konuya göre YENİ çizilir; motoru kopyalayıp değiştirme,
   eksik ifade/poz gerekiyorsa `engine/kupkafa.py`'ye ekle.
2. Kontrol kareleri: `mkdir -p kontrol && cd kontrol && python3 ../render.py stills` (her kesmenin 0,6. sn'si; ya da zamanları
   ver) → kareleri bir sayfaya birleştirip Read ile BAK. Yazı başlıkla/ekran kenarıyla çakışmasın, karakter kırpılmasın,
   balon kuyruğu konuşanı göstersin. Düzelt, tekrar bak.
3. `music.py`: kesme zamanlarına (stills çıktısındaki "kesmeler") oturan müzik + efektler. **Her videoda FARKLI müzik**:
   panel `kup.musicUsed` + `siluet.musicUsed` son 5'inden farklı ton/tempo/enstrüman/ritim (`musicMenu` fikir listesi).
   `python3 music.py muzik.wav`
4. Render: `python3 render.py /tmp/x.mp4 muzik.wav` (motor sesi -14 LUFS'a normalize eder; ~10-30 sn sürer).
5. Son kontrol: 15 karelik tile sayfası (`ffmpeg -vf "fps=15/<süre>,scale=216:-1,tile=8x2"`) Read ile; `ffprobe` süre,
   1080×1920, h264 + aac; `volumedetect` ortalama ≈ -16 dB.
6. Yayın: `videos/<P>-<slug>.mp4` commit + push; panel asset yükle; job `tamam`. Başlık: TOP cümlesi + 1-2 emoji.
   Açıklama: başlık + 1 satır merak cümlesi (sonu söyleme) + "… arkadaşını etiketle 👇" + 6-8 hashtag
   (#komik #mizah #animasyon #reelsturkiye #keşfet + konuya özel).
