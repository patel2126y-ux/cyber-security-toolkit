import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import re, random, string, socket, threading, math
import urllib.request, urllib.parse, urllib.error

# ── Credentials ───────────────────────────────────────────────────────────────
USERNAME = "admin"
PASSWORD = "admin123"

# ── Palette ───────────────────────────────────────────────────────────────────
BG         = "#050a0e"
CARD       = "#0d1f2d"
CARD2      = "#0a1628"
ACCENT     = "#00d4ff"
ACCENT2    = "#7b2fff"
GREEN      = "#00ff88"
RED        = "#ff3355"
ORANGE     = "#ffaa00"
TEXT       = "#cce8ff"
MUTED      = "#4a7fa5"
BORDER     = "#1a3a5c"
BTN_FONT   = ("Consolas", 11, "bold")
LBL_FONT   = ("Consolas", 12)
TITLE_FONT = ("Consolas", 24, "bold")
SMALL_FONT = ("Consolas", 9)

# ══════════════════════════════════════════════════════════════════════════════
#  ANIMATED BACKGROUND ENGINE
# ══════════════════════════════════════════════════════════════════════════════

class MatrixRainBG:
    """Draws animated Matrix-style falling characters on a Canvas."""
    CHARS = "アイウエオカキクケコサシスセソタチツテトナニヌネノ01アイウ10ハヒフヘホ#@!%&<>{}[]ABCDEF01"

    def __init__(self, canvas, color="#00ff88", speed=80):
        self.canvas = canvas
        self.color  = color
        self.speed  = speed
        self.cols   = []
        self._ids   = []
        self._running = True
        canvas.bind("<Configure>", self._on_resize)
        self._setup()
        self._tick()

    def _setup(self):
        w = self.canvas.winfo_width()  or 1200
        h = self.canvas.winfo_height() or 800
        col_w = 18
        n_cols = w // col_w + 2
        self.col_w = col_w
        self.h = h
        self.cols = [
            {"x": i * col_w,
             "y": random.randint(-h, 0),
             "speed": random.uniform(0.5, 2.2),
             "length": random.randint(8, 28),
             "chars": [random.choice(self.CHARS) for _ in range(32)],
             "bright": random.random()}
            for i in range(n_cols)
        ]

    def _on_resize(self, _=None):
        self._setup()

    def _tick(self):
        if not self._running:
            return
        c = self.canvas
        try:
            c.delete("matrix")
            w = c.winfo_width()
            h = c.winfo_height()
            for col in self.cols:
                col["y"] += col["speed"] * 3
                if col["y"] - col["length"] * 16 > h:
                    col["y"] = random.randint(-200, -20)
                    col["speed"] = random.uniform(0.5, 2.2)
                    col["length"] = random.randint(8, 28)
                    col["bright"] = random.random()
                for j in range(col["length"]):
                    cy = col["y"] - j * 16
                    if cy < 0 or cy > h:
                        continue
                    frac = 1 - j / col["length"]
                    if j == 0:
                        alpha_hex = "ff"
                        ch_color  = "#ffffff"
                    else:
                        v = int(frac * 180 * col["bright"] + 20)
                        v = max(0, min(255, v))
                        r = int(v * int(self.color[1:3], 16) / 255)
                        g = int(v * int(self.color[3:5], 16) / 255)
                        b = int(v * int(self.color[5:7], 16) / 255)
                        ch_color = f"#{r:02x}{g:02x}{b:02x}"
                    ch = random.choice(self.CHARS) if random.random() < 0.02 else col["chars"][j % len(col["chars"])]
                    c.create_text(col["x"], cy, text=ch,
                                  fill=ch_color, font=("Consolas", 11),
                                  tags="matrix")
            c.after(self.speed, self._tick)
        except tk.TclError:
            pass

    def stop(self):
        self._running = False


class CircuitBG:
    """Draws animated glowing circuit-board lines + nodes on a Canvas."""
    def __init__(self, canvas):
        self.canvas   = canvas
        self.nodes    = []
        self.pulses   = []
        self._running = True
        canvas.bind("<Configure>", self._on_resize)
        self._setup()
        self._tick()

    def _setup(self):
        w = self.canvas.winfo_width()  or 1200
        h = self.canvas.winfo_height() or 800
        self.w, self.h = w, h
        # Generate random grid-aligned circuit lines
        self.lines = []
        self.nodes = []
        step = 60
        for _ in range(120):
            x1 = random.randrange(0, w, step)
            y1 = random.randrange(0, h, step)
            if random.random() > 0.5:
                x2, y2 = x1 + step * random.randint(1, 5), y1
            else:
                x2, y2 = x1, y1 + step * random.randint(1, 5)
            self.lines.append((x1, y1, x2, y2))
            self.nodes.append((x2, y2))
        # Pulse data-packets travelling along lines
        self.pulses = [
            {"line": random.choice(self.lines),
             "t":    random.random(),
             "speed": random.uniform(0.004, 0.015),
             "color": random.choice([ACCENT, ACCENT2, GREEN])}
            for _ in range(40)
        ]

    def _on_resize(self, _=None):
        self._setup()

    def _tick(self):
        if not self._running:
            return
        c = self.canvas
        try:
            c.delete("circuit")
            # Draw static lines (dim)
            for x1, y1, x2, y2 in self.lines:
                c.create_line(x1, y1, x2, y2, fill="#0a2540", width=1, tags="circuit")
            # Draw nodes
            for nx, ny in self.nodes:
                c.create_oval(nx-3, ny-3, nx+3, ny+3,
                              fill="#0d2a45", outline="#1a4060", tags="circuit")
            # Animate pulses
            for p in self.pulses:
                p["t"] += p["speed"]
                if p["t"] > 1.0:
                    p["t"] = 0.0
                    p["line"] = random.choice(self.lines)
                    p["color"] = random.choice([ACCENT, ACCENT2, GREEN])
                x1, y1, x2, y2 = p["line"]
                t  = p["t"]
                px = x1 + (x2 - x1) * t
                py = y1 + (y2 - y1) * t
                col = p["color"]
                # glow rings
                for r, alpha in [(10, "10"), (6, "30"), (3, "cc")]:
                    gc = col[:1] + col[1:]
                    c.create_oval(px-r, py-r, px+r, py+r,
                                  fill="", outline=col + alpha if len(col)==7 else col,
                                  width=1, tags="circuit")
                c.create_oval(px-2, py-2, px+2, py+2,
                              fill=col, outline=col, tags="circuit")
            c.after(40, self._tick)
        except tk.TclError:
            pass

    def stop(self):
        self._running = False


class HexGridBG:
    """Pulsing hex-grid scanline effect."""
    def __init__(self, canvas, color=ACCENT):
        self.canvas   = canvas
        self.color    = color
        self._phase   = 0
        self._running = True
        self._tick()

    def _tick(self):
        if not self._running:
            return
        c = self.canvas
        try:
            c.delete("hexgrid")
            w = c.winfo_width()  or 1200
            h = c.winfo_height() or 800
            r = 38
            dx = r * 1.732
            dy = r * 1.5
            col = self.color
            self._phase = (self._phase + 1) % 360
            ph = self._phase
            row = 0
            y = -r
            while y < h + r:
                offx = dx/2 if row % 2 else 0
                x = -dx + offx
                while x < w + dx:
                    dist = math.sqrt((x - w/2)**2 + (y - h/2)**2)
                    pulse = 0.3 + 0.25 * math.sin(math.radians(ph) - dist / 120)
                    pulse = max(0.05, min(1.0, pulse))
                    v  = int(pulse * 50)
                    cr = int(v * int(col[1:3], 16) / 255)
                    cg = int(v * int(col[3:5], 16) / 255)
                    cb = int(v * int(col[5:7], 16) / 255)
                    hx_col = f"#{cr:02x}{cg:02x}{cb:02x}"
                    pts = []
                    for ang in range(0, 360, 60):
                        rad = math.radians(ang + 30)
                        pts += [x + r * math.cos(rad), y + r * math.sin(rad)]
                    c.create_polygon(pts, outline=hx_col, fill="", width=1, tags="hexgrid")
                    x += dx
                y  += dy
                row += 1
            c.after(50, self._tick)
        except tk.TclError:
            pass

    def stop(self):
        self._running = False


# ══════════════════════════════════════════════════════════════════════════════
#  SHARED UI HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def styled_btn(parent, text, command, bg=ACCENT, fg=BG, **kw):
    return tk.Button(parent, text=text, command=command,
                     font=BTN_FONT, bg=bg, fg=fg,
                     relief="flat", bd=0, padx=16, pady=7,
                     activebackground=fg, activeforeground=bg,
                     cursor="hand2", **kw)


def change_tool_btn(parent, callback):
    btn = styled_btn(parent, "⟵  Change Tool", callback, bg=CARD2, fg=ACCENT)
    btn.place(relx=1.0, rely=0.0, anchor="ne", x=-20, y=16)


def glowing_label(parent, text, font=TITLE_FONT, color=ACCENT, bg=BG, **kw):
    return tk.Label(parent, text=text, font=font, fg=color, bg=bg, **kw)


def card_frame(parent, width=560, **kw):
    outer = tk.Frame(parent, bg=BORDER, bd=0)
    inner = tk.Frame(outer, bg=CARD, bd=0)
    inner.pack(padx=1, pady=1)
    return outer, inner


def make_canvas_window(title_text):
    win = tk.Tk()
    win.configure(bg=BG)
    win.title(title_text)
    win.state("zoomed")
    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    return win, canvas


def make_toplevel(dash, title_text):
    dash.withdraw()
    win = tk.Toplevel(dash)
    win.configure(bg=BG)
    win.title(title_text)
    win.state("zoomed")
    return win


def tool_page_canvas(win):
    """Create a canvas with circuit bg for tool pages."""
    c = tk.Canvas(win, bg=BG, highlightthickness=0)
    c.pack(fill="both", expand=True)
    bg = CircuitBG(c)
    return c, bg


# ══════════════════════════════════════════════════════════════════════════════
#  LOGIN PAGE  –  Matrix Rain background
# ══════════════════════════════════════════════════════════════════════════════
def show_login():
    win, canvas = make_canvas_window("Cyber Security Toolkit – Login")
    rain = MatrixRainBG(canvas, color="#00ff88", speed=60)

    # Semi-transparent dark overlay
    overlay = canvas.create_rectangle(0, 0, 9999, 9999, fill="#050a0e", stipple="gray50", tags="overlay")

    # Login card
    card = tk.Frame(canvas, bg=CARD, bd=0)
    card_border = tk.Frame(canvas, bg=BORDER, bd=0)

    def place_card(event=None):
        w, h = canvas.winfo_width(), canvas.winfo_height()
        canvas.coords(overlay, 0, 0, w, h)
        canvas.create_window(w//2, h//2, window=card_border, tags="card_border")

    canvas.bind("<Configure>", place_card)

    inner = tk.Frame(card_border, bg=CARD, bd=0)
    inner.pack(padx=2, pady=2)

    # Top accent bar
    accent_bar = tk.Frame(inner, bg=ACCENT, height=3)
    accent_bar.pack(fill="x")

    tk.Label(inner, text="⬡", font=("Arial", 36), bg=CARD, fg=ACCENT).pack(pady=(24, 2))
    tk.Label(inner, text="CYBER SECURITY TOOLKIT",
             font=("Consolas", 15, "bold"), bg=CARD, fg=ACCENT).pack()
    tk.Label(inner, text="", bg=CARD).pack(pady=(2, 10))

    def mk_field(label, show=""):
        row = tk.Frame(inner, bg=CARD)
        row.pack(fill="x", padx=36, pady=(0, 10))
        tk.Label(row, text=label, font=("Consolas", 10), bg=CARD, fg=MUTED, anchor="w").pack(fill="x")
        e = tk.Entry(row, font=("Consolas", 13), bg="#061525", fg=TEXT,
                     insertbackground=ACCENT, relief="flat", bd=0,
                     highlightthickness=1, highlightcolor=ACCENT,
                     highlightbackground=BORDER, show=show, width=26)
        e.pack(fill="x", ipady=7)
        return e

    u_e = mk_field("USERNAME")
    p_e = mk_field("PASSWORD", show="*")

    msg_lbl = tk.Label(inner, text="", font=SMALL_FONT, bg=CARD, fg=RED)
    msg_lbl.pack()

    def do_login():
        if u_e.get() == USERNAME and p_e.get() == PASSWORD:
            rain.stop()
            win.destroy()
            show_dashboard()
        else:
            msg_lbl.config(text="✗  Invalid credentials")

    def do_skip():
        rain.stop()
        win.destroy()
        show_dashboard()

    btn_f = tk.Frame(inner, bg=CARD)
    btn_f.pack(fill="x", padx=36, pady=(10, 6))
    styled_btn(btn_f, "LOGIN", do_login, bg=ACCENT).pack(fill="x", ipady=5)

    tk.Frame(inner, bg=BORDER, height=1).pack(fill="x", padx=36, pady=6)
    styled_btn(inner, "Skip  →", do_skip, bg=CARD2, fg=MUTED).pack(padx=36, fill="x", pady=(0, 24))

    tk.Label(win, text="Developed by Harsh Patel",
             font=SMALL_FONT, bg=BG, fg=MUTED).place(relx=0.5, rely=1.0, anchor="s", y=-8)

    win.mainloop()


# ══════════════════════════════════════════════════════════════════════════════
#  DASHBOARD  –  Hex-grid background
# ══════════════════════════════════════════════════════════════════════════════
TOOLS = [
    ("🔑", "Password Tools",    "Checker · Generator · Show/Hide", "#00ff88"),
    ("🔌", "Port Scanner",      "Scan open ports on any host",     "#00d4ff"),
    ("📷", "QR Generator",      "Generate QR codes instantly",     "#7b2fff"),
    ("🔒", "Encrypt/Decrypt",   "AES encryption & decryption",     "#ffaa00"),
    ("🌐", "URL Checker",       "Check URL safety & details",      "#00d4ff"),
    ("🎣", "Phishing Detector", "Detect phishing & fake sites",    "#ff3355"),
]


def show_dashboard(parent_win=None):
    if parent_win:
        parent_win.destroy()

    win = tk.Tk()
    win.configure(bg=BG)
    win.title("Cyber Security Toolkit – Dashboard")
    win.state("zoomed")

    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    hex_bg = HexGridBG(canvas, color=ACCENT)

    # Title overlay
    title_frame = tk.Frame(canvas, bg=BG)
    canvas.create_window(0, 0, window=title_frame, anchor="nw", tags="title_f")

    def place_title(e=None):
        canvas.coords("title_f", canvas.winfo_width()//2 - title_frame.winfo_reqwidth()//2, 20)

    canvas.bind("<Configure>", place_title)

    glowing_label(title_frame, "◈  CYBER SECURITY TOOLKIT  ◈",
                  font=("Consolas", 26, "bold"), color=ACCENT, bg=BG).pack()
    glowing_label(title_frame, "Select a tool below to get started",
                  font=("Consolas", 11), color=MUTED, bg=BG).pack()

    # Tool cards grid
    grid_frame = tk.Frame(canvas, bg=BG)
    canvas.create_window(0, 0, window=grid_frame, anchor="nw", tags="grid_f")

    def place_grid(e=None):
        gw = grid_frame.winfo_reqwidth()
        gh = grid_frame.winfo_reqheight()
        cw = canvas.winfo_width()
        ch = canvas.winfo_height()
        canvas.coords("grid_f", (cw - gw)//2, (ch - gh)//2 + 30)

    canvas.bind("<Configure>", lambda e: (place_title(e), place_grid(e)))

    handlers = [
        lambda: (hex_bg.stop(), show_password_tool(win)),
        lambda: (hex_bg.stop(), show_port_scanner(win)),
        lambda: (hex_bg.stop(), show_qr_generator(win)),
        lambda: (hex_bg.stop(), show_encrypt_decrypt(win)),
        lambda: (hex_bg.stop(), show_url_checker(win)),
        lambda: (hex_bg.stop(), show_phishing_detector(win)),
    ]

    for i, ((icon, name, desc, col), handler) in enumerate(zip(TOOLS, handlers)):
        outer = tk.Frame(grid_frame, bg=col, bd=0)
        outer.grid(row=i//3, column=i%3, padx=14, pady=14)
        inner = tk.Frame(outer, bg=CARD2, bd=0)
        inner.pack(padx=1, pady=1, ipadx=22, ipady=16)

        tk.Label(inner, text=icon, font=("Arial", 34), bg=CARD2, fg=col).pack()
        tk.Label(inner, text=name, font=("Consolas", 13, "bold"), bg=CARD2, fg=TEXT).pack(pady=(4,2))
        tk.Label(inner, text=desc, font=("Consolas", 9), bg=CARD2, fg=MUTED, wraplength=170).pack()
        styled_btn(inner, "Launch →", handler, bg=col, fg=BG).pack(pady=(14, 4))

    tk.Label(win, text="Developed by Harsh Patel",
             font=SMALL_FONT, bg=BG, fg=MUTED).place(relx=0.5, rely=1.0, anchor="s", y=-6)

    win.mainloop()


# ══════════════════════════════════════════════════════════════════════════════
#  SHARED: return-to-dashboard helper
# ══════════════════════════════════════════════════════════════════════════════
def back_to_dash(win, bg_obj, dash):
    bg_obj.stop()
    win.destroy()
    dash.deiconify()


# ══════════════════════════════════════════════════════════════════════════════
#  TOOL 1 – PASSWORD TOOLS  (Circuit BG)
# ══════════════════════════════════════════════════════════════════════════════
def show_password_tool(dash):
    win = make_toplevel(dash, "Password Tools")
    win.protocol("WM_DELETE_WINDOW", lambda: back_to_dash(win, cbg, dash))

    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    cbg = CircuitBG(canvas)

    change_tool_btn(win, lambda: back_to_dash(win, cbg, dash))

    # Card
    card = tk.Frame(canvas, bg=CARD2, bd=0)
    border = tk.Frame(canvas, bg=GREEN, bd=0)
    inner = tk.Frame(border, bg=CARD2)
    inner.pack(padx=1, pady=1)
    canvas.create_window(0, 0, window=border, anchor="nw", tags="card")
    canvas.bind("<Configure>", lambda e: canvas.coords(
        "card", canvas.winfo_width()//2 - border.winfo_reqwidth()//2,
        canvas.winfo_height()//2 - border.winfo_reqheight()//2))

    tk.Frame(inner, bg=GREEN, height=3).pack(fill="x")
    glowing_label(inner, "🔑  Password Tools", color=GREEN, bg=CARD2,
                  font=("Consolas", 18, "bold")).pack(pady=(16, 12))

    pw_var = tk.StringVar()
    pw_entry = tk.Entry(inner, textvariable=pw_var, font=("Consolas", 14),
                        bg="#061525", fg=TEXT, insertbackground=GREEN,
                        relief="flat", bd=0, highlightthickness=1,
                        highlightcolor=GREEN, highlightbackground=BORDER,
                        show="*", width=32)
    pw_entry.pack(padx=30, ipady=8)

    strength_lbl = tk.Label(inner, text="Strength: —",
                             font=("Consolas", 13, "bold"), bg=CARD2, fg=MUTED)
    strength_lbl.pack(pady=(12, 4))

    req_lbl = tk.Label(inner, text="", font=("Consolas", 11), bg=CARD2, fg=TEXT, justify="left")
    req_lbl.pack(pady=(0, 10), padx=30)

    def update(*_):
        pw = pw_var.get()
        checks = [
            ("At least 8 characters", len(pw) >= 8),
            ("Uppercase letter",       bool(re.search(r"[A-Z]", pw))),
            ("Lowercase letter",       bool(re.search(r"[a-z]", pw))),
            ("Number",                 bool(re.search(r"\d", pw))),
            ("Special character",      bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', pw))),
        ]
        score = sum(v for _, v in checks)
        lines = []
        for t, v in checks:
            color_tag = GREEN if v else RED
            lines.append(("✓  " if v else "✗  ") + t)
        req_lbl.config(text="\n".join(lines))
        if score <= 2:
            strength_lbl.config(text="Strength: ██░░░  Weak",   fg=RED)
        elif score <= 4:
            strength_lbl.config(text="Strength: ████░  Medium", fg=ORANGE)
        else:
            strength_lbl.config(text="Strength: █████  Strong", fg=GREEN)

    pw_var.trace_add("write", update)

    def generate():
        chars = string.ascii_uppercase + string.ascii_lowercase + string.digits + "!@#$%^&*"
        pw_var.set("".join(random.choice(chars) for _ in range(16)))

    tog_btn_ref = [None]
    def toggle():
        if pw_entry.cget("show") == "*":
            pw_entry.config(show="")
            tog_btn_ref[0].config(text="🙈  Hide Password")
        else:
            pw_entry.config(show="*")
            tog_btn_ref[0].config(text="👁  Show Password")

    btn_row = tk.Frame(inner, bg=CARD2)
    btn_row.pack(pady=(8, 24))
    styled_btn(btn_row, "⚙  Generate", generate, bg=GREEN, fg=BG).pack(side="left", padx=6)
    tog = styled_btn(btn_row, "👁  Show Password", toggle, bg=CARD, fg=MUTED)
    tog.pack(side="left", padx=6)
    tog_btn_ref[0] = tog


# ══════════════════════════════════════════════════════════════════════════════
#  TOOL 2 – PORT SCANNER  (Matrix Rain BG)
# ══════════════════════════════════════════════════════════════════════════════
def show_port_scanner(dash):
    win = make_toplevel(dash, "Port Scanner")

    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    rain = MatrixRainBG(canvas, color="#00d4ff", speed=70)
    overlay = canvas.create_rectangle(0, 0, 9999, 9999, fill=BG, stipple="gray75", tags="ov")
    canvas.bind("<Configure>", lambda e: canvas.coords("ov", 0, 0, canvas.winfo_width(), canvas.winfo_height()))

    win.protocol("WM_DELETE_WINDOW", lambda: back_to_dash(win, rain, dash))
    change_tool_btn(win, lambda: back_to_dash(win, rain, dash))

    border = tk.Frame(canvas, bg=ACCENT, bd=0)
    inner  = tk.Frame(border, bg=CARD2); inner.pack(padx=1, pady=1)
    canvas.create_window(0,0, window=border, anchor="nw", tags="card")
    canvas.bind("<Configure>", lambda e: (
        canvas.coords("ov", 0,0, e.width, e.height),
        canvas.coords("card", e.width//2 - border.winfo_reqwidth()//2,
                      e.height//2 - border.winfo_reqheight()//2)))

    tk.Frame(inner, bg=ACCENT, height=3).pack(fill="x")
    glowing_label(inner, "🔌  Port Scanner", color=ACCENT, bg=CARD2,
                  font=("Consolas", 18, "bold")).pack(pady=(16, 12))

    def mk_field(lbl, default, w=32):
        tk.Label(inner, text=lbl, font=("Consolas", 10), bg=CARD2, fg=MUTED, anchor="w").pack(
            fill="x", padx=30)
        e = tk.Entry(inner, font=("Consolas", 12), bg="#061525", fg=TEXT,
                     insertbackground=ACCENT, relief="flat", bd=0,
                     highlightthickness=1, highlightcolor=ACCENT,
                     highlightbackground=BORDER, width=w)
        e.insert(0, default); e.pack(padx=30, ipady=6, pady=(2,8), fill="x")
        return e

    host_e  = mk_field("TARGET HOST / IP", "127.0.0.1")
    start_e = mk_field("START PORT", "1")
    end_e   = mk_field("END PORT", "1024")

    prog = ttk.Progressbar(inner, mode="indeterminate")
    prog.pack(fill="x", padx=30, pady=(4,2))
    status_l = tk.Label(inner, text="", font=SMALL_FONT, bg=CARD2, fg=MUTED)
    status_l.pack()

    out = tk.Text(inner, font=("Consolas", 10), bg="#020d18", fg=GREEN,
                  relief="flat", bd=0, height=10, state="disabled", width=58)
    out.pack(padx=30, pady=(6,4))

    scan_btn = styled_btn(inner, "▶  Start Scan", None, bg=ACCENT, fg=BG)
    scan_btn.pack(pady=(4,20))

    def scan():
        host = host_e.get().strip()
        try: sp = int(start_e.get()); ep = int(end_e.get())
        except: messagebox.showerror("Error", "Ports must be integers", parent=win); return
        out.config(state="normal"); out.delete("1.0","end"); out.config(state="disabled")
        prog.start(10); scan_btn.config(state="disabled")

        def worker():
            found = []
            for p in range(sp, ep+1):
                try:
                    s = socket.socket(); s.settimeout(0.25)
                    if s.connect_ex((host, p)) == 0:
                        found.append(p)
                        try: svc = socket.getservbyport(p)
                        except: svc = "unknown"
                        win.after(0, lambda pp=p, sv=svc: add(f"  ✓  PORT {pp:5d}  OPEN  [{sv}]\n"))
                    s.close()
                except: pass
                win.after(0, lambda pp=p: status_l.config(text=f"Scanning port {pp}…", fg=MUTED))
            win.after(0, lambda: finish(found))

        def add(t):
            out.config(state="normal"); out.insert("end", t); out.see("end"); out.config(state="disabled")

        def finish(ports):
            prog.stop(); scan_btn.config(state="normal")
            status_l.config(text=f"Done — {len(ports)} open port(s) found.",
                            fg=GREEN if ports else RED)
            if not ports: add("  No open ports found in range.\n")

        threading.Thread(target=worker, daemon=True).start()

    scan_btn.config(command=scan)


# ══════════════════════════════════════════════════════════════════════════════
#  TOOL 3 – QR CODE GENERATOR  (Circuit BG)
# ══════════════════════════════════════════════════════════════════════════════
def show_qr_generator(dash):
    try:
        import qrcode
        from PIL import Image, ImageTk
    except ImportError:
        messagebox.showerror("Missing Library", "pip install qrcode[pil] Pillow"); return

    win = make_toplevel(dash, "QR Code Generator")

    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    cbg = CircuitBG(canvas)
    win.protocol("WM_DELETE_WINDOW", lambda: back_to_dash(win, cbg, dash))
    change_tool_btn(win, lambda: back_to_dash(win, cbg, dash))

    border = tk.Frame(canvas, bg=ACCENT2, bd=0)
    inner  = tk.Frame(border, bg=CARD2); inner.pack(padx=1, pady=1)
    canvas.create_window(0,0, window=border, anchor="nw", tags="card")
    canvas.bind("<Configure>", lambda e: canvas.coords(
        "card", e.width//2 - border.winfo_reqwidth()//2,
        e.height//2 - border.winfo_reqheight()//2))

    tk.Frame(inner, bg=ACCENT2, height=3).pack(fill="x")
    glowing_label(inner, "📷  QR Code Generator", color=ACCENT2, bg=CARD2,
                  font=("Consolas", 18, "bold")).pack(pady=(16, 10))

    txt_e = tk.Entry(inner, font=("Consolas", 13), bg="#061525", fg=TEXT,
                     insertbackground=ACCENT2, relief="flat", bd=0,
                     highlightthickness=1, highlightcolor=ACCENT2,
                     highlightbackground=BORDER, width=40)
    txt_e.insert(0, "https://")
    txt_e.pack(padx=30, ipady=8)

    qr_lbl = tk.Label(inner, bg=CARD2)
    qr_lbl.pack(pady=12)

    ref = [None]
    save_btn = styled_btn(inner, "💾  Save PNG", None, bg=CARD, fg=MUTED, state="disabled")

    def gen():
        data = txt_e.get().strip()
        if not data: messagebox.showwarning("Empty", "Enter text or URL", parent=win); return
        qr = qrcode.QRCode(box_size=6, border=3)
        qr.add_data(data); qr.make(fit=True)
        img = qr.make_image(fill_color="#0d0d0d", back_color="#f0f0ff")
        photo = ImageTk.PhotoImage(img)
        ref[0] = (img, photo)
        qr_lbl.config(image=photo)
        save_btn.config(state="normal", bg=ACCENT2, fg=BG)

    def save():
        if not ref[0]: return
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG","*.png")], parent=win)
        if path: ref[0][0].save(path); messagebox.showinfo("Saved", path, parent=win)

    save_btn.config(command=save)
    styled_btn(inner, "⚡  Generate QR", gen, bg=ACCENT2, fg=BG).pack(pady=(4,4))
    save_btn.pack(pady=(0,24))


# ══════════════════════════════════════════════════════════════════════════════
#  TOOL 4 – ENCRYPT / DECRYPT  (Hex-grid BG)
# ══════════════════════════════════════════════════════════════════════════════
def show_encrypt_decrypt(dash):
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        messagebox.showerror("Missing Library", "pip install cryptography"); return

    win = make_toplevel(dash, "Encrypt / Decrypt")

    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    hbg = HexGridBG(canvas, color=ORANGE)
    win.protocol("WM_DELETE_WINDOW", lambda: back_to_dash(win, hbg, dash))
    change_tool_btn(win, lambda: back_to_dash(win, hbg, dash))

    border = tk.Frame(canvas, bg=ORANGE, bd=0)
    inner  = tk.Frame(border, bg=CARD2); inner.pack(padx=1, pady=1)
    canvas.create_window(0,0, window=border, anchor="nw", tags="card")
    canvas.bind("<Configure>", lambda e: canvas.coords(
        "card", e.width//2 - border.winfo_reqwidth()//2,
        e.height//2 - border.winfo_reqheight()//2))

    tk.Frame(inner, bg=ORANGE, height=3).pack(fill="x")
    glowing_label(inner, "🔒  Encrypt / Decrypt", color=ORANGE, bg=CARD2,
                  font=("Consolas", 18, "bold")).pack(pady=(16, 10))

    key_row = tk.Frame(inner, bg=CARD2)
    key_row.pack(fill="x", padx=30)
    tk.Label(key_row, text="Key:", font=("Consolas", 10), bg=CARD2, fg=MUTED).pack(side="left")
    key_var = tk.StringVar()
    key_e = tk.Entry(key_row, textvariable=key_var, font=("Consolas", 9),
                     bg="#061525", fg=TEXT, insertbackground=ORANGE,
                     relief="flat", bd=0, highlightthickness=1,
                     highlightcolor=ORANGE, highlightbackground=BORDER, width=44)
    key_e.pack(side="left", padx=(6,6), ipady=4)

    def new_key():
        key_var.set(Fernet.generate_key().decode())

    styled_btn(key_row, "New", new_key, bg=ORANGE, fg=BG).pack(side="left")
    new_key()

    def txt_area(lbl):
        tk.Label(inner, text=lbl, font=("Consolas", 10), bg=CARD2, fg=MUTED, anchor="w").pack(
            fill="x", padx=30, pady=(10,2))
        t = tk.Text(inner, font=("Consolas", 11), bg="#061525", fg=TEXT,
                    insertbackground=ORANGE, relief="flat", bd=0,
                    highlightthickness=1, highlightcolor=ORANGE,
                    highlightbackground=BORDER, height=5, width=58)
        t.pack(fill="x", padx=30, ipady=4)
        return t

    in_t  = txt_area("INPUT TEXT")
    out_t = txt_area("OUTPUT")

    def run(mode):
        k = key_var.get().strip(); d = in_t.get("1.0","end").strip()
        if not k or not d:
            messagebox.showwarning("Missing", "Provide key and input text.", parent=win); return
        try:
            f = Fernet(k.encode())
            res = f.encrypt(d.encode()).decode() if mode=="encrypt" else f.decrypt(d.encode()).decode()
            out_t.config(state="normal"); out_t.delete("1.0","end"); out_t.insert("1.0", res)
        except Exception as ex:
            messagebox.showerror("Error", str(ex), parent=win)

    br = tk.Frame(inner, bg=CARD2); br.pack(pady=(12,24))
    styled_btn(br, "🔒  Encrypt", lambda: run("encrypt"), bg=GREEN, fg=BG).pack(side="left", padx=8)
    styled_btn(br, "🔓  Decrypt", lambda: run("decrypt"), bg=ORANGE, fg=BG).pack(side="left", padx=8)


# ══════════════════════════════════════════════════════════════════════════════
#  TOOL 5 – URL CHECKER  (Matrix Rain BG)
# ══════════════════════════════════════════════════════════════════════════════
def show_url_checker(dash):
    win = make_toplevel(dash, "URL Checker")

    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    rain = MatrixRainBG(canvas, color="#00d4ff", speed=80)
    ov = canvas.create_rectangle(0,0,9999,9999, fill=BG, stipple="gray75", tags="ov")

    win.protocol("WM_DELETE_WINDOW", lambda: back_to_dash(win, rain, dash))
    change_tool_btn(win, lambda: back_to_dash(win, rain, dash))

    border = tk.Frame(canvas, bg=ACCENT, bd=0)
    inner  = tk.Frame(border, bg=CARD2); inner.pack(padx=1, pady=1)
    canvas.create_window(0,0, window=border, anchor="nw", tags="card")

    def place(e=None):
        w = canvas.winfo_width(); h = canvas.winfo_height()
        canvas.coords("ov", 0, 0, w, h)
        canvas.coords("card", w//2 - border.winfo_reqwidth()//2,
                      h//2 - border.winfo_reqheight()//2)

    canvas.bind("<Configure>", place)

    tk.Frame(inner, bg=ACCENT, height=3).pack(fill="x")
    glowing_label(inner, "🌐  URL Checker", color=ACCENT, bg=CARD2,
                  font=("Consolas", 18, "bold")).pack(pady=(16, 10))

    url_e = tk.Entry(inner, font=("Consolas", 13), bg="#061525", fg=TEXT,
                     insertbackground=ACCENT, relief="flat", bd=0,
                     highlightthickness=1, highlightcolor=ACCENT,
                     highlightbackground=BORDER, width=52)
    url_e.insert(0, "https://example.com")
    url_e.pack(padx=30, ipady=8)

    out = tk.Text(inner, font=("Consolas", 10), bg="#020d18", fg=TEXT,
                  relief="flat", bd=0, height=14, state="disabled", width=60)
    out.pack(padx=30, pady=(8,4))
    for tag, col in [("ok",GREEN),("warn",ORANGE),("bad",RED),("head",ACCENT)]:
        out.tag_config(tag, foreground=col,
                       font=("Consolas",10,"bold") if tag=="head" else ("Consolas",10))

    prog = ttk.Progressbar(inner, mode="indeterminate")
    prog.pack(fill="x", padx=30, pady=(4,4))
    chk_btn = styled_btn(inner, "🔍  Check URL", None, bg=ACCENT, fg=BG)
    chk_btn.pack(pady=(4,20))

    def ap(text, tag=""):
        out.config(state="normal"); out.insert("end", text, tag)
        out.see("end"); out.config(state="disabled")

    def check():
        url = url_e.get().strip()
        if not url: messagebox.showwarning("Empty","Enter a URL",parent=win); return
        if not url.startswith(("http://","https://")): url = "https://" + url
        out.config(state="normal"); out.delete("1.0","end"); out.config(state="disabled")
        prog.start(10); chk_btn.config(state="disabled")

        def worker():
            try:
                p = urllib.parse.urlparse(url)
                h = p.hostname or ""
                win.after(0, lambda: ap("─── URL Info ─────────────────────\n","head"))
                win.after(0, lambda: ap(f"  URL    : {url}\n"))
                win.after(0, lambda: ap(f"  Scheme : {p.scheme}\n",
                                        "ok" if p.scheme=="https" else "warn"))
                win.after(0, lambda: ap(f"  Host   : {h}\n"))
                win.after(0, lambda: ap(f"  Path   : {p.path or '/'}\n"))
                win.after(0, lambda: ap("  ✓ HTTPS\n","ok") if p.scheme=="https"
                          else ap("  ⚠ No HTTPS!\n","warn"))

                win.after(0, lambda: ap("\n─── Security ─────────────────────\n","head"))
                pats = [
                    (r"\d{1,3}(\.\d{1,3}){3}", "IP used as domain"),
                    (r"@",                       "@ in URL (phishing)"),
                    (r"(login|verify|secure|account|update|confirm)", "Suspicious keyword"),
                    (r"(\.ru|\.cn|\.tk|\.ml|\.ga|\.cf)$",           "High-risk TLD"),
                ]
                issues = False
                for pat, msg in pats:
                    if re.search(pat, url, re.I):
                        win.after(0, lambda m=msg: ap(f"  ⚠ {m}\n","warn")); issues=True
                if not issues:
                    win.after(0, lambda: ap("  ✓ No suspicious patterns\n","ok"))

                win.after(0, lambda: ap("\n─── Reachability ─────────────────\n","head"))
                try:
                    r = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
                    resp = urllib.request.urlopen(r, timeout=6)
                    code = resp.getcode()
                    win.after(0, lambda c=code: ap(f"  HTTP {c}\n","ok" if 200<=c<300 else "warn"))
                    win.after(0, lambda: ap("  ✓ Reachable\n","ok"))
                except urllib.error.HTTPError as he:
                    win.after(0, lambda e=he: ap(f"  HTTP {e.code} {e.reason}\n","bad"))
                except Exception as ex:
                    win.after(0, lambda e=ex: ap(f"  ✗ Unreachable: {e}\n","bad"))
                try:
                    ip = socket.gethostbyname(h)
                    win.after(0, lambda i=ip: ap(f"  IP: {i}\n"))
                except:
                    win.after(0, lambda: ap("  ✗ DNS failed\n","bad"))
            except Exception as ex:
                win.after(0, lambda e=ex: ap(f"Error: {e}\n","bad"))
            win.after(0, lambda: (prog.stop(), chk_btn.config(state="normal")))

        threading.Thread(target=worker, daemon=True).start()

    chk_btn.config(command=check)


# ══════════════════════════════════════════════════════════════════════════════
#  TOOL 6 – PHISHING DETECTOR  (Matrix Rain RED BG)
# ══════════════════════════════════════════════════════════════════════════════
def show_phishing_detector(dash):
    win = make_toplevel(dash, "Phishing Detector")

    canvas = tk.Canvas(win, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    rain = MatrixRainBG(canvas, color="#ff3355", speed=65)
    ov = canvas.create_rectangle(0,0,9999,9999, fill=BG, stipple="gray75", tags="ov")

    win.protocol("WM_DELETE_WINDOW", lambda: back_to_dash(win, rain, dash))
    change_tool_btn(win, lambda: back_to_dash(win, rain, dash))

    border = tk.Frame(canvas, bg=RED, bd=0)
    inner  = tk.Frame(border, bg=CARD2); inner.pack(padx=1, pady=1)
    canvas.create_window(0,0, window=border, anchor="nw", tags="card")

    def place(e=None):
        w = canvas.winfo_width(); h = canvas.winfo_height()
        canvas.coords("ov", 0, 0, w, h)
        canvas.coords("card", w//2 - border.winfo_reqwidth()//2,
                      h//2 - border.winfo_reqheight()//2)

    canvas.bind("<Configure>", place)

    tk.Frame(inner, bg=RED, height=3).pack(fill="x")
    glowing_label(inner, "🎣  Phishing Detector", color=RED, bg=CARD2,
                  font=("Consolas", 18, "bold")).pack(pady=(16, 4))
    tk.Label(inner, text="20+ heuristic checks · live DNS · redirect detection",
             font=SMALL_FONT, bg=CARD2, fg=MUTED).pack(pady=(0,10))

    url_e = tk.Entry(inner, font=("Consolas", 13), bg="#061525", fg=TEXT,
                     insertbackground=RED, relief="flat", bd=0,
                     highlightthickness=1, highlightcolor=RED,
                     highlightbackground=BORDER, width=54)
    url_e.insert(0, "https://")
    url_e.pack(padx=30, ipady=8)

    verdict_lbl = tk.Label(inner, text="", font=("Consolas", 13, "bold"), bg=CARD2)
    verdict_lbl.pack(pady=(10,4))

    bar_row = tk.Frame(inner, bg=CARD2)
    bar_row.pack(fill="x", padx=30)
    tk.Label(bar_row, text="Risk:", font=("Consolas",10), bg=CARD2, fg=MUTED).pack(side="left")
    risk_bar = ttk.Progressbar(bar_row, length=360, maximum=100, mode="determinate")
    risk_bar.pack(side="left", padx=8)
    risk_pct = tk.Label(bar_row, text="0/100", font=("Consolas",11,"bold"), bg=CARD2, fg=TEXT)
    risk_pct.pack(side="left")

    out = tk.Text(inner, font=("Consolas", 10), bg="#020d18", fg=TEXT,
                  relief="flat", bd=0, height=13, state="disabled", width=60)
    out.pack(padx=30, pady=(8,4))
    for tag, col in [("ok",GREEN),("warn",ORANGE),("bad",RED),
                     ("head",ACCENT),("safe",GREEN),("phish",RED),("sus",ORANGE)]:
        out.tag_config(tag, foreground=col,
                       font=("Consolas",11,"bold") if tag in ("safe","phish","sus","head")
                       else ("Consolas",10))

    prog = ttk.Progressbar(inner, mode="indeterminate")
    prog.pack(fill="x", padx=30, pady=(4,4))
    scan_btn = styled_btn(inner, "🔍  Scan for Phishing", None, bg=RED, fg=BG)
    scan_btn.pack(pady=(4,20))

    def ap(text, tag=""):
        out.config(state="normal"); out.insert("end", text, tag)
        out.see("end"); out.config(state="disabled")

    PHISH_KW = ["login","signin","verify","secure","account","update","confirm",
                "banking","paypal","password","credential","ebay","amazon","apple",
                "microsoft","google","support","unusual","suspended","urgent","click","free"]
    SUS_TLDS = {".tk",".ml",".ga",".cf",".gq",".xyz",".top",".club",
                ".online",".site",".icu",".info",".biz",".ru",".cn"}
    BRANDS   = ["paypal","apple","google","microsoft","amazon","facebook","instagram",
                "netflix","bank","chase","wellsfargo","citibank","ebay","linkedin",
                "twitter","dropbox","adobe"]

    def analyse(url):
        findings = []; score = 0
        if not url.startswith(("http://","https://")): url = "https://" + url
        try:
            p = urllib.parse.urlparse(url)
            host = (p.hostname or "").lower()
            path = (p.path or "").lower()
            full = url.lower()
        except Exception as e:
            return 100, [(f"Cannot parse URL: {e}","bad")]

        if p.scheme=="http":
            findings.append(("No HTTPS — plain text connection","bad")); score+=15
        else:
            findings.append(("HTTPS present","ok"))

        if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host):
            findings.append(("IP address used as hostname","bad")); score+=20

        for tld in SUS_TLDS:
            if host.endswith(tld):
                findings.append((f"High-risk TLD: {tld}","bad")); score+=12; break
        else:
            findings.append(("TLD looks normal","ok"))

        if len(host)>50:
            findings.append((f"Very long domain ({len(host)} chars)","warn")); score+=8
        if len(host.split("."))>4:
            findings.append(("Many subdomain levels","warn")); score+=10
        if "@" in url:
            findings.append(("@ in URL — classic phishing trick","bad")); score+=20
        if "//" in path:
            findings.append(("Double slashes in path","warn")); score+=8

        kw = [k for k in PHISH_KW if k in full]
        if kw:
            findings.append((f"Phishing keywords: {', '.join(kw[:5])}","bad"))
            score += min(len(kw)*5, 20)
        else:
            findings.append(("No phishing keywords found","ok"))

        for brand in BRANDS:
            if brand in host:
                if not re.search(rf"(^|\.){re.escape(brand)}\.(com|org|net|co)$", host):
                    findings.append((f"Brand impersonation: '{brand}' in unofficial domain","bad"))
                    score+=25; break

        hc = host.count("-")
        if hc>=3: findings.append((f"Many hyphens ({hc}) — evasion tactic","warn")); score+=8
        elif hc>=1: findings.append((f"Hyphens in domain ({hc})","warn")); score+=3

        digs = sum(c.isdigit() for c in host.replace(".",""))
        if digs>=4: findings.append((f"Many digits in domain ({digs})","warn")); score+=6

        if len(url)>100: findings.append((f"Very long URL ({len(url)} chars)","warn")); score+=8
        elif len(url)>75: findings.append((f"Long URL ({len(url)} chars)","warn")); score+=4

        if p.port and p.port not in (80,443):
            findings.append((f"Non-standard port: {p.port}","warn")); score+=10

        try:
            req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
            resp= urllib.request.urlopen(req, timeout=6)
            final = resp.geturl()
            if final.lower() != url.lower():
                findings.append((f"Redirects to: {final[:70]}","warn")); score+=8
            else:
                findings.append(("No unexpected redirect","ok"))
        except urllib.error.HTTPError as he:
            findings.append((f"HTTP {he.code} error","warn")); score+=5
        except:
            findings.append(("URL unreachable","warn")); score+=5

        try:
            ip = socket.gethostbyname(host)
            findings.append((f"Resolved to IP: {ip}","ok"))
        except:
            findings.append(("Cannot resolve domain","bad")); score+=15

        return min(score,100), findings

    def scan():
        url = url_e.get().strip()
        if not url or url=="https://":
            messagebox.showwarning("Empty","Enter a URL to scan.",parent=win); return
        out.config(state="normal"); out.delete("1.0","end"); out.config(state="disabled")
        verdict_lbl.config(text=""); risk_bar["value"]=0; risk_pct.config(text="0/100")
        prog.start(10); scan_btn.config(state="disabled")

        def worker():
            score, findings = analyse(url)
            win.after(0, lambda: ap("─── Detection Results ──────────────────────────\n","head"))
            for msg,tag in findings:
                sym = "✓" if tag=="ok" else ("⚠" if tag=="warn" else "✗")
                win.after(0, lambda m=msg,t=tag,s=sym: ap(f"  {s}  {m}\n",t))
            win.after(0, lambda: ap("\n─── Verdict ────────────────────────────────────\n","head"))

            if score>=60:
                vt="  🚨  HIGH RISK — Likely Phishing!"; vtag="phish"; vc=RED
            elif score>=30:
                vt="  ⚠   SUSPICIOUS — Proceed with Caution"; vtag="sus"; vc=ORANGE
            else:
                vt="  ✅  LIKELY SAFE"; vtag="safe"; vc=GREEN

            vtext = f"{vt}  (Score: {score}/100)"
            win.after(0, lambda: ap(vtext+"\n", vtag))
            win.after(0, lambda: verdict_lbl.config(text=vtext.strip(), fg=vc))
            win.after(0, lambda: risk_bar.config(value=score))
            win.after(0, lambda: risk_pct.config(text=f"{score}/100", fg=vc))
            win.after(0, lambda: (prog.stop(), scan_btn.config(state="normal")))

        threading.Thread(target=worker, daemon=True).start()

    scan_btn.config(command=scan)


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    show_login()
