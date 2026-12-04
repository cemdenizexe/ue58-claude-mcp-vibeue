🇹🇷 **Türkçe** · 🇬🇧 [English](SETUP.en.md)

# Unreal Engine 5.8 × Claude (MCP + VibeUE) — Taşınabilir Kurulum Rehberi

> **Bu nedir:** kurulumu kullanıcının kendi bilgisayarında yapacak bir **Claude ajanının**
> (Claude Code ya da Cowork) **okuması için yazılmış**, makineden bağımsız bir kurulum rehberi.
> Gerçek bir kurulumda karşılaşılan bütün tuzakları içerir; aynı saatleri kaybetmezsin.
>
> **Nasıl kullanılır:** dosya sistemi/terminal erişimi olan bir Claude ajanı aç, ona bu dosyayı
> göster ve şunu söyle: *"Bu rehberi takip ederek makineme UE 5.8 + Claude MCP + VibeUE kur.
> Yollarımı tespit et, bir sonraki faza geçmeden önce her fazı doğrula ve arayüzde bir işlem ya da
> ücretli hesap girişi gerekirse dur ve bana sor."*
>
> Platform: öncelikle Windows (yollar/komutlar). macOS/Linux'ta farklı olan yerler not edildi.
> Komutlar ve kod içindeki yorumlar İngilizce bırakıldı.

---

## 0. Yığın (her parça neden var)

| Parça | Görevi | Nereden gelir |
|---|---|---|
| **UE 5.8 yerleşik MCP** (`ModelContextProtocol` + `AllToolsets` + `ToolsetRegistry`) | Editör içinde `127.0.0.1:8000/mcp` üzerinde MCP sunucusu; ~52 tipli araç seti (Actor, Scene, PCG, Niagara, Anim…) | Motorun kendisi (indirme yok) |
| **VibeUE** (eklenti) | `execute_python_code` (serbest `unreal.*`), GLB import, arazi, ses, StateTree, derin materyal/graph ekler → ~30 araç seti daha | GitHub (MIT, ücretsiz) |
| **Claude Code** | Sunucuya bağlanıp editörü yöneten ajan | Yerel (native) yükleyici |
| **CLAUDE.md / AGENTS.md** | Ajanın otomatik okuduğu kullanım kılavuzu | top3d.ai |

Ajanın çalışırken uyması gereken kural: **önce yerleşik araçlar; VibeUE'ye (Python) sadece
yerleşik araçların yapamadığı işler için geç** (GLB import, serbest Python, derin graph düzenlemeleri).

---

## 1. Ön koşullar ve resmî linkler

| İhtiyaç | Link | Notlar |
|---|---|---|
| Unreal Engine **5.8** | https://www.unrealengine.com/en-US/download (Epic Games Launcher / Fab üzerinden) | Yerleşik MCP içinde gelir; ek bir şey indirmek gerekmez |
| **Claude Code** | Windows: `irm https://claude.ai/install.ps1 \| iex` · macOS/Linux: `curl -fsSL https://claude.ai/install.sh \| bash` · ya da `winget install Anthropic.ClaudeCode` | Önerilen yöntem yerel yükleyici (npm yolu artık önerilmiyor). **Ücretli** bir plan (Pro/Max/Team/Enterprise) ya da bir Console API anahtarı gerekir. Doküman: https://code.claude.com/docs/en/setup |
| **Git for Windows** | https://git-scm.com/download/win | VibeUE'yi klonlamak ve Claude Code'un Bash aracı için gerekli |
| **Node.js LTS** (isteğe bağlı) | https://nodejs.org | Sadece npm ile kuruyorsan; yerel yükleyici gerektirmez |
| **Visual Studio 2022** (+ C++) | https://visualstudio.microsoft.com/downloads/ | **VibeUE'yi derlemek** için gerekli. **17.14+** ve **yasaklı olmayan bir MSVC toolset'i** olmalı — bkz. Faz A |
| **VibeUE** eklentisi | https://github.com/kevinpbuckley/VibeUE (`5-8` dalı) · bilgi: https://www.vibeue.com/v5-8 | MIT, açık kaynak, lisans anahtarı yok |
| **CLAUDE.md / AGENTS.md** kılavuzu | https://www.top3d.ai/learn/unreal-engine-5-8-mcp (dosyalar `.../CLAUDE.md` ve `.../AGENTS.md` adreslerinde) | Proje köküne koy |

---

## 2. Altın kurallar (kaybedilen zamanın %90'ını bunlar önler)

1. **BOŞLUK İÇERMEYEN bir proje yolu seç** (ör. `D:\UnrealProjects\MCP_Test`; `MCP_Test 5.8` değil). Boşluklar başlatma argümanlarını ve `-Project=` ayrıştırmasını bozar, aynı projenin kopyalarıyla karışıklık yaratır. Boşluk kaçınılmazsa **her komuttaki her yolu tırnak içine al**.
2. **VibeUE'yi derlemeden ÖNCE MSVC toolchain'ini kontrol et** (Faz A). UE 5.8 **MSVC 14.40.0–14.43.99999 sürümlerini yasaklar** ve **14.50.35717**'yi tercih eder. Eski bir VS 2022 (17.13 ya da öncesi) sadece yasaklı/eski toolset'lerle gelir → derleme anlaşılmaz bir *"could not be compiled"* hatasıyla başarısız olur. Toolchain'i sonra değil, önce düzelt.
3. **Editörü PowerShell `Start-Process` ile değil `cmd /c start` ile başlat** — Start-Process tırnaklı ve boşluklu argümanları bozar (Project Browser'a düşersin ya da `-Project` bozulur).
4. **C++ eklentisini motorla gelen dotnet + `UnrealBuildTool.dll` ile** ya da editörün "eksik modülleri yeniden derle" uyarısıyla derle — mümkünse `Build.bat` ile **asla** derleme (kilit dosyası ve sistemde eksik .NET runtime'ı takılmalara yol açar). Bkz. Faz C.
5. Claude Code ile yönetirken: `call_tool`'un iç alanının adı **`arguments`**'tır, `parameters` değil. **Her seferinde tek araç çağrısı** (sunucu game thread üzerinde tek iş parçacıklı çalışır). Her MCP çağrısı kendi kısa ömürlü HTTP bağlantısını açar (SSE `keep-alive: timeout=15s`).

---

## 3. Faz A — Ortam ön kontrolü (önce toolchain'i tespit et ve düzelt)

**Ajan: başka hiçbir şey yapmadan önce bu tespitleri çalıştır ve RAPORLA.**

### A1 — UE 5.8 kurulumunu bul (yolu koda gömme)
```powershell
# Registry (most reliable), then LauncherInstalled.dat, then common dirs
Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.8' -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty InstalledDirectory
Get-Content 'C:\ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat' -ErrorAction SilentlyContinue
# Fallback: scan drives for Engine\Binaries\Win64\UnrealEditor.exe under an UE_5.8-like folder
```
`…\Engine\Binaries\Win64\UnrealEditor.exe` dosyasının var olduğunu ve `…\Engine\Build\Build.version` içinde `"MinorVersion": 8` yazdığını doğrula. **Gerçek motor kökünü not et** (yükleyiciler bazen bir seviye daha iç içe kurar, ör. `…\UE_5.8\UE_5.8`).

### A2 — Claude Code, Git ve Node'u doğrula
```powershell
claude --version   # if missing, install per section 1 (native installer). Then: claude doctor
git --version
node --version     # only needed for npm path
```

### A3 — MSVC toolchain kapısı (asıl önemli olan)
```powershell
# Find VS 2022 and list installed MSVC toolsets
& 'C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe' -all -products Microsoft.VisualStudio.Product.Community -property installationVersion
Get-ChildItem 'C:\Program Files\Microsoft Visual Studio\2022\*\VC\Tools\MSVC' -Directory | Select-Object -ExpandProperty Name
```
**Karar:**
- Herhangi bir toolset **≥ 14.44** ise (ideali **14.50.35717**) → tamam, devam et.
- Sadece **14.38** ve/veya **14.40–14.43** aralığında bir şey görüyorsan → **YASAKLI/yetersiz.** Visual Studio 2022'yi **17.14+** sürümüne güncelle (14.50'yi getirir):
  - **Bunu kullanıcının çalıştırmasını iste** (UAC gerekir; sessiz `--passive` modunun çöktüğü biliniyor — arayüzü kullan): **Başlat → "Visual Studio Installer" → Community kartında Update**. Update görünmüyorsa **Modify → Individual components → "MSVC v143 - VS 2022 C++ x64/x86 build tools (Latest)"** → Install.
  - Devam etmeden önce ≥14.44 olduğunu doğrulamak için A3'ü tekrar çalıştır.

> A3'ü atlama. VibeUE'yi 14.38 ya da yasaklı toolchain'lerle derlemeye çalışmak en büyük zaman kaybıdır.

---

## 4. Faz B — Proje + yerleşik MCP

### B1 — Boşluksuz bir proje oluştur/seç
- En kolayı: UE'de boşluksuz bir yolda (ör. `D:\UnrealProjects\MCP_Test`) boş bir **Blueprint** projesi oluştur.
- Ya da o yolda minimal bir `.uproject` (sadece Blueprint) hazırla:
```json
{
  "FileVersion": 3,
  "EngineAssociation": "5.8",
  "Plugins": [
    { "Name": "ModelContextProtocol", "Enabled": true },
    { "Name": "AllToolsets",          "Enabled": true },
    { "Name": "ToolsetRegistry",      "Enabled": true }
  ]
}
```

### B2 — İstemci ayarı + kılavuz proje kökünde
```powershell
# Download the operating playbook the agent will read
Invoke-WebRequest 'https://www.top3d.ai/learn/unreal-engine-5-8-mcp/CLAUDE.md'  -OutFile '<PROJECT>\CLAUDE.md'
Invoke-WebRequest 'https://www.top3d.ai/learn/unreal-engine-5-8-mcp/AGENTS.md'  -OutFile '<PROJECT>\AGENTS.md'
```
`.mcp.json` (proje kökü) — Claude Code'u editör içindeki sunucuya yönlendirir:
```json
{ "mcpServers": { "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" } } }
```
(Alternatif olarak editör açıldıktan sonra konsolunda `ModelContextProtocol.GenerateClientConfig ClaudeCode` çalıştırarak `.mcp.json` dosyasını yazdırabilirsin.)

### B3 — Başlat + sunucuyu çalıştır (doğru başlatma yöntemi)
```powershell
# Use cmd start (handles paths safely). Flag auto-starts the MCP server on load:
cmd /c start "" "<ENGINE>\Engine\Binaries\Win64\UnrealEditor.exe" "<PROJECT>\<Name>.uproject" -ModelContextProtocolStartServer
```
- İlk yüklemede çıkan **"experimental plugin"** uyarılarını kabul et (**Yes**).
- **"Select Unreal Engine Version"** penceresi çıkarsa **"Binary build at <UE 5.8 yolun>"** seçeneğini seç (eski bir sürümü değil).
- Kalıcı yap: **Editor Preferences → Model Context Protocol → Auto Start Server**.
- Bir shell'den doğrula:
```powershell
(Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Measure-Object).Count  # expect 1
```

**Kontrol noktası:** VibeUE'yi eklemeden önce Claude Code'u şimdi bağla ve yerleşik araçların çalıştığını doğrula (Faz D testi, sadece yerleşik kısım). Önce yerleşik araçlarla başlamak sorunları ayrıştırır.

---

## 5. Faz C — VibeUE (klonla + güvenilir yoldan derle)

### C1 — Projenin Plugins klasörüne klonla
```powershell
New-Item -ItemType Directory -Force -Path '<PROJECT>\Plugins' | Out-Null
git clone -b 5-8 https://github.com/kevinpbuckley/VibeUE.git '<PROJECT>\Plugins\VibeUE'
```
VibeUE'yi `.uproject` içindeki Plugins dizisine ekle: `{ "Name": "VibeUE", "Enabled": true }`.

### C2 — C++ modülünü derle — **Build.bat'ten kaçın**
Önce editörü kapat. İki güvenilir yöntem var; ajanlar için ilki tercih edilir:

**Yöntem 1 (script ile, Build.bat kilidi yok, sistem .NET'ine bağımlılık yok):** UBT'yi doğrudan çalıştırmak için motorla *birlikte gelen* dotnet'i kullan.
```powershell
$engine  = '<ENGINE>'
$dotnet  = Get-ChildItem "$engine\Engine\Binaries\ThirdParty\DotNet" -Recurse -Filter dotnet.exe |
           Where-Object { $_.FullName -match 'win-x64' } | Select-Object -First 1 -ExpandProperty FullName
$ubt     = "$engine\Engine\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll"
$project = '<PROJECT>\<Name>.uproject'
# Single QUOTED argument line (spaces in path must be quoted or the -Project arg splits):
$argline = '"' + $ubt + '" <Name>Editor Win64 Development -Project="' + $project + '" -waitmutex'
Start-Process -FilePath $dotnet -ArgumentList $argline -RedirectStandardOutput '<PROJECT>\build.log' -RedirectStandardError '<PROJECT>\build.err' -PassThru -Wait
Get-Content '<PROJECT>\build.log' -Tail 10   # expect "Result: Succeeded"
```
`UnrealBuildTool.exe`'yi doğrudan **çağırma** — tek başına çalışan exe, büyük ihtimalle sende olmayan bir sistem .NET runtime'ı ister; yukarıdaki **motorla gelen** dotnet doğru runtime'ı içerir.

**Yöntem 2 (arayüz, insanlar için en basiti):** projeyi aç; UE eksik modülü fark eder ve *"…rebuild VibeUE now?"* diye sorar → **Yes**. Motorun kendi toolchain'ini kullanır; Build.bat kilidi olmaz.

**`Build.bat is already running, waiting…` mesajını görürsen (eskimiş kilit):** zorla kapatılmış bir derlemeden kalmıştır. Temizle:
```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'BatchFiles\\Build.bat' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Get-ChildItem $env:TEMP -Filter '*Build.bat.lock' | Remove-Item -Force
```

### C3 — DLL'i doğrula, sonra yeniden başlat
```powershell
Test-Path '<PROJECT>\Plugins\VibeUE\Binaries\Win64\UnrealEditor-VibeUE.dll'   # expect True
```
B3'teki `cmd /c start` satırıyla yeniden başlat. DLL varken yeniden derleme uyarısı çıkmaz.

---

## 6. Faz D — Claude Code'u bağla + doğrula

```powershell
cd "<PROJECT>"
claude
```
İlk çalıştırmada `unreal-mcp` sunucusunu onaylaman istenebilir → onayla. Sonra şunu yapıştır:
```
"unreal-mcp" MCP sunucusu (127.0.0.1:8000) üzerinden Unreal Engine 5.8'e bağlısın, tool-search modundasın
(list_toolsets / describe_toolset / call_tool). Her seferinde tek araç çağrısı; `parameters` DEĞİL `arguments` alanını kullan.

1. list_toolsets — ~82 araç seti olduğunu ve VibeUE.* servislerinin bulunduğunu doğrula.
2. Yerleşik: (0,0,0)'da bir küp oluştur, adını "SetupCheck" koy, (0,0,200)'e taşı, transform'u geri oku.
3. VibeUE: execute_python_code → import unreal; print(unreal.SystemLibrary.get_engine_version())
4. CaptureViewport ve raporla: bağlantı tamam mı? yerleşik araçlar tamam mı? VibeUE Python tamam mı?
```
Başarı = ~82 araç seti, viewport'ta görünen bir küp, dönen motor sürümü `5.8.0-…Release-5.8`.

---

## 7. Tuzak → önlem (hızlı başvuru)

| Belirti | Kök neden | Önlem / çözüm |
|---|---|---|
| `"<Project> could not be compiled"` | MSVC 14.38/yasaklı (14.40–14.43); ≥14.44/14.50 gerekli | **Önce Faz A3** — VS'yi 17.14+ sürümüne güncelle |
| VS Installer `--passive` ile çöküyor (exit -2146233036) | Sessiz mod yükleyici hatası | **Arayüzden** Installer → Update kullan |
| Sonsuza kadar `Build.bat is already running, waiting…` | Kapatılmış bir derlemeden kalan eski kilit + sahipsiz Build.bat | Motorla gelen dotnet ile derle (C2 Y1); ya da kilidi temizle (C2) |
| `UnrealBuildTool.exe: install .NET 10` | Tek başına UBT sistem .NET'i ister | **Motorla gelen** dotnet'i kullan (C2 Y1) |
| `Unable to find project file based on argument …` | Boşluklu `-Project=` yolu bölünüyor | Yolu **tırnak** içine al; daha iyisi: **boşluksuz proje yolu** |
| Editör proje yerine **Project Browser**'ı açıyor | `Start-Process` argümanları bozuyor | **`cmd /c start`** ile başlat (B3) |
| "Select Unreal Engine Version" (5.7 / binary build) | `.uproject` motor ilişkisi bir GUID | **"Binary build at <UE 5.8>"** seç |
| Araç çağrısı `"params is empty"` döndürüyor | Yanlış alan adı | `parameters` değil **`arguments`** kullan |
| `list_toolsets` çok küçük görünüyor (3 araç) | Tool-search modu | Normal — gerçek araçlar `call_tool` arkasında |
| Sadece PCG araç seti var; actor/scene yok | `AllToolsets` kapalı | `.uproject` içinde `AllToolsets`'i aç, yeniden başlat |
| Yeni eklenen araç görünmüyor | Live Coding yaymıyor | `ModelContextProtocol.RefreshTools`; yeni bir UFUNCTION ise yeniden başlat |
| Viewport kamerası kayıyor / kontrol edilemiyor (menüler kayıyor) | Analog çubuğu kayan bağlı/emüle edilmiş bir **oyun kumandası** (ör. Steam Input + ViGEmBus) — MCP ile ilgisi yok | Kumandayı çıkar, Steam'den çık; sonra takılı kalan girdiyi temizlemek için **editörü yeniden başlat** |

---

## 8. Kullanılan yer tutucular

- `<ENGINE>` — UE 5.8 motor kökü (ör. `D:\UE_5.8` ya da A1'in `…\Engine\Binaries\Win64\UnrealEditor.exe` dosyasını bulduğu yer).
- `<PROJECT>` — proje klasörün, **boşluksuz** olması önerilir.
- `<Name>` — proje adı (`.uproject`'in temel adı; derleme hedefi `<Name>Editor`).

**Ajana hatırlatma:** her yer tutucunun gerçek değerini tespit et, bir sonrakine geçmeden önce her
fazın kontrol noktasını doğrula ve UAC onayı, ücretli hesap girişi ya da arayüzde tıklama gerektiren
her adımda durup kullanıcıya sor.
