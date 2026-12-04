🇹🇷 [Türkçe](SETUP.md) · 🇬🇧 **English**

# Unreal Engine 5.8 × Claude (MCP + VibeUE) — Portable Setup Runbook

> **What this is:** a machine-agnostic install guide written to be **read by a Claude agent**
> (Claude Code or Cowork) that will perform the setup on the user's own computer. It bakes in
> every pitfall discovered during a real install so you don't lose the same hours.
>
> **How to use:** open a Claude agent with filesystem/terminal access, point it at this file, and
> say: *"Follow this runbook to set up UE 5.8 + Claude MCP + VibeUE on my machine. Detect my paths,
> verify each phase before moving on, and stop and ask me if a GUI action or a paid-account login is
> required."*
>
> Platform: Windows-first (paths/commands). macOS/Linux notes where they differ.

---

## 0. The stack (why each piece)

| Piece | Role | Ships with |
|---|---|---|
| **UE 5.8 native MCP** (`ModelContextProtocol` + `AllToolsets` + `ToolsetRegistry`) | In-editor MCP server on `127.0.0.1:8000/mcp`; ~52 typed toolsets (Actor, Scene, PCG, Niagara, Anim…) | The engine (no download) |
| **VibeUE** (plugin) | Adds `execute_python_code` (arbitrary `unreal.*`), GLB import, terrain, audio, StateTree, deep material/graph → ~30 more toolsets | GitHub (MIT, free) |
| **Claude Code** | The agent that connects to the server and drives the editor | Native installer |
| **CLAUDE.md / AGENTS.md** | Operating playbook the agent auto-reads | top3d.ai |

Rule the agent must follow at runtime: **native tools first, fall back to VibeUE (Python) only for what native can't do** (GLB import, arbitrary Python, deep graph edits).

---

## 1. Prerequisites & official links

| Need | Link | Notes |
|---|---|---|
| Unreal Engine **5.8** | https://www.unrealengine.com/en-US/download (via Epic Games Launcher / Fab) | Native MCP is built in; nothing extra to download |
| **Claude Code** | Windows: `irm https://claude.ai/install.ps1 \| iex` · macOS/Linux: `curl -fsSL https://claude.ai/install.sh \| bash` · or `winget install Anthropic.ClaudeCode` | Native installer is the recommended method (npm is deprecated). Requires a **paid** plan (Pro/Max/Team/Enterprise) or a Console API key. Docs: https://code.claude.com/docs/en/setup |
| **Git for Windows** | https://git-scm.com/download/win | Needed to clone VibeUE and for Claude Code's Bash tool |
| **Node.js LTS** (optional) | https://nodejs.org | Only if you use the npm install path; native installer needs none |
| **Visual Studio 2022** (+ C++) | https://visualstudio.microsoft.com/downloads/ | Needed to **compile VibeUE**. Must be **17.14+** with a **non-banned MSVC toolset** — see Phase A |
| **VibeUE** plugin | https://github.com/kevinpbuckley/VibeUE (branch `5-8`) · info: https://www.vibeue.com/v5-8 | MIT, open source, no license key |
| **CLAUDE.md / AGENTS.md** playbook | https://www.top3d.ai/learn/unreal-engine-5-8-mcp (files at `.../CLAUDE.md` and `.../AGENTS.md`) | Drop into project root |

---

## 2. Golden rules (these prevent 90% of the lost time)

1. **Pick a project path with NO SPACES** (e.g. `D:\UnrealProjects\MCP_Test`, not `MCP_Test 5.8`). Spaces break launch args, `-Project=` parsing, and cause duplicate-project confusion. If a space is unavoidable, **quote every path** in every command.
2. **Check the MSVC toolchain BEFORE building VibeUE** (Phase A). UE 5.8 **bans MSVC 14.40.0–14.43.99999** and prefers **14.50.35717**. A stale VS 2022 (17.13 or older) ships only banned/old toolsets → the build fails with a cryptic *"could not be compiled"*. Fix the toolchain first, not after.
3. **Launch the editor with `cmd /c start`, not PowerShell `Start-Process`** — Start-Process mangles quoted spaced args (you end up in the Project Browser or with a broken `-Project`).
4. **Build the C++ plugin via the engine's bundled dotnet + `UnrealBuildTool.dll`**, or via the editor's "rebuild missing modules" prompt — **never** via `Build.bat` if you can avoid it (its lock file + the system's missing .NET runtime cause stalls). See Phase C.
5. When driving via Claude Code: the inner field of `call_tool` is **`arguments`**, not `parameters`. **One tool call at a time** (server is single-threaded on the game thread). Each MCP call opens its own short-lived HTTP connection (SSE `keep-alive: timeout=15s`).

---

## 3. Phase A — Environment preflight (detect + fix toolchain FIRST)

**Agent: run these detections and REPORT before doing anything else.**

### A1 — Locate the UE 5.8 install (don't hardcode)
```powershell
# Registry (most reliable), then LauncherInstalled.dat, then common dirs
Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.8' -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty InstalledDirectory
Get-Content 'C:\ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat' -ErrorAction SilentlyContinue
# Fallback: scan drives for Engine\Binaries\Win64\UnrealEditor.exe under an UE_5.8-like folder
```
Verify `…\Engine\Binaries\Win64\UnrealEditor.exe` exists and `…\Engine\Build\Build.version` shows `"MinorVersion": 8`. **Note the true engine root** (installers sometimes nest one level deeper, e.g. `…\UE_5.8\UE_5.8`).

### A2 — Verify Claude Code, Git, Node
```powershell
claude --version   # if missing, install per section 1 (native installer). Then: claude doctor
git --version
node --version     # only needed for npm path
```

### A3 — MSVC toolchain gate (the big one)
```powershell
# Find VS 2022 and list installed MSVC toolsets
& 'C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe' -all -products Microsoft.VisualStudio.Product.Community -property installationVersion
Get-ChildItem 'C:\Program Files\Microsoft Visual Studio\2022\*\VC\Tools\MSVC' -Directory | Select-Object -ExpandProperty Name
```
**Decision:**
- If any toolset is **≥ 14.44** (ideally **14.50.35717**) → OK, proceed.
- If you only see **14.38** and/or anything in **14.40–14.43** → **BANNED/insufficient.** Update Visual Studio 2022 to **17.14+** (brings 14.50):
  - **Ask the user to run this** (needs UAC; the silent `--passive` mode is known to crash — use the GUI): open **Start → "Visual Studio Installer" → Update** on the Community card. If no Update shows, **Modify → Individual components → "MSVC v143 - VS 2022 C++ x64/x86 build tools (Latest)"** → Install.
  - Re-run A3 to confirm ≥14.44 before continuing.

> Do not skip A3. Building VibeUE against 14.38/banned toolchains is the #1 time sink.

---

## 4. Phase B — Project + native MCP

### B1 — Create/choose a no-space project
- Easiest: in UE, create a blank **Blueprint** project at a no-space path (e.g. `D:\UnrealProjects\MCP_Test`).
- Or scaffold a minimal `.uproject` (Blueprint-only) at that path:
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

### B2 — Client config + playbook in project root
```powershell
# Download the operating playbook the agent will read
Invoke-WebRequest 'https://www.top3d.ai/learn/unreal-engine-5-8-mcp/CLAUDE.md'  -OutFile '<PROJECT>\CLAUDE.md'
Invoke-WebRequest 'https://www.top3d.ai/learn/unreal-engine-5-8-mcp/AGENTS.md'  -OutFile '<PROJECT>\AGENTS.md'
```
`.mcp.json` (project root) — points Claude Code at the in-editor server:
```json
{ "mcpServers": { "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" } } }
```
(Alternatively, once the editor is open, run `ModelContextProtocol.GenerateClientConfig ClaudeCode` in its console to write `.mcp.json`.)

### B3 — Launch + start the server (correct launch method)
```powershell
# Use cmd start (handles paths safely). Flag auto-starts the MCP server on load:
cmd /c start "" "<ENGINE>\Engine\Binaries\Win64\UnrealEditor.exe" "<PROJECT>\<Name>.uproject" -ModelContextProtocolStartServer
```
- On first load, accept any **"experimental plugin"** prompt (**Yes**).
- If a **"Select Unreal Engine Version"** dialog appears, choose **"Binary build at <your UE 5.8 path>"** (not an older version).
- Make it permanent: **Editor Preferences → Model Context Protocol → Auto Start Server**.
- Verify from a shell:
```powershell
(Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Measure-Object).Count  # expect 1
```

**Checkpoint:** connect Claude Code now and confirm native works before adding VibeUE (Phase D test, native part only). Native-first isolates problems.

---

## 5. Phase C — VibeUE (clone + build the reliable way)

### C1 — Clone into the project's Plugins folder
```powershell
New-Item -ItemType Directory -Force -Path '<PROJECT>\Plugins' | Out-Null
git clone -b 5-8 https://github.com/kevinpbuckley/VibeUE.git '<PROJECT>\Plugins\VibeUE'
```
Add VibeUE to the `.uproject` Plugins array: `{ "Name": "VibeUE", "Enabled": true }`.

### C2 — Build the C++ module — **avoid Build.bat**
Close the editor first. Two reliable methods; prefer the first for agents:

**Method 1 (scripted, no Build.bat lock, no system .NET dependency):** use the engine's *bundled* dotnet to run UBT directly.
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
Do **not** call `UnrealBuildTool.exe` directly — the standalone exe needs a system .NET runtime you likely don't have; the **bundled** dotnet above ships the right one.

**Method 2 (GUI, simplest for humans):** just open the project; UE detects the missing module and prompts *"…rebuild VibeUE now?"* → **Yes**. Uses the engine's own toolchain; no Build.bat lock.

**If you ever see `Build.bat is already running, waiting…` (stale lock):** it's leftover from a force-killed build. Clear it:
```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'BatchFiles\\Build.bat' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Get-ChildItem $env:TEMP -Filter '*Build.bat.lock' | Remove-Item -Force
```

### C3 — Verify the DLL, then relaunch
```powershell
Test-Path '<PROJECT>\Plugins\VibeUE\Binaries\Win64\UnrealEditor-VibeUE.dll'   # expect True
```
Relaunch via the B3 `cmd /c start` line. With the DLL present, no rebuild prompt appears.

---

## 6. Phase D — Connect Claude Code + verify

```powershell
cd "<PROJECT>"
claude
```
First run may ask to approve the `unreal-mcp` server → approve. Then paste:
```
Connected to Unreal Engine 5.8 via the "unreal-mcp" MCP server (127.0.0.1:8000), tool-search mode
(list_toolsets / describe_toolset / call_tool). One tool call at a time; use the `arguments` field, NOT `parameters`.

1. list_toolsets — confirm ~82 toolsets and that VibeUE.* services are present.
2. Native: spawn a cube at (0,0,0), name it "SetupCheck", move it to (0,0,200), read the transform back.
3. VibeUE: execute_python_code → import unreal; print(unreal.SystemLibrary.get_engine_version())
4. CaptureViewport and report: connection OK? native OK? VibeUE Python OK?
```
Success = ~82 toolsets, cube visible in the viewport, engine version `5.8.0-…Release-5.8` returned.

---

## 7. Pitfall → prevention (quick reference)

| Symptom | Root cause | Prevention / fix |
|---|---|---|
| `"<Project> could not be compiled"` | MSVC 14.38/banned (14.40–14.43); needs ≥14.44/14.50 | **Phase A3 first** — update VS to 17.14+ |
| VS Installer crashes on `--passive` (exit -2146233036) | Silent-mode installer bug | Use the **GUI** Installer → Update |
| `Build.bat is already running, waiting…` forever | Stale lock + orphan Build.bat from a killed build | Use bundled-dotnet build (C2 M1); or clear lock (C2) |
| `UnrealBuildTool.exe: install .NET 10` | Standalone UBT needs system .NET | Use the **bundled** dotnet (C2 M1) |
| `Unable to find project file based on argument …` | Spaced `-Project=` path split | **Quote** the path; better: **no-space project path** |
| Editor opens the **Project Browser** instead of the project | `Start-Process` arg mangling | Launch via **`cmd /c start`** (B3) |
| "Select Unreal Engine Version" (5.7 / binary build) | `.uproject` engine assoc is a GUID | Pick **"Binary build at <UE 5.8>"** |
| Tool call returns `"params is empty"` | Wrong field name | Use **`arguments`**, not `parameters` |
| `list_toolsets` looks tiny (3 tools) | Tool-search mode | Normal — real tools live behind `call_tool` |
| Only PCG toolset; no actor/scene | `AllToolsets` disabled | Enable `AllToolsets` in `.uproject`, restart |
| New tool not visible after adding | Live Coding doesn't propagate | `ModelContextProtocol.RefreshTools`; restart if it was a new UFUNCTION |
| Viewport camera drifts / can't control (menus scroll) | A connected/emulated **game controller** with stick drift (e.g. Steam Input + ViGEmBus) — unrelated to MCP | Unplug controller, exit Steam; then **restart the editor** to clear latched input |

---

## 8. Placeholders used

- `<ENGINE>` — UE 5.8 engine root (e.g. `D:\UE_5.8` or wherever A1 found `…\Engine\Binaries\Win64\UnrealEditor.exe`).
- `<PROJECT>` — your project folder, **no spaces** recommended.
- `<Name>` — project name (the `.uproject` base name; build target is `<Name>Editor`).

**Agent reminder:** detect real values for every placeholder, verify each phase's checkpoint before proceeding, and stop to ask the user for any step that needs a UAC prompt, a paid-account login, or a GUI click.
