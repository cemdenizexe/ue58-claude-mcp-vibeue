<div align="center">

<img src="assets/banner.svg" alt="Node grafiği: Claude Code → MCP Server (127.0.0.1:8000/mcp) → Unreal Editor 5.8, VibeUE Python ekliyor" width="100%">

# Unreal Engine 5.8 × Claude — MCP + VibeUE Kurulumu

![UE](https://img.shields.io/badge/Unreal_Engine-5.8-a33a2b?style=flat-square&labelColor=1d1d1d)
![MCP](https://img.shields.io/badge/MCP-yerle%C5%9Fik_sunucu-0f8f8a?style=flat-square&labelColor=1d1d1d)
![agent](https://img.shields.io/badge/ajan-Claude_Code-3b5bdb?style=flat-square&labelColor=1d1d1d)
![plugin](https://img.shields.io/badge/eklenti-VibeUE-2f8a3a?style=flat-square&labelColor=1d1d1d)
![runbook](https://img.shields.io/badge/rehber-ajan_okuyabilir-d8d8d8?style=flat-square&labelColor=1d1d1d)
![license](https://img.shields.io/badge/dok%C3%BCman-MIT-9a9a9a?style=flat-square&labelColor=1d1d1d)

[Yığın](#yığın) · [Hızlı başlangıç](#hızlı-başlangıç) · [Gereksinimler](#gereksinimler) · [SETUP.md](SETUP.md) · [USAGE.md](USAGE.md)

🇹🇷 **Türkçe** · 🇬🇧 [English](README.en.md)

</div>


Bir Claude ajanını (Claude Code) motorun yerleşik **Model Context Protocol (MCP)** sunucusu
üzerinden **Unreal Engine 5.8**'e bağla ve **VibeUE** eklentisiyle güçlendir — böylece ajan doğal
dille aktör oluşturabilir, ışık kurabilir, materyal düzenleyebilir, PCG/Niagara'yı yönetebilir ve
istediğin `unreal.*` Python kodunu çalıştırabilir.

Bu repo, **ajanın okuması için yazılmış, makineden bağımsız bir kurulum rehberi**. Ajanına
[`SETUP.md`](SETUP.md) dosyasını göster, kendi yollarını tespit etsin; bütün kurulumu adım adım
yürütür — yaygın tuzakların hepsi önceden ele alınmış, saatlerini onlara kaptırmazsın.

> Anthropic ya da Epic Games ile bağlantılı değildir. UE 5.8'in yerleşik MCP'si ve VibeUE **deneysel**dir.

---

## Yığın

| Parça | Görevi | Kaynak |
|---|---|---|
| **UE 5.8 yerleşik MCP** (`ModelContextProtocol` + `AllToolsets`) | Editör içinde `127.0.0.1:8000/mcp` üzerinde MCP sunucusu; ~52 tipli araç seti (Actor, Scene, PCG, Niagara, Anim…) | Motorla birlikte gelir |
| **VibeUE** | `execute_python_code`, GLB import, arazi, ses, StateTree, derin materyal/graph ekler → ~30 araç seti daha | [github.com/kevinpbuckley/VibeUE](https://github.com/kevinpbuckley/VibeUE) (MIT) |
| **Claude Code** | Editöre bağlanıp onu yöneten ajan | [code.claude.com](https://code.claude.com/docs/en/setup) |
| **CLAUDE.md / AGENTS.md** | Ajanının otomatik okuduğu kullanım kılavuzu (playbook) | [top3d.ai](https://www.top3d.ai/learn/unreal-engine-5-8-mcp) |

**Çalışma kuralı:** önce yerleşik araçlar; VibeUE'ye (Python) sadece yerleşik araçların
yapamadığı işler için geç (GLB import, serbest Python, derin graph düzenlemeleri).

---

## Hızlı başlangıç

**Ajanına yaptır (önerilen):** boş bir klasörde terminal erişimi olan Claude Code'u (ya da Cowork'ü)
aç, sonra:

> *"`https://github.com/cemdenizexe/ue58-claude-mcp-vibeue` adresindeki SETUP.md'yi takip ederek
> makineme UE 5.8 + Claude MCP + VibeUE kur. Kendi yollarımı tespit et, bir sonraki faza geçmeden
> önce her fazı doğrula ve UAC onayı, ücretli hesap girişi ya da arayüzde tıklama gerektiren her
> adımda dur ve bana sor."*

**Elle, kısaca:**
1. Ön koşulları kur — bkz. [Gereksinimler](#gereksinimler).
2. **Boşluksuz** bir proje yolunda `ModelContextProtocol` + `AllToolsets` eklentilerini aç; sunucuyu başlat.
3. **VibeUE**'yi (`-b 5-8`) projenin `Plugins/` klasörüne klonla, derle, etkinleştir.
4. Proje kökünden `claude` çalıştır ve doğrula. Tüm ayrıntılar + tuzaklar: **[SETUP.md](SETUP.md)**.

Günlük kullanım: **[USAGE.md](USAGE.md)** (zihinsel model, dikkat edilecekler, kopyala-yapıştır prompt kütüphanesi).

---

## Gereksinimler

| İhtiyaç | Link |
|---|---|
| Unreal Engine **5.8** | https://www.unrealengine.com/en-US/download |
| Claude Code (ücretli plan / Console anahtarı) | `irm https://claude.ai/install.ps1 \| iex` · macOS/Linux: `curl -fsSL https://claude.ai/install.sh \| bash` · doküman: https://code.claude.com/docs/en/setup |
| Git for Windows | https://git-scm.com/download/win |
| Visual Studio 2022 **17.14+** (Desktop C++) — VibeUE'yi derlemek için | https://visualstudio.microsoft.com/downloads/ |
| VibeUE eklentisi (`5-8` dalı) | https://github.com/kevinpbuckley/VibeUE · bilgi: https://www.vibeue.com/ |
| CLAUDE.md / AGENTS.md kılavuzu | https://www.top3d.ai/learn/unreal-engine-5-8-mcp |

> **Toolchain notu (en çok zamanı bu kazandırır):** UE 5.8 **MSVC 14.40.0–14.43.99999 sürümlerini
> yasaklar** ve **14.50.35717**'yi tercih eder. VS 2022 sürümün 17.14'ten eskiyse VibeUE derlemesi
> anlaşılmaz bir hatayla başarısız olur. VS'yi derlemeden **önce** güncelle. Ayrıntılar:
> [SETUP.md → Faz A](SETUP.md).

---

## Neyi yapabilir / neyi yapamaz (dürüstçe)

- **Yapabilir:** kontrol edilebilir prosedürel sahneler — spline yollar/nehirler, PCG ile dağıtma
  (evler, bitki örtüsü, objeler), ışık geçişleri, materyal kurulumu, Blueprint/PCG graph kurma,
  otomasyon testleri.
- **Yapamaz:** bir konsept görseli tek seferde birebir kurmak (uzamsal akıl yürütme sınırı).
  Kompozisyonu sen yönetirsin; o inşa eder. Üretilen Blueprint/PCG graph'ları çalışır ama görsel
  olarak dağınıktır (mantık çalışır, düzeni toparlamak sana kalır).

---

## Emeği geçenler ve kaynaklar

- **UE 5.8 yerleşik MCP** — Epic Games.
- **VibeUE** — [kevinpbuckley/VibeUE](https://github.com/kevinpbuckley/VibeUE) (MIT).
- **Kullanım kılavuzu (CLAUDE.md / AGENTS.md)** — [top3d.ai](https://www.top3d.ai/). Bu repo o
  dosyaları **yeniden dağıtmaz**; en güncelini top3d'den indirmen için kaynağa link verir.
- Bu repodaki kurulum rehberi, kullanım kılavuzu ve tuzak kataloğu özgündür; gerçek, uçtan uca bir
  kurulumdan damıtılmıştır.

## Lisans

Bu repodaki dokümanlar: **MIT** (bkz. [`LICENSE`](LICENSE)). VibeUE, motor ve üçüncü taraf
rehberler kendi lisanslarını korur.
