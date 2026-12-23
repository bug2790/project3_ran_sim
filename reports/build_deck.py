"""Generate the project presentation (<=15 slides) as project_presentation.pptx
Run with the python-pptx-enabled interpreter:
  <rad_modelling .venv>/Scripts/python.exe build_deck.py
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "project_presentation.pptx")

# ---- palette ----
def C(h): return RGBColor.from_string(h)
NAVY=C("17233F"); NAVY2=C("22345C"); INK=C("1A1A1A"); INK2=C("5A6473")
ICE=C("EAF1F8"); BLUE=C("2563C9"); GREEN=C("0A9B2E"); AMBER=C("C98A00")
RED=C("C8443F"); WHITE=C("FFFFFF"); CARD=C("F4F7FB"); LINE=C("D8E0EA")
HEAD="Cambria"; BODY="Calibri"; MONO="Consolas"

EMU_IN = 914400
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H, M = 13.333, 7.5, 0.6

def slide():
    return prs.slides.add_slide(BLANK)

def bg(s, color):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = color

def noshadow(shp):
    shp.shadow.inherit = False

def box(s, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    noshadow(shp)
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(lw)
    shp.text_frame.clear()
    return shp

def txt(s, x, y, w, h, runs, size=14, color=INK, bold=False, italic=False,
        font=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, wrap=True,
        space_after=None, line_mult=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    for m in ("margin_left","margin_right","margin_top","margin_bottom"):
        setattr(tf, m, 0)
    if isinstance(runs, str):
        runs = [runs.split("\n")]
        lines = runs
    else:
        lines = None
    # normalize: list of paragraphs; each paragraph list of (text, opts)
    if lines is not None:
        paras = [[(seg, {})] for seg in runs[0]]
    else:
        paras = runs  # list of paragraphs, each a list of (text, opts) or str
    first = True
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        if space_after is not None: p.space_after = Pt(space_after)
        if line_mult is not None: p.line_spacing = line_mult
        if isinstance(para, str):
            para = [(para, {})]
        for seg in para:
            if isinstance(seg, str): seg = (seg, {})
            t, o = seg
            r = p.add_run(); r.text = t
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", italic)
            r.font.name = o.get("font", font)
            r.font.color.rgb = o.get("color", color)
    return tb

def shape_text(shp, s, size=14, color=WHITE, bold=True, font=HEAD,
               align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
    tf = shp.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for m in ("margin_left","margin_right","margin_top","margin_bottom"):
        setattr(tf, m, Emu(int(0.03*EMU_IN)))
    first = True
    for line in s.split("\n"):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = font; r.font.color.rgb = color

def circle(s, x, y, d, color, label):
    shp = box(s, x, y, d, d, fill=color, shape=MSO_SHAPE.OVAL)
    shape_text(shp, label, size=15, color=WHITE, bold=True, font=HEAD)
    return shp

def card(s, x, y, w, h, fill=CARD):
    return box(s, x, y, w, h, fill=fill, line=LINE, lw=1.0)

def arrow(s, x1, y1, x2, y2, color=INK2, width=1.25):
    conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color; conn.line.width = Pt(width)
    ln = conn.line._get_or_add_ln()
    tail = ln.makeelement(qn('a:tailEnd'), {'type': 'triangle'})
    ln.append(tail)
    noshadow(conn)
    return conn

def title(s, t, sub=None):
    txt(s, M, 0.42, W-2*M, 0.8, t, size=30, bold=True, color=NAVY, font=HEAD)
    if sub:
        txt(s, M, 1.18, W-2*M, 0.4, sub, size=14, color=INK2, italic=True)

def footer(s, n):
    txt(s, M, 7.02, 8, 0.3, "Controlled File Security Simulator", size=9, color=INK2)
    txt(s, W-1.1, 7.02, 0.5, 0.3, str(n), size=9, color=INK2, align=PP_ALIGN.RIGHT)

# =====================================================================
# 1 TITLE
# =====================================================================
s = slide(); bg(s, NAVY)
txt(s, 0.9, 2.0, 11.6, 1.8, "Controlled File Security, Access Control\n& Recovery Simulator",
    size=38, bold=True, color=WHITE, font=HEAD, line_mult=1.0)
txt(s, 0.9, 3.95, 11.0, 0.6, "An academic demonstration of ransomware-class behaviour in an isolated, synthetic environment",
    size=16, color=C("CADCFC"))
chips = ["Sandboxed", "Originals preserved", "Verified recovery"]
cx = 0.9
for c in chips:
    w = 0.4 + len(c)*0.11
    sh = box(s, cx, 4.95, w, 0.5, fill=NAVY2, line=GREEN, lw=1.0)
    shape_text(sh, c, size=12.5, color=C("D6F5DE"), bold=True, font=BODY)
    cx += w + 0.25
txt(s, 0.9, 6.0, 11, 0.4, "Python 3.11+    |    AES-256-GCM    |    SHA-256 verified    |    Isolated VM",
    size=12, color=C("9FB3D1"))

# =====================================================================
# 2 PROBLEM & MOTIVATION
# =====================================================================
s = slide(); title(s, "Problem & Motivation")
rows = [
    ("Understand the threat", "Defenders must know how file-encrypting malware discovers a host, selects files, encrypts them, and notifies the victim."),
    ("Study it safely", "That behaviour can only be studied responsibly in a controlled setting - never on real data or systems."),
    ("Reproduce, don't harm", "This project reproduces the behaviour and structure of such software while operating only on synthetic data in a sandbox."),
]
y = 1.8
for i, r in enumerate(rows):
    card(s, M, y, W-2*M, 1.4)
    circle(s, M+0.3, y+0.42, 0.55, [BLUE, AMBER, GREEN][i], str(i+1))
    txt(s, M+1.15, y+0.22, 10.5, 0.4, r[0], size=18, bold=True, color=NAVY, font=HEAD)
    txt(s, M+1.15, y+0.68, 10.9, 0.6, r[1], size=14, color=INK)
    y += 1.6
footer(s, 2)

# =====================================================================
# 3 OBJECTIVES
# =====================================================================
s = slide(); title(s, "Objectives")
objs = [
    ("Read-only discovery", "Report host, OS, user, drives - without bypassing OS permissions."),
    ("Synthetic data + manifest", "Generate sample files and record a SHA-256 integrity manifest."),
    ("Authenticated encryption", "Encrypt sample data while preserving every original."),
    ("Structured logging", "Produce analysable, per-file activity logs."),
    ("Mock monitoring", "Simulate security events with application-owned records."),
    ("Verified recovery", "A separate tool restores and verifies all data."),
]
cols=3; cw=(W-2*M-2*0.3)/cols; ch=1.9
for i,o in enumerate(objs):
    r=i//cols; c=i%cols; x=M+c*(cw+0.3); y=1.75+r*(ch+0.3)
    card(s,x,y,cw,ch)
    circle(s, x+0.25, y+0.25, 0.5, BLUE, str(i+1))
    txt(s, x+0.2, y+0.85, cw-0.4, 0.4, o[0], size=15, bold=True, color=NAVY, font=HEAD)
    txt(s, x+0.2, y+1.25, cw-0.4, 0.6, o[1], size=12.5, color=INK)
footer(s, 3)

# =====================================================================
# 4 DATA REQUIREMENTS
# =====================================================================
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
s = slide(); title(s, "Data Requirements", "All data is synthetic and generated by the application itself")
cd = CategoryChartData()
cd.categories = ["Documents", "Source", "Images", "Archives"]
cd.add_series("Files", (8, 6, 4, 2))
gframe = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(M), Inches(1.75), Inches(6.6), Inches(4.6), cd)
chart = gframe.chart
chart.has_legend = False
chart.has_title = True
chart.chart_title.text_frame.text = "Synthetic files by category"
chart.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
chart.chart_title.text_frame.paragraphs[0].runs[0].font.name = BODY
chart.chart_title.text_frame.paragraphs[0].runs[0].font.bold = False
chart.chart_title.text_frame.paragraphs[0].runs[0].font.color.rgb = NAVY
plot = chart.plots[0]
plot.has_data_labels = True
plot.data_labels.font.size = Pt(11); plot.data_labels.font.color.rgb = INK; plot.data_labels.font.name = BODY
plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
ser = plot.series[0]; ser.format.fill.solid(); ser.format.fill.fore_color.rgb = BLUE
for ax in (chart.category_axis, chart.value_axis):
    ax.tick_labels.font.size = Pt(11); ax.tick_labels.font.name = BODY; ax.tick_labels.font.color.rgb = INK2
# stat callouts
stats = [("20","synthetic files"),("70.3 KB","total data"),("4","file categories")]
y=1.85
for a,b in stats:
    card(s,7.5,y,5.2,1.0)
    txt(s,7.7,y+0.08,3,0.7,a,size=30,bold=True,color=BLUE,font=HEAD)
    txt(s,9.9,y+0.3,2.65,0.5,b,size=13,color=INK2,align=PP_ALIGN.RIGHT,anchor=MSO_ANCHOR.MIDDLE)
    y+=1.15
card(s,7.5,y,5.2,1.0,fill=C("EAF7EE"))
txt(s,7.7,y+0.1,4.85,0.8,[[("Integrity manifest.  ",{"bold":True,"color":GREEN}),
    ("Every file is logged with a SHA-256 checksum - the ground truth recovery verifies against.",{"color":INK})]],
    size=12.5, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 4)

# =====================================================================
# 5 ARCHITECTURE
# =====================================================================
s = slide(); title(s, "System Architecture")
cx = W/2
cliW,cliH,cliY=2.2,0.7,1.7
sh=box(s,cx-cliW/2,cliY,cliW,cliH,fill=AMBER,line=NAVY,lw=1.0); shape_text(sh,"CLI  (cli.py)",size=14,color=WHITE,bold=True,font=HEAD)
mods=[("Setup","\u00a71"),("Discovery","\u00a72"),("Demo Engine","\u00a73"),("Events","\u00a75"),("Notice",""),("Recovery","\u00a77")]
n=len(mods); mw=1.75; gap=0.22; bandW=n*mw+(n-1)*gap
mx=cx-bandW/2; my=2.95; mh=0.9
for i,(nm,rq) in enumerate(mods):
    fill = C("EAF7EE") if i==5 else ICE
    sh=box(s,mx,my,mw,mh,fill=fill,line=NAVY,lw=1.0)
    shape_text(sh, (nm+"\n"+rq) if rq else nm, size=12, color=NAVY, bold=True, font=BODY)
    arrow(s, cx, cliY+cliH, mx+mw/2, my, color=INK2, width=1.0)
    mx+=mw+gap
comX=cx-bandW/2; comY=4.45; comH=0.75
sh=box(s,comX,comY,bandW,comH,fill=NAVY2,line=NAVY,lw=1.0)
shape_text(sh,"common/  :  paths (SandboxGuard)  |  config  |  crypto  |  logutil",size=13,color=WHITE,bold=True,font=BODY)
arrow(s, cx, my+mh, cx, comY, color=INK2, width=1.5)
sbW=4.4; sbY=5.75; sbH=0.7; sbX=cx-sbW/2
sh=box(s,sbX,sbY,sbW,sbH,fill=C("F6E7E7"),line=RED,lw=1.0)
shape_text(sh,"lab_workspace/   (the sandbox)",size=13,color=NAVY,bold=True,font=BODY)
arrow(s, cx, comY+comH, cx, sbY, color=INK2, width=1.5)
footer(s, 5)

# =====================================================================
# 6 TECH STACK
# =====================================================================
s = slide(); title(s, "Technology Stack")
items=[("Language","Python 3.11+ (Windows / Linux VM)"),("Cryptography","cryptography - AES-256-GCM / Fernet"),
    ("Integrity","hashlib - SHA-256 checksums"),("Configuration","PyYAML"),("Logging","Structured JSON Lines"),
    ("CLI / output","argparse + rich"),("Testing","pytest"),("Packaging","PyInstaller (standalone exe)")]
cols=2; cw=(W-2*M-0.3)/cols; ch=1.0
for i,(a,b) in enumerate(items):
    r=i//cols; c=i%cols; x=M+c*(cw+0.3); y=1.7+r*(ch+0.22)
    card(s,x,y,cw,ch)
    txt(s,x+0.25,y+0.14,cw-0.5,0.35,a,size=15,bold=True,color=BLUE,font=HEAD)
    txt(s,x+0.25,y+0.52,cw-0.5,0.4,b,size=13,color=INK)
footer(s, 6)

# =====================================================================
# 7 MODULES TABLE
# =====================================================================
s = slide(); title(s, "Modules mapped to Requirements")
data=[("setup_env.py","\u00a71","Generate synthetic files; write SHA-256 manifest"),
    ("discovery.py","\u00a72","Read-only host / OS / user / drive / file stats"),
    ("demo_engine.py","\u00a73, \u00a76","Encrypt samples to .enc copies; log activity"),
    ("events_sim.py","\u00a75","Append mock security-event journal"),
    ("notice.py","-","On-screen encryption notice (simulation)"),
    ("common/config.py","\u00a74","Load / validate configurable parameters"),
    ("common/logutil.py","\u00a76","Structured eleven-field activity logging"),
    ("recovery/recover.py","\u00a77","Decrypt, rebuild, SHA-256 verify, report")]
rows=len(data)+1
tbl_shape = s.shapes.add_table(rows, 3, Inches(M), Inches(1.7), Inches(W-2*M), Inches(0.56*rows))
tbl = tbl_shape.table
tbl.columns[0].width=Inches(2.8); tbl.columns[1].width=Inches(1.3); tbl.columns[2].width=Inches(7.9)
hdr=["Module","Req.","Responsibility"]
for j,htext in enumerate(hdr):
    cell=tbl.cell(0,j); cell.fill.solid(); cell.fill.fore_color.rgb=NAVY
    cell.vertical_anchor=MSO_ANCHOR.MIDDLE
    p=cell.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER if j==1 else PP_ALIGN.LEFT
    r=p.add_run(); r.text=htext; r.font.bold=True; r.font.color.rgb=WHITE; r.font.size=Pt(13); r.font.name=BODY
for i,row in enumerate(data):
    for j,val in enumerate(row):
        cell=tbl.cell(i+1,j); cell.fill.solid(); cell.fill.fore_color.rgb = CARD if i%2 else WHITE
        cell.vertical_anchor=MSO_ANCHOR.MIDDLE
        cell.margin_left=Inches(0.08); cell.margin_top=Inches(0.02); cell.margin_bottom=Inches(0.02)
        p=cell.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER if j==1 else PP_ALIGN.LEFT
        rn=p.add_run(); rn.text=val
        rn.font.size=Pt(12); rn.font.color.rgb=NAVY if j==0 else INK; rn.font.bold=(j==0)
        rn.font.name=MONO if j==0 else BODY
footer(s, 7)

# =====================================================================
# 8 CRYPTO DEMO
# =====================================================================
s = slide(); title(s, "Cryptographic Demonstration", "Separate encrypted copies - originals are never touched")
steps=[("Synthetic\nsample",ICE,False),("AES-256-GCM\n(authenticated)",BLUE,True),
    ("Self-describing\n.enc container",NAVY2,True),("Original\npreserved",GREEN,True)]
sw=2.55; gap=0.55; totalW=len(steps)*sw+(len(steps)-1)*gap
x=(W-totalW)/2; y=2.3; h=1.5
for i,(t,fill,dark) in enumerate(steps):
    sh=box(s,x,y,sw,h,fill=fill,line=NAVY,lw=1.0)
    shape_text(sh,t,size=15,color=(WHITE if dark else NAVY),bold=True,font=HEAD)
    if i<len(steps)-1:
        arrow(s,x+sw,y+h/2,x+sw+gap,y+h/2,color=INK2,width=2.0)
    x+=sw+gap
notes=["Default cipher AES-256-GCM provides authenticated encryption with a fresh 96-bit nonce per file.",
    "Each output container holds a magic marker, a JSON header (algorithm, nonce, filename) and ciphertext - recovery is self-contained.",
    "Fernet (AES-128-CBC + HMAC) is available as an alternative, selectable in config."]
ny=4.3
for t in notes:
    box(s,M+0.1,ny+0.07,0.14,0.14,fill=BLUE,shape=MSO_SHAPE.OVAL)
    txt(s,M+0.45,ny-0.05,W-2*M-0.5,0.5,t,size=14,color=INK)
    ny+=0.68
footer(s, 8)

# =====================================================================
# 9 ACTIVITY LOGGING
# =====================================================================
s = slide(); title(s, "Activity Logging", "Structured JSON Lines - eleven fields per file, no raw keys")
fields=["timestamp","hostname","username","experiment_id (operation ID)","sample_filename",
    "original_extension","output_extension","algorithm","key_identifier","processing_status","integrity_status"]
card(s,M,1.75,5.6,4.6)
txt(s,M+0.25,1.9,5.1,0.4,"Fields recorded",size=15,bold=True,color=NAVY,font=HEAD)
txt(s,M+0.3,2.35,5.1,3.9,[[("\u2022  "+f,{})] for f in fields],size=12.5,color=INK,space_after=4)
card(s,6.5,1.75,6.2,3.5,fill=NAVY)
rec=('{\n  "timestamp": "2026-12-08T17:34:41Z",\n  "hostname": "lab-vm",\n  "username": "riya",\n'
     '  "experiment_id": "EXP-2026-001",\n  "sample_filename": "documents_000.txt",\n'
     '  "original_extension": ".txt",\n  "output_extension": ".enc",\n  "algorithm": "AES-256-GCM",\n'
     '  "key_identifier": "sha256:5702a6bb657d7066",\n  "processing_status": "SUCCESS"\n}')
txt(s,6.75,1.95,5.75,3.1,[[ (ln,{}) ] for ln in rec.split("\n")],size=11,color=C("D6E2F0"),font=MONO)
card(s,6.5,5.45,6.2,0.9,fill=C("EAF7EE"))
txt(s,6.75,5.5,5.7,0.8,[[("Key safety:  ",{"bold":True,"color":GREEN}),
    ("the raw key is never logged - only a non-reversible SHA-256 key identifier.",{"color":INK})]],
    size=13,anchor=MSO_ANCHOR.MIDDLE)
footer(s, 9)

# =====================================================================
# 10 ENCRYPTION NOTICE
# =====================================================================
s = slide(); title(s, "On-Screen Encryption Notice")
box(s,M,1.8,6.6,4.5,fill=C("1C0A0A"),line=None)
sh=box(s,M,1.8,6.6,0.55,fill=AMBER); shape_text(sh,"ACADEMIC SIMULATION - NOT A REAL ATTACK",size=13,color=C("0B0B0B"),bold=True,font=BODY)
txt(s,M+0.35,2.6,5.9,0.5,"Your files have been encrypted",size=20,bold=True,color=C("FF6B6B"),font=HEAD)
txt(s,M+0.35,3.15,5.9,0.8,"Only synthetic sample files were encrypted, inside an isolated sandbox. No personal or system files were touched.",size=13,color=C("F3DEDE"))
txt(s,M+0.35,4.05,5.9,0.7,[[("[SIMULATED]  ",{"bold":True,"color":C("FFD98A")}),
    ("a real note would demand payment here - this has no payment, wallet, or threat.",{"color":C("FFD98A"),"italic":True})]],size=12)
box(s,M+0.35,4.95,5.9,1.0,fill=C("042410"),line=GREEN,lw=1.0)
txt(s,M+0.6,5.2,5.4,0.6,[[("Recover for free:  ",{"bold":True,"color":C("B8F5C4")}),
    ("python -m recovery.recover",{"color":C("9EFFB4"),"font":MONO})]],size=13,anchor=MSO_ANCHOR.MIDDLE)
txt(s,7.5,1.9,5.2,0.5,"Demonstrates behaviour, not harm",size=17,bold=True,color=NAVY,font=HEAD)
pts=["Mirrors how real ransomware drops a note - the format and behaviour, safely.",
    "Persistent banner labels it an academic simulation.",
    "No payment demand, wallet address, threat, or deadline.",
    "An ordinary browser page: no screen lock, no persistence.",
    "Points to the free, built-in recovery utility."]
y=2.55
for p in pts:
    box(s,7.5,y+0.06,0.14,0.14,fill=GREEN,shape=MSO_SHAPE.OVAL)
    txt(s,7.85,y-0.06,4.9,0.6,p,size=13.5,color=INK)
    y+=0.75
footer(s, 10)

# =====================================================================
# 11 MOCK SECURITY EVENTS
# =====================================================================
s = slide(); title(s, "Mock Security-Event Simulation", "Application-owned journal entries - no real system state is changed")
events=[("BACKUP_CREATED","INFO",GREEN),("RECOVERY_AVAILABLE","INFO",GREEN),
    ("RECOVERY_UNAVAILABLE","WARNING",AMBER),("ACCESS_DENIED","WARNING",AMBER),
    ("FILE_MODIFICATION","WARNING",AMBER),("DIAGNOSTIC","INFO",GREEN),("MONITORING","INFO",GREEN)]
cols=2; cw=(W-2*M-0.3)/cols; ch=0.72
for i,(nm,sev,col) in enumerate(events):
    r=i//cols; c=i%cols; x=M+c*(cw+0.3); y=1.95+r*(ch+0.18)
    card(s,x,y,cw,ch)
    txt(s,x+0.25,y,cw-2.0,ch,nm,size=13,bold=True,color=NAVY,font=MONO,anchor=MSO_ANCHOR.MIDDLE)
    sh=box(s,x+cw-1.5,y+0.19,1.25,0.34,fill=col); shape_text(sh,sev,size=11,color=WHITE,bold=True,font=BODY)
card(s,M,6.15,W-2*M,0.75,fill=CARD)
txt(s,M+0.25,6.15,W-2*M-0.5,0.75,'Every record is tagged  "simulated": true  - no real backup, registry, recovery mechanism, or security tool is touched.',size=13,color=INK,anchor=MSO_ANCHOR.MIDDLE)
footer(s, 11)

# =====================================================================
# 12 SAFETY
# =====================================================================
s = slide(); title(s, "Safety by Design")
txt(s,M,1.75,6,0.4,"Built-in controls",size=17,bold=True,color=GREEN,font=HEAD)
controls=["Sandbox jail - nothing outside lab_workspace/ is reachable",
    "Originals preserved - separate .enc copies (test-verified)",
    "Mock-only events - no real system state changes",
    "No keys in logs - hashed identifier only (test-verified)",
    "Reversible - recovery restores & SHA-256 verifies"]
y=2.25
for c in controls:
    sh=box(s,M,y,0.34,0.34,fill=GREEN); shape_text(sh,"\u2713",size=14,color=WHITE,bold=True,font=BODY)
    txt(s,M+0.5,y-0.06,5.8,0.6,c,size=13,color=INK)
    y+=0.82
txt(s,7.0,1.75,5.7,0.4,"Out of scope - impossible by construction",size=17,bold=True,color=RED,font=HEAD)
nope=["Modifying personal or system files","Privilege escalation","Network activity or propagation",
    "Interfering with security software","Modifying real backups","Arbitrary-directory encryption"]
y=2.25
for c in nope:
    sh=box(s,7.0,y,0.34,0.34,fill=RED); shape_text(sh,"\u2715",size=13,color=WHITE,bold=True,font=BODY)
    txt(s,7.5,y-0.06,5.2,0.5,c,size=13,color=INK)
    y+=0.66
footer(s, 12)

# =====================================================================
# 13 RESULTS
# =====================================================================
s = slide(); title(s, "Results")
metrics=[("8 / 8","tests passed",GREEN),("20","files encrypted",BLUE),("100%","recovered & verified",GREEN),("0","failures",GREEN)]
mw=(W-2*M-3*0.3)/4
for i,(a,b,col) in enumerate(metrics):
    x=M+i*(mw+0.3); y=1.55
    card(s,x,y,mw,1.1)
    txt(s,x,y+0.08,mw,0.6,a,size=28,bold=True,color=col,font=HEAD,align=PP_ALIGN.CENTER)
    txt(s,x,y+0.72,mw,0.35,b,size=12,color=INK2,align=PP_ALIGN.CENTER)
def place_img(fname, cx_center, top, max_h):
    pic = s.shapes.add_picture(os.path.join(HERE,fname), Inches(cx_center), Inches(top), height=Inches(max_h))
    pic.left = Inches(cx_center) - pic.width//2
    return pic
place_img("C1.jpg", 3.6, 2.95, 3.5)
place_img("C2.jpg", 9.75, 2.95, 3.5)
txt(s,M,6.65,W-2*M,0.3,"Dashboard: summary, charts & activity log (left)  |  mock security-event journal (right)",size=11,italic=True,color=INK2)
footer(s, 13)

# =====================================================================
# 14 LIVE DEMO & VM
# =====================================================================
s = slide(); title(s, "Live Demo & VM Workflow")
steps=["Create isolated VM","Install deps, then isolate network","Clean snapshot","python -m src.cli all","python -m recovery.recover","Open dashboard"]
sw=(W-2*M-5*0.25)/6
for i,st in enumerate(steps):
    x=M+i*(sw+0.25); y=2.0
    card(s,x,y,sw,2.0)
    circle(s, x+sw/2-0.3, y+0.25, 0.6, BLUE if i>=3 else NAVY2, str(i+1))
    txt(s,x+0.12,y+1.0,sw-0.24,0.9,st,size=12,color=INK,align=PP_ALIGN.CENTER)
card(s,M,4.5,W-2*M,1.7,fill=C("FFF6E5"))
txt(s,M+0.3,4.5,W-2*M-0.6,1.7,[[("Important:  ",{"bold":True,"color":AMBER}),
    ("install the Python dependencies BEFORE isolating the VM network - otherwise pip cannot reach the internet and the install fails. Install first, then isolate.",{"color":INK})]],
    size=15,anchor=MSO_ANCHOR.MIDDLE)
footer(s, 14)

# =====================================================================
# 15 CONCLUSION
# =====================================================================
s = slide(); bg(s, NAVY)
txt(s,0.9,0.7,11,0.8,"Conclusion",size=34,bold=True,color=WHITE,font=HEAD)
pts=["Reproduces file-encrypting malware behaviour - discovery, encryption, a dropped notice, monitoring, and logging.",
    "Completely safe: synthetic data only, confined to a sandbox, originals preserved, no keys in logs.",
    "Fully reversible and verifiable - 8/8 tests pass and 100% of files recovered and verified."]
y=1.85
for p in pts:
    box(s,0.95,y+0.08,0.16,0.16,fill=GREEN,shape=MSO_SHAPE.OVAL)
    txt(s,1.35,y-0.08,10.9,0.75,p,size=16,color=C("D6E2F0"))
    y+=1.0
sh=box(s,0.9,5.25,11.5,0.9,fill=NAVY2,line=GREEN,lw=1.0)
shape_text(sh,"Contained  |  Reversible  |  Verifiable - by construction, not by convention",size=17,color=C("D6F5DE"),bold=True,font=HEAD)
txt(s,0.9,6.35,11.5,0.5,"Thank you",size=18,italic=True,color=C("9FB3D1"),align=PP_ALIGN.CENTER,font=HEAD)

prs.save(OUT)
print("WROTE", OUT, "slides:", len(prs.slides._sldIdLst))
