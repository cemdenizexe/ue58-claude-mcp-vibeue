🇹🇷 **Türkçe** · 🇬🇧 [English](USAGE.en.md)

# Claude Code ile Unreal Engine 5.8'i Yönetmek

[`SETUP.md`](SETUP.md) için pratik bir tamamlayıcı: zihinsel model, can yakan noktalar ve
kopyala-yapıştır bir prompt kütüphanesi. İstersen proje kökünde `CLAUDE.md`'nin yanına koy — ajan
bunu bağlam olarak okur. Prompt'ların İngilizce sürümleri [`USAGE.en.md`](USAGE.en.md) içinde.

---

## 1. Zihinsel model

- Editörün içinde `http://127.0.0.1:8000/mcp` adresinde bir **MCP sunucusu** çalışır.
- Claude Code ona proje kökündeki **`.mcp.json`** üzerinden bağlanır.
- Sunucu **tool-search modundadır**: sadece 3 meta-araç açar —
  `list_toolsets`, `describe_toolset`, `call_tool`. Gerçek araçlara (VibeUE ile ~82) `call_tool`
  üzerinden ulaşılır.
- **Yerleşik ve VibeUE araç setleri tek bir listede birleşir.** "Hangi eklenti" diye düşünme; doğru
  aracı ajan seçer. Kural: **önce yerleşik, VibeUE (Python) sadece yerleşik yapamadığında.**

---

## 2. Bir oturum başlat

```bash
# 1) Open the editor (server auto-starts if Auto Start Server is on; otherwise run
#    ModelContextProtocol.StartServer in the editor console).
# 2) From the project root:
cd <PROJECT>
claude
# 3) First message:
"MCP bağlantısını kontrol et ve list_toolsets çalıştır"
```
Bağlantı koparsa editör konsolunda `ModelContextProtocol.RefreshTools` çalıştır, sonra Claude
Code'da tekrar `list_toolsets` iste.

---

## 3. Can yakacak noktalar

- **`parameters` değil, `arguments`.** `call_tool`'un iç argüman alanının adı `arguments`'tır.
  `parameters` gönderirsen sunucu sessizce **"params is empty"** der ve hiçbir şey yapmaz.
- **Her seferinde tek araç çağrısı.** Sunucu game thread üzerinde sırayla çalışır; çağrıları asla üst
  üste gönderme. İyi bir kalıcı talimat: *"her seferinde tek araç çağrısı."*
- **Yeni UFUNCTION aracı ⇒ editörü yeniden başlat.** Live Coding yeni eklenen araçları yaymaz.
- **Görsel karar insanındır.** Ajanın kendi ekran görüntüsünden "doğru görünüyor mu" diye kendini
  doğrulamasına izin verme; `CaptureViewport` yapsın, kararı **sen** ver.
- **GLB import** yerleşik araçlarda yok — VibeUE Python'u (Interchange) kullan ve **ağır importları
  bir post-tick callback'e ertele**, yoksa çökebilir.
- **Düzenleme anında `new_level`** `execute_python_code` içinde senkron çalıştırılırsa çökebilir —
  açık bir level'da çalış ya da bir tick'e ertele.
- **Çağrı başına HTTP bağlantısı.** SSE cevapları `keep-alive: timeout=15s` kullanır; her MCP çağrısı
  kendi kısa bağlantısını açmalı ve `data:` satırını okuduktan sonra kapatmalı.

---

## 4. Prompt kütüphanesi (kopyala-yapıştır)

### Seviye 0 — bağlan ve keşfet
```
MCP bağlantısını kontrol et. list_toolsets çağır ve araç seti ailelerini göster.
Sonra actor ve scene araç setlerinde describe_toolset çağır ki araçlarını göreyim.
```

### Seviye 1 — temel sahne (yerleşik, güvenli alan)
```
Mevcut level'da, her seferinde tek araç çağrısıyla (`parameters` değil `arguments` alanını kullan):
- Orijinde ~20x20 m bir zemin düzlemi oluştur.
- Orijin etrafında yarıçapı 300 olan bir çembere eşit aralıklarla 6 küp yerleştir.
- (0,0,450)'ye bir Point Light ve ikindi saatine göre açılı bir Directional Light ekle.
- Sonra CaptureViewport yap ve kareyi bana göster.
```

### Seviye 2 — materyal ve ışık
```
Basit, çimen yeşili bir materyal oluştur ve zemine ata.
Temel bir dış mekân görünümü kur (gökyüzü + ufkun ~15° üstünde directional güneş).
Pozlama kilitli görünüyorsa (kahverengi/patlamış), auto-exposure'ın kilidini aç (HISTOGRAM, min<max).
Viewport'u yakala ve devam etmeden önce görünümün doğru olup olmadığını bana sor.
```

### Seviye 3 — VibeUE / Python (yerleşik araçların bittiği yer)
```
execute_python_code (VibeUE) kullanarak:
1) unreal.SystemLibrary.get_engine_version() değerini yazdır
2) level'daki bütün StaticMeshActor'ları dünya konumlarıyla listele
Script'e şununla başla: import warnings; warnings.simplefilter("ignore")
ve her adımdan sonra print() kullan (hata olursa çıktı yutulur).
```

### Seviye 4 — GLB import (VibeUE'nin öne çıkan özelliği)
```
<ASSET_DIR> içinde .glb dosyalarım var. VibeUE kullanarak onları /Game/Imported içine import et.
Unutma: yerleşik MCP GLB import edemez — VibeUE Python Interchange kullan ve importu
bir post-tick callback'e ERTELE (ağır task-graph işlemi senkron çalışırsa çöker).
Import'tan sonra her birinden birini orijinin yakınına yerleştir ve CaptureViewport yap.
```

### Seviye 5 — PCG prosedürel (asıl güç)
```
Önce PCG skill'ini yükle (AgentSkillToolset: ListSkills sonra PCG tarifi için GetSkills). Sonra:
- Bir landscape oluştur ve çimen materyalini ata.
- Spline ile yönetilen bir yol ekle; spline'ı pointer ile değil TAG İLE oku (Get Spline Data).
- Yol boyunca ev blokajlarını, spline graph'ına birleştirilmiş bir subgraph olarak dağıt;
  yolun üstüne hiçbir şey çıkmasın diye bir boşluk (clearance) filtresi kullan.
Bir sonrakine geçmeden önce her katmanı programatik olarak doğrula (sayılar, Z≈0), sonra göz kontrolü için bana sor.
```

### Çalışma deseni (karmaşık işler)
```
Bu sırayla çalış ve çalışan her adımdan sonra commit at (git):
1) planla, 2) katmanı kur, 3) programatik olarak doğrula, 4) yakala + bana sor, 5) sonraki katman.
Önce yerleşik araçlar; VibeUE'ye sadece Python/GLB/derin graph için geç.
Araç çağrılarını asla üst üste gönderme.
```

---

## 5. "Bitti, doğrulandı demek"

- **Programatik kontroller ajanın işidir:** aktör sayıları, transform'u geri okuma, node parametre
  override'ları, instance konumları. Bunları yapsın ve bunlara güven.
- **Görsel kararlar insanındır:** renk, z-fighting, kompozisyon, "yol spline'ı takip ediyor mu."
  Bir ekran görüntüsü al ve sor.

---

## 6. Hızlı teşhis

| Sorun | Kontrol et / yap |
|---|---|
| `list_toolsets` kısa görünüyor | Normal — tool-search modu; araçlar `call_tool` arkasında |
| Sadece PCG araç seti, actor/scene yok | `.uproject` içinde `AllToolsets` kapalı → aç, yeniden başlat |
| "params is empty" | `parameters` değil `arguments` kullan |
| Yeni araç görünmüyor | `ModelContextProtocol.RefreshTools`; yeni bir UFUNCTION eklendiyse yeniden başlat |
| Bağlantı koptu | Editör açık mı? 8000 portu dinliyor mu? `claude` proje kökünden mi başlatıldı? |
| `execute_python_code` yok | VibeUE derlenmemiş/etkin değil — çıplak yerleşik sunucu |
| Editör çöktü | Crash reporter'ı ve donmuş editörü kapat, yeniden başlat (~1–2 dk), yeniden bağlan |
| Viewport kamerası kayıyor, menüler kayıyor ama yazmak sorunsuz | Analog çubuğu kayan bağlı/emüle edilmiş bir **oyun kumandası** — çıkar / Steam'den çık, sonra editörü yeniden başlat |

---

*Kurulum ve tuzak→önlem kataloğunun tamamı için [`SETUP.md`](SETUP.md) dosyasına bak.*
