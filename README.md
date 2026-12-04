<div align="center">

<img src="assets/banner.svg" alt="Node graph: Claude Code → MCP Server (127.0.0.1:8000/mcp) → Unreal Editor 5.8, with VibeUE adding Python" width="100%">

# Unreal Engine 5.8 × Claude — MCP + VibeUE Setup

![UE](https://img.shields.io/badge/Unreal_Engine-5.8-a33a2b?style=flat-square&labelColor=1d1d1d)
![MCP](https://img.shields.io/badge/MCP-native_server-0f8f8a?style=flat-square&labelColor=1d1d1d)
![agent](https://img.shields.io/badge/agent-Claude_Code-3b5bdb?style=flat-square&labelColor=1d1d1d)
![plugin](https://img.shields.io/badge/plugin-VibeUE-2f8a3a?style=flat-square&labelColor=1d1d1d)
![runbook](https://img.shields.io/badge/runbook-agent--readable-d8d8d8?style=flat-square&labelColor=1d1d1d)
![license](https://img.shields.io/badge/docs-MIT-9a9a9a?style=flat-square&labelColor=1d1d1d)

[Stack](#the-stack) · [Quick start](#quick-start) · [Requirements](#requirements) · [SETUP.md](SETUP.md) · [USAGE.md](USAGE.md) · [Türkçe](#türkçe)

</div>


Connect a Claude agent (Claude Code) to **Unreal Engine 5.8** through the engine's built-in
**Model Context Protocol (MCP)** server, and supercharge it with the **VibeUE** plugin — so the
agent can spawn actors, build lighting, edit materials, drive PCG/Niagara, and run arbitrary
`unreal.*` Python, all from natural language.

This repo is a **machine-agnostic setup guide written to be read by your agent**. Point your agent
at [`SETUP.md`](SETUP.md), let it detect your own paths, and it walks the whole install — with every
common pitfall pre-empted so you don't lose hours to them.

> Not affiliated with Anthropic or Epic Games. UE 5.8's native MCP and VibeUE are **experimental**.

---

## The stack

| Piece | Role | Source |
|---|---|---|
| **UE 5.8 native MCP** (`ModelContextProtocol` + `AllToolsets`) | In-editor MCP server on `127.0.0.1:8000/mcp`; ~52 typed toolsets (Actor, Scene, PCG, Niagara, Anim…) | Ships with the engine |
| **VibeUE** | Adds `execute_python_code`, GLB import, terrain, audio, StateTree, deep material/graph → ~30 more toolsets | [github.com/kevinpbuckley/VibeUE](https://github.com/kevinpbuckley/VibeUE) (MIT) |
| **Claude Code** | The agent that connects and drives the editor | [code.claude.com](https://code.claude.com/docs/en/setup) |
| **CLAUDE.md / AGENTS.md** | Operating playbook your agent auto-reads | [top3d.ai](https://www.top3d.ai/learn/unreal-engine-5-8-mcp) |

**Runtime rule:** native tools first; fall back to VibeUE (Python) only for what native can't do
(GLB import, arbitrary Python, deep graph edits).

---

## Quick start

**Let your agent do it (recommended):** open Claude Code (or Cowork) with terminal access in a fresh
folder, then:

> *"Follow SETUP.md from `https://github.com/cemdenizexe/ue58-claude-mcp-vibeue` to install UE 5.8 +
> Claude MCP + VibeUE on my machine. Detect my own paths, verify each phase before moving on, and
> stop and ask me for any step needing a UAC prompt, a paid-account login, or a GUI click."*

**Manual, in short:**
1. Install prerequisites — see [Requirements](#requirements).
2. Enable `ModelContextProtocol` + `AllToolsets` in a **no-space** project path; start the server.
3. Clone **VibeUE** (`-b 5-8`) into the project's `Plugins/`, build it, enable it.
4. Run `claude` from the project root and verify. Full detail + pitfalls: **[SETUP.md](SETUP.md)**.

Driving it day-to-day: **[USAGE.md](USAGE.md)** (mental model, gotchas, copy-paste prompt library).

---

## Requirements

| Need | Link |
|---|---|
| Unreal Engine **5.8** | https://www.unrealengine.com/en-US/download |
| Claude Code (paid plan / Console key) | `irm https://claude.ai/install.ps1 \| iex` · macOS/Linux: `curl -fsSL https://claude.ai/install.sh \| bash` · docs: https://code.claude.com/docs/en/setup |
| Git for Windows | https://git-scm.com/download/win |
| Visual Studio 2022 **17.14+** (Desktop C++) — for building VibeUE | https://visualstudio.microsoft.com/downloads/ |
| VibeUE plugin (`5-8` branch) | https://github.com/kevinpbuckley/VibeUE · info: https://www.vibeue.com/ |
| CLAUDE.md / AGENTS.md playbook | https://www.top3d.ai/learn/unreal-engine-5-8-mcp |

> **Toolchain note (saves the most time):** UE 5.8 **bans MSVC 14.40.0–14.43.99999** and prefers
> **14.50.35717**. If VS 2022 is older than 17.14 the VibeUE build fails cryptically. Update VS
> **before** building. Details in [SETUP.md → Phase A](SETUP.md).

---

## What it can / can't do (honest)

- **Can:** controllable procedural scenes — spline roads/rivers, PCG scatter (houses, foliage,
  props), lighting passes, material setup, Blueprint/PCG graph construction, automation tests.
- **Can't:** one-shot a concept image 1:1 (spatial-reasoning ceiling). You direct composition; it
  builds. Generated Blueprint/PCG graphs are functional but visually messy (logic works, layout is
  yours to tidy).

---

## Credits & attribution

- **UE 5.8 native MCP** — Epic Games.
- **VibeUE** — [kevinpbuckley/VibeUE](https://github.com/kevinpbuckley/VibeUE) (MIT).
- **Operating playbook (CLAUDE.md / AGENTS.md)** — [top3d.ai](https://www.top3d.ai/). This repo does
  **not** redistribute those files; it links to the source so you download the latest from top3d.
- Setup runbook, usage guide, and pitfall catalog in this repo are original, distilled from a real
  end-to-end install.

## License

Docs in this repo: **MIT** (see [`LICENSE`](LICENSE)). VibeUE, the engine, and third-party guides
keep their own licenses.

---

## Türkçe

<details>
<summary><b>Türkçe özet</b></summary>

UE 5.8'in motora gömülü **MCP** sunucusuna Claude Code'u bağlayıp **VibeUE** ile güçlendiren,
**herkesin kendi makinesine göre** yazılmış bir kurulum rehberi. Agent'ına
[`SETUP.md`](SETUP.md)'yi okut; yolları kendisi tespit eder, her fazı doğrular, bizim yaşadığımız
tüm tuzaklar (özellikle **MSVC toolchain**'i build'den önce güncelleme, `Build.bat` lock'una
takılmadan derleme, boşluksuz proje yolu) baştan gömülü. Günlük kullanım ve hazır prompt'lar:
[`USAGE.md`](USAGE.md). Kaynaklar: top3d.ai ve vibeue.com.
</details>
