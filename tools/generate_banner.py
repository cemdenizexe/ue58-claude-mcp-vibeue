"""Builds assets/banner.svg (node-graph style banner, pure SVG + CSS, no JavaScript).
Run from the repo root:  python tools/generate_banner.py"""
W,H=1200,380
SANS='Roboto, -apple-system, Segoe UI, Helvetica, Arial, sans-serif'
MONO='ui-monospace, Consolas, Menlo, monospace'
o=[]; a=o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Claude Code connected to Unreal Engine 5.8 through MCP and VibeUE, drawn as a node graph">')
a('<title>UE 5.8 × Claude — MCP + VibeUE</title>')
a('''<defs>
  <pattern id="minor" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M16 0H0V16" fill="none" stroke="#2a2a2a" stroke-width="1"/></pattern>
  <pattern id="major" width="128" height="128" patternUnits="userSpaceOnUse"><rect width="128" height="128" fill="url(#minor)"/><path d="M128 0H0V128" fill="none" stroke="#111" stroke-width="2"/></pattern>
  <radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".65"/></radialGradient>
  <filter id="nodeShadow" x="-10%" y="-10%" width="125%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity=".6"/></filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="frame"><rect width="1200" height="380" rx="14"/></clipPath>
</defs>''')
a('''<style>
  .flow { stroke-dasharray: 6 14; animation: flow 1.2s linear infinite; }
  .flow.slow { animation-duration: 1.8s; }
  @keyframes flow { to { stroke-dashoffset: -40; } }
  .pulse { animation: pulse 2.4s ease-in-out infinite; }
  @keyframes pulse { 0%,100% { opacity: .35; } 50% { opacity: .9; } }
  .caret { animation: blink 1.1s steps(1) infinite; }
  @keyframes blink { 50% { opacity: 0; } }
  @media (prefers-reduced-motion: reduce) { .flow, .pulse, .caret { animation: none; } }
</style>''')
a('<g clip-path="url(#frame)">')
a(f'<rect width="{W}" height="{H}" fill="#1d1d1d"/><rect width="{W}" height="{H}" fill="url(#major)"/>')

# comment box (UE comment node style)
a('<g>')
a('<rect x="36" y="26" width="600" height="108" rx="4" fill="#ffffff" fill-opacity=".035" stroke="#ffffff" stroke-opacity=".12"/>')
a('<rect x="36" y="26" width="600" height="30" rx="4" fill="#ffffff" fill-opacity=".08"/>')
a(f'<text x="50" y="47" font-family="{SANS}" font-size="15" fill="#d8d8d8">// Comment — what this repo sets up</text>')
a(f'<text x="50" y="92" font-family="{SANS}" font-size="31" font-weight="700" fill="#f2f2f2">UE 5.8 <tspan fill="#9a9a9a">×</tspan> Claude <tspan fill="#9a9a9a">—</tspan> MCP + VibeUE</text>')
a(f'<text x="50" y="120" font-family="{MONO}" font-size="14" fill="#a7d1a0">natural language → actors · lighting · materials · PCG · python<tspan class="caret"> ▍</tspan></text>')
a('</g>')

def node(x,y,w,h,title,col,rows,sub=None,indent=14):
    a(f'<g filter="url(#nodeShadow)">')
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#181818" fill-opacity=".96" stroke="#000" stroke-opacity=".9"/>')
    a(f'<path d="M{x} {y+30}V{y+8}a8 8 0 0 1 8-8H{x+w-8}a8 8 0 0 1 8 8V{y+30}Z" fill="{col}"/>')
    a(f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="8" fill="url(#hdrShine)" opacity="0"/>')
    a(f'<text x="{x+12}" y="{y+20}" font-family="{SANS}" font-size="14" font-weight="700" fill="#fff">{title}</text>')
    if sub: a(f'<text x="{x+w-10}" y="{y+20}" text-anchor="end" font-family="{MONO}" font-size="11" fill="#ffffff" fill-opacity=".75">{sub}</text>')
    for i,(txt,c) in enumerate(rows):
        a(f'<text x="{x+indent}" y="{y+52+i*22}" font-family="{SANS}" font-size="13" fill="{c}">{txt}</text>')
    a('</g>')
def execpin(x,y,filled=True):
    a(f'<path d="M{x-5} {y-6}h5l6 6-6 6h-5z" fill="{"#fff" if filled else "none"}" stroke="#fff" stroke-width="1.5"/>')
def datapin(x,y,c):
    a(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{c}" stroke="#000" stroke-opacity=".5"/>')
def wire(x1,y1,x2,y2,c,w=2.5,cls='flow'):
    dx=max(60,(x2-x1)*0.5)
    d=f'M{x1} {y1} C{x1+dx} {y1} {x2-dx} {y2} {x2} {y2}'
    a(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-opacity=".55"/>')
    a(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" class="{cls}" filter="url(#glow)"/>')

# nodes
A=(60,170,250,120); B=(430,170,280,120); C=(840,150,320,150); D=(470,300,250,64)
# wires first (under nodes)
wire(A[0]+A[2]+4, A[1]+46, B[0]-4, B[1]+46, '#ffffff')                  # exec A->B
wire(A[0]+A[2]+4, A[1]+90, B[0]-4, B[1]+90, '#ff6fb5', cls='flow slow')  # prompt (text) A->B
wire(B[0]+B[2]+4, B[1]+46, C[0]-4, C[1]+46, '#ffffff')                  # exec B->C
wire(B[0]+B[2]+4, B[1]+90, C[0]-4, C[1]+90, '#47c3ff', cls='flow slow')  # tool calls B->C
wire(D[0]+D[2]+4, D[1]+38, C[0]-4, C[1]+128, '#7ee07e', cls='flow slow') # python D->C
node(*A,'Claude Code','#3b5bdb',[('Exec','#cfcfcf'),('','#fff'),('prompt (text)','#ff9ccd')],'agent')
node(*B,'MCP Server','#0f8f8a',[('~52 native toolsets','#cfcfcf'),('','#fff'),('prompt  →  tool calls','#8fd9ff')],'127.0.0.1:8000/mcp',indent=28)
node(*C,'Unreal Editor 5.8','#a33a2b',[('Exec','#cfcfcf'),('Actors · Lighting · Materials','#e6e6e6'),('tool calls','#8fd9ff'),('PCG · Niagara · StateTree','#e6e6e6'),('python','#a8f0a8')],'UE 5.8',indent=28)
node(*D,'VibeUE','#2f8a3a',[('execute_python_code · GLB import','#cfcfcf')],'plugin')
# pins
execpin(A[0]+A[2]-8, A[1]+46); datapin(A[0]+A[2]-8, A[1]+90, '#ff6fb5')
execpin(B[0]+10, B[1]+46); datapin(B[0]+10, B[1]+90, '#ff6fb5')
execpin(B[0]+B[2]-8, B[1]+46); datapin(B[0]+B[2]-8, B[1]+90, '#47c3ff')
execpin(C[0]+10, C[1]+46); datapin(C[0]+10, C[1]+90, '#47c3ff'); datapin(C[0]+10, C[1]+128, '#7ee07e')
datapin(D[0]+D[2]-8, D[1]+38, '#7ee07e')
# status chip (live)
a(f'<g><circle cx="1104" cy="44" r="6" fill="#3ddc84" class="pulse"/><text x="1092" y="49" text-anchor="end" font-family="{MONO}" font-size="13" fill="#bdbdbd">MCP server · listening</text></g>')
a(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
a('</g>')
a(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="#000" stroke-opacity=".6"/>')
a('</svg>')
s='\n'.join(o)
open('assets/banner.svg','w').write(s); print(len(s.encode()))
