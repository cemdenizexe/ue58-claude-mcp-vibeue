🇹🇷 [Türkçe](USAGE.md) · 🇬🇧 **English**

# Using Claude Code to Drive Unreal Engine 5.8

Practical companion to [`SETUP.en.md`](SETUP.en.md): the mental model, the gotchas that bite, and a
copy-paste prompt library. Drop this next to `CLAUDE.md` in your project root if you like — the
agent reads it as context.

---

## 1. Mental model

- A **MCP server** runs inside the editor at `http://127.0.0.1:8000/mcp`.
- Claude Code connects to it via **`.mcp.json`** in the project root.
- The server is in **tool-search mode**: it exposes only 3 meta-tools —
  `list_toolsets`, `describe_toolset`, `call_tool`. The real tools (~82 with VibeUE) are reached
  through `call_tool`.
- **Native + VibeUE toolsets merge into one list.** Don't think in terms of "which plugin"; the
  agent picks the right tool. Rule: **native first, VibeUE (Python) only when native can't.**

---

## 2. Start a session

```bash
# 1) Open the editor (server auto-starts if Auto Start Server is on; otherwise run
#    ModelContextProtocol.StartServer in the editor console).
# 2) From the project root:
cd <PROJECT>
claude
# 3) First message:
"check the MCP connection and list_toolsets"
```
If the connection drops, run `ModelContextProtocol.RefreshTools` in the editor console, then
`list_toolsets` again in Claude Code.

---

## 3. Gotchas that will bite you

- **`arguments`, not `parameters`.** The inner argument field of `call_tool` is named `arguments`.
  Passing `parameters` makes the server silently report **"params is empty"** and do nothing.
- **One tool call at a time.** The server runs on the game thread serially; never issue overlapping
  calls. Good standing instruction: *"one tool call at a time."*
- **New UFUNCTION tool ⇒ editor restart.** Live Coding doesn't propagate newly added tools.
- **Visual judgment is the human's.** Don't let the agent self-verify "does it look right" from its
  own screenshot; have it `CaptureViewport`, and **you** decide.
- **GLB import** isn't in native — use VibeUE Python (Interchange), and **defer heavy imports to a
  post-tick callback** or they can crash.
- **`new_level` at edit time can crash** if run synchronously inside `execute_python_code` — work in
  an open level or defer to a tick.
- **Per-call HTTP connection.** SSE responses use `keep-alive: timeout=15s`; each MCP call should
  open its own short connection and close after reading the `data:` line.

---

## 4. Prompt library (copy-paste)

### Level 0 — connect & discover
```
check the MCP connection. Call list_toolsets and show the toolset families.
Then describe_toolset on the actor and scene toolsets so I can see their tools.
```

### Level 1 — basic scene (native, safe zone)
```
In the current level, one tool call at a time (use the `arguments` field, not `parameters`):
- Spawn a floor plane ~20x20 m at origin.
- Spawn 6 cubes in a circle of radius 300 around the origin, evenly spaced.
- Add a Point Light at (0,0,450) and a Directional Light angled for late afternoon.
- Then CaptureViewport and show me the frame.
```

### Level 2 — material & lighting
```
Create a simple grass-green material and assign it to the floor.
Set up a basic outdoor look (sky + directional sun ~15° above horizon).
If exposure looks locked (brown/blown-out), UNLOCK auto-exposure (HISTOGRAM, min<max).
Capture the viewport and ask me if the look is right before continuing.
```

### Level 3 — VibeUE / Python (where native stops)
```
Use execute_python_code (VibeUE) to:
1) print unreal.SystemLibrary.get_engine_version()
2) list all StaticMeshActors in the level with their world locations
Start the script with: import warnings; warnings.simplefilter("ignore")
and print() after each step (output is swallowed on exception).
```

### Level 4 — GLB import (VibeUE's headline)
```
I have .glb assets in <ASSET_DIR>. Using VibeUE, import them into /Game/Imported.
Remember: native MCP can't import GLB — use VibeUE Python Interchange, and DEFER the import
to a post-tick callback (heavy task-graph op crashes if run synchronously).
After import, place one of each near the origin and CaptureViewport.
```

### Level 5 — PCG procedural (the real power)
```
Load the PCG skill first (AgentSkillToolset: ListSkills then GetSkills for the PCG recipe). Then:
- Create a landscape and assign the grass material.
- Add a spline-driven road; read the spline BY TAG (Get Spline Data), not by pointer.
- Scatter house blockouts along the road as a subgraph merged into the spline graph,
  with a clearance filter so nothing spawns on the road.
Verify each layer programmatically (counts, Z≈0) before moving on, then ask me to eyeball it.
```

### Workflow pattern (complex tasks)
```
Work in this order and commit after each working step (git):
1) plan, 2) build layer, 3) verify programmatically, 4) capture + ask me, 5) next layer.
Native tools first; fall back to VibeUE only for Python/GLB/deep graph.
Never run overlapping tool calls.
```

---

## 5. "Done means verified"

- **Programmatic checks are the agent's job:** actor counts, transform read-backs, node param
  overrides, instance positions. Do these and trust them.
- **Visual decisions are the human's:** color, z-fighting, composition, "does the road follow the
  spline." Capture a screenshot and ask.

---

## 6. Quick diagnostics

| Problem | Check / do |
|---|---|
| `list_toolsets` looks short | Normal — tool-search mode; tools live behind `call_tool` |
| Only PCG toolset, no actor/scene | `AllToolsets` disabled in `.uproject` → enable, restart |
| "params is empty" | Use `arguments`, not `parameters` |
| New tool not visible | `ModelContextProtocol.RefreshTools`; restart if a new UFUNCTION was added |
| Connection dropped | Editor open? Port 8000 listening? `claude` launched from project root? |
| No `execute_python_code` | VibeUE not built/enabled — bare native server |
| Editor crash | Close the crash reporter + frozen editor, relaunch (~1–2 min), reconnect |
| Viewport camera drifts, menus scroll, but typing is fine | A connected/emulated **game controller** with stick drift — unplug it / exit Steam, then restart the editor |

---

*See [`SETUP.en.md`](SETUP.en.md) for installation and the full pitfall→prevention catalog.*
