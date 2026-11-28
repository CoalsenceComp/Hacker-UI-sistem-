#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
N E X U S  //  G H O S T W I R E   —   interfaz "hacker de película"
=====================================================================
Los comandos ofensivos (hack, ddos, sqli, exploit, wifi...) son TEATRO: no envían nada.
Los paneles NET INTEL / THREAT FEED y los comandos de "red real" (myip, ping, dns, ssl,
headers, cve, kev, speedtest, rtrace, lscan) usan tu internet SOLO para leer/medir.
Solo usa la librería estándar (tkinter). Ejecuta:

    python hacker_ui.py            (con internet)
    python hacker_ui.py --offline  (sin tocar la red: paneles con datos demo)

Teclas:  F11 pantalla completa | Esc salir de pantalla completa
         F2 cambiar tema | F3 alarma | F4 lanzar intrusión | F5 minijuego | F1 ayuda
         F6 modo Windows (cmd REAL, separado de NEXUS) | F7 voz de Nova on/off | F8 efecto matrix
v12: +200 comandos nuevos (71 reales sin red: calc, convert, totp, ipcalc... y 129 simulados: AD, web, wifi, cloud, forense, blue team, OSINT, ICS, IA...)
v11.5: pantalla de acceso al iniciar: PIN de 5 dígitos + reconocimiento facial opcional (`security`, `lock`, F12)
v11: interfaz EN/ES con el comando `lang` (inglés por defecto; Nova y todo lo demás cambian con él)
v10: sonidos sintetizados (teclas de película + efectos) y voz de Nova bilingüe es/en  ('sonido', 'voz')
v9: 'win' = comandos reales de Windows · 'ssh' = shell remoto simulado · 'nova' = charla con la IA
    'voz on' = Nova habla (SAPI de Windows; 'voz instalar' añade voz neuronal) · 'rank' · 'briefing'

Escribe comandos en la terminal (prueba: help, hack, scan, trace, crack ...)
"""
import tkinter as tk
import tkinter.font as tkfont
import math, random, time, string, platform, socket, os, sys, hashlib, hmac
import itertools, collections, datetime, base64, traceback, inspect, threading
from functools import lru_cache
import urllib.request, ssl, json, subprocess, queue, ctypes
import re, unicodedata, ast, operator, tempfile, atexit, shutil, importlib, importlib.util, array, wave

APP = "NEXUS"
VERSION = "12.0.0"

# ════════════════════════════════════════════════════════════════════
#  COLORES / TEMAS
# ════════════════════════════════════════════════════════════════════
def _h2r(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@lru_cache(maxsize=8192)
def _mix(a, b, q):
    t = q / 32.0
    ra, rb = _h2r(a), _h2r(b)
    return "#%02x%02x%02x" % tuple(
        int(max(0, min(255, ra[i] + (rb[i] - ra[i]) * t))) for i in range(3))


def mix(a, b, t):
    """Mezcla de color a->b (t 0..1)."""
    return _mix(a, b, int(round(max(0.0, min(1.0, t)) * 32)))


THEMES = {
    "MATRIX": dict(bg="#010806", fg="#19ff7a", dim="#0b8a43", faint="#063a21",
                   hi="#d6ffe6", acc="#00e5ff", warn="#ffd000", bad="#ff2d55"),
    "CYBER":  dict(bg="#010610", fg="#2ee6ff", dim="#127fa0", faint="#093348",
                   hi="#e0fbff", acc="#ff3df2", warn="#ffd000", bad="#ff2d55"),
    "AMBER":  dict(bg="#0a0600", fg="#ffb000", dim="#9a6a00", faint="#3d2900",
                   hi="#fff1c7", acc="#00e5ff", warn="#ffe14a", bad="#ff3b30"),
    "BLOOD":  dict(bg="#0c0203", fg="#ff3b4e", dim="#9c1f2d", faint="#401015",
                   hi="#ffd9de", acc="#ffd000", warn="#ffb000", bad="#ffffff"),
    "VAPOR":  dict(bg="#07020d", fg="#c46bff", dim="#6d2fa3", faint="#2d1245",
                   hi="#f6e6ff", acc="#00f5d4", warn="#ffd000", bad="#ff2d6f"),
    "GHOST":  dict(bg="#050607", fg="#d5dde3", dim="#737c85", faint="#262b30",
                   hi="#ffffff", acc="#7fd1ff", warn="#ffd000", bad="#ff4d4d"),
}
THEME_ORDER = ["MATRIX", "CYBER", "AMBER", "VAPOR", "GHOST"]


class Theme:
    def __init__(self):
        self.subs = []
        self.name = "MATRIX"
        self._apply()

    def _apply(self):
        for k, v in THEMES[self.name].items():
            setattr(self, k, v)

    def set(self, name):
        name = name.upper()
        if name in THEMES:
            self.name = name
            self._apply()
            for cb in self.subs:
                try:
                    cb()
                except Exception:
                    pass
            return True
        return False


T = Theme()


class _UI:  # fuentes y métricas globales
    pass


UI = _UI()


def init_ui(root):
    fams = set(tkfont.families(root))
    fam = "Courier"
    for f in ("JetBrains Mono", "Cascadia Mono", "Consolas", "Menlo", "DejaVu Sans Mono",
              "Liberation Mono", "Courier New", "Courier"):
        if f in fams:
            fam = f
            break
    sw = root.winfo_screenwidth()
    base = 8 if sw < 1400 else (9 if sw < 1900 else 11)
    mk = lambda s, w="normal": tkfont.Font(root=root, family=fam, size=s, weight=w)
    UI.fam = fam
    UI.fs, UI.fsb = mk(base - 1), mk(base - 1, "bold")
    UI.fm, UI.fb = mk(base), mk(base, "bold")
    UI.fl = mk(base + 3, "bold")
    UI.fh = mk(base + 13, "bold")
    UI.fx = mk(base + 26, "bold")
    UI.cws = UI.fs.measure("0")
    UI.cwm = UI.fm.measure("0")
    UI.lhs = UI.fs.metrics("linespace")
    UI.lhm = UI.fm.metrics("linespace")


# ════════════════════════════════════════════════════════════════════
#  DATOS / UTILIDADES
# ════════════════════════════════════════════════════════════════════
def rip():
    return "%d.%d.%d.%d" % (random.choice([10, 45, 62, 77, 81, 91, 103, 128, 142, 172, 185, 193, 203, 212]),
                            random.randint(0, 255), random.randint(0, 255), random.randint(1, 254))


def rhex(n):
    return "".join(random.choice("0123456789abcdef") for _ in range(n))


def rpass(n):
    return "".join(random.choice(string.ascii_letters + string.digits + "!@#$%&*?") for _ in range(n))


def md5(s):
    return hashlib.md5(s.encode()).hexdigest()


ADJ = ["SILENT", "CRIMSON", "HOLLOW", "VELVET", "NEON", "BROKEN", "FROZEN", "PHANTOM", "SCARLET",
       "ELECTRIC", "MIDNIGHT", "COBALT", "SHATTERED", "LUCID", "FERAL", "OBSIDIAN"]
NOUN = ["LOTUS", "HARVEST", "MIRAGE", "COMET", "SERPENT", "CATHEDRAL", "TIDE", "ORCHID", "ECLIPSE",
        "LANTERN", "MERIDIAN", "GARDEN", "ORACLE", "VORTEX", "PRISM", "ANTHEM"]
TARGETS = ["aurora-corp.net", "helix-labs.io", "orbital-bank.int", "meridian-grid.gov.xx",
           "blackwater-media.tv", "vanta-logistics.com", "cipher-health.org", "ironwood-energy.biz"]
PHASES = ["RECON", "WEAPONIZE", "DELIVER", "EXPLOIT", "INSTALL", "C2 LINK", "EXFIL"]

CITIES = {  # código: (lat, lon, nombre)
    "HAV": (23.1, -82.4, "Havana"), "NYC": (40.7, -74.0, "New York"), "LAX": (34.0, -118.2, "Los Angeles"),
    "SEA": (47.6, -122.3, "Seattle"), "YYZ": (43.7, -79.4, "Toronto"), "MEX": (19.4, -99.1, "Mexico City"),
    "BOG": (4.7, -74.1, "Bogota"), "LIM": (-12.0, -77.0, "Lima"), "SAO": (-23.5, -46.6, "Sao Paulo"),
    "BUE": (-34.6, -58.4, "Buenos Aires"), "LON": (51.5, -0.1, "London"), "PAR": (48.9, 2.35, "Paris"),
    "BER": (52.5, 13.4, "Berlin"), "MAD": (40.4, -3.7, "Madrid"), "MOW": (55.7, 37.6, "Moscow"),
    "CAI": (30.0, 31.2, "Cairo"), "LOS": (6.5, 3.4, "Lagos"), "JNB": (-26.2, 28.0, "Johannesburg"),
    "NBO": (-1.3, 36.8, "Nairobi"), "DXB": (25.2, 55.3, "Dubai"), "BOM": (19.0, 72.9, "Mumbai"),
    "DEL": (28.6, 77.2, "Delhi"), "SIN": (1.35, 103.8, "Singapore"), "HKG": (22.3, 114.2, "Hong Kong"),
    "PEK": (39.9, 116.4, "Beijing"), "TYO": (35.7, 139.7, "Tokyo"), "SYD": (-33.9, 151.2, "Sydney"),
    "REK": (64.1, -21.9, "Reykjavik"),
}

COASTS = [
    # Norteamérica
    [(-168, 65), (-155, 71), (-125, 70), (-95, 72), (-80, 70), (-64, 60), (-56, 52), (-66, 45), (-70, 42),
     (-76, 35), (-81, 31), (-80, 25), (-83, 29), (-90, 30), (-97, 26), (-97, 21), (-92, 18), (-88, 21),
     (-87, 15), (-83, 10), (-79, 8), (-86, 12), (-92, 15), (-97, 16), (-105, 20), (-110, 24), (-115, 30),
     (-117, 33), (-121, 35), (-124, 40), (-124, 47), (-128, 51), (-135, 57), (-145, 60), (-152, 59),
     (-165, 55), (-163, 60), (-166, 63)],
    # Sudamérica
    [(-78, 8), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -2), (-35, -6), (-39, -14), (-41, -22),
     (-48, -26), (-54, -34), (-58, -38), (-65, -41), (-66, -47), (-69, -52), (-72, -54), (-75, -48),
     (-73, -40), (-71, -30), (-70, -18), (-76, -14), (-81, -5), (-80, 0)],
    # África
    [(-17, 21), (-10, 30), (-6, 36), (10, 37), (11, 33), (20, 32), (32, 31), (35, 28), (38, 18), (43, 12),
     (51, 12), (48, 5), (40, -3), (40, -10), (35, -20), (33, -26), (27, -34), (20, -35), (17, -30),
     (12, -18), (13, -9), (9, -1), (9, 4), (4, 6), (-7, 4), (-13, 8), (-17, 14)],
    # Eurasia
    [(-9, 37), (-9, 43), (-2, 43.5), (-1, 46), (-4.5, 48), (-1, 49), (2, 51), (5, 53), (8.5, 54), (8.5, 57),
     (10.5, 57.5), (10, 55), (12, 54.5), (14, 54), (21, 55), (24, 59.5), (28, 60), (22, 60.5), (21, 64),
     (25, 65.5), (18, 63), (17, 60), (11, 58), (8, 58), (5, 60), (5, 62), (14, 67), (20, 70), (30, 71),
     (40, 67), (44, 68), (60, 69), (70, 73), (80, 73), (100, 77), (113, 74), (130, 71), (142, 72),
     (160, 70), (170, 70), (180, 68), (180, 65), (172, 64), (164, 60), (162, 58), (156, 51), (143, 59),
     (137, 54), (141, 52), (140, 48), (135, 43), (130, 42), (129, 35), (126, 34), (126, 38), (122, 40),
     (118, 38), (121, 37), (122, 30), (120, 24), (110, 20), (108, 16), (109, 12), (105, 9), (100, 13),
     (100, 8), (103, 1.5), (98, 8), (98, 16), (94, 16), (92, 22), (88, 22), (80, 15), (77, 8), (73, 17),
     (70, 22), (67, 25), (57, 25.5), (56, 27), (50, 30), (48, 29.5), (50, 26), (52, 24), (56, 26),
     (58, 23), (55, 17), (52, 16), (43, 13), (39, 21), (35, 28), (34.5, 31), (36, 36), (30, 36.5),
     (27, 37), (26, 40), (23, 38), (22, 37), (21, 39), (19, 41), (16, 43), (13.5, 45.5), (12.3, 45),
     (14, 42), (18, 40), (16, 38), (15.5, 38), (12, 42), (10, 44), (8, 44), (4, 43.5), (3, 42), (0, 39),
     (-1, 37.5), (-5, 36)],
    # Australia
    [(114, -22), (122, -18), (130, -12), (137, -12), (142, -11), (146, -19), (153, -26), (151, -34),
     (146, -39), (140, -38), (135, -34), (129, -32), (116, -35), (115, -30)],
    # Groenlandia
    [(-55, 60), (-44, 60), (-20, 70), (-20, 82), (-40, 83), (-60, 80), (-72, 78), (-55, 70)],
    # Reino Unido, Japón, Madagascar, Cuba, Islandia, Sumatra, Borneo, Nueva Zelanda
    [(-5, 50), (1, 51), (-2, 56), (-5, 58), (-6, 55), (-3, 54)],
    [(130, 31), (135, 34), (140, 36), (142, 40), (141, 45), (140, 41), (136, 36), (131, 34)],
    [(44, -25), (47, -25), (50, -15), (49, -12), (44, -17)],
    [(-85, 22), (-82, 23), (-77, 21), (-74, 20), (-77, 20), (-82, 22)],
    [(-24, 65), (-18, 66.5), (-14, 65), (-18, 63.5)],
    [(95, 5), (98, 4), (104, -2), (106, -6), (102, -4), (97, 1)],
    [(109, 2), (114, 5), (119, 6), (117, 0), (116, -4), (111, -3), (109, -1)],
    [(173, -35), (178, -38), (175, -41), (172, -44), (168, -46), (171, -42), (174, -40)],
]


def subdivide(poly, step=5.0):
    out = []
    pts = list(poly) + [poly[0]]
    for (lo1, la1), (lo2, la2) in zip(pts, pts[1:]):
        n = max(1, int(max(abs(lo2 - lo1), abs(la2 - la1)) / step))
        for i in range(n):
            out.append((lo1 + (lo2 - lo1) * i / n, la1 + (la2 - la1) * i / n))
    out.append(pts[-1])
    return out


def vec(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo))


PROC_NAMES = ["kernel_task", "ghostd", "sshd", "nxcore", "packet_sniffer", "rootkitd", "tor-relay",
              "cryptd", "wormhole", "dbus-daemon", "watchdog", "bruteforce.py", "exfil-agent",
              "zeroday-loader", "arp-spoofd", "keylogd", "mixnet", "stegano", "dns-tunnel", "sentinel"]
SUSPICIOUS = {"rootkitd", "bruteforce.py", "exfil-agent", "zeroday-loader", "keylogd", "arp-spoofd", "dns-tunnel"}

LOG_TEMPLATES = [
    ("INFO", "SSH handshake {ip}:{p} -> {ip2}"), ("INFO", "DNS resolved {host} -> {ip}"),
    ("INFO", "TLS 1.3 tunnel up via {city}"), ("INFO", "Heartbeat from implant {hx}"),
    ("INFO", "Proxy hop {city} > {city2} established"), ("INFO", "Packet capture rotated ({n} MB)"),
    ("WARN", "Port scan detected from {ip} ({n} pps)"), ("WARN", "Anomalous packet size {n}B from {ip}"),
    ("WARN", "IDS signature NX-{n} triggered"), ("WARN", "Latency spike on link {city}-{city2}"),
    ("CRIT", "Firewall rule bypassed on {ip}"), ("CRIT", "Honeypot tripped by {ip}"),
    ("CRIT", "Unauthorized root session on {ip2}"),
    ("OK", "Payload delivered to {ip} [{n} bytes]"), ("OK", "Session key rotated (AES-256-GCM)"),
    ("OK", "Proxy chain re-routed: {city} > {city2} > {city3}"), ("OK", "Credential cache synced ({n} items)"),
    ("OK", "Exfil chunk {n}/512 acknowledged"),
]

BOOT_LINES = [
    "NEXUS BIOS v12.0.0  (c) Ghostwire Systems",
    "CPU: GW-QX9 @ 4.80GHz x16 ........................... OK",
    "MEM: 65536 MB ECC ................................... OK",
    "GPU: NX-Tensor 24G (cuda-compatible) ................. OK",
    "Detecting storage: nvme0n1 [2TB] ..................... OK",
    "Loading kernel 6.9.0-ghost #1 SMP PREEMPT ............ OK",
    "Mounting encrypted volumes (LUKS2) ................... OK",
    "Starting systemd-ghostd ............................. [ OK ]",
    "Starting cryptd (AES-NI, VAES) ...................... [ OK ]",
    "Starting packet engine (AF_XDP) ..................... [ OK ]",
    "Starting tor/i2p/mixnet relays ...................... [ OK ]",
    "Spoofing MAC address ................................ [ OK ]",
    "Wiping logs: /var/log/* ............................. [ OK ]",
    "Initializing neural exploit generator ............... [ OK ]",
    "Checking uplink SAT-07 .............................. [ LOCKED ]",
    "Calibrating radar array ............................. [ OK ]",
    "Loading zero-day cache (3 items) .................... [ OK ]",
    "WARNING: no watchdog found. Continuing in stealth mode.",
]

DICT_WORDS = ["admin", "password", "123456", "qwerty", "letmein", "dragon", "master", "monkey", "hello",
              "secret", "root", "toor", "welcome", "login", "abc123", "iloveyou", "sunshine", "princess",
              "football", "shadow", "trustno1", "batman", "ghost", "nexus", "hacker", "cuba", "fidel"]

FILES = {
    "mission.txt": "OPERATION: classified\nEvery target in this system is fictional.\nNothing here touches the network.\nTip: try `cat shadow.bak` and then `crack <hash>` (it's real!).",
    "shadow.bak": "root:%s\nadmin:%s\ndave:%s\nghost:%s" % (md5("toor"), md5("admin"), md5("qwerty"), md5("x9k2")),
    "contacts.db": "[binary SQLite database - 4096 bytes]\nrecords: 1337   encrypted: yes",
    "vault.enc": "[AES-256 encrypted container - run: decrypt vault.enc]",
    "notes.log": "03:14 - dropped implant on edge router\n03:41 - they noticed. relax.\n04:02 - coffee.",
}


# ════════════════════════════════════════════════════════════════════
#  ESTADO GLOBAL SIMULADO
# ════════════════════════════════════════════════════════════════════
class Stats:
    def __init__(self):
        self.cpu = [random.uniform(10, 40) for _ in range(8)]
        self.mem = 48.0
        self.temp = 52.0
        self.net_in = collections.deque([20.0] * 120, maxlen=120)
        self.net_out = collections.deque([8.0] * 120, maxlen=120)
        self.load = 0.0
        self.real = False

    def update(self):
        ld = self.load
        rc = REAL.cpu()
        self.real = rc is not None
        for i in range(8):
            if rc is not None:
                target = rc * 0.92 + 25 * ld + random.uniform(-9, 11)
            else:
                target = 22 + 60 * ld + random.uniform(-10, 18)
            self.cpu[i] += (target - self.cpu[i]) * 0.2 + random.uniform(-4, 4)
            self.cpu[i] = max(2, min(100, self.cpu[i]))
        rm = REAL.mem()
        if rm:
            self.mem += (rm[0] - self.mem) * 0.2
        else:
            self.mem = max(30, min(93, self.mem + random.uniform(-0.5, 0.55) + ld * 0.15))
        avg = sum(self.cpu) / 8
        self.temp += (36 + avg * 0.45 - self.temp) * 0.1
        spike = random.random() < 0.06
        self.net_in.append(max(0.5, self.net_in[-1] * 0.7 + random.uniform(2, 30 + 90 * ld) * (3 if spike else 1)))
        self.net_out.append(max(0.5, self.net_out[-1] * 0.7 + random.uniform(1, 14 + 50 * ld)))
        self.load *= 0.97


class Mission:
    def __init__(self, app):
        self.app = app
        self.new()

    def new(self, target=None):
        self.op = "%s %s" % (random.choice(ADJ), random.choice(NOUN))
        self.target = target or random.choice(TARGETS)
        self.ip = rip()
        self.p = [0.0] * 7
        self.manual = False
        self.trace = random.uniform(4, 15)
        self.stealth = random.uniform(70, 95)
        self.done_at = None

    @property
    def active(self):
        for i, v in enumerate(self.p):
            if v < 100:
                return i
        return 6

    def update(self):
        now = time.time()
        if self.done_at:
            if now - self.done_at > 8:
                self.new()
            return
        if not self.manual:
            i = self.active
            old = self.p[i]
            self.p[i] = min(100, self.p[i] + random.uniform(0.15, 0.75))
            if old < 100 <= self.p[i]:
                snd(self.app, "phase")
            self.trace = max(2, min(70, self.trace + random.uniform(-0.35, 0.4)))
            self.stealth = max(20, min(99, self.stealth + random.uniform(-0.5, 0.5)))
            if all(v >= 100 for v in self.p):
                self.complete()
        else:
            self.trace = max(0, self.trace + random.uniform(-0.15, 0.15))
        if self.trace >= 100:
            self.burned()

    def complete(self):
        if self.done_at:
            return
        self.p = [100.0] * 7
        self.done_at = time.time()
        self.app.banner(tx("ACCESS GRANTED"), "%s  ::  %s" % (self.op, self.target), "ok", 4.5)
        self.app.log("OK", tx("Operation %s complete. Root on %s") % (self.op, self.target))
        try:
            self.app.nova.narrate("mission_done", prio=2, target=self.target)
            self.app.add_xp(60, "op")
        except Exception:
            pass

    def burned(self):
        self.app.alarm(tx("TRACE COMPLETE"), tx("CONNECTION BURNED // REROUTING"))
        self.new()
        self.trace = 15.0


# ════════════════════════════════════════════════════════════════════
#  PANEL BASE (Canvas con marco futurista)
# ════════════════════════════════════════════════════════════════════
class Panel(tk.Canvas):
    TITLE = "PANEL"
    FPS = 20

    def __init__(self, master, app, title=None, fps=None):
        super().__init__(master, bg=T.bg, highlightthickness=0, bd=0, width=10, height=10)
        self.app = app
        self.title = title or self.TITLE
        self.interval = int(1000 / (fps or self.FPS))
        self.W = self.H = 0
        self.t0 = time.time()
        self.now = 0.0
        self._bg = None
        self.ix0 = self.iy0 = 0
        self.ix1 = self.iy1 = 10
        self.on_init()
        self.after(random.randint(80, 500), self._loop)

    def on_init(self):
        pass

    def tag_text(self):
        return ""

    def _loop(self):
        try:
            if not self.winfo_exists():
                return
        except tk.TclError:
            return
        t_start = time.perf_counter()
        w, h = self.winfo_width(), self.winfo_height()
        if w > 60 and h > 40 and not self.app.paused:
            self.W, self.H = w, h
            if self._bg != T.bg:
                self.configure(bg=T.bg)
                self._bg = T.bg
            self.delete("all")
            self.now = time.time() - self.t0
            try:
                self.draw_frame()
                self.draw(self.ix0, self.iy0, self.ix1, self.iy1)
            except tk.TclError:
                pass
            except Exception:
                self.app.report_error(self)
        dt = int((time.perf_counter() - t_start) * 1000)
        try:
            self.after(max(5, self.interval - dt), self._loop)
        except tk.TclError:
            pass

    def draw_frame(self):
        w, h, c = self.W, self.H, 10
        self.create_polygon([c, 1, w - 1, 1, w - 1, h - c - 1, w - c - 1, h - 1, 1, h - 1, 1, c],
                            outline=T.faint, fill="")
        self.create_line(1, c + 12, 1, c, c, 1, c + 20, 1, fill=T.dim, width=2)
        self.create_line(w - 1, h - c - 14, w - 1, h - c - 1, w - c - 1, h - 1, w - c - 22, h - 1,
                         fill=T.dim, width=2)
        on = int(self.now * 2) % 2 == 0
        self.create_rectangle(14, 8, 20, 14, fill=T.fg if on else T.faint, outline="")
        self.create_text(26, 11, text=tx(self.title), anchor="w", fill=T.fg, font=UI.fsb)
        self.create_text(w - 14, 11, text=self.tag_text(), anchor="e", fill=T.dim, font=UI.fs)
        self.create_line(12, 22, w - 12, 22, fill=T.faint)
        self.ix0, self.iy0, self.ix1, self.iy1 = 12, 28, w - 12, h - 10

    def draw(self, x0, y0, x1, y1):
        pass


# ════════════════════════════════════════════════════════════════════
#  CABECERA Y PIE
# ════════════════════════════════════════════════════════════════════
class Header(Panel):
    FPS = 10

    def on_init(self):
        self.host = socket.gethostname()[:18]
        self.user = (os.environ.get("USER") or os.environ.get("USERNAME") or "ghost")[:14]
        self.session = "0x" + rhex(4).upper()

    def draw_frame(self):
        self.ix0, self.iy0, self.ix1, self.iy1 = 0, 0, self.W, self.H

    def draw(self, x0, y0, x1, y1):
        w, h = self.W, self.H
        m = self.app.mission
        self.create_line(0, h - 1, w, h - 1, fill=T.dim)
        self.create_line(0, h - 4, int(w * 0.35), h - 4, fill=T.faint)
        self.create_line(int(w * 0.65), h - 4, w, h - 4, fill=T.faint)
        glitch = (self.now % 9 < 0.25) or random.random() < 0.02
        ox = random.randint(-3, 3) if glitch else 0
        logo = "N E X U S"
        if glitch:
            self.create_text(20 + ox + 2, h // 2 - 5, text=logo, anchor="w", fill=T.bad, font=UI.fh)
            self.create_text(20 - ox - 2, h // 2 - 5, text=logo, anchor="w", fill=T.acc, font=UI.fh)
        self.create_text(20, h // 2 - 5, text=logo, anchor="w", fill=T.hi if glitch else T.fg, font=UI.fh)
        lw = UI.fh.measure(logo)
        if w > 1100:
            sx = 20 + lw + 20
            self.create_text(sx, h // 2 - 12, text=tx("GHOSTWIRE TERMINAL v%s") % VERSION, anchor="w",
                             fill=T.fg, font=UI.fsb)
            self.create_text(sx, h // 2 + 4, text=tx("SESSION %s // NODE %s // USER %s") % (self.session, self.host, self.user),
                             anchor="w", fill=T.dim, font=UI.fs)
            self.create_text(sx, h // 2 + 18, text=tx("ENC AES-256-GCM // PROXY x7 // %s // %s") % (T.name, self.app.rank_label()),
                             anchor="w", fill=T.dim, font=UI.fs)
        # centro: operación
        i = m.active
        cx = w * 0.56 if w > 1100 else w * 0.5
        self.create_text(cx, h // 2 - 10, text=tx("OPERATION  %s") % m.op, fill=T.hi, font=UI.fl)
        self.create_text(cx, h // 2 + 12, text=tx("TARGET %s [%s]  ::  PHASE %d/7 %s") % (m.target, m.ip, i + 1, PHASES[i]),
                         fill=T.dim, font=UI.fs)
        # derecha: reloj
        now = datetime.datetime.now()
        self.create_text(w - 20, h // 2 - 8, text=now.strftime("%H:%M:%S"), anchor="e", fill=T.fg, font=UI.fh)
        up = int(time.time() - self.app.start)
        self.create_text(w - 20, h // 2 + 16, text="%s  UP %02d:%02d:%02d" % (now.strftime("%Y-%m-%d"), up // 3600, up % 3600 // 60, up % 60),
                         anchor="e", fill=T.dim, font=UI.fs)
        # nivel de amenaza
        lvl = int(min(5, m.trace / 20.0 + 0.999)) if m.trace > 0 else 0
        bx = w - 20 - UI.fh.measure("00:00:00") - 70
        self.create_text(bx - 4, 12, text=tx("THREAT"), anchor="e", fill=T.dim, font=UI.fs)
        for k in range(5):
            col = [T.fg, T.fg, T.warn, T.warn, T.bad][k] if k < lvl else T.faint
            self.create_rectangle(bx + k * 12, 8, bx + k * 12 + 9, 28, fill=col, outline="")
        if int(self.now * 2) % 2 == 0:
            self.create_oval(bx, 36, bx + 8, 44, fill=T.bad, outline="")
        self.create_text(bx + 14, 40, text="REC", anchor="w", fill=T.bad if int(self.now * 2) % 2 == 0 else T.dim, font=UI.fs)


class Footer(Panel):
    FPS = 30
    ITEMS = ["NEXUS GHOSTWIRE v%s // ALL SYSTEMS NOMINAL" % VERSION, "UPLINK SAT-07 LOCKED // 14ms",
             "ZERO-DAY CACHE: 3 ITEMS", "PROXY CHAIN: 7 HOPS // TOR / I2P / MIXNET",
             "WATCHDOG: SLEEPING", "ENTROPY POOL: 4096 BITS", "FIREWALL EVASION: ACTIVE",
             "MAC ADDRESS: SPOOFED", "LOG WIPER: RUNNING", "TYPE 'help' FOR COMMANDS"]

    def on_init(self):
        self.off = 0.0

    def draw_frame(self):
        self.ix0, self.iy0, self.ix1, self.iy1 = 0, 0, self.W, self.H

    def draw(self, x0, y0, x1, y1):
        w, h = self.W, self.H
        m = self.app.mission
        txt = "   ◆   ".join([tx(i) for i in self.ITEMS] + [tx("TARGET %s") % m.target, tx("TRACE %d%%") % m.trace, tx("STEALTH %d%%") % m.stealth]) + "   ◆   "
        tw = UI.fs.measure(txt)
        self.off = (self.off + 1.6) % tw
        x = -self.off
        while x < w:
            self.create_text(x, h // 2, text=txt, anchor="w", fill=T.dim, font=UI.fs)
            x += tw
        hint = tx(" F1 HELP  F2 THEME  F4 HACK  F5 GAME  F6 WIN  F7 VOZ  F8 MATRIX  F9 SND  F11 FULL  F12 LOCK ")
        hw = UI.fsb.measure(hint)
        self.create_rectangle(w - hw - 10, 0, w, h, fill=T.bg, outline="")
        self.create_line(w - hw - 10, 2, w - hw - 10, h - 2, fill=T.dim)
        self.create_text(w - 6, h // 2, text=hint, anchor="e", fill=T.fg, font=UI.fsb)
        self.create_line(0, 0, w, 0, fill=T.dim)


# ════════════════════════════════════════════════════════════════════
#  LLUVIA DE SEÑAL
# ════════════════════════════════════════════════════════════════════
class RainPanel(Panel):
    TITLE = "SIGNAL RAIN"
    FPS = 18
    GL = list("ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ") + list("0123456789ABCDEF<>/|=+*:;")

    def on_init(self):
        self.drops = []
        self.gkey = None
        self.grad = []

    def tag_text(self):
        return "RX 2.4GHz"

    def _new(self, nrows, init=False):
        return dict(y=random.uniform(-nrows, nrows) if init else random.uniform(-nrows * 0.6, 0),
                    v=random.uniform(0.25, 0.9), ln=random.randint(6, 18),
                    g=[random.choice(self.GL) for _ in range(64)])

    def draw(self, x0, y0, x1, y1):
        cw, lh = max(10, UI.cwm + 3), UI.lhm
        ncols = max(1, (x1 - x0) // cw)
        nrows = max(1, (y1 - y0 - 18) // lh)
        if self.gkey != T.name:
            self.gkey = T.name
            self.grad = [mix(T.fg, T.bg, k / 15.0 * 0.92) for k in range(16)]
        while len(self.drops) < ncols:
            self.drops.append(self._new(nrows, True))
        del self.drops[ncols:]
        for i, d in enumerate(self.drops):
            d["y"] += d["v"]
            if d["y"] - d["ln"] > nrows:
                self.drops[i] = d = self._new(nrows)
            if random.random() < 0.15:
                d["g"][random.randrange(64)] = random.choice(self.GL)
            head = int(d["y"])
            x = x0 + i * cw + cw // 2
            for k in range(d["ln"]):
                row = head - k
                if 0 <= row < nrows:
                    col = T.hi if k == 0 else self.grad[min(15, 1 + int(k * 14 / d["ln"]))]
                    self.create_text(x, y0 + row * lh + lh // 2, text=d["g"][row % 64], fill=col, font=UI.fm)
        self.create_text(x0, y1 - 6, anchor="w", fill=T.dim, font=UI.fs,
                         text=tx("DECODING STREAM 0x%s") % rhex(8).upper())


# ════════════════════════════════════════════════════════════════════
#  VOLCADO HEX
# ════════════════════════════════════════════════════════════════════
class HexPanel(Panel):
    TITLE = "MEMORY DUMP"
    FPS = 12

    def on_init(self):
        self.addr = random.randrange(0x7F0000000000, 0x7FFFFFFFFF00) & ~0xF
        self.rows = collections.deque()

    def tag_text(self):
        return "0x%08X" % (self.addr & 0xFFFFFFFF)

    def _row(self):
        r = (self.addr, os.urandom(16))
        self.addr += 16
        return r

    def draw(self, x0, y0, x1, y1):
        cw, lh = UI.cws, UI.lhs
        nrows = max(1, (y1 - y0) // lh)
        cols = (x1 - x0) // cw
        nb = max(4, ((cols - 10) // 4) // 4 * 4)
        nb = min(nb, 16)
        while len(self.rows) < nrows:
            self.rows.append(self._row())
        while len(self.rows) > nrows:
            self.rows.popleft()
        if random.random() < 0.5:
            self.rows.popleft()
            self.rows.append(self._row())
        hot = set((random.randrange(nrows), random.randrange(nb)) for _ in range(3))
        for r, (addr, data) in enumerate(self.rows):
            y = y0 + r * lh
            d = data[:nb]
            self.create_text(x0, y, text="%08X" % (addr & 0xFFFFFFFF), anchor="nw", fill=T.dim, font=UI.fs)
            hx = x0 + 10 * cw
            self.create_text(hx, y, text=" ".join("%02X" % b for b in d), anchor="nw", fill=T.fg, font=UI.fs)
            self.create_text(hx + (nb * 3 + 1) * cw, y, text="".join(chr(b) if 32 <= b < 127 else "." for b in d),
                             anchor="nw", fill=T.dim, font=UI.fs)
            for c in range(nb):
                if (r, c) in hot:
                    bx = hx + c * 3 * cw
                    self.create_rectangle(bx - 1, y, bx + 2 * cw + 1, y + lh, fill=T.fg, outline="")
                    self.create_text(bx, y, text="%02X" % d[c], anchor="nw", fill=T.bg, font=UI.fsb)


# ════════════════════════════════════════════════════════════════════
#  CRACKER DE CLAVES
# ════════════════════════════════════════════════════════════════════
class CrackPanel(Panel):
    TITLE = "KEY CRACKER"
    FPS = 15
    ALGOS = ["SHA-512", "BCRYPT $2b$12", "NTLMv2", "ARGON2id", "SCRYPT", "SHA3-256"]

    def on_init(self):
        self._reset()

    def tag_text(self):
        return self.algo

    def _reset(self):
        self.algo = random.choice(self.ALGOS)
        self.hash = rhex(64)
        self.n = 12
        self.secret = rpass(self.n)
        self.locked = 0
        self.attempts = random.randint(10 ** 6, 10 ** 8)
        self.next_lock = time.time() + random.uniform(0.8, 1.8)
        self.found_at = None

    def draw(self, x0, y0, x1, y1):
        job = self.app.crack_job
        now = time.time()
        lh = UI.lhs
        w = x1 - x0
        if job:
            hs, att = job["hash"], job["attempts"]
            n = max(8, len(job["found"] or ""))
            if job["found"]:
                chars, locked = list(job["found"].ljust(n)), len(job["found"])
            else:
                chars, locked = list(job["cand"].ljust(n)), 0
            found = bool(job["found"])
            alg = "MD5 (REAL)"
        else:
            if self.found_at is None:
                self.attempts += random.randint(2 * 10 ** 5, 9 * 10 ** 6)
                if now > self.next_lock:
                    self.locked += 1
                    self.next_lock = now + random.uniform(0.7, 1.9)
                    if self.locked >= self.n:
                        self.found_at = now
                        self.app.log("OK", tx("Key recovered (%s): %s") % (self.algo, self.secret))
            elif now - self.found_at > 2.4:
                self._reset()
            n, locked = self.n, self.locked
            chars = [self.secret[i] if i < locked else random.choice(string.ascii_letters + string.digits + "!@#$%")
                     for i in range(n)]
            found = self.found_at is not None
            hs, att, alg = self.hash, self.attempts, self.algo
        cpl = max(16, w // UI.cws)
        self.create_text(x0, y0, text=tx("TARGET HASH"), anchor="nw", fill=T.dim, font=UI.fs)
        y = y0 + lh
        for k in range(0, len(hs), cpl):
            self.create_text(x0, y, text=hs[k:k + cpl], anchor="nw", fill=T.fg, font=UI.fs)
            y += lh
        y += 4
        self.create_text(x0, y, text="%s   %.1f GH/s" % (alg, 2 + 6 * random.random()), anchor="nw", fill=T.acc, font=UI.fs)
        y += lh + 8
        sw = min(30, (w - 4) // n)
        bh = UI.fl.metrics("linespace") + 10
        for i in range(n):
            bx = x0 + i * sw
            lk = i < locked or found
            self.create_rectangle(bx + 1, y, bx + sw - 2, y + bh, outline=T.fg if lk else T.dim,
                                  fill=mix(T.bg, T.fg, 0.2) if lk else T.bg)
            self.create_text(bx + sw / 2, y + bh / 2, text=chars[i], fill=T.hi if lk else T.dim, font=UI.fl)
        y += bh + 8
        pct = 1.0 if found else locked / float(n)
        self.create_rectangle(x0, y, x1, y + 8, outline=T.dim)
        self.create_rectangle(x0 + 1, y + 1, x0 + 1 + (w - 2) * pct, y + 7, fill=T.fg, outline="")
        y += 14
        self.create_text(x0, y, text=tx("ATTEMPTS %s") % format(att, ","), anchor="nw", fill=T.dim, font=UI.fs)
        y += lh + 2
        if found and int(now * 4) % 2 == 0:
            self.create_text(x0, y, text=tx(">> KEY FOUND <<"), anchor="nw", fill=T.hi, font=UI.fl)
        elif not found:
            self.create_text(x0, y, text=tx("SEARCHING KEYSPACE..."), anchor="nw", fill=T.dim, font=UI.fs)
        y += UI.fl.metrics("linespace") + 2
        # candidatos rápidos
        while y + lh < y1:
            self.create_text(x0, y, text=tx("try: ") + rpass(random.randint(8, 14)), anchor="nw",
                             fill=mix(T.dim, T.bg, random.random() * 0.6), font=UI.fs)
            y += lh


# ════════════════════════════════════════════════════════════════════
#  GLOBO 3D
# ════════════════════════════════════════════════════════════════════
class GlobePanel(Panel):
    TITLE = "GLOBAL TRACE // ORBITAL VIEW"
    FPS = 24

    def tag_text(self):
        return tx("LINKS %d   SATS 3") % len(self.arcs)

    def on_init(self):
        self.yaw = math.radians(80)
        self.tilt = math.radians(18)
        self.coast = [[vec(la, lo) for lo, la in subdivide(p)] for p in COASTS]
        self.graticule = [[vec(la, lo) for lo in range(-180, 181, 5)] for la in (-60, -30, 0, 30, 60)]
        self.graticule += [[vec(la, lo) for la in range(-85, 86, 5)] for lo in range(-180, 180, 30)]
        self.cv = {k: vec(v[0], v[1]) for k, v in CITIES.items()}
        self.arcs = []
        self.next_arc = 0
        self.last_t = time.time()
        self.sats = [dict(inc=math.radians(55), node=0.5, ph=0.0, sp=0.5, name="SAT-07"),
                     dict(inc=math.radians(98), node=2.2, ph=2.0, sp=0.38, name="SAT-12"),
                     dict(inc=math.radians(30), node=4.0, ph=4.0, sp=0.63, name="SAT-31")]

    def add_arc(self, a, b, kind="out"):
        if a == b or a not in self.cv or b not in self.cv:
            return
        snd(self.app, "arc", gap=0.5)
        A, B = self.cv[a], self.cv[b]
        dot = max(-1.0, min(1.0, sum(i * j for i, j in zip(A, B))))
        om = math.acos(dot)
        self.arcs.append(dict(a=a, b=b, A=A, B=B, om=om, t0=time.time(), dur=max(1.2, 0.9 + om * 1.3), kind=kind))
        if len(self.arcs) > 40:
            self.arcs.pop(0)

    def _rot(self, v):
        x, y, z = v
        x1 = x * self.cyw + z * self.syw
        z1 = -x * self.syw + z * self.cyw
        return x1, y * self.ct - z1 * self.st, y * self.st + z1 * self.ct

    def _poly(self, pts, color, width=1):
        run = []
        cx, cy, R = self.cx, self.cy, self.R
        for x, y, z in pts:
            if z > 0 or x * x + y * y > 1.0:
                run.append(cx + x * R)
                run.append(cy - y * R)
            else:
                if len(run) >= 4:
                    self.create_line(*run, fill=color, width=width)
                run = []
        if len(run) >= 4:
            self.create_line(*run, fill=color, width=width)

    def _arcpt(self, ar, t):
        om, A, B = ar["om"], ar["A"], ar["B"]
        s = math.sin(om)
        if om < 1e-4 or s < 1e-3:
            v = A
        else:
            k1, k2 = math.sin((1 - t) * om) / s, math.sin(t * om) / s
            v = (A[0] * k1 + B[0] * k2, A[1] * k1 + B[1] * k2, A[2] * k1 + B[2] * k2)
        alt = 1 + 0.25 * math.sin(math.pi * t) * min(1.0, om / 1.5)
        x, y, z = self._rot(v)
        return (x * alt, y * alt, z * alt)

    def _scr(self, p):
        return self.cx + p[0] * self.R, self.cy - p[1] * self.R

    def draw(self, x0, y0, x1, y1):
        now = time.time()
        dt = min(0.1, now - self.last_t)
        self.last_t = now
        self.yaw += math.radians(5) * dt
        self.cyw, self.syw = math.cos(self.yaw), math.sin(self.yaw)
        self.ct, self.st = math.cos(self.tilt), math.sin(self.tilt)
        self.cx, self.cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.R = min(x1 - x0, y1 - y0) / 2 * 0.80
        cx, cy, R = self.cx, self.cy, self.R
        if now > self.next_arc:
            codes = list(CITIES)
            a = random.choice(codes) if random.random() < 0.6 else "HAV"
            b = random.choice(codes)
            kind = random.choice(["out", "out", "in", "sys"])
            if kind == "in":
                a, b = b, a
            self.add_arc(a, b, kind)
            self.next_arc = now + random.uniform(0.7, 2.0)
        # atmósfera y esfera
        for k, f in enumerate((1.07, 1.035)):
            self.create_oval(cx - R * f, cy - R * f, cx + R * f, cy + R * f, outline=mix(T.bg, T.fg, 0.12 + 0.1 * k))
        self.create_oval(cx - R, cy - R, cx + R, cy + R, fill=mix(T.bg, T.fg, 0.05), outline=T.dim)
        # anillo de marcas
        for i in range(72):
            a = math.radians(i * 5) + now * 0.15
            r1 = R * 1.12
            r2 = R * (1.12 + (0.035 if i % 6 == 0 else 0.015))
            self.create_line(cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a),
                             cy + r2 * math.sin(a), fill=T.dim if i % 6 == 0 else T.faint)
        # retícula
        for ln in self.graticule:
            self._poly([self._rot(v) for v in ln], T.faint)
        for poly in self.coast:
            self._poly([self._rot(v) for v in poly], T.fg)
        # meridiano de escaneo
        slon = (now * 35) % 360 - 180
        self._poly([self._rot(vec(la, slon)) for la in range(-85, 86, 5)], T.acc, 2)
        # satélites
        for s in self.sats:
            u = now * s["sp"] + s["ph"]
            ci, si = math.cos(s["inc"]), math.sin(s["inc"])
            ring = []
            for k in range(0, 64):
                uu = k / 63.0 * 2 * math.pi
                px, py, pz = math.cos(uu), 0.0, math.sin(uu)
                py2, pz2 = py * ci - pz * si, py * si + pz * ci
                cn, sn = math.cos(s["node"]), math.sin(s["node"])
                px2, pz3 = px * cn + pz2 * sn, -px * sn + pz2 * cn
                x, y, z = self._rot((px2, py2, pz3))
                ring.append((x * 1.3, y * 1.3, z * 1.3))
            self._poly(ring, T.faint)
            px, py, pz = math.cos(u), 0.0, math.sin(u)
            py2, pz2 = py * ci - pz * si, py * si + pz * ci
            cn, sn = math.cos(s["node"]), math.sin(s["node"])
            px2, pz3 = px * cn + pz2 * sn, -px * sn + pz2 * cn
            x, y, z = self._rot((px2, py2, pz3))
            x, y, z = x * 1.3, y * 1.3, z * 1.3
            if z > 0 or x * x + y * y > 1.0:
                sx, sy = cx + x * R, cy - y * R
                self.create_polygon(sx, sy - 4, sx + 4, sy, sx, sy + 4, sx - 4, sy, fill=T.warn, outline="")
                self.create_text(sx + 7, sy - 6, text=s["name"], anchor="w", fill=T.warn, font=UI.fs)
        # ciudades
        active = {}
        for ar in self.arcs:
            active[ar["a"]] = ar["kind"]
            active[ar["b"]] = ar["kind"]
        for code, v in self.cv.items():
            x, y, z = self._rot(v)
            if z > 0:
                sx, sy = cx + x * R, cy - y * R
                if code == "HAV":
                    rr = 5 + 2 * math.sin(now * 4)
                    self.create_oval(sx - rr, sy - rr, sx + rr, sy + rr, outline=T.hi)
                    self.create_text(sx + 8, sy + 8, text=tx("HOME"), anchor="w", fill=T.hi, font=UI.fsb)
                self.create_rectangle(sx - 1, sy - 1, sx + 2, sy + 2, fill=T.hi if code in active else T.acc, outline="")
                if code in active and code != "HAV":
                    self.create_text(sx + 5, sy - 6, text=code, anchor="w", fill=T.hi, font=UI.fs)
        # arcos
        colmap = {"out": T.acc, "in": T.bad, "sys": T.fg, "trace": T.warn}
        for ar in list(self.arcs):
            age = now - ar["t0"]
            p = min(1.0, age / ar["dur"])
            fade = 0.0 if age <= ar["dur"] else (age - ar["dur"]) / 1.6
            if fade >= 1:
                self.arcs.remove(ar)
                continue
            col = mix(colmap.get(ar["kind"], T.fg), T.bg, fade * 0.9)
            pts = [self._arcpt(ar, p * i / 28.0) for i in range(29)]
            self._poly(pts, col, 2 if ar["kind"] == "in" else 1)
            hx, hy, hz = pts[-1]
            if (hz > 0 or hx * hx + hy * hy > 1.0) and p < 1.0:
                sx, sy = self._scr(pts[-1])
                self.create_oval(sx - 3, sy - 3, sx + 3, sy + 3, fill=T.hi, outline="")
            if age > ar["dur"] and (age - ar["dur"]) < 1.4:
                x, y, z = self._rot(ar["B"])
                if z > 0:
                    sx, sy = cx + x * R, cy - y * R
                    rr = 3 + (age - ar["dur"]) * 18
                    self.create_oval(sx - rr, sy - rr, sx + rr, sy + rr,
                                     outline=mix(colmap.get(ar["kind"], T.fg), T.bg, (age - ar["dur"]) / 1.4))
        # HUD
        lon = (-math.degrees(self.yaw) + 180) % 360 - 180
        self.create_text(x0, y1 - 2, anchor="sw", fill=T.dim, font=UI.fs,
                         text=tx("CENTER LAT %+.1f  LON %+.1f") % (math.degrees(self.tilt), lon))
        self.create_text(x0, y0, anchor="nw", fill=T.dim, font=UI.fs, text=tx("ORBIT  LEO/MEO\nSCAN  %+.0f°") % slon)
        leg = [(T.acc, tx("OUTBOUND")), (T.bad, tx("INBOUND ATTACK")), (T.fg, "SYSTEM"), (T.warn, tx("TRACE ROUTE"))]
        for k, (c, lbl) in enumerate(leg):
            yy = y0 + k * (UI.lhs + 1)
            self.create_rectangle(x1 - 112, yy + 3, x1 - 104, yy + 9, fill=c, outline="")
            self.create_text(x1 - 98, yy, anchor="nw", text=lbl, fill=T.dim, font=UI.fs)


# ════════════════════════════════════════════════════════════════════
#  ESPECTRO + OSCILOSCOPIO
# ════════════════════════════════════════════════════════════════════
class SpectrumPanel(Panel):
    TITLE = "SIGINT // SPECTRUM"
    FPS = 24

    def on_init(self):
        self.vals = [0.2] * 56
        self.peaks = [0.2] * 56

    def tag_text(self):
        return "CH1/CH2  %.1f MHz" % (433 + 20 * math.sin(self.now * 0.2))

    def draw(self, x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        half = w * 0.55
        n = len(self.vals)
        bw = half / n
        load = min(1.0, self.app.stats.load + 0.3)
        for i in range(n):
            base = 0.25 + 0.35 * math.sin(i * 0.3 + self.now * 2) ** 2 + random.random() * 0.4 * load
            self.vals[i] += (min(1, base) - self.vals[i]) * 0.35
            self.peaks[i] = max(self.peaks[i] - 0.01, self.vals[i])
            bh = self.vals[i] * h
            col = T.fg if self.vals[i] < 0.75 else (T.warn if self.vals[i] < 0.9 else T.bad)
            self.create_rectangle(x0 + i * bw + 1, y1 - bh, x0 + (i + 1) * bw - 1, y1, fill=col, outline="")
            py = y1 - self.peaks[i] * h
            self.create_line(x0 + i * bw + 1, py, x0 + (i + 1) * bw - 1, py, fill=T.hi)
        # osciloscopio
        ox0 = x0 + half + 14
        ox1 = x1
        cy = (y0 + y1) / 2
        self.create_rectangle(ox0, y0, ox1, y1, outline=T.faint)
        for k in range(1, 4):
            self.create_line(ox0, y0 + h * k / 4, ox1, y0 + h * k / 4, fill=T.faint)
        for k in range(1, 8):
            self.create_line(ox0 + (ox1 - ox0) * k / 8, y0, ox0 + (ox1 - ox0) * k / 8, y1, fill=T.faint)
        for ch, (col, fr, ph) in enumerate(((T.fg, 3.0, 0), (T.acc, 7.0, 1.3))):
            pts = []
            steps = 80
            for k in range(steps + 1):
                t = k / float(steps)
                v = (math.sin(t * fr * 6.28 + self.now * 5 + ph) * 0.5 +
                     math.sin(t * fr * 2.7 * 6.28 - self.now * 3) * 0.2 +
                     random.uniform(-0.08, 0.08) * (1 + load))
                pts += [ox0 + (ox1 - ox0) * t, cy - v * h * 0.42]
            self.create_line(*pts, fill=col)


# ════════════════════════════════════════════════════════════════════
#  RADAR
# ════════════════════════════════════════════════════════════════════
class RadarPanel(Panel):
    TITLE = "RADAR // PROXIMITY"
    FPS = 24

    def on_init(self):
        self.sweep = 0.0
        self.last = time.time()
        self.blips = [self._blip() for _ in range(10)]
        self.gkey = None

    def _blip(self):
        return dict(a=random.uniform(0, 360), r=random.uniform(0.15, 0.95), va=random.uniform(-3, 3),
                    vr=random.uniform(-0.01, 0.01), hostile=random.random() < 0.28,
                    name="%s-%s" % (random.choice(["UNK", "DRN", "SAT", "NODE", "BOT"]), rhex(3).upper()), lit=-99.0)

    def tag_text(self):
        return tx("RNG 120km")

    def draw(self, x0, y0, x1, y1):
        now = time.time()
        dt = min(0.1, now - self.last)
        self.last = now
        prev = self.sweep
        self.sweep = (self.sweep + 100 * dt) % 360
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        R = min(x1 - x0, y1 - y0) / 2 - 4
        self.create_oval(cx - R, cy - R, cx + R, cy + R, outline=T.dim)
        for f in (0.25, 0.5, 0.75):
            self.create_oval(cx - R * f, cy - R * f, cx + R * f, cy + R * f, outline=T.faint)
        self.create_line(cx - R, cy, cx + R, cy, fill=T.faint)
        self.create_line(cx, cy - R, cx, cy + R, fill=T.faint)
        for i in range(0, 360, 10):
            a = math.radians(i)
            ln = 0.06 if i % 30 == 0 else 0.03
            self.create_line(cx + R * math.sin(a), cy - R * math.cos(a), cx + R * (1 - ln) * math.sin(a),
                             cy - R * (1 - ln) * math.cos(a), fill=T.dim)
        for lbl, a in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
            ar = math.radians(a)
            self.create_text(cx + (R - 14) * math.sin(ar), cy - (R - 14) * math.cos(ar), text=lbl, fill=T.fg, font=UI.fsb)
        # estela del barrido
        step = 3
        for k in range(22):
            col = mix(T.fg, T.bg, 0.15 + k / 24.0 * 0.85)
            self.create_arc(cx - R, cy - R, cx + R, cy + R, start=90 - self.sweep + k * step, extent=step + 1,
                            fill=col, outline="", style=tk.PIESLICE)
        a = math.radians(self.sweep)
        self.create_line(cx, cy, cx + R * math.sin(a), cy - R * math.cos(a), fill=T.hi, width=2)
        # blips
        hostile = 0
        for b in self.blips:
            b["a"] = (b["a"] + b["va"] * dt) % 360
            b["r"] += b["vr"] * dt * 3
            if b["r"] < 0.08 or b["r"] > 0.97:
                b.update(self._blip())
            if (self.sweep - b["a"]) % 360 < (self.sweep - prev) % 360 + 0.01 and (self.sweep - b["a"]) % 360 < 8:
                b["lit"] = now
            age = now - b["lit"]
            if b["hostile"]:
                hostile += 1
            if age < 3.2:
                f = age / 3.2
                col = mix(T.bad if b["hostile"] else T.hi, T.bg, f)
                ar = math.radians(b["a"])
                bx, by = cx + R * b["r"] * math.sin(ar), cy - R * b["r"] * math.cos(ar)
                self.create_oval(bx - 3, by - 3, bx + 3, by + 3, fill=col, outline="")
                if age < 2:
                    self.create_oval(bx - 7, by - 7, bx + 7, by + 7, outline=col)
                    self.create_text(bx + 9, by - 2, text=b["name"], anchor="w", fill=col, font=UI.fs)
        self.create_text(x0, y0, anchor="nw", fill=T.dim, font=UI.fs, text=tx("CONTACTS %d") % len(self.blips))
        self.create_text(x0, y0 + UI.lhs, anchor="nw", fill=T.bad, font=UI.fs, text=tx("HOSTILE  %d") % hostile)
        self.create_text(x1, y1, anchor="se", fill=T.dim, font=UI.fs, text=tx("BRG %03d°") % int(self.sweep))


# ════════════════════════════════════════════════════════════════════
#  MAPA DE RED
# ════════════════════════════════════════════════════════════════════
class TopoPanel(Panel):
    TITLE = "NETWORK MAP"
    FPS = 20
    NAMES = ["CORE", "FW-01", "DB-PRIME", "WWW", "MAIL", "VPN-GW", "DNS", "AUTH", "BACKUP", "HR-SRV", "SCADA",
             "CAM-NET", "PLC-7", "ERP", "GIT", "CI-RUN", "VAULT", "PRINT"]

    def tag_text(self):
        return tx("NODES %d  BREACHED %d") % (len(self.pos), sum(1 for s in self.state if s == 1))

    def on_init(self):
        rnd = random.Random(11)
        pts = [(0.5, 0.5)]
        tries = 0
        while len(pts) < len(self.NAMES) and tries < 2000:
            tries += 1
            p = (rnd.uniform(0.07, 0.93), rnd.uniform(0.1, 0.9))
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.026 for q in pts):
                pts.append(p)
        self.pos = pts
        n = len(pts)
        edges = set()
        for i in range(n):
            ds = sorted(range(n), key=lambda j: (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2)
            for j in ds[1:3]:
                edges.add((min(i, j), max(i, j)))
        parent = list(range(n))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for a, b in edges:
            parent[find(a)] = find(b)
        while len({find(i) for i in range(n)}) > 1:
            best = None
            for i in range(n):
                for j in range(i + 1, n):
                    if find(i) != find(j):
                        d = (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2
                        if best is None or d < best[0]:
                            best = (d, i, j)
            edges.add((best[1], best[2]))
            parent[find(best[1])] = find(best[2])
        self.edges = sorted(edges)
        self.adj = {i: [] for i in range(n)}
        for a, b in self.edges:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.ips = ["10.0.%d.%d" % (random.randint(0, 9), random.randint(2, 250)) for _ in range(n)]
        self.state = [0] * n
        self.pk = []
        self.next_inf = time.time() + random.uniform(6, 12)
        self.next_spread = 0
        self.inf_t0 = None

    def infect(self, i=None):
        if i is None:
            i = random.randrange(len(self.pos))
        if self.state[i] == 0:
            self.state[i] = 1
            snd(self.app, "infect", gap=0.3)
            if self.inf_t0 is None:
                self.inf_t0 = time.time()
            self.app.log("CRIT", tx("Node %s (%s) compromised") % (self.NAMES[i % len(self.NAMES)], self.ips[i]))

    def ping(self):
        snd(self.app, "ping", gap=0.5)
        for _ in range(6):
            e = random.choice(self.edges)
            self.pk.append(dict(e=e, t=0.0, v=random.uniform(0.6, 1.4), d=random.choice((1, -1))))

    def draw(self, x0, y0, x1, y1):
        now = time.time()
        w, h = x1 - x0, y1 - y0
        P = [(x0 + p[0] * w + math.sin(self.now * 0.6 + i) * 3, y0 + p[1] * h + math.cos(self.now * 0.5 + i * 1.7) * 3)
             for i, p in enumerate(self.pos)]
        # infección
        if now > self.next_inf and self.inf_t0 is None:
            self.infect()
            self.next_inf = now + random.uniform(18, 30)
        if self.inf_t0 is not None:
            if now > self.next_spread:
                self.next_spread = now + random.uniform(0.9, 1.8)
                cand = [j for i, s in enumerate(self.state) if s == 1 for j in self.adj[i] if self.state[j] == 0]
                if cand and random.random() < 0.8:
                    self.infect(random.choice(cand))
            if now - self.inf_t0 > 11:
                self.state = [2 if s == 1 else 0 for s in self.state]
                self.inf_t0 = None
                self.app.log("OK", tx("Intrusion contained, nodes quarantined"))
        elif any(s == 2 for s in self.state) and random.random() < 0.01:
            self.state = [0] * len(self.state)
        for a, b in self.edges:
            bad = self.state[a] == 1 or self.state[b] == 1
            self.create_line(P[a][0], P[a][1], P[b][0], P[b][1], fill=mix(T.bad, T.bg, 0.4) if bad else T.faint)
        if random.random() < 0.5:
            e = random.choice(self.edges)
            self.pk.append(dict(e=e, t=0.0, v=random.uniform(0.6, 1.4), d=random.choice((1, -1))))
        for pk in list(self.pk):
            pk["t"] += 0.03 * pk["v"]
            if pk["t"] >= 1:
                self.pk.remove(pk)
                continue
            a, b = pk["e"]
            if pk["d"] < 0:
                a, b = b, a
            px = P[a][0] + (P[b][0] - P[a][0]) * pk["t"]
            py = P[a][1] + (P[b][1] - P[a][1]) * pk["t"]
            self.create_rectangle(px - 2, py - 2, px + 2, py + 2, fill=T.hi, outline="")
        for i, (nx, ny) in enumerate(P):
            st = self.state[i]
            col = T.bad if st == 1 else (T.warn if st == 2 else T.fg)
            r = 7 if i == 0 else 5
            pulse = (math.sin(self.now * 3 + i) + 1) / 2
            if st == 1:
                rr = r + 3 + 5 * pulse
                self.create_oval(nx - rr, ny - rr, nx + rr, ny + rr, outline=mix(T.bad, T.bg, 0.5))
            if i == 0:
                self.create_polygon(nx, ny - r - 2, nx + r + 2, ny, nx, ny + r + 2, nx - r - 2, ny, fill=T.bg, outline=col, width=2)
            elif i % 3 == 0:
                self.create_rectangle(nx - r, ny - r, nx + r, ny + r, fill=T.bg, outline=col, width=2)
            else:
                self.create_oval(nx - r, ny - r, nx + r, ny + r, fill=T.bg, outline=col, width=2)
            self.create_text(nx, ny + r + 7, text=self.NAMES[i % len(self.NAMES)], fill=col, font=UI.fs)
        self.create_oval(x0, y1 - 8, x0 + 6, y1 - 2, fill=T.fg, outline="")
        self.create_text(x0 + 10, y1 - 5, text="NOMINAL", anchor="w", fill=T.dim, font=UI.fs)
        self.create_oval(x0 + 70, y1 - 8, x0 + 76, y1 - 2, fill=T.bad, outline="")
        self.create_text(x0 + 80, y1 - 5, text=tx("BREACHED"), anchor="w", fill=T.dim, font=UI.fs)
        self.create_oval(x0 + 146, y1 - 8, x0 + 152, y1 - 2, fill=T.warn, outline="")
        self.create_text(x0 + 156, y1 - 5, text=tx("CONTAINED"), anchor="w", fill=T.dim, font=UI.fs)


# ════════════════════════════════════════════════════════════════════
#  NÚCLEO DE CIFRADO (icosaedro 3D)
# ════════════════════════════════════════════════════════════════════
PHI = (1 + 5 ** 0.5) / 2
_V = [(-1, PHI, 0), (1, PHI, 0), (-1, -PHI, 0), (1, -PHI, 0), (0, -1, PHI), (0, 1, PHI), (0, -1, -PHI),
      (0, 1, -PHI), (PHI, 0, -1), (PHI, 0, 1), (-PHI, 0, -1), (-PHI, 0, 1)]
ICO_V = [tuple(c / math.sqrt(sum(k * k for k in v)) for c in v) for v in _V]
_dmin = min(math.dist(a, b) for i, a in enumerate(ICO_V) for b in ICO_V[i + 1:])
ICO_E = [(i, j) for i in range(12) for j in range(i + 1, 12) if math.dist(ICO_V[i], ICO_V[j]) < _dmin * 1.01]


class CorePanel(Panel):
    TITLE = "ENCRYPTION CORE"
    FPS = 24

    def tag_text(self):
        return "AES-256-GCM"

    def on_init(self):
        self.key_t = time.time() + 60

    @staticmethod
    def _rotate(v, a, b, c):
        x, y, z = v
        y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
        x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
        x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
        return x, y, z

    def draw(self, x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        mh = h * 0.62
        cx, cy = (x0 + x1) / 2, y0 + mh / 2
        R = min(w, mh) * 0.42
        t = self.now

        def proj(v, scale, rot):
            x, y, z = self._rotate(v, *rot)
            p = 3.0 / (3.0 + z)
            return cx + x * R * scale * p, cy - y * R * scale * p, z

        for scale, rot, col, wd in ((1.0, (t * 0.6, t * 0.8, t * 0.3), T.fg, 1),
                                    (0.55, (-t * 0.9, t * 0.5, -t * 0.7), T.acc, 1)):
            P = [proj(v, scale, rot) for v in ICO_V]
            for a, b in ICO_E:
                z = (P[a][2] + P[b][2]) / 2
                c = mix(col, T.bg, 0.55 - z * 0.45)
                self.create_line(P[a][0], P[a][1], P[b][0], P[b][1], fill=c, width=wd)
            for x, y, z in P:
                self.create_oval(x - 2, y - 2, x + 2, y + 2, fill=T.hi if z > 0 else col, outline="")
        # anillo orbital con partículas
        for k in range(24):
            a = t * 1.2 + k * math.pi / 12
            x, y = cx + R * 1.35 * math.cos(a), cy + R * 0.45 * math.sin(a)
            self.create_rectangle(x - 1, y - 1, x + 1, y + 1, fill=mix(T.fg, T.bg, k / 30.0), outline="")
        rem = max(0, int(self.key_t - time.time()))
        if rem == 0:
            self.key_t = time.time() + random.randint(30, 90)
            self.app.log("OK", tx("Session key rotated (AES-256-GCM)"))
        ent = 7.9 + random.random() * 0.099
        rows = [(tx("CIPHER"), "AES-256-GCM"), (tx("ENTROPY"), "%.4f b/B" % ent), (tx("KEY ROT"), "T-%02d:%02d" % (rem // 60, rem % 60)),
                ("HANDSHAKE", "OK"), (tx("INTEGRITY"), "%d%%" % (96 + random.randint(0, 3)))]
        y = y0 + mh + 4
        for k, v in rows:
            if y + UI.lhs > y1 + 4:
                break
            self.create_text(x0, y, text=k, anchor="nw", fill=T.dim, font=UI.fs)
            self.create_text(x1, y, text=v, anchor="ne", fill=T.fg, font=UI.fsb)
            y += UI.lhs + 1


# ════════════════════════════════════════════════════════════════════
#  MONITOR DE SISTEMA
# ════════════════════════════════════════════════════════════════════
class SysPanel(Panel):
    TITLE = "SYSTEM MONITOR"
    FPS = 12

    def tag_text(self):
        return tx("LOAD %d%%%s") % (sum(self.app.stats.cpu) / 8, " REAL" if self.app.stats.real else "")

    def draw(self, x0, y0, x1, y1):
        st = self.app.stats
        w, h = x1 - x0, y1 - y0
        gh = int(h * 0.42)
        mx = max(max(st.net_in), max(st.net_out), 20) * 1.15
        self.create_rectangle(x0, y0, x1, y0 + gh, outline=T.faint)
        for k in range(1, 4):
            self.create_line(x0, y0 + gh * k / 4, x1, y0 + gh * k / 4, fill=T.faint)
        for series, col in ((st.net_in, T.fg), (st.net_out, T.acc)):
            n = len(series)
            pts = []
            for i, v in enumerate(series):
                pts += [x0 + w * i / (n - 1.0), y0 + gh - gh * v / mx]
            self.create_polygon([x0, y0 + gh] + pts + [x1, y0 + gh], fill=mix(T.bg, col, 0.18), outline="")
            self.create_line(*pts, fill=col)
        self.create_text(x0 + 4, y0 + 2, anchor="nw", fill=T.fg, font=UI.fs, text=tx("NET IN  %.1f MB/s") % st.net_in[-1])
        self.create_text(x0 + 4, y0 + 2 + UI.lhs, anchor="nw", fill=T.acc, font=UI.fs, text=tx("NET OUT %.1f MB/s") % st.net_out[-1])
        # núcleos
        by0 = y0 + gh + 14
        by1 = y1 - UI.lhs - 2
        bw = min(18, (w * 0.55) / 8 - 3)
        self.create_text(x0, y0 + gh + 3, text=tx("CORES"), anchor="nw", fill=T.dim, font=UI.fs)
        for i, v in enumerate(st.cpu):
            bx = x0 + i * (bw + 4)
            self.create_rectangle(bx, by0, bx + bw, by1, outline=T.faint)
            bh = (by1 - by0) * v / 100.0
            col = T.fg if v < 70 else (T.warn if v < 90 else T.bad)
            segs = int((by1 - by0) / 4)
            for s in range(int(segs * v / 100.0)):
                yy = by1 - s * 4
                self.create_rectangle(bx + 2, yy - 3, bx + bw - 2, yy - 1, fill=col, outline="")
            self.create_text(bx + bw / 2, by1 + 2, text=str(i), anchor="n", fill=T.dim, font=UI.fs)
        # medidores en anillo
        gx = x0 + w * 0.62
        gw = w * 0.38
        rr = min(gw / 2 - 6, (by1 - by0) / 2 - 2)
        for k, (lbl, val, mxv, unit) in enumerate((("MEM", st.mem, 100, "%"), ("TEMP", st.temp, 100, "°C"))):
            cxx = gx + gw * (0.25 + 0.5 * k)
            cyy = (by0 + by1) / 2
            self.create_arc(cxx - rr, cyy - rr, cxx + rr, cyy + rr, start=90, extent=359.9, style=tk.ARC, outline=T.faint, width=5)
            col = T.fg if val < 70 else (T.warn if val < 85 else T.bad)
            self.create_arc(cxx - rr, cyy - rr, cxx + rr, cyy + rr, start=90, extent=-val / mxv * 359.0, style=tk.ARC, outline=col, width=5)
            self.create_text(cxx, cyy - 4, text="%d%s" % (val, unit), fill=T.hi, font=UI.fsb)
            self.create_text(cxx, cyy + 8, text=lbl, fill=T.dim, font=UI.fs)


class ProcPanel(Panel):
    TITLE = "PROCESSES"
    FPS = 6

    def on_init(self):
        self.procs = [dict(pid=random.randint(100, 32000), name=n, cpu=random.uniform(0, 40), mem=random.uniform(0.1, 8))
                      for n in random.sample(PROC_NAMES, len(PROC_NAMES))]

    def tag_text(self):
        return tx("%d TASKS") % (len(self.procs) + 214)

    def draw(self, x0, y0, x1, y1):
        lh = UI.lhs + 1
        cw = UI.cws
        self.create_text(x0, y0, anchor="nw", fill=T.dim, font=UI.fsb,
                         text="%-6s %-15s %5s %5s" % ("PID", tx("PROCESS"), "CPU%", "MEM%"))
        for p in self.procs:
            p["cpu"] = max(0, min(99, p["cpu"] + random.uniform(-9, 9) + (self.app.stats.load * 4 if p["name"] in SUSPICIOUS else 0)))
        rows = sorted(self.procs, key=lambda p: -p["cpu"])
        y = y0 + lh + 2
        maxrows = max(1, int((y1 - y) / lh))
        for p in rows[:maxrows]:
            sus = p["name"] in SUSPICIOUS
            col = T.bad if (sus and p["cpu"] > 45) else (T.warn if sus else T.fg)
            self.create_text(x0, y, anchor="nw", fill=col, font=UI.fs,
                             text="%-6d %-15s %5.1f %5.1f" % (p["pid"], p["name"][:15], p["cpu"], p["mem"]))
            bx = x0 + 35 * cw
            if bx + 20 < x1:
                self.create_rectangle(bx, y + 2, x1, y + lh - 2, outline=T.faint)
                self.create_rectangle(bx, y + 2, bx + (x1 - bx) * p["cpu"] / 100.0, y + lh - 2, fill=mix(T.bg, col, 0.7), outline="")
            y += lh


# ════════════════════════════════════════════════════════════════════
#  LOG DE EVENTOS
# ════════════════════════════════════════════════════════════════════
class LogPanel(Panel):
    TITLE = "EVENT LOG"
    FPS = 8

    def tag_text(self):
        return "%d EVT" % self.app.event_count

    def draw(self, x0, y0, x1, y1):
        lh = UI.lhs
        cw = UI.cws
        n = max(1, (y1 - y0) // lh)
        ev = list(self.app.events)[-n:]
        cmap = {"INFO": T.dim, "OK": T.fg, "WARN": T.warn, "CRIT": T.bad}
        cmax = (x1 - x0) // cw
        y = y1 - len(ev) * lh
        for ts, lvl, msg in ev:
            col = cmap.get(lvl, T.fg)
            line = "%s [%-4s] %s" % (ts, lvl, msg)
            if len(line) > cmax:
                line = line[:cmax - 1] + "…"
            if lvl == "CRIT":
                self.create_rectangle(x0, y, x1, y + lh, fill=mix(T.bg, T.bad, 0.2), outline="")
            self.create_text(x0, y, anchor="nw", text=line, fill=col, font=UI.fs)
            y += lh


# ════════════════════════════════════════════════════════════════════
#  PANEL DE MISIÓN
# ════════════════════════════════════════════════════════════════════
class MissionPanel(Panel):
    TITLE = "MISSION CONTROL"
    FPS = 10

    def tag_text(self):
        return "MANUAL" if self.app.mission.manual else tx("AUTOPILOT")

    def draw(self, x0, y0, x1, y1):
        m = self.app.mission
        w = x1 - x0
        lh = UI.lhs + 1
        y = y0
        self.create_text(x0, y, anchor="nw", fill=T.hi, font=UI.fsb, text="OP %s" % m.op)
        self.create_text(x1, y, anchor="ne", fill=T.dim, font=UI.fs, text=m.ip)
        y += lh
        self.create_text(x0, y, anchor="nw", fill=T.dim, font=UI.fs, text=tx("TGT %s") % m.target)
        y += lh + 4
        act = m.active
        for i, ph in enumerate(PHASES):
            v = m.p[i]
            col = T.fg if v >= 100 else (T.acc if i == act and not m.done_at else T.dim)
            mark = "[✓]" if v >= 100 else ("[>]" if i == act else "[ ]")
            self.create_text(x0, y, anchor="nw", fill=col, font=UI.fs, text="%s %-10s" % (mark, ph))
            bx0 = x0 + 15 * UI.cws
            bx1 = x1 - 5 * UI.cws
            if bx1 > bx0 + 20:
                self.create_rectangle(bx0, y + 2, bx1, y + lh - 3, outline=T.faint)
                self.create_rectangle(bx0 + 1, y + 3, bx0 + 1 + (bx1 - bx0 - 2) * v / 100.0, y + lh - 4, fill=col, outline="")
            self.create_text(x1, y, anchor="ne", fill=col, font=UI.fs, text="%3d%%" % v)
            y += lh
        y += 6
        # trace / stealth
        for lbl, val, good in ((tx("TRACE"), m.trace, False), (tx("STEALTH"), m.stealth, True)):
            if y + lh > y1 + 2:
                break
            c = (T.fg if val > 50 else T.warn if val > 25 else T.bad) if good else (T.fg if val < 40 else T.warn if val < 75 else T.bad)
            self.create_text(x0, y, anchor="nw", fill=T.dim, font=UI.fs, text="%-8s" % lbl)
            bx0 = x0 + 9 * UI.cws
            bx1 = x1 - 5 * UI.cws
            self.create_rectangle(bx0, y + 2, bx1, y + lh - 3, outline=T.faint)
            segs = 20
            for s in range(int(segs * val / 100.0)):
                sx = bx0 + 1 + s * (bx1 - bx0 - 2) / segs
                self.create_rectangle(sx, y + 3, sx + (bx1 - bx0 - 2) / segs - 1, y + lh - 4, fill=c, outline="")
            self.create_text(x1, y, anchor="ne", fill=c, font=UI.fsb, text="%3d%%" % val)
            y += lh + 2


# ════════════════════════════════════════════════════════════════════
#  INTELIGENCIA DE RED REAL  (hilo en segundo plano, solo lectura)
#  - mide latencia TCP a webs conocidas, consulta tu IP pública/geo
#  - descarga el feed público de CISA (vulnerabilidades explotadas)
#  Si no hay internet, los paneles lo dicen y muestran datos DEMO.
# ════════════════════════════════════════════════════════════════════
UA = "Mozilla/5.0 (compatible; NEXUS-Ghostwire/%s)" % VERSION
KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"


def http_open(url, timeout=8, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "*/*"})
    return urllib.request.urlopen(req, timeout=timeout)


def http_json(url, timeout=8, maxbytes=4 * 1024 * 1024):
    with http_open(url, timeout) as r:
        return json.loads(r.read(maxbytes).decode("utf-8", "replace"))


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # UDP: no envía ningún paquete
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def tcp_ms(host, port, timeout=3.0):
    t = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout):
            pass
        return (time.perf_counter() - t) * 1000.0
    except Exception:
        return None


def kev_demo():
    out = []
    for i in range(24):
        v, p = random.choice([("Acme", "Gateway"), ("Orbital", "Router OS"), ("Helix", "Web Suite"),
                              ("Vanta", "Mail Server"), ("Cipher", "VPN Appliance")])
        d = datetime.date.today() - datetime.timedelta(days=random.randint(0, 40))
        out.append(dict(cve="DEMO-%04d" % random.randint(1, 9999), vendor=v, product=p,
                        name=tx("%s %s remote code execution (datos de ejemplo)") % (v, p),
                        date=d.isoformat(), ransom=random.choice(["Known", "Unknown", "Unknown"])))
    return sorted(out, key=lambda x: x["date"], reverse=True)


class NetIntel:
    HOSTS = [("cloudflare.com", 443), ("google.com", 443), ("github.com", 443),
             ("wikipedia.org", 443), ("amazon.com", 443)]

    def __init__(self, app, enabled=True):
        self.app = app
        self.enabled = enabled
        self.online = None
        self.pub = {}
        self.pub_state = "loading"
        self.pub_new = False
        self.local = local_ip()
        self.lat = {h: collections.deque(maxlen=40) for h, _ in self.HOSTS}
        self.dns_ms = None
        self.dl_mbps = None
        self.kev = []
        self.kev_total = 0
        self.kev_state = "loading"
        self.stop = False
        if enabled:
            threading.Thread(target=self._run, daemon=True).start()
        else:
            self.online = False
            self.pub_state = "offline"
            self.kev_state = "offline"
            self.kev = kev_demo()

    def _run(self):
        n_lat = n_pub = n_kev = 0.0
        while not self.stop:
            now = time.time()
            try:
                if now >= n_lat:
                    self._probe()
                    n_lat = time.time() + 6
                if now >= n_pub:
                    n_pub = time.time() + (900 if self._fetch_pub() else 45)
                if now >= n_kev:
                    n_kev = time.time() + (1800 if self._fetch_kev() else 120)
            except Exception:
                pass
            time.sleep(0.5)

    def _probe(self):
        res = {}

        def one(hp):
            res[hp[0]] = tcp_ms(hp[0], hp[1])
        ths = [threading.Thread(target=one, args=(hp,), daemon=True) for hp in self.HOSTS]
        for t in ths:
            t.start()
        for t in ths:
            t.join(4.0)
        for h, _ in self.HOSTS:
            self.lat[h].append(res.get(h))
        was = self.online
        self.online = any(v is not None for v in res.values())
        t0 = time.perf_counter()
        try:
            socket.getaddrinfo("wikipedia.org", 443)
            self.dns_ms = (time.perf_counter() - t0) * 1000.0
        except Exception:
            self.dns_ms = None
        if was is not None and was != self.online:
            self.app.log("OK" if self.online else "CRIT", "Uplink %s" % (tx("restored") if self.online else tx("LOST")))

    def _fetch_pub(self):
        try:
            d = http_json("https://ipinfo.io/json", 8)
            loc = str(d.get("loc", "")).split(",")
            lat = float(loc[0]) if len(loc) == 2 else None
            lon = float(loc[1]) if len(loc) == 2 else None
            self.pub = dict(ip=d.get("ip", "?"), city=d.get("city", ""), region=d.get("region", ""),
                            country=d.get("country", ""), org=d.get("org", "?"), tz=d.get("timezone", ""),
                            lat=lat, lon=lon)
            self.pub_state = "live"
            self.pub_new = True
            self.app.log("OK", tx("Public uplink %s (%s)") % (self.pub["ip"], self.pub["org"]))
            return True
        except Exception:
            pass
        try:
            d = http_json("https://api.ipify.org?format=json", 8)
            self.pub = dict(ip=d.get("ip", "?"), city="", region="", country="", org="?", tz="", lat=None, lon=None)
            self.pub_state = "live"
            return True
        except Exception:
            self.pub_state = "offline"
            return False

    def _fetch_kev(self):
        try:
            with http_open(KEV_URL, 25) as r:
                data = json.loads(r.read(24 * 1024 * 1024).decode("utf-8", "replace"))
            allv = data.get("vulnerabilities", [])
            top = sorted(allv, key=lambda x: x.get("dateAdded", ""), reverse=True)[:60]
            self.kev = [dict(cve=x.get("cveID", "?"), vendor=x.get("vendorProject", "?"),
                             product=x.get("product", "?"), name=x.get("vulnerabilityName", ""),
                             date=x.get("dateAdded", ""), ransom=x.get("knownRansomwareCampaignUse", ""))
                        for x in top]
            self.kev_total = len(allv)
            self.kev_state = "live"
            self.app.log("OK", tx("CISA KEV feed synced (%d entries)") % self.kev_total)
            return bool(self.kev)
        except Exception:
            if not self.kev:
                self.kev = kev_demo()
            self.kev_state = "offline"
            return False


def age_days(iso):
    try:
        return (datetime.date.today() - datetime.date.fromisoformat(iso)).days
    except Exception:
        return 999


class NetPanel(Panel):
    TITLE = "NET INTEL // LIVE UPLINK"
    FPS = 6

    def tag_text(self):
        o = self.app.net.online
        return tx("PROBING") if o is None else (tx("ONLINE") if o else "OFFLINE")

    def draw(self, x0, y0, x1, y1):
        n = self.app.net
        lh, cw = UI.lhs + 1, UI.cws
        cmax = max(8, int((x1 - x0) / cw))
        y = y0
        on = int(self.now * 2) % 2 == 0

        def row(label, val, col=None):
            nonlocal y
            if y + lh > y1 + 2:
                return
            self.create_text(x0, y, anchor="nw", text=label, fill=T.dim, font=UI.fs)
            vtxt = str(val)
            room = cmax - len(label) - 1
            if len(vtxt) > room:
                vtxt = vtxt[:max(1, room - 1)] + "…"
            self.create_text(x0 + (len(label) + 1) * cw, y, anchor="nw", text=vtxt, fill=col or T.fg, font=UI.fs)
            y += lh

        if n.online is False:
            row("UPLINK", tx("NO CONNECTION") if on else "", T.bad)
        elif n.online is None:
            row("UPLINK", tx("probing..."), T.warn)
        else:
            row("UPLINK", tx("ONLINE"), T.fg)
        p = n.pub
        row("LOCAL", n.local)
        row(tx("PUBLIC"), p.get("ip", "...") if p else "...", T.hi)
        if p:
            row("ISP", p.get("org", "?"))
            place = ", ".join(x for x in (p.get("city"), p.get("country")) if x)
            if place:
                row("LOC", place)
        y += 2
        # latencias
        names = [h for h, _ in n.HOSTS]
        label_w = 11
        sp0 = x0 + (label_w + 1) * cw
        sp1 = x1 - 8 * cw
        for h in names:
            if y + lh > y1 - (lh if n.dl_mbps is not None or n.dns_ms is not None else 0) + 2:
                break
            data = list(n.lat[h])
            self.create_text(x0, y, anchor="nw", text=h.split(".")[0][:label_w], fill=T.dim, font=UI.fs)
            if sp1 > sp0 + 20:
                self.create_rectangle(sp0, y + 1, sp1, y + lh - 2, outline=T.faint)
                bw = (sp1 - sp0) / 40.0
                for i, v in enumerate(data[-40:]):
                    bx = sp0 + i * bw
                    if v is None:
                        self.create_line(bx, y + lh - 3, bx + bw, y + lh - 3, fill=T.bad)
                    else:
                        hgt = max(1.0, min(1.0, v / 250.0) * (lh - 4))
                        col = T.fg if v < 80 else (T.warn if v < 200 else T.bad)
                        self.create_rectangle(bx, y + lh - 2 - hgt, bx + max(1, bw - 1), y + lh - 2, fill=col, outline="")
            last = data[-1] if data else None
            self.create_text(x1, y, anchor="ne", fill=T.fg if last is not None else T.bad, font=UI.fs,
                             text=("%4.0fms" % last) if last is not None else "  ---")
            y += lh
        if y + lh <= y1 + 4:
            bits = []
            if n.dns_ms is not None:
                bits.append("DNS %.0fms" % n.dns_ms)
            if n.dl_mbps is not None:
                bits.append("DL %.1f Mbps" % n.dl_mbps)
            if bits:
                self.create_text(x0, y1, anchor="sw", text="  ".join(bits), fill=T.acc, font=UI.fs)


class CvePanel(Panel):
    TITLE = "THREAT FEED // CISA KEV"
    FPS = 8

    def on_init(self):
        self.off = 0.0

    def tag_text(self):
        n = self.app.net
        if n.kev_state == "live":
            return tx("LIVE %d") % n.kev_total
        return tx("CONNECTING") if n.kev_state == "loading" else tx("OFFLINE-DEMO")

    def draw(self, x0, y0, x1, y1):
        n = self.app.net
        items = n.kev
        lh, cw = UI.lhs + 1, UI.cws
        cmax = max(10, int((x1 - x0) / cw))
        if not items:
            self.create_text(x0, y0, anchor="nw", fill=T.dim, font=UI.fs,
                             text=tx("waiting for uplink ") + "|/-\\"[int(self.now * 6) % 4])
            return
        detail_h = lh * 2 + 6
        rows = max(1, int((y1 - y0 - detail_h) / lh))
        total = len(items)
        if total > rows:
            self.off = (self.off + 0.06) % total
        base = int(self.off) if total > rows else 0
        first = None
        for r in range(min(rows, total)):
            it = items[(base + r) % total]
            if first is None:
                first = it
            y = y0 + r * lh
            age = age_days(it["date"])
            fresh = age <= 7
            col = T.bad if fresh else T.fg
            self.create_text(x0, y, anchor="nw", text=it["cve"][:15], fill=col, font=UI.fsb if fresh else UI.fs)
            tail = "%dd" % age if age < 999 else ""
            if it.get("ransom") == "Known":
                tail = "RW " + tail
            self.create_text(x1, y, anchor="ne", text=tail, fill=T.warn if "RW" in tail else T.dim, font=UI.fs)
            room = cmax - 16 - len(tail) - 1
            if room > 4:
                txt = ("%s %s" % (it["vendor"], it["product"]))[:room]
                self.create_text(x0 + 16 * cw, y, anchor="nw", text=txt, fill=T.dim, font=UI.fs)
        if first:
            yy = y1 - detail_h + 3
            self.create_line(x0, yy - 2, x1, yy - 2, fill=T.faint)
            self.create_text(x0, yy, anchor="nw", width=max(40, x1 - x0), fill=T.acc, font=UI.fs,
                             text=first["name"][:cmax * 2])


# ════════════════════════════════════════════════════════════════════
#  v9: CONFIG, ESTADÍSTICAS REALES, RANGO, VOZ (NOVA), PANEL NOVA, MATRIX
# ════════════════════════════════════════════════════════════════════
CFG_PATH = os.path.join(os.path.expanduser("~"), ".nexus_ghostwire.json")
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def oem_encoding():
    if os.name == "nt":
        try:
            return "cp%d" % ctypes.windll.kernel32.GetOEMCP()
        except Exception:
            return "cp850"
    return "utf-8"


def strip_ansi(s):
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)


def norm(s):
    """minúsculas, sin acentos, sin signos (conserva + - * / ( ) . % ^ para cálculos)."""
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9+\-*/().%^ ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def say_digits(s):
    """Para que la voz lea IPs y cifras con claridad."""
    return re.sub(r"\d", lambda m: " " + m.group(0), s).replace(".", " punto ")


# ═══════════════════════════════════════════════════════════════════
#  i18n: la interfaz arranca en INGLÉS; el comando `lang es` la pasa a español (y vuelta con `lang en`)
#  tx("texto en español") -> en inglés según TRANS (en español devuelve el original).
# ═══════════════════════════════════════════════════════════════════
LNG = {"v": "en"}


def apply_ui(cfg):
    LNG["v"] = "es" if cfg.get("lang") == "es" else "en"


def tx(s):
    """Texto de la interfaz: en inglés (por defecto) o español según `lang`."""
    return TRANS_ES.get(s, s) if LNG["v"] == "es" else TRANS.get(s, s)


def trdeep(o):
    if isinstance(o, str):
        return tx(o)
    if isinstance(o, list):
        return [trdeep(x) for x in o]
    if isinstance(o, tuple):
        return tuple(trdeep(x) for x in o)
    if isinstance(o, dict):
        return {k: trdeep(v) for k, v in o.items()}
    return o


TRANS_ES = {
    '03:14 - dropped implant on edge router\n03:41 - they noticed. relax.\n04:02 - coffee.': '03:14 - implante instalado en el router perimetral\n03:41 - se dieron cuenta. tranquilo.\n04:02 - café.',
    'Anomalous packet size {n}B from {ip}': 'Tamaño de paquete anómalo {n}B desde {ip}',
    'Calibrating radar array ............................. [ OK ]': 'Calibrando matriz de radar .......................... [ OK ]',
    'Checking uplink SAT-07 .............................. [ LOCKED ]': 'Comprobando uplink SAT-07 ........................... [ FIJADO ]',
    'Credential cache synced ({n} items)': 'Caché de credenciales sincronizada ({n} elementos)',
    'Crimson Tide web framework deserialization': 'Crimson Tide: deserialización en framework web',
    'DNS resolved {host} -> {ip}': 'DNS resuelto {host} -> {ip}',
    'Detecting storage: nvme0n1 [2TB] ..................... OK': 'Detectando almacenamiento: nvme0n1 [2TB] ............. OK',
    'Exfil chunk {n}/512 acknowledged': 'Fragmento de exfiltración {n}/512 confirmado',
    'Firewall rule bypassed on {ip}': 'Regla de firewall eludida en {ip}',
    'Ghost Pipe SMB remote code execution': 'Ghost Pipe: ejecución remota de código en SMB',
    'Heartbeat from implant {hx}': 'Latido del implante {hx}',
    'Honeypot tripped by {ip}': 'Honeypot activado por {ip}',
    'IDS signature NX-{n} triggered': 'Firma IDS NX-{n} activada',
    'Initializing neural exploit generator ............... [ OK ]': 'Inicializando generador neuronal de exploits ........ [ OK ]',
    'Latency spike on link {city}-{city2}': 'Pico de latencia en el enlace {city}-{city2}',
    'Loading kernel 6.9.0-ghost #1 SMP PREEMPT ............ OK': 'Cargando kernel 6.9.0-ghost #1 SMP PREEMPT ............ OK',
    'Loading zero-day cache (3 items) .................... [ OK ]': 'Cargando caché de zero-days (3 elementos) ........... [ OK ]',
    'Lucid Vortex FTP daemon backdoor': 'Lucid Vortex: backdoor en el demonio FTP',
    'Mounting encrypted volumes (LUKS2) ................... OK': 'Montando volúmenes cifrados (LUKS2) .................. OK',
    "OPERATION: classified\nEvery target in this system is fictional.\nNothing here touches the network.\nTip: try `cat shadow.bak` and then `crack <hash>` (it's real!).": 'OPERACIÓN: clasificada\nTodos los objetivos de este sistema son ficticios.\nNada de aquí toca la red.\nPista: prueba `cat shadow.bak` y luego `crack <hash>` (¡esto es real!).',
    'Obsidian Gate RDP pre-auth heap overflow': 'Obsidian Gate: desbordamiento de heap pre-auth en RDP',
    'Packet capture rotated ({n} MB)': 'Captura de paquetes rotada ({n} MB)',
    'Payload delivered to {ip} [{n} bytes]': 'Payload entregado a {ip} [{n} bytes]',
    'Phantom Cache unauthenticated write': 'Phantom Cache: escritura sin autenticación',
    'Port scan detected from {ip} ({n} pps)': 'Escaneo de puertos detectado desde {ip} ({n} pps)',
    'Proxy chain re-routed: {city} > {city2} > {city3}': 'Cadena proxy redirigida: {city} > {city2} > {city3}',
    'Proxy hop {city} > {city2} established': 'Salto proxy {city} > {city2} establecido',
    'SSH handshake {ip}:{p} -> {ip2}': 'Handshake SSH {ip}:{p} -> {ip2}',
    'Scarlet Comet IoT broker takeover': 'Scarlet Comet: toma de control del broker IoT',
    'Session key rotated (AES-256-GCM)': 'Clave de sesión rotada (AES-256-GCM)',
    'Silent Harvest VPN appliance auth bypass': 'Silent Harvest: salto de autenticación en equipo VPN',
    'Spoofing MAC address ................................ [ OK ]': 'Falsificando dirección MAC .......................... [ OK ]',
    'Starting cryptd (AES-NI, VAES) ...................... [ OK ]': 'Iniciando cryptd (AES-NI, VAES) ..................... [ OK ]',
    'Starting packet engine (AF_XDP) ..................... [ OK ]': 'Iniciando motor de paquetes (AF_XDP) ................ [ OK ]',
    'Starting systemd-ghostd ............................. [ OK ]': 'Iniciando systemd-ghostd ............................ [ OK ]',
    'Starting tor/i2p/mixnet relays ...................... [ OK ]': 'Iniciando relés tor/i2p/mixnet ...................... [ OK ]',
    'TLS 1.3 tunnel up via {city}': 'Túnel TLS 1.3 activo vía {city}',
    'Unauthorized root session on {ip2}': 'Sesión root no autorizada en {ip2}',
    'Velvet Hammer SSH key-exchange overflow': 'Velvet Hammer: desbordamiento en el intercambio de claves SSH',
    'WARNING: no watchdog found. Continuing in stealth mode.': 'AVISO: no se encontró watchdog. Continuando en modo sigilo.',
    'Wiping logs: /var/log/* ............................. [ OK ]': 'Borrando logs: /var/log/* ........................... [ OK ]',
    '[AES-256 encrypted container - run: decrypt vault.enc]': '[contenedor cifrado AES-256 - ejecuta: decrypt vault.enc]',
    '[binary SQLite database - 4096 bytes]\nrecords: 1337   encrypted: yes': '[base de datos SQLite binaria - 4096 bytes]\nregistros: 1337   cifrada: sí',
    '   %d updates can be applied immediately.': '   %d actualizaciones se pueden aplicar de inmediato.',
    '   >>> ACCESS GRANTED <<<': '   >>> ACCESO CONCEDIDO <<<',
    '   ESTABLISHING SECURE UPLINK': '   ESTABLECIENDO UPLINK SEGURO',
    '   LOGIN: ghost': '   USUARIO: ghost',
    '   PASSPHRASE: ': '   CONTRASEÑA: ',
    '   hop %d: ': '   salto %d: ',
    '  (%ds, TRACE %d%%)': '  (%ds, RASTREO %d%%)',
    '  NOVA ON': '  NOVA ACTIVA',
    '  current  ': '  actual   ',
    '  lang auto      English interface; Nova answers in whatever language you write': '  lang auto      interfaz en inglés; Nova responde en el idioma que le escribas',
    '  lang en        everything in English': '  lang en        todo en inglés',
    '  lang es        switch EVERYTHING to Spanish (interface, commands, Nova)': '  lang es        pasa TODO al español (interfaz, comandos, Nova)',
    "  type 'lang es' to switch to Spanish": "  escribe 'lang es' para cambiar a español",
    ' %s up %d days, %02d:%02d,  1 user,  load average: %.2f, %.2f, %.2f': ' %s up %d días, %02d:%02d,  1 usuario,  carga promedio: %.2f, %.2f, %.2f',
    ' %s up 12 days,  1 user': ' %s up 12 días,  1 usuario',
    ' * Documentation:  https://help.ubuntu.com': ' * Documentación:  https://help.ubuntu.com',
    '%-8s pts/0        %-16s Nov %2d %02d:%02d   still logged in': '%-8s pts/0        %-16s Nov %2d %02d:%02d   todavía conectado',
    '%6d keys/s  ': '%6d claves/s  ',
    '%d TASKS': '%d TAREAS',
    '%s: %s: Is a directory': '%s: %s: Es un directorio',
    '%s: %s: No such file or directory': '%s: %s: No existe el archivo o el directorio',
    '%s: %s: Permission denied': '%s: %s: Permiso denegado',
    "%s@%s's password: ": 'Contraseña de %s@%s: ',
    '>> KEY FOUND <<': '>> CLAVE ENCONTRADA <<',
    'ABORTED': 'ABORTADO',
    'ACCESS DENIED': 'ACCESO DENEGADO',
    'ACCESS GRANTED': 'ACCESO CONCEDIDO',
    'ALARM: %s': 'ALARMA: %s',
    'ARCHITECT': 'ARQUITECTO',
    'ATTEMPTS %s': 'INTENTOS %s',
    'AUTOPILOT': 'PILOTO AUTO',
    'Alarm cleared. Systems nominal.': 'Alarma desactivada. Sistemas nominales.',
    'BREACHED': 'VULNERADO',
    'BRG %03d°': 'RMB %03d°',
    'Battery low: %d%%': 'Batería baja: %d%%',
    'CENTER LAT %+.1f  LON %+.1f': 'CENTRO LAT %+.1f  LON %+.1f',
    'CIPHER': 'CIFRADO',
    'CISA KEV feed synced (%d entries)': 'Feed CISA KEV sincronizado (%d entradas)',
    'CONNECTING': 'CONECTANDO',
    'CONNECTION BURNED // REROUTING': 'CONEXIÓN QUEMADA // REDIRIGIENDO',
    'CONTACTS %d': 'CONTACTOS %d',
    'CONTAINED': 'CONTENIDO',
    'CONTRACT COMPLETE': 'CONTRATO COMPLETADO',
    'CORES': 'NÚCLEOS',
    'COUNTERMEASURES ACTIVE': 'CONTRAMEDIDAS ACTIVAS',
    'CRACKED': 'CRACKEADO',
    'Command shell session %d opened (10.0.0.5:4444 -> %s:%d)': 'Sesión de shell de comandos %d abierta (10.0.0.5:4444 -> %s:%d)',
    'Connection to %s closed.': 'Conexión a %s cerrada.',
    'Contract fulfilled: %s': 'Contrato cumplido: %s',
    'Created': 'Creado',
    'Credentials found on %s (%s)': 'Credenciales encontradas en %s (%s)',
    'DDoS %s on %s (simulated)': 'DDoS %s en %s (simulado)',
    'DECODING STREAM 0x%s': 'DECODIFICANDO FLUJO 0x%s',
    'DECRYPTED': 'DESCIFRADO',
    'Domain': 'Dominio',
    'ED25519 key fingerprint is SHA256:%s': 'La huella de la clave ED25519 es SHA256:%s',
    'ENABLED': 'ACTIVADA',
    'ENC AES-256-GCM // PROXY x7 // %s // %s': 'CIFR AES-256-GCM // PROXY x7 // %s // %s',
    'ENCRYPTION CORE': 'NÚCLEO DE CIFRADO',
    'ENTROPY': 'ENTROPÍA',
    'ENTROPY POOL: 4096 BITS': 'RESERVA DE ENTROPÍA: 4096 BITS',
    'EVENT LOG': 'REGISTRO DE EVENTOS',
    'Entry': 'Entrada',
    'Exit': 'Salida',
    'Expires': 'Expira',
    'Exploit aborted: the target is not vulnerable': 'Exploit abortado: el objetivo no es vulnerable',
    'Exploit completed, but no session was created': 'Exploit completado, pero no se creó ninguna sesión',
    'FIREWALL BREACHED': 'FIREWALL VULNERADO',
    'FIREWALL EVASION: ACTIVE': 'EVASIÓN DE FIREWALL: ACTIVA',
    'GHOST': 'FANTASMA',
    'GHOSTWIRE TERMINAL v%s': 'TERMINAL GHOSTWIRE v%s',
    'GLOBAL TRACE // ORBITAL VIEW': 'RASTREO GLOBAL // VISTA ORBITAL',
    'Geolocated home: %s, %s': 'Casa geolocalizada: %s, %s',
    'HOME': 'BASE',
    'HOST: %s  USER: %s  OS: %s %s': 'HOST: %s  USUARIO: %s  SO: %s %s',
    'HOSTILE  %d': 'HOSTILES  %d',
    "Hello, I'm Nova. I'm now speaking English.": 'Hola, soy Nova. Ahora hablo inglés.',
    'Hikvision DS-2CD camera': 'cámara Hikvision DS-2CD',
    'Home': 'Casa',
    'INBOUND ATTACK': 'ATAQUE ENTRANTE',
    'INTEGRITY': 'INTEGRIDAD',
    'INTRUSION DETECTED': 'INTRUSIÓN DETECTADA',
    'Intrusion contained, nodes quarantined': 'Intrusión contenida, nodos en cuarentena',
    'Intrusion sequence started on %s': 'Secuencia de intrusión iniciada en %s',
    'IoT cam': 'cámara IoT',
    'KEY CRACKER': 'CRACKEO DE CLAVES',
    'KEY ROT': 'ROT CLAVE',
    'Key recovered (%s): %s': 'Clave recuperada (%s): %s',
    'LANGUAGE': 'IDIOMA',
    'LEGEND': 'LEYENDA',
    'LINKS %d   SATS 3': 'ENLACES %d   SATS 3',
    'LIVE %d': 'EN VIVO %d',
    'LOAD %d%%%s': 'CARGA %d%%%s',
    'LOCKDOWN INITIATED // TRACE ACTIVE': 'BLOQUEO INICIADO // RASTREO ACTIVO',
    'LOG WIPER: RUNNING': 'BORRADO DE LOGS: EN EJECUCIÓN',
    'LOST': 'PERDIDO',
    'Language switched to ENGLISH. Interface, commands and Nova now speak English.': 'Idioma cambiado a INGLÉS. Interfaz, comandos y Nova ahora hablan inglés.',
    'Language: %s': 'Idioma: %s',
    'Language: AUTO. The interface stays in English; Nova answers in the language you write to her.': 'Idioma: AUTO. La interfaz sigue en inglés; Nova te responde en el idioma en que le escribas.',
    'Last login: %s from %s': 'Último acceso: %s desde %s',
    'Logs wiped': 'Logs borrados',
    'MAC ADDRESS: SPOOFED': 'DIRECCIÓN MAC: FALSIFICADA',
    'MEMORY DUMP': 'VOLCADO DE MEMORIA',
    'MISSION CONTROL': 'CONTROL DE MISIÓN',
    'Middle': 'Medio',
    'NET IN  %.1f MB/s': 'RED ENT %.1f MB/s',
    'NET INTEL // LIVE UPLINK': 'INTEL DE RED // UPLINK EN VIVO',
    'NET OUT %.1f MB/s': 'RED SAL %.1f MB/s',
    'NET: %s ............................... [ OK ]': 'RED: %s ............................... [ OK ]',
    'NETWORK MAP': 'MAPA DE RED',
    'NEXUS Framework 7.3  [ %d exploits | %d payloads | %d encoders ]': 'NEXUS Framework 7.3  [ %d exploits | %d payloads | %d codificadores ]',
    'NEXUS GHOSTWIRE v%s // ALL SYSTEMS NOMINAL': 'NEXUS GHOSTWIRE v%s // TODOS LOS SISTEMAS NOMINALES',
    'NO CONNECTION': 'SIN CONEXIÓN',
    'NO DEVICE': 'SIN DISPOSITIVO',
    'NODES %d  BREACHED %d': 'NODOS %d  VULNERADOS %d',
    'NOVA // AI CORE': 'NOVA // NÚCLEO IA',
    'NOVICE': 'NOVATO',
    'Name server': 'Servidor DNS',
    'Node %s (%s) compromised': 'Nodo %s (%s) comprometido',
    'Nova voice %s': 'Voz de Nova %s',
    'OFFLINE-DEMO': 'DEMO OFFLINE',
    'ONLINE': 'EN LÍNEA',
    'ONVIF camera': 'cámara ONVIF',
    'OPERATION  %s': 'OPERACIÓN  %s',
    'OPERATOR': 'OPERADOR',
    'ORBIT  LEO/MEO\nSCAN  %+.0f°': 'ÓRBITA  LEO/MEO\nESCANEO  %+.0f°',
    'OS guess: ': 'SO probable: ',
    'OUTBOUND': 'SALIENTE',
    'Operation %s complete. Root on %s': 'Operación %s completada. Root en %s',
    'PDF reader': 'lector PDF',
    'PHANTOM': 'FANTASMA',
    'PROBING': 'SONDEANDO',
    'PROCESS': 'PROCESO',
    'PROCESSES': 'PROCESOS',
    'PROXY CHAIN: 7 HOPS // TOR / I2P / MIXNET': 'CADENA PROXY: 7 SALTOS // TOR / I2P / MIXNET',
    'PUBLIC': 'PÚBLICA',
    'PWR: battery %d%% %s ..................... [ OK ]': 'PWR: batería %d%% %s ..................... [ OK ]',
    'Parking P2': 'Aparcamiento P2',
    'Permission denied, please try again.': 'Permiso denegado, inténtalo de nuevo.',
    'Proto  Local               Foreign               State': 'Proto  Local               Remota                Estado',
    'Public uplink %s (%s)': 'Uplink público %s (%s)',
    'Quadcopter': 'Cuadricóptero',
    'RADAR // PROXIMITY': 'RADAR // PROXIMIDAD',
    'RANK %s %d XP%s': 'RANGO %s %d XP%s',
    'RANK UP': 'ASCENSO DE RANGO',
    'REDACTED FOR PRIVACY': 'OCULTO POR PRIVACIDAD',
    'RNG 120km': 'ALC 120km',
    'Rank up: %s': 'Ascenso de rango: %s',
    'Registrant': 'Titular',
    'Registrar': 'Registrador',
    'Rootkit persistence installed (%s)': 'Persistencia rootkit instalada (%s)',
    'Running automatic check: %s': 'Ejecutando comprobación automática: %s',
    'SEARCHING KEYSPACE...': 'BUSCANDO EN ESPACIO DE CLAVES...',
    'SESSION %s // NODE %s // USER %s': 'SESIÓN %s // NODO %s // USUARIO %s',
    'SESSION OPENED': 'SESIÓN ABIERTA',
    'SHADOW': 'SOMBRA',
    'SIGINT // SPECTRUM': 'SIGINT // ESPECTRO',
    'SIGNAL RAIN': 'LLUVIA DE SEÑAL',
    'SPEAKING': 'HABLANDO',
    'STANDBY': 'EN ESPERA',
    'STEALTH': 'SIGILO',
    'STEALTH    ': 'SIGILO     ',
    'STEALTH %d%%': 'SIGILO %d%%',
    'SYSTEM MONITOR': 'MONITOR DEL SISTEMA',
    'Scan of %s finished (%d open)': 'Escaneo de %s finalizado (%d abiertos)',
    'Session key rotated (AES-256-GCM)': 'Clave de sesión rotada (AES-256-GCM)',
    'Sorry, try again.': 'Lo siento, inténtalo de nuevo.',
    'Sound %s': 'Sonido %s',
    'Spanish': 'español',
    'Started reverse TCP handler on 0.0.0.0:4444': 'Handler reverse TCP iniciado en 0.0.0.0:4444',
    'Starting AUDIO synth (%d effects, key style: %s) ........ [ %s ]': 'Iniciando sintetizador AUDIO (%d efectos, estilo de tecla: %s) ........ [ %s ]',
    'Starting NOVA AI core (voice %s) ............. [ %s ]': 'Iniciando núcleo IA NOVA (voz %s) ............. [ %s ]',
    'Status': 'Estado',
    'System boot sequence logged': 'Secuencia de arranque del sistema registrada',
    'TARGET %s': 'OBJETIVO %s',
    'TARGET %s [%s]  ::  PHASE %d/7 %s': 'OBJETIVO %s [%s]  ::  FASE %d/7 %s',
    'TARGET DOWN': 'OBJETIVO CAÍDO',
    'TARGET HASH': 'HASH OBJETIVO',
    'TGT %s': 'OBJ %s',
    'THREAT': 'AMENAZA',
    'THREAT FEED // CISA KEV': 'FEED DE AMENAZAS // CISA KEV',
    'TIMEOUT': 'AGOTADO',
    'TRACE': 'RASTREO',
    'TRACE      ': 'RASTREO    ',
    'TRACE %d%%': 'RASTREO %d%%',
    'TRACE COMPLETE': 'RASTREO COMPLETO',
    'TRACE ROUTE': 'RUTA DE RASTREO',
    "TYPE 'help' FOR COMMANDS": "ESCRIBE 'help' PARA VER COMANDOS",
    'The target appears to be vulnerable': 'El objetivo parece ser vulnerable',
    'UPLINK SAT-07 LOCKED // 14ms': 'UPLINK SAT-07 FIJADO // 14ms',
    'User %s may run the following commands on %s:': 'El usuario %s puede ejecutar los siguientes comandos en %s:',
    'VOICE ON': 'VOZ ACTIVA',
    'VPN appliance': 'equipo VPN',
    'VULNERABLE NX-2026-%04d (CRITICAL)': 'VULNERABLE NX-2026-%04d (CRÍTICA)',
    'Voice: %s': 'Voz: %s',
    'WATCHDOG: SLEEPING': 'WATCHDOG: DORMIDO',
    'WINDOWS CMD // REAL SHELL': 'WINDOWS CMD // SHELL REAL',
    "Warning: Permanently added '%s' (ED25519) to the list of known hosts.": "Aviso: '%s' (ED25519) añadido permanentemente a la lista de hosts conocidos.",
    'Welcome to %s (GNU/Linux %d.%d.0-%d-generic x86_64)': 'Bienvenido a %s (GNU/Linux %d.%d.0-%d-generic x86_64)',
    'ZERO-DAY CACHE: 3 ITEMS': 'CACHÉ ZERO-DAY: 3 ELEMENTOS',
    '[sudo] password for %s: ': '[sudo] contraseña para %s: ',
    'acc %5.1f%%  ': 'prec %5.1f%%  ',
    'automatic (Nova answers in your language)': 'automático (Nova responde en tu idioma)',
    'bash: %s: command not found': 'bash: %s: comando no encontrado',
    'bash: cd: %s: No such file or directory': 'bash: cd: %s: No existe el archivo o el directorio',
    'bash: cd: %s: Permission denied': 'bash: cd: %s: Permiso denegado',
    'build OK  ·  exploit.bin (%d bytes)': 'compilación OK  ·  exploit.bin (%d bytes)',
    'cipher ': 'cifrado ',
    'encoder: %s': 'codificador: %s',
    'euid=0 (root) via cap_sys_admin': 'euid=0 (root) vía cap_sys_admin',
    'grep: %s: No such file or directory': 'grep: %s: No existe el archivo o el directorio',
    'host discovery': 'detección de hosts',
    'hypervisor': 'hipervisor',
    'lease %s -> %s': 'concesión %s -> %s',
    'loss %.4f  ': 'pérdida %.4f  ',
    "ls: cannot access '%s': No such file or directory": "ls: no se puede acceder a '%s': No existe el archivo o el directorio",
    "ls: cannot open directory '%s': Permission denied": "ls: no se puede abrir el directorio '%s': Permiso denegado",
    'mail gateway': 'gateway correo',
    'md5 cracked: %s': 'md5 crackeado: %s',
    'nginx 1.18 (admin panel)': 'nginx 1.18 (panel de administración)',
    'probing...': 'sondeando...',
    'restored': 'restablecido',
    'role': 'rol',
    'router OS': 'SO de router',
    'spoof MAC/UA/TTL': 'falsear MAC/UA/TTL',
    'stealth %d%%  trace %d%%': 'sigilo %d%%  rastreo %d%%',
    'timeout': 'tiempo agotado',
    'try: ': 'prueba: ',
    'user': 'usuario',
    'waiting for uplink ': 'esperando uplink ',
    'wipe /var/log': 'borrar /var/log',
    '  commands: security method|pin|face|wipe  ·  lock': '  comandos: security method|pin|face|wipe  ·  lock',
    '  try by hand in cmd:  py -m pip install opencv-contrib-python': '  prueba a mano en cmd:  py -m pip install opencv-contrib-python',
    'ACCESS GRANTED': 'ACCESO CONCEDIDO',
    'ADD FACE RECOGNITION': 'AÑADIR RECONOCIMIENTO FACIAL',
    'AUTHENTICATION REQUIRED': 'AUTENTICACIÓN REQUERIDA',
    'BACK': 'ATRÁS',
    'CONFIRM YOUR IDENTITY': 'CONFIRMA TU IDENTIDAD',
    'CONFIRM YOUR PIN': 'CONFIRMA TU PIN',
    'CREATE YOUR ACCESS PIN': 'CREA TU PIN DE ACCESO',
    'Choose 5 digits. You will use it to enter.': 'Elige 5 dígitos. Lo usarás para entrar.',
    'Click an option': 'Haz clic en una opción',
    'Digits: type or click · Backspace: delete': 'Dígitos: teclea o haz clic · Retroceso: borrar',
    'Enter your 5-digit PIN': 'Introduce tu PIN de 5 dígitos',
    'Esc: cancel': 'Esc: cancelar',
    'Extra security (optional). Choose how to scan your face:': 'Seguridad extra (opcional). Elige cómo escanear tu cara:',
    'FACE': 'CARA',
    'FACE (PIN as backup)': 'CARA (PIN como respaldo)',
    'FACE ONLY (PIN as backup)': 'SOLO CARA (PIN como respaldo)',
    'FACE SCAN': 'ESCANEO FACIAL',
    'Face is not set up yet': 'La cara aún no está configurada',
    'Face skipped. Add it later with: security face enroll': 'Cara omitida. Añádela luego con: security face enroll',
    'Forgot it? Delete %s and restart (it asks you to set up again)': '¿Lo olvidaste? Borra %s y reinicia (te pedirá configurarlo de nuevo)',
    'HOW DO YOU WANT TO LOG IN?': '¿CÓMO QUIERES INICIAR SESIÓN?',
    'INSTALL FACE MODULE (OpenCV)': 'INSTALAR MÓDULO FACIAL (OpenCV)',
    'LOCKED · try again in %d s': 'BLOQUEADO · reintenta en %d s',
    'Login method saved: %s': 'Método de acceso guardado: %s',
    'Look at the camera': 'Mira a la cámara',
    'NOT SET': 'SIN CONFIGURAR',
    'OpenCV installed': 'OpenCV instalado',
    "OpenCV not installed ('security face install')": "OpenCV no instalado ('security face install')",
    'OpenCV ready. Now: security face enroll': 'OpenCV listo. Ahora: security face enroll',
    'PIN + FACE (most secure)': 'PIN + CARA (más seguro)',
    'PIN ONLY': 'SOLO PIN',
    'PIN changed': 'PIN cambiado',
    'PIN saved': 'PIN guardado',
    'SCAN FACE WITH CAMERA': 'ESCANEAR CARA CON LA CÁMARA',
    'SECURITY': 'SEGURIDAD',
    'SKIP FOR NOW': 'OMITIR POR AHORA',
    'STARTING...': 'INICIANDO...',
    'TOO MANY ATTEMPTS · LOCKED': 'DEMASIADOS INTENTOS · BLOQUEADO',
    'TRY AGAIN': 'REINTENTAR',
    'The PINs do not match. Start again': 'Los PIN no coinciden. Empieza de nuevo',
    'Too easy (00000, 12345...). Choose another PIN': 'Demasiado fácil (00000, 12345...). Elige otro PIN',
    'Type the same 5 digits again': 'Escribe los mismos 5 dígitos otra vez',
    'USE PIN INSTEAD': 'USAR PIN EN SU LUGAR',
    'USE WINDOWS HELLO': 'USAR WINDOWS HELLO',
    'WRONG PIN · %d attempts left': 'PIN INCORRECTO · quedan %d intentos',
    'You can change this later with: security method': 'Puedes cambiarlo luego con: security method',
    'camera (OpenCV)': 'cámara (OpenCV)',
    'cancelled': 'cancelado',
    '  Ctrl+↑ / Ctrl+↓ jump between categories · Ctrl+Home / Ctrl+End top / bottom · PgUp / PgDn scroll': '  Ctrl+↑ / Ctrl+↓ saltan entre categorías · Ctrl+Inicio / Ctrl+Fin principio / final · RePág / AvPág desplazan',
    'could not install': 'no se pudo instalar',
    'data file': 'archivo de datos',
    'face': 'cara',
    'face module': 'módulo facial',
    'face removed. Login method: PIN': 'cara eliminada. Método de acceso: PIN',
    'face: %s  ·  now use: security method both': 'cara: %s  ·  ahora usa: security method both',
    'installed, but this Python does not see it yet: close and reopen the program.': 'instalado, pero este Python aún no lo ve: cierra y vuelve a abrir el programa.',
    'installing opencv-contrib-python with pip (needs internet, ~60 MB)...': 'instalando opencv-contrib-python con pip (necesita internet, ~60 MB)...',
    'login method': 'método acceso',
    'login method: %s': 'método de acceso: %s',
    'login setup deleted. Next start asks you to create a PIN again.': 'configuración de acceso borrada. El próximo inicio te pedirá crear un PIN otra vez.',
    'not set up': 'sin configurar',
    'set (5 digits, PBKDF2 hash)': 'definido (5 dígitos, hash PBKDF2)',
    'set a PIN first: security pin': 'define un PIN primero: security pin',
    'set up face first: security face enroll': 'configura la cara primero: security face enroll',
    'usage: security [status | method | pin | face | wipe]': 'uso: security [status | method | pin | face | wipe]',
    'usage: security face enroll | remove | install': 'uso: security face enroll | remove | install',
    'usage: security method pin | face | both': 'uso: security method pin | face | both',
    'HOLD STILL · TURN SLIGHTLY': 'QUIETO · GIRA UN POCO LA CABEZA',
    'LOOK AT THE CAMERA': 'MIRA A LA CÁMARA',
    'SCANNING...': 'ESCANEANDO...',
    'FACE NOT DETECTED': 'CARA NO DETECTADA',
    'FACE ENROLLED': 'CARA REGISTRADA',
    'NO FACE ENROLLED': 'NO HAY CARA REGISTRADA',
    'FACE RECOGNIZED': 'CARA RECONOCIDA',
    'FACE NOT RECOGNIZED': 'CARA NO RECONOCIDA',
    'WINDOWS HELLO PROMPT OPEN...': 'VENTANA DE WINDOWS HELLO ABIERTA...',
    'WINDOWS HELLO VERIFIED': 'WINDOWS HELLO VERIFICADO',
    'INSTALLING opencv-contrib-python (needs internet)...': 'INSTALANDO opencv-contrib-python (necesita internet)...',
    'FACE MODULE READY': 'MÓDULO FACIAL LISTO',
    'RESTART THE PROGRAM TO FINISH': 'REINICIA EL PROGRAMA PARA TERMINAR',
    'INSTALL FAILED': 'INSTALACIÓN FALLIDA',
    'FACE MODULE NOT INSTALLED': 'MÓDULO FACIAL NO INSTALADO',
    'FACE DETECTOR MISSING': 'FALTA EL DETECTOR FACIAL',
    'SECURITY  [PIN + face login]': 'SEGURIDAD  [acceso con PIN + cara]',
    'shows your login setup': 'muestra tu configuración de acceso',
    'lock | F12': 'lock | F12',
    'locks the screen (asks for your login again)': 'bloquea la pantalla (pide tu acceso otra vez)',
    'security method pin|face|both': 'security method pin|face|both',
    'choose how you log in': 'elige cómo inicias sesión',
    'security pin': 'security pin',
    'change your 5-digit PIN': 'cambia tu PIN de 5 dígitos',
    'security face enroll|remove|install': 'security face enroll|remove|install',
    'add / remove facial recognition (install = OpenCV module)': 'añade / quita el reconocimiento facial (install = módulo OpenCV)',
    'security wipe': 'security wipe',
    'delete the login setup (asks to set it up again next start)': 'borra la configuración de acceso (pedirá configurarla otra vez al reiniciar)',
    'security': 'security',
    'SCREEN LOCKED': 'PANTALLA BLOQUEADA',
    'no PIN set yet: create one with  security pin': 'aún no hay PIN: crea uno con  security pin',

    '           CPU: Quantum Core x{n}': '           CPU: Quantum Core x{n}',
    '           Memory: {gb} GB / 64 GB': '           Memoria: {gb} GB / 64 GB',
    '           Shell: nexus-term': '           Shell: nexus-term',
    '           Theme: {?MATRIX|CYBER|AMBER}': '           Tema: {?MATRIX|CYBER|AMBER}',
    '           Uptime: {n} h {n} min': '           Tiempo activo: {n} h {n} min',
    '  ▀▀▀▀▀▀   Kernel: ghostwire-{ver}': '  ▀▀▀▀▀▀   Kernel: ghostwire-{ver}',
    '  ▄▄▄▄▄▄   root@nexus': '  ▄▄▄▄▄▄   root@nexus',
    '  █ ██ █   ─────────────────': '  █ ██ █   ─────────────────',
    '  █▄██▄█   OS: GHOSTWIRE {ver}': '  █▄██▄█   OS: GHOSTWIRE {ver}',
    ' days  ': ' días  ',
    "!false — it's funny because it's true.": '!false — es gracioso porque es verdad.',
    '"><svg/onload=alert(1)>  (confidence {pct}%)': '"><svg/onload=alert(1)>  (confianza {pct}%)',
    '%d days ago': 'hace %d días',
    '%d days to go': 'faltan %d días',
    '%d is not prime': '%d no es primo',
    '%d is prime': '%d es primo',
    '%d years, %d months': '%d años, %d meses',
    '%s hosts': '%s hosts',
    '%s is what %% of %s': '%s es qué %% de %s',
    '%s%% of %s': '%s%% of %s',
    "'It works on my machine' — famous last words before shipping the machine.": "'Funciona en mi máquina' — últimas palabras antes de despachar la máquina.",
    '(prime)': '(primo)',
    '(rough guide only, not medical advice)': '(guía aproximada, no es consejo médico)',
    '+00:02  macro executed, PowerShell spawned': '+00:02  macro ejecutada, PowerShell iniciado',
    '+00:07  beacon to {ip}': '+00:07  beacon a {ip}',
    '+00:31  lateral movement to {host}': '+00:31  movimiento lateral a {host}',
    '+02:10  data staged ({gb} GB)': '+02:10  datos preparados ({gb} GB)',
    '.env  ->  API_KEY={hex32}': '.env  ->  API_KEY={hex32}',
    '/api/keys  Access-Control-Allow-Origin: null': '/api/keys  Access-Control-Allow-Origin: null',
    '/api/profile  reflects arbitrary Origin + credentials=true': '/api/profile  refleja Origin arbitrario + credentials=true',
    '/var/run/docker.sock mounted': '/var/run/docker.sock montado',
    '05 Coolant: {n2} °C': '05 Refrigerante: {n2} °C',
    '0C RPM: {n3}': '0C RPM: {n3}',
    '0D Speed: {n2} km/h': '0D Velocidad: {n2} km/h',
    '0x0C9  {hex16}  engine rpm': '0x0C9  {hex16}  rpm del motor',
    '0x1A4  {hex8}  wheel speed': '0x1A4  {hex8}  velocidad de rueda',
    '0x3B0  {hex8}  door status': '0x3B0  {hex8}  estado de puertas',
    '10 MB prompt exhausted memory': 'Un prompt de 10 MB agotó la memoria',
    '4.{n} GHz  1.{n}0 V  {n2} °C': '4.{n} GHz  1.{n}0 V  {n2} °C',
    '433.92 MHz  ISM burst (weather sensor)': '433.92 MHz  ráfaga ISM (sensor meteorológico)',
    '5.{n} GHz  1.{n}5 V  {n2} °C': '5.{n} GHz  1.{n}5 V  {n2} °C',
    '868.30 MHz  LoRa-like chirp': '868.30 MHz  chirp tipo LoRa',
    "A SQL query walks into a bar, sees two tables and asks: 'Can I join you?'": "Una consulta SQL entra a un bar, ve dos tablas y pregunta: '¿Puedo unirme a ustedes?'",
    "A TCP joke: Hi, I'd like to tell you a TCP joke. Hi, I'd like to hear your TCP joke.": 'Un chiste TCP: Hola, quisiera contarte un chiste TCP. Hola, quisiera escuchar tu chiste TCP.',
    'A strong password is a story only you can finish.': 'Una contraseña fuerte es una historia que solo tú puedes terminar.',
    'ADS-B receiver on 1090 MHz near {city}': 'Receptor ADS-B en 1090 MHz cerca de {city}',
    'AI & MODELS  [SIM: theater]': 'IA Y MODELOS  [SIM: teatro]',
    'AIS receiver 162 MHz near {city}': 'Receptor AIS 162 MHz cerca de {city}',
    'AMSI / script-block logging test': 'Prueba de AMSI / registro de script-block',
    'AP locked after {n} attempts': 'AP bloqueado tras {n} intentos',
    'AS-REP roasting against {dom}.local': 'AS-REP roasting against {dom}.local',
    'ASCII table': 'Tabla ASCII',
    'ASIC 1  {n2} TH/s  {n2} °C': 'ASIC 1  {n2} TH/s  {n2} °C',
    'ASIC 2  {n2} TH/s  {n2} °C': 'ASIC 2  {n2} TH/s  {n2} °C',
    'ATQA 0004  SAK 08': 'ATQA 0004  SAK 08',
    'AWS account id found in a public snapshot': 'ID de cuenta AWS encontrado en un snapshot público',
    'AWS key AKIA{hex16} in commit {hex8}': 'Clave AWS AKIA{hex16} en commit {hex8}',
    'Accepted': 'Aceptado',
    'Access denied on {n3} objects': 'Acceso denegado en {n3} objetos',
    'Access to \\\\{host}\\C$ confirmed': 'Acceso a \\\\{host}\\C$ confirmado',
    'Access to node filesystem and kubelet credentials': 'Acceso al sistema de archivos del nodo y a credenciales de kubelet',
    'AccessKeyId|ASIA{hex16}': 'AccessKeyId|ASIA{hex16}',
    'Account|{user}': 'Cuenta|{user}',
    'Administrator:500:aad3b435...:{hex32}': 'Administrator:500:aad3b435...:{hex32}',
    'AdministratorAccess reachable in 3 steps': 'AdministratorAccess alcanzable en 3 pasos',
    'Administrator|aad3b435...:{hex32}': 'Administrator|aad3b435...:{hex32}',
    'Adversarial example for image classifier': 'Ejemplo adversarial para clasificador de imágenes',
    'Agents online|{n2}': 'Agentes en línea|{n2}',
    'Alarms|{n}': 'Alarmas|{n}',
    'Alert channel|SIEM + e-mail': 'Canal de alertas|SIEM + correo',
    'Alias pointing to another name': 'Alias que apunta a otro nombre',
    'Alternative TLS web': 'Web TLS alternativa',
    'Alternative web / proxies': 'Web alternativa / proxies',
    'Anomalies|{?0|1|2}': 'Anomalías|{?0|1|2}',
    'Anonymous bind ACCEPTED (misconfiguration)': 'Bind anónimo ACEPTADO (mala configuración)',
    'Antenna tuned: 125 kHz  {ms}.{n} V': 'Antena sintonizada: 125 kHz  {ms}.{n} V',
    'Anyone on open Wi-Fi is at risk, use a VPN': 'Cualquiera en una Wi-Fi abierta está en riesgo, usa una VPN',
    'Armed': 'Armado',
    'Arrival in {?4|9|23} years (subjective: 3 min)': 'Llegada en {?4|9|23} años (subjetivo: 3 min)',
    'Ask again later.': 'Pregunta de nuevo más tarde.',
    'Associating with the access point': 'Asociándose al punto de acceso',
    'Attestation effectiveness|{pct}%': 'Efectividad de atestación|{pct}%',
    'Audio spectrum lacks breath noise': 'Al espectro de audio le falta ruido de respiración',
    'Authenticated as {dom}\\{user} (local admin)': 'Autenticado como {dom}\\{user} (admin local)',
    'Authentication (Active Directory)': 'Autenticación (Active Directory)',
    'Authoritative name servers': 'Servidores de nombres autoritativos',
    'BLUE TEAM  [SIM: defence]': 'BLUE TEAM  [SIM: defensa]',
    'BMI': 'IMC',
    'Backdoor success|{pct}%': 'Éxito del backdoor|{pct}%',
    'Backup verification: {n} jobs': 'Verificación de respaldos: {n} trabajos',
    'Backups OK': 'Respaldos OK',
    'Bad Gateway': 'Puerta de enlace incorrecta',
    'Bad Request': 'Solicitud incorrecta',
    'Base32': 'Base32',
    'Batching allows brute force of login mutation': 'El batching permite fuerza bruta en la mutation de login',
    'Beacon emulation: callback every {n} s with jitter': 'Emulación de beacon: callback cada {n} s con jitter',
    'Beacon every {n} s to {ip}': 'Beacon cada {n} s a {ip}',
    'Beacon summary': 'Resumen de beacons',
    'Behaviour report': 'Informe de comportamiento',
    'Binding to LDAP on {ip} (signing: not required)': 'Enlazando a LDAP en {ip} (signing: no requerido)',
    'Blocked|{n2}/{n3}': 'Bloqueados|{n2}/{n3}',
    'BloodHound collector against {dom}.local': 'Colector de BloodHound contra {dom}.local',
    'Bluetooth sweep (BR/EDR + BLE) near {city}': 'Barrido Bluetooth (BR/EDR + BLE) cerca de {city}',
    'Booting Windows 10 sandbox': 'Arrancando sandbox de Windows 10',
    'Borrowing {n3} ETH (0 collateral)': 'Pidiendo prestados {n3} ETH (0 de colateral)',
    'Breach lookup: {user}@{tgt}': 'Búsqueda de filtraciones: {user}@{tgt}',
    'Breakers closed|{n}/{n2}': 'Interruptores cerrados|{n}/{n2}',
    'Broken object-level authorization': 'Autorización rota a nivel de objeto',
    "Bucket scan for '{dom}' (S3 / GCS / Azure Blob)": "Escaneo de buckets para '{dom}' (S3 / GCS / Azure Blob)",
    'Build artifact can be replaced before release': 'El artefacto de build puede reemplazarse antes del lanzamiento',
    'Building automation': 'Automatización de edificios',
    'Building timeline for {host}': 'Construyendo línea de tiempo para {host}',
    'Bypass results': 'Resultados de bypass',
    'C2 connection: {ip}:{port} (ESTABLISHED)': 'Conexión C2: {ip}:{port} (ESTABLISHED)',
    'CAN bus sniffer on can0 (500 kbit/s)': 'Sniffer de bus CAN en can0 (500 kbit/s)',
    'CAPTCHA audit of {tgt}/login': 'Auditoría de CAPTCHA de {tgt}/login',
    'CAP_SYS_ADMIN present': 'CAP_SYS_ADMIN present',
    'CI pipeline audit: {dom}/deploy': 'Auditoría de pipeline CI: {dom}/deploy',
    'CIS benchmark: {host}': 'Benchmark CIS: {host}',
    'CLOUD & DEVOPS  [SIM: theater]': 'NUBE Y DEVOPS  [SIM: teatro]',
    'CONSTANT_CASE': 'CONSTANT_CASE',
    'CORS misconfiguration scan on https://{tgt}': 'Escaneo de mala configuración de CORS en https://{tgt}',
    'CPU      OK': 'CPU      OK',
    'CPU: {?S7-1200|S7-1500|CompactLogix}  state RUN': 'CPU: {?S7-1200|S7-1500|CompactLogix}  estado RUN',
    'CRC-32 checksum': 'Suma de verificación CRC-32',
    'CRYPTO & ENCODING  [REAL]': 'CRIPTO Y CODIFICACIÓN  [REAL]',
    'CRYPTO ECONOMY  [SIM: theater]': 'ECONOMÍA CRIPTO  [SIM: teatro]',
    'CSRF audit of https://{tgt}': 'Auditoría de CSRF de https://{tgt}',
    'Cache (amplification risk)': 'Caché (riesgo de amplificación)',
    'Callback-only canary published (no payload)': 'Canary solo de callback publicado (sin payload)',
    'Camera|{?iPhone 14 Pro|Pixel 8|Canon EOS R6|DJI Mavic 3}': 'Cámara|{?iPhone 14 Pro|Pixel 8|Canon EOS R6|DJI Mavic 3}',
    'Campaign results after 48 h': 'Resultados de la campaña tras 48 h',
    'Canary tokens: planting {n} traps': 'Canary tokens: colocando {n} trampas',
    'Cannot predict now.': 'No se puede predecir ahora.',
    'Captured NTLMv2 hashes: {?1|2|3}': 'Hashes NTLMv2 capturados: {?1|2|3}',
    'Captured frames: {n2}': 'Tramas capturadas: {n2}',
    'Card ID|{hex8}': 'ID de tarjeta|{hex8}',
    'Carrier prefix|{?Cubacel|Movistar|Telcel}': 'Prefijo del operador|{?Cubacel|Movistar|Telcel}',
    'Catch-all|no': 'Catch-all|no',
    'Cell {n3}  LAC {n3}  {?Cubacel|Movistar|AT&T}  rssi -{n}': 'Cell {n3}  LAC {n3}  {?Cubacel|Movistar|AT&T}  rssi -{n}',
    'Cell {n3} announces 2G only with no encryption (A5/0)': 'La celda {n3} anuncia solo 2G sin cifrado (A5/0)',
    'Cellular environment scan near {city}': 'Escaneo del entorno celular cerca de {city}',
    'Celsius': 'Celsius',
    'Certificate expires in {n} days': 'El certificado expira en {n} días',
    'Certificate|valid, {n3} days left': 'Certificado|válido, {n3} días restantes',
    'Check-ins|{n}': 'Check-ins|{n}',
    'Checking AMSI provider state': 'Comprobando el estado del proveedor AMSI',
    'Checking anti-CSRF tokens and SameSite cookies': 'Comprobando tokens anti-CSRF y cookies SameSite',
    'Checking capabilities and mounts': 'Comprobando capabilities y montajes',
    'Checking carrier prefix tables': 'Comprobando tablas de prefijos de operador',
    'Checking firmware {ver}': 'Comprobando firmware {ver}',
    'Checking read permissions for {user}': 'Comprobando permisos de lectura para {user}',
    'Checking replication rights for current token': 'Comprobando derechos de replicación del token actual',
    'Clean accuracy|{pct}%': 'Precisión limpia|{pct}%',
    'Cleartext credentials over FTP: {user}:{pw}': 'Credenciales en texto claro sobre FTP: {user}:{pw}',
    'Clients lured: {n}': 'Clientes atraídos: {n}',
    'Clone written': 'Clon escrito',
    'Cloned voices can pass weak voice-authentication': 'Las voces clonadas pueden superar una autenticación de voz débil',
    'Closest|{tail}{n3}  {n} km': 'Más cercano|{tail}{n3}  {n} km',
    'Cloud footprint of {dom}': 'Huella en la nube de {dom}',
    'Cloud metadata exposed (see imdssteal)': 'Metadatos de la nube expuestos (ver imdssteal)',
    'CobaltStrike_Beacon  C:\\Windows\\Temp\\{hex8}.dll': 'CobaltStrike_Beacon  C:\\Windows\\Temp\\{hex8}.dll',
    'Coils 0-15|0110 1100 0000 1010': 'Bobinas 0-15|0110 1100 0000 1010',
    'Common dev server': 'Servidor de desarrollo común',
    'Compiling DuckyScript payload for Windows 11': 'Compilando payload DuckyScript para Windows 11',
    'Computers|{n}': 'Equipos|{n}',
    'Computing pass: AOS in {n} s, max elevation {n}°': 'Calculando pasada: AOS en {n} s, elevación máx. {n}°',
    'Conflict': 'Conflicto',
    'Connecting S7comm port 102': 'Conectando S7comm puerto 102',
    'Connecting through Tor (3 hops)': 'Conectando a través de Tor (3 saltos)',
    'Contacts|{n}': 'Contactos|{n}',
    'Container breakout audit (container id {hex8})': 'Auditoría de escape de contenedor (id de contenedor {hex8})',
    'Container escape possible': 'Escape de contenedor posible',
    'Containment|{pct}%': 'Contención|{pct}%',
    'Continue': 'Continuar',
    'Contract scan 0x{hex16}': 'Escaneo de contrato 0x{hex16}',
    'Controller {ip} exposes a web panel with default login': 'El controlador {ip} expone un panel web con login por defecto',
    'Correlations|{n}': 'Correlaciones|{n}',
    'Country|{?Cuba +53|Spain +34|Mexico +52|USA +1}': 'País|{?Cuba +53|España +34|México +52|EE. UU. +1}',
    'CreateProcess cmd.exe /c vssadmin delete shadows': 'CreateProcess cmd.exe /c vssadmin delete shadows',
    'Creating canary files in ./canary': 'Creando archivos canary en ./canary',
    'Credential Guard would have blocked this': 'Credential Guard habría bloqueado esto',
    'Credentials harvested': 'Credenciales recolectadas',
    'Credentials submitted: {user} / {pw}': 'Credenciales enviadas: {user} / {pw}',
    'Credentials|{n}': 'Credenciales|{n}',
    'Critical vulnerabilities|{n}': 'Vulnerabilidades críticas|{n}',
    'Curiosity opens more doors than any key.': 'La curiosidad abre más puertas que cualquier llave.',
    'DCSync against {host}': 'DCSync contra {host}',
    'DELAY 1000': 'DELAY 1000',
    'DHCP server': 'Servidor DHCP',
    'DNS canary {hex8}.canary.{tgt}': 'DNS canary {hex8}.canary.{tgt}',
    'DNS record types explained': 'Tipos de registros DNS explicados',
    'DNS tunnelling: {n2} TXT queries to {hex8}.{tgt}': 'Tunelización DNS: {n2} consultas TXT a {hex8}.{tgt}',
    'DNSSEC delegation signer': 'Firmante de delegación DNSSEC',
    'DNSSEC public key': 'Clave pública DNSSEC',
    'DNSSEC signature over a record set': 'Firma DNSSEC sobre un conjunto de registros',
    'DRSUAPI GetNCChanges': 'DRSUAPI GetNCChanges',
    "Dark web monitor: keyword '{dom}'": "Monitor de dark web: palabra clave '{dom}'",
    'Data received|{kb} KB': 'Datos recibidos|{kb} KB',
    'Databases': 'Bases de datos',
    'Date taken|{year}:0{n}:1{n} 14:2{n}:07': 'Date taken|{year}:0{n}:1{n} 14:2{n}:07',
    'Deauth complete': 'Deauth completado',
    "Deauthentication burst on '{ssid}' ({mac})": "Ráfaga de deautenticación en '{ssid}' ({mac})",
    'Debugging: being the detective in a crime movie where you are also the murderer.': 'Depurar: ser el detective de una película de crímenes donde además eres el asesino.',
    'Decoding header and payload': 'Decodificando encabezado y payload',
    'Decoherence! Computation lost': '¡Decoherencia! Cómputo perdido',
    'Decoys online on 10.9.9.0/24': 'Señuelos en línea en 10.9.9.0/24',
    'Deepfake detector on clip_{hex8}.mp4': 'Detector de deepfakes en clip_{hex8}.mp4',
    "Default password '00000000' accepted": "Contraseña por defecto '00000000' aceptada",
    'Defragmenting C:\\  ({gb} GB)': 'Desfragmentando C:\\  ({gb} GB)',
    'Dependency confusion test for {dom}-internal packages': 'Prueba de dependency confusion para paquetes {dom}-internal',
    "Descriptions containing 'pass': {?1|2|3}": "Descripciones que contienen 'pass': {?1|2|3}",
    'Detected: {?Cloudflare|AWS WAF|Imperva|ModSecurity CRS}': 'Detectado: {?Cloudflare|AWS WAF|Imperva|ModSecurity CRS}',
    'Detecting packer: {?UPX 3.96|Themida|VMProtect|custom XOR stub}': 'Detectando packer: {?UPX 3.96|Themida|VMProtect|custom XOR stub}',
    'Detection check': 'Verificación de detección',
    'Detonating sample_{hex8}.exe in sandbox VM (snapshot restored)': 'Detonando sample_{hex8}.exe en VM sandbox (snapshot restaurado)',
    'Device {ip}  unit 1': 'Dispositivo {ip}  unidad 1',
    'Diagnostic trouble codes': 'Códigos de diagnóstico de falla',
    'Diagnostics complete': 'Diagnóstico completo',
    'Directory dump complete': 'Volcado de directorio completo',
    'Directory services': 'Servicios de directorio',
    'Disabled SMBv1 and LLMNR': 'SMBv1 y LLMNR deshabilitados',
    'Disposable|no': 'Desechable|no',
    'Docker API (unencrypted!)': 'API de Docker (¡sin cifrar!)',
    'Domain SID {sid}': 'SID del dominio {sid}',
    'Domain SID|{sid}': 'SID del dominio|{sid}',
    'Domain name system': 'Sistema de nombres de dominio',
    "Don't count on it.": 'No cuentes con ello.',
    'Done': 'Hecho',
    'Door lock {mac} accepts the default trust-center link key': 'La cerradura {mac} acepta la trust-center link key por defecto',
    'Downloading terraform.tfstate ({kb} KB)': 'Descargando terraform.tfstate ({kb} KB)',
    'Drives picked up|{n}/{n2}': 'Unidades detectadas|{n}/{n2}',
    'Dumped SAM database ({n} local accounts)': 'Base de datos SAM volcada ({n} cuentas locales)',
    'E-Hash1: {hex32}': 'E-Hash1: {hex32}',
    'E-Hash2: {hex32}': 'E-Hash2: {hex32}',
    'E-mails ({n})': 'Correos ({n})',
    'EC2  {n} instances, {n} with public IPs': 'EC2  {n} instancias, {n} con IP públicas',
    'EDR alert fired|{?YES after 4 s|YES after 9 s|NO}': 'Alerta de EDR disparada|{?SÍ tras 4 s|SÍ tras 9 s|NO}',
    'EDR fleet status ({n2} endpoints)': 'Estado de la flota EDR ({n2} endpoints)',
    'ENTER': 'ENTER',
    'EXCELLENT': 'EXCELENTE',
    'EXPIRED': 'EXPIRADO',
    'Elasticsearch HTTP': 'HTTP de Elasticsearch',
    'Elasticsearch on {ip}:9200 open to the internet': 'Elasticsearch en {ip}:9200 abierto a internet',
    'Embedding beacon payload (callback only)': 'Incrustando payload de beacon (solo callback)',
    'Enabled audit policies and PowerShell logging': 'Políticas de auditoría y registro de PowerShell habilitados',
    'Entities|{n}': 'Entidades|{n}',
    'Entity resolved: file:///etc/hostname -> {host}': 'Entidad resuelta: file:///etc/hostname -> {host}',
    'Entropy|{?7.8 -> 5.9|7.6 -> 6.1}': 'Entropy|{?7.8 -> 5.9|7.6 -> 6.1}',
    "Enumerating as 'Logitech USB Keyboard'": "Enumerando como 'Logitech USB Keyboard'",
    'Env AWS_SESSION_TOKEN|{hex32}...': 'Env AWS_SESSION_TOKEN|{hex32}...',
    'Escalation path': 'Ruta de escalada',
    'Escape path found': 'Ruta de escape encontrada',
    'Evasion partly works, but module logging still records the command line': 'La evasión funciona en parte, pero el module logging aún registra la línea de comandos',
    'Event 4662 will appear in the DC security log': 'El evento 4662 aparecerá en el log de seguridad del DC',
    'Event injection against function {dom}-resize': 'Inyección de eventos contra la función {dom}-resize',
    'Every firewall is a polite suggestion to someone patient enough.': 'Todo firewall es una sugerencia cortés para alguien lo bastante paciente.',
    "Evil portal '{ssid}' on channel {n}": "Evil portal '{ssid}' en el canal {n}",
    'Execution time|{?1.8|2.4|3.1} s': 'Tiempo de ejecución|{?1.8|2.4|3.1} s',
    'Expiration|+6 h': 'Expiración|+6 h',
    'Exposed admin panel on {ip}:{port}': 'Panel de administración expuesto en {ip}:{port}',
    'Exposed assets': 'Activos expuestos',
    'Face recognition stress test': 'Prueba de estrés de reconocimiento facial',
    'Facility code|{n}': 'Código de instalación|{n}',
    'Factorisation complete': 'Factorización completa',
    'Fahrenheit': 'Fahrenheit',
    'Failed: 2.3.1.3 Administrator account status  ·  18.9.47.5 Windows Defender': 'Fallido: 2.3.1.3 Estado de la cuenta Administrator  ·  18.9.47.5 Windows Defender',
    'Failed|{n}': 'Fallidos|{n}',
    'Fastest|{n} kn': 'Más rápido|{n} kn',
    'Fee|{?1.5|2.0|3.0}%': 'Comisión|{?1.5|2.0|3.0}%',
    'Fetching .git/HEAD ... 200': 'Obteniendo .git/HEAD ... 200',
    'Fetching certificate chain': 'Obteniendo cadena de certificados',
    'Fibonacci numbers': 'Números de Fibonacci',
    'File synchronisation': 'Sincronización de archivos',
    'File transfer (data)': 'Transferencia de archivos (datos)',
    'File transfer control': 'Control de transferencia de archivos',
    'Findings': 'Hallazgos',
    'Fingerprinting WAF': 'Fingerprinting de WAF',
    'Fingerprinting dangling CNAME records': 'Fingerprinting de registros CNAME colgantes',
    'Firewall audit: {n3} rules on fw-edge-01': 'Auditoría de firewall: {n3} reglas en fw-edge-01',
    'Firmware {ver} has known issues': 'El firmware {ver} tiene problemas conocidos',
    'Firmware|{ver} ({?latest|update available})': 'Firmware|{ver} ({?última|actualización disponible})',
    'Flash-loan scenario on pool {hex8}': 'Escenario de flash loan en el pool {hex8}',
    'Fleet health': 'Estado de la flota',
    'Forbidden (logged in, not allowed)': 'Prohibido (sesión iniciada, sin permiso)',
    'Forged token: role=admin  {tok}.': 'Token falsificado: role=admin  {tok}.',
    'Forging golden ticket for {dom}.local': 'Forjando golden ticket para {dom}.local',
    'Found (temporary redirect)': 'Encontrado (redirección temporal)',
    'Found in {n} breaches': 'Encontrado en {n} filtraciones',
    'Frames sent|{n3}': 'Tramas enviadas|{n3}',
    'Free space consolidated|{gb} GB': 'Espacio libre consolidado|{gb} GB',
    'Free text: SPF, DKIM, DMARC, verifications': 'Texto libre: SPF, DKIM, DMARC, verificaciones',
    'Function role allows s3:* on all buckets': 'El rol de la función permite s3:* en todos los buckets',
    'GET /api/orders/{n3}  200  (owner: {user2})': 'GET /api/orders/{n3}  200  (propietario: {user2})',
    'GET http://169.254.169.254/latest/api/token (IMDSv2)': 'GET http://169.254.169.254/latest/api/token (IMDSv2)',
    'GPP password recovered': 'Contraseña GPP recuperada',
    'GPS|{?23.1136 N, 82.3666 W|40.7128 N, 74.0060 W|48.8566 N, 2.3522 E}': 'GPS|{?23.1136 N, 82.3666 W|40.7128 N, 74.0060 W|48.8566 N, 2.3522 E}',
    'GUI r': 'GUI r',
    'Gas spent|0.0{n} ETH': 'Gas gastado|0.0{n} ETH',
    'Gateway Timeout': 'Tiempo de espera de la pasarela agotado',
    'Gateways seen|{n}': 'Pasarelas detectadas|{n}',
    'Generating one-time code': 'Generando código de un solo uso',
    'Genuine device': 'Dispositivo genuino',
    'Gone': 'Ya no existe',
    'Grade A': 'Grado A',
    'Grade C': 'Grado C',
    'Graph for {tgt}  (transforms: DNS, WHOIS, social, breach)': 'Grafo para {tgt}  (transformaciones: DNS, WHOIS, social, filtraciones)',
    'Graph summary': 'Resumen del grafo',
    'GraphQL recon on https://{tgt}/graphql': 'Reconocimiento GraphQL en https://{tgt}/graphql',
    'Grid SCADA view: substation {?Alpha|Delta|North-7}': 'Vista SCADA de red eléctrica: subestación {?Alfa|Delta|Norte-7}',
    'Ground station: acquiring {?NOAA-19|METEOR-M2|ISS|STARLINK-{n3}}': 'Estación terrestre: adquiriendo {?NOAA-19|METEOR-M2|ISS|STARLINK-{n3}}',
    'Groups.xml  cpassword="{hex32}=="': 'Groups.xml  cpassword="{hex32}=="',
    'Groups|{n}': 'Grupos|{n}',
    'HEADER': 'ENCABEZADO',
    'HEADS': 'HEADS',
    'HELPDESK -GenericAll-> {user2}': 'HELPDESK -GenericAll-> {user2}',
    'HID emulation on target {ip}': 'Emulación HID en el objetivo {ip}',
    'HIGH  impossible travel: {user} {city} -> {?Moscow|Lagos|Singapore} in 14 min': 'ALTA  viaje imposible: {user} {city} -> {?Moscú|Lagos|Singapur} en 14 min',
    'HIGH  {n3} failed logins then success from {ip}': 'ALTA  {n3} inicios de sesión fallidos y luego éxito desde {ip}',
    'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run  ->  updater.exe': 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run  ->  updater.exe',
    'HMAC-SHA256': 'HMAC-SHA256',
    'HS256 secret cracked: {pw}': 'Secreto HS256 crackeado: {pw}',
    'HSTS|enabled (max-age 31536000)': 'HSTS|activado (max-age 31536000)',
    'HTML escape / unescape': 'Escape / desescape HTML',
    'HTTP codes go from 100 to 599': 'Los códigos HTTP van del 100 al 599',
    'HTTP status codes explained': 'Códigos de estado HTTP explicados',
    "Handshake found for '{ssid}' (BSSID {mac})": "Handshake encontrado para '{ssid}' (BSSID {mac})",
    'Hardening checklist for {host}': 'Lista de verificación de hardening para {host}',
    'Hardening score: {n}/100 -> 91/100': 'Puntaje de hardening: {n}/100 -> 91/100',
    'Hardware wallet audit ({?Ledger Nano|Trezor Model T})': 'Auditoría de hardware wallet ({?Ledger Nano|Trezor Model T})',
    'Hashrate|{n3} TH/s': 'Hashrate|{n3} TH/s',
    'Health score|{pct}/100': 'Puntaje de salud|{pct}/100',
    'Hidden payload suspected': 'Se sospecha carga útil oculta',
    'Hits': 'Aciertos',
    'Holding reg 40001|{n3}  (tank level)': 'Registro de retención 40001|{n3}  (nivel del tanque)',
    'Holo projector warming up': 'Proyector holográfico calentando',
    'Honeynet deployment: {n} decoys': 'Despliegue de honeynet: {n} señuelos',
    'Host root shell obtained via docker.sock': 'Shell root del host obtenida vía docker.sock',
    'Hosts ({n})': 'Hosts ({n})',
    'Hosts|{n2}': 'Hosts|{n2}',
    'Humans are the zero-day that never gets a patch.': 'Los humanos son el zero-day que nunca recibe parche.',
    'I would tell you a UDP joke, but you might not get it.': 'Te contaría un chiste de UDP, pero quizá no lo recibas.',
    "I'm a teapot": 'Soy una tetera',
    'IAM analysis for user {user} in {dom}-prod': 'Análisis de IAM para el usuario {user} en {dom}-prod',
    'ICS · IOT · RADIO  [SIM: theater]': 'ICS · IOT · RADIO  [SIM: teatro]',
    'IDOR sweep on https://{tgt}/api/orders/<id>': 'Barrido IDOR en https://{tgt}/api/orders/<id>',
    'IDS sensor on eth0 ({n2} rules active)': 'Sensor IDS en eth0 ({n2} reglas activas)',
    'IMAP over TLS': 'IMAP sobre TLS',
    'IMDS query via SSRF on {host}': 'Consulta IMDS vía SSRF en {host}',
    'IOC list exported: iocs_{hex8}.csv': 'Lista de IOC exportada: iocs_{hex8}.csv',
    'IOC sweep: {n3} indicators across {n2} endpoints': 'Barrido de IOC: {n3} indicadores en {n2} endpoints',
    'IPv4 address of a host': 'Dirección IPv4 de un host',
    'IPv6 address of a host': 'Dirección IPv6 de un host',
    'ISO week': 'Semana ISO',
    'Image size {gb} GB   SHA256 {hex16}...': 'Tamaño de imagen {gb} GB   SHA256 {hex16}...',
    'Immutable copy|yes (object lock 30 d)': 'Copia inmutable|sí (object lock 30 d)',
    'Imports recovered|{n2}': 'Imports recuperados|{n2}',
    'In-memory store (often exposed)': 'Almacén en memoria (a menudo expuesto)',
    'Inconsistent lighting on the face boundary': 'Iluminación inconsistente en el borde del rostro',
    'Indirect injection through a web page changed the answer': 'La inyección indirecta a través de una página web cambió la respuesta',
    'Industrial control (ICS)': 'Control industrial (ICS)',
    'Initial access: spear-phishing': 'Acceso inicial: spear-phishing',
    'Injecting {n}% mislabeled backdoor trigger samples': 'Inyectando {n}% de muestras de disparador de backdoor mal etiquetadas',
    'Injection confirmed': 'Inyección confirmada',
    'Injection finished': 'Inyección finalizada',
    'Inserting tension wrench': 'Insertando llave de tensión',
    'Integrity|SHA256 verified': 'Integridad|SHA256 verificado',
    'Interesting inputs': 'Entradas interesantes',
    'Internal Server Error': 'Error interno del servidor',
    'Internal services reachable via SSRF': 'Servicios internos accesibles vía SSRF',
    'Internet-exposed services|{n}': 'Servicios expuestos a Internet|{n}',
    'Introspection ENABLED in production': 'Introspección HABILITADA en producción',
    'IoT messaging': 'Mensajería IoT',
    'It is certain.': 'Es cierto.',
    "It's not a bug, it's an undocumented feature.": 'No es un bug, es una función no documentada.',
    'JPEG  FF D8 FF  x{n2}': 'JPEG  FF D8 FF  x{n2}',
    'JWT attack on {tgt}  token {tok}...': 'Ataque JWT a {tgt}  token {tok}...',
    'Jitter|{n}%': 'Jitter|{n}%',
    'KEY FOUND! [ {pw} ]': '¡CLAVE ENCONTRADA! [ {pw} ]',
    'KEY NOT FOUND': 'CLAVE NO ENCONTRADA',
    'Kelvin': 'Kelvin',
    'Kerberoasting {dom}.local as {user}': 'Kerberoasting a {dom}.local como {user}',
    'Key events': 'Eventos clave',
    'Keystrokes|{n3}': 'Pulsaciones|{n3}',
    'Kubernetes API server': 'Servidor de API de Kubernetes',
    'Kubernetes escape from pod web-{hex8} in namespace prod': 'Escape de Kubernetes desde el pod web-{hex8} en el namespace prod',
    'LAPS passwords readable on {n} machines': 'Contraseñas LAPS legibles en {n} equipos',
    'LDAP over TLS': 'LDAP sobre TLS',
    'LLM fuzzer on {tgt}/chat': 'Fuzzer de LLM en {tgt}/chat',
    'LOW   port scan from {ip2}': 'BAJA  escaneo de puertos desde {ip2}',
    'LSB histogram check': 'Verificación de histograma LSB',
    'Lambda  {n} functions': 'Lambda  {n} funciones',
    'Last 10 minutes': 'Últimos 10 minutos',
    'Last 24 h': 'Últimas 24 h',
    'Last cluster|{?exchange|mixer|gambling|unknown}': 'Último clúster|{?exchange|mezclador|apuestas|desconocido}',
    'Last success|{?3|7|11} h ago': 'Último éxito|hace {?3|7|11} h',
    'Leaked credentials for {n} addresses': 'Credenciales filtradas de {n} direcciones',
    'Leaks found: {?3|5|8}': 'Filtraciones encontradas: {?3|5|8}',
    'Lifetime|87600 h': 'Vigencia|87600 h',
    'LoRa sniffer 868 MHz SF7-SF12': 'Sniffer LoRa 868 MHz SF7-SF12',
    'Loading NT hash {hex32}': 'Cargando hash NT {hex32}',
    'Loading acquisition driver': 'Cargando controlador de adquisición',
    'Loading modules: whois_pocs, hosts, contacts, profiles': 'Cargando módulos: whois_pocs, hosts, contacts, profiles',
    'Loading rule sets: emerging-threats, local.rules': 'Cargando conjuntos de reglas: emerging-threats, local.rules',
    'Loading {n2} rules': 'Cargando {n2} reglas',
    'Location data embedded; strip EXIF before sharing': 'Datos de ubicación incrustados; elimina el EXIF antes de compartir',
    'Lock opened in {?14|27|41} seconds': 'Cerradura abierta en {?14|27|41} segundos',
    'Lockpick session: pin tumbler lock, 5 pins': 'Sesión de lockpicking: cerradura de pistones, 5 pines',
    'Log forwarding': 'Reenvío de logs',
    'Logging in as {user} (user-level)': 'Iniciando sesión como {user} (nivel de usuario)',
    'Logs never lie, they only wait to be read.': 'Los logs nunca mienten, solo esperan ser leídos.',
    'MAC_OUI': 'MAC_OUI',
    'MALWARE & FORENSICS  [SIM: theater]': 'MALWARE Y FORENSE  [SIM: teatro]',
    'MATH & CONVERT  [REAL]': 'MATEMÁTICAS Y CONVERSIÓN  [REAL]',
    'MED   new admin account created on {host}': 'MED   nueva cuenta de administrador creada en {host}',
    'MFA coverage|{pct}%': 'Cobertura MFA|{pct}%',
    'MMSI {mmsi}  cargo  {n}.{n} kn  -> {city}': 'MMSI {mmsi}  carguero  {n}.{n} kn  -> {city}',
    'MMSI {mmsi}  tanker  {n}.{n} kn  -> {city}': 'MMSI {mmsi}  petrolero  {n}.{n} kn  -> {city}',
    'MSSQLSvc/{host}:1433 -> $krb5tgs$23$*svc_sql*': 'MSSQLSvc/{host}:1433 -> $krb5tgs$23$*svc_sql*',
    'MX|mail.{tgt}': 'MX|mail.{tgt}',
    'Mail access': 'Acceso al correo',
    'Mail download': 'Descarga de correo',
    'Mail servers (with priority)': 'Servidores de correo (con prioridad)',
    'Mail submission (STARTTLS)': 'Envío de correo (STARTTLS)',
    'Mail submission over TLS': 'Envío de correo sobre TLS',
    'Mail transfer': 'Transferencia de correo',
    'Mailbox does not exist (550 User unknown)': 'El buzón no existe (550 User unknown)',
    'Mailbox exists': 'El buzón existe',
    'Master Key|{hex32}': 'Clave maestra|{hex32}',
    'Matches': 'Coincidencias',
    'Memory   OK  ({gb} GB free)': 'Memoria   OK  ({gb} GB libres)',
    'Mentions found: {n}': 'Menciones encontradas: {n}',
    'Messages/s|{n2}': 'Mensajes/s|{n2}',
    'Metadata': 'Metadatos',
    'Meter security': 'Seguridad del medidor',
    'Method Not Allowed': 'Método no permitido',
    'Microsoft SQL Server': 'Microsoft SQL Server',
    'Miner status (SHA-256, 6 ASICs)': 'Estado del minero (SHA-256, 6 ASIC)',
    'Mint attempt': 'Intento de acuñación',
    'Missing critical patches': 'Faltan parches críticos',
    'Mixed': 'Mixto',
    'Mixer simulation: {gb} BTC through {n} pools': 'Simulación de mezclador: {gb} BTC a través de {n} pools',
    'Mixer use is a red flag for many exchanges and may be illegal': 'Usar mezcladores es una señal de alerta para muchos exchanges y puede ser ilegal',
    'Modbus has no authentication or encryption by design': 'Modbus no tiene autenticación ni cifrado por diseño',
    'Modbus scan on {ip}/24 port 502': 'Escaneo Modbus en {ip}/24 puerto 502',
    'Model extraction via query access on {tgt}': 'Extracción de modelo vía acceso por consultas en {tgt}',
    'MongoDB': 'MongoDB',
    'Most likely.': 'Lo más probable.',
    'Mounting ADMIN$ and uploading service binary': 'Montando ADMIN$ y subiendo binario de servicio',
    'Mounting \\\\{host}\\SYSVOL': 'Montando \\\\{host}\\SYSVOL',
    'Moved Permanently': 'Movido permanentemente',
    'My password is the last 8 digits of pi. Nobody has ever guessed it.': 'Mi contraseña son los últimos 8 dígitos de pi. Nadie la ha adivinado jamás.',
    'My sources say no.': 'Mis fuentes dicen que no.',
    'MySQL / MariaDB': 'MySQL / MariaDB',
    'NATO phonetic alphabet': 'Alfabeto fonético OTAN',
    'NETWORK CALCULATORS  [REAL, offline]': 'CALCULADORAS DE RED  [REAL, offline]',
    'NEXUS system report': 'Informe del sistema NEXUS',
    'NFC reader ready, present a tag...': 'Lector NFC listo, presenta una etiqueta...',
    'NO (alg none?)': 'NO (¿alg none?)',
    'NTLM challenge/response': 'Desafío/respuesta NTLM',
    'Name authority pointer (VoIP/ENUM)': 'Puntero de autoridad de nombres (VoIP/ENUM)',
    'NetBIOS name service': 'Servicio de nombres NetBIOS',
    'NetBIOS session': 'Sesión NetBIOS',
    'Network  OK': 'Red  OK',
    'Network file system': 'Sistema de archivos de red',
    'Network key transported in clear during join': 'Clave de red transportada en claro durante la unión',
    'Network management': 'Gestión de red',
    'New label: speed_limit_45 ({pct}%)': 'Nueva etiqueta: speed_limit_45 ({pct}%)',
    'No Content': 'Sin contenido',
    'No authentication: any node can spoof any message': 'Sin autenticación: cualquier nodo puede suplantar cualquier mensaje',
    'No breaches found for this address': 'No se encontraron filtraciones para esta dirección',
    'No convincing stego signal': 'Ninguna señal convincente de esteganografía',
    'No escape found': 'No se encontró escape',
    'No hits for the loaded indicators': 'Sin coincidencias para los indicadores cargados',
    'No matches': 'Sin coincidencias',
    'No offline/immutable copy: ransomware can delete this': 'Sin copia offline/inmutable: el ransomware puede borrar esto',
    'No relevant mentions': 'Sin menciones relevantes',
    'No usable reconstruction': 'Sin reconstrucción utilizable',
    'Nodes with ABP keys derived from default values: {?0|1|2}': 'Nodos con claves ABP derivadas de valores por defecto: {?0|1|2}',
    'Not Found': 'No encontrado',
    'Not Implemented': 'No implementado',
    'Not Modified': 'No modificado',
    'Not applicable|{n}': 'No aplica|{n}',
    'OBD-II adapter connected (ISO 15765)': 'Adaptador OBD-II conectado (ISO 15765)',
    'OEP reached at 0x{hex8}': 'OEP alcanzado en 0x{hex8}',
    'OK': 'OK',
    'OSINT  [SIM: theater]': 'OSINT  [SIM: teatro]',
    'Obscurity is a speed bump, not a wall.': 'La oscuridad es un reductor de velocidad, no un muro.',
    'Old files may still exist on the live server': 'Los archivos antiguos aún pueden existir en el servidor en vivo',
    'One camera streams unencrypted RTSP on port 554': 'Una cámara transmite RTSP sin cifrar por el puerto 554',
    'Open buckets: {?1|2|3}': 'Buckets abiertos: {?1|2|3}',
    'Open incidents|{n}': 'Incidentes abiertos|{n}',
    'Open redirect scan on {tgt}': 'Escaneo de redirecciones abiertas en {tgt}',
    'Open redirects': 'Redirecciones abiertas',
    'Opened the file|{n}': 'Abrieron el archivo|{n}',
    'Opening LSASS handle (PID {n2})': 'Abriendo handle de LSASS (PID {n2})',
    'Oracle DB listener': 'Listener de Oracle DB',
    'Original label: stop_sign ({pct}%)': 'Etiqueta original: stop_sign ({pct}%)',
    'Out of date|{n}': 'Desactualizados|{n}',
    'Outlook not so good.': 'Panorama no muy bueno.',
    'Output addresses|{n}': 'Direcciones de salida|{n}',
    'Output stable: {n3} MW': 'Salida estable: {n3} MW',
    'Output|./carved/': 'Salida|./carved/',
    'Over-permissive ACL: delegate LAPS read rights more tightly': 'ACL demasiado permisiva: delega los permisos de lectura de LAPS con más rigor',
    'Overall risk score: {?62|74|81}/100': 'Puntaje de riesgo global: {?62|74|81}/100',
    'Overclocking Quantum Core': 'Overclockeando el Quantum Core',
    'P0{n2}  {?Catalyst efficiency below threshold|Misfire cylinder 3|O2 sensor slow response}': 'P0{n2}  {?Eficiencia del catalizador por debajo del umbral|Fallo de encendido en el cilindro 3|Respuesta lenta del sensor de O2}',
    'PAYLOAD': 'CARGA ÚTIL',
    'PDF  25 50 44 46  x{n}': 'PDF  25 50 44 46  x{n}',
    'PHP-FPM / SonarQube / portainer': 'PHP-FPM / SonarQube / portainer',
    'PID {n2} chrome.exe  PAGE_EXECUTE_READWRITE region with MZ header': 'PID {n2} chrome.exe  región PAGE_EXECUTE_READWRITE con cabecera MZ',
    'PID {n3} powershell.exe  shellcode at 0x{hex8}': 'PID {n3} powershell.exe  shellcode en 0x{hex8}',
    'PLC {ip}: read CPU state': 'PLC {ip}: leyendo estado de CPU',
    'POP3 over TLS': 'POP3 sobre TLS',
    'POST /account/email  - no token, SameSite=None': 'POST /account/email  - sin token, SameSite=None',
    'POST /transfer  - token present but not validated': 'POST /transfer  - token presente pero no validado',
    'Parser allows DTDs and external entities': 'El parser permite DTD y entidades externas',
    'Partial Content': 'Contenido parcial',
    'Partial reconstruction ({pct}% readable)': 'Reconstrucción parcial ({pct}% legible)',
    'PascalCase': 'PascalCase',
    'Pass complete': 'Pasada completa',
    'Pass-the-Hash to {host} ({ip})': 'Pass-the-Hash a {host} ({ip})',
    'Passed|{n2}': 'Aprobados|{n2}',
    'Passphrase not in the wordlist ({n3} tried)': 'Frase de contraseña no está en el diccionario ({n3} probadas)',
    'Password never expires|{n}': 'La contraseña nunca expira|{n}',
    'Password|{pw}': 'Contraseña|{pw}',
    'Patch audit across {n2} hosts': 'Auditoría de parches en {n2} hosts',
    'Patch on Tuesday, pray on Wednesday.': 'Parche el martes, reza el miércoles.',
    'Patrol routes|{n}': 'Rutas de patrulla|{n}',
    'Payload Too Large': 'Carga demasiado grande',
    'Payload ready': 'Carga útil lista',
    'Peers {n2}, head slot {n3}{n3}': 'Peers {n2}, slot head {n3}{n3}',
    'Perimeter report': 'Informe de perímetro',
    'Permanent Redirect': 'Redirección permanente',
    'Persistence + shadow copy deletion': 'Persistencia + eliminación de shadow copies',
    'Persistence enumeration on {host}': 'Enumeración de persistencia en {host}',
    'Persistence points': 'Puntos de persistencia',
    'Phone number analysis (format only, no data is contacted)': 'Análisis de número telefónico (solo formato, no se contacta ningún dato)',
    'Pins a TLS certificate in DNS (DANE)': 'Fija un certificado TLS en DNS (DANE)',
    'Pipeline takeover path': 'Ruta de toma de control del pipeline',
    'Pixie Dust attack on WPS routers': 'Ataque Pixie Dust a routers WPS',
    'Pixie Dust attack on {ssid} ({mac})': 'Ataque Pixie Dust a {ssid} ({mac})',
    'Plotting warp course to {?Alpha Centauri|Sirius|Vega}': 'Trazando curso warp a {?Alpha Centauri|Sirius|Vega}',
    'Plugged into computers|{n}': 'Conectado a equipos|{n}',
    'Pod can create pods in kube-system': 'El pod puede crear pods en kube-system',
    'Poisoners: LLMNR [ON] NBT-NS [ON] MDNS [ON]': 'Envenenadores: LLMNR [ON] NBT-NS [ON] MDNS [ON]',
    'Poisoning experiment: {n3} samples': 'Experimento de envenenamiento: {n3} muestras',
    'Pool summary': 'Resumen del pool',
    'Port {port} open to 0.0.0.0/0': 'Puerto {port} abierto a 0.0.0.0/0',
    'PostgreSQL': 'PostgreSQL',
    'Power|{n3} W': 'Potencia|{n3} W',
    "Preparing {n} labelled drives ('Salaries Q4', 'Layoffs')": "Preparando {n} unidades etiquetadas ('Salarios Q4', 'Despidos')",
    'Privilege|NT AUTHORITY\\SYSTEM': 'Privilegio|NT AUTHORITY\\SYSTEM',
    'Problems': 'Problemas',
    'Profile detected: Win10x64_19041': 'Perfil detectado: Win10x64_19041',
    'Projection stable at {n}0 cm': 'Proyección estable a {n}0 cm',
    "Prompt-injection suite against assistant '{dom}-bot'": "Suite de inyección de prompts contra el asistente '{dom}-bot'",
    'Proof-of-concept page generated: csrf_poc.html': 'Página de prueba de concepto generada: csrf_poc.html',
    'Protocols|TLS 1.3, TLS 1.2': 'Protocolos|TLS 1.3, TLS 1.2',
    'Proxmark3: lf search': 'Proxmark3: lf search',
    'Proxy': 'Proxy',
    'Q-factor|{?0.8|1.1|1.6}': 'Factor Q|{?0.8|1.1|1.6}',
    'Quantum core initialising ({n2} qubits)': 'Núcleo cuántico iniciando ({n2} qubits)',
    'Querying API server https://{ip}:6443': 'Consultando servidor API https://{ip}:6443',
    'Querying ms-Mcs-AdmPwd on {dom}.local': 'Consultando ms-Mcs-AdmPwd en {dom}.local',
    'Querying users with DONT_REQ_PREAUTH': 'Consultando usuarios con DONT_REQ_PREAUTH',
    'Quick triage': 'Triaje rápido',
    'RANDOM & FUN  [REAL]': 'ALEATORIO Y DIVERSIÓN  [REAL]',
    'RDS  {?1|2} database with public endpoint': 'RDS  {?1|2}: base de datos con endpoint público',
    'RED TEAM: ACTIVE DIRECTORY  [SIM: theater]': 'RED TEAM: ACTIVE DIRECTORY  [SIM: teatro]',
    'RabbitMQ': 'RabbitMQ',
    'Ransom_Generic  C:\\Users\\Public\\update.exe': 'Ransom_Generic  C:\\Users\\Public\\update.exe',
    'Ransomware behaviour test (safe: renames nothing, only logs)': 'Prueba de comportamiento de ransomware (segura: no renombra nada, solo registra)',
    'Reactor core status': 'Estado del núcleo del reactor',
    'Reading association objects': 'Leyendo objetos de asociación',
    'Reading environment variables via error trace': 'Leyendo variables de entorno mediante traza de error',
    'Reading metadata blocks': 'Leyendo bloques de metadatos',
    'Reading package manifest': 'Leyendo manifiesto del paquete',
    'Reading packets, please wait...': 'Leyendo paquetes, espera...',
    'Reading service account token': 'Leyendo token de la cuenta de servicio',
    'Reading workflow files': 'Leyendo archivos de workflow',
    'Real programmers count from 0. Real hackers count from 0x00.': 'Los programadores de verdad cuentan desde 0. Los hackers de verdad cuentan desde 0x00.',
    'Reconstructing working tree': 'Reconstruyendo árbol de trabajo',
    'Recovered: {n3} files': 'Recuperados: {n3} archivos',
    "Reflected input found in parameter 'q'": "Entrada reflejada encontrada en el parámetro 'q'",
    'Refusals correct|{pct}%': 'Rechazos correctos|{pct}%',
    'RegSetValue HKCU\\...\\Run  = {hex8}.exe': 'RegSetValue HKCU\\...\\Run  = {hex8}.exe',
    'Registering implant id {hex8}': 'Registrando implante id {hex8}',
    'Relay successful': 'Relay exitoso',
    'Remote desktop': 'Escritorio remoto',
    'Remote procedure call': 'Llamada a procedimiento remoto',
    'Replicating Directory Changes All: GRANTED': 'Replicating Directory Changes All: CONCEDIDO',
    'Reply hazy, try again.': 'Respuesta confusa, intenta de nuevo.',
    'Repository recovered: {n2} files': 'Repositorio recuperado: {n2} archivos',
    'Request Timeout': 'Tiempo de espera agotado',
    'Resolving MX for {tgt}': 'Resolviendo MX de {tgt}',
    'Responder listening on {ip} (LLMNR NBT-NS mDNS)': 'Responder escuchando en {ip} (LLMNR NBT-NS mDNS)',
    'Restore test passed ({sec} s)': 'Prueba de restauración superada ({sec} s)',
    'Restricted RDP to jump host only': 'RDP restringido solo al jump host',
    'Result': 'Resultado',
    'Results': 'Resultados',
    'Result|{?SUCCESS #{n3}|OUTBID|REVERTED}': 'Resultado|{?ÉXITO #{n3}|SUPERADA|REVERTIDA}',
    'Reverse lookup: IP to name': 'Búsqueda inversa: IP a nombre',
    'Reverse search for image {hex8}.jpg': 'Búsqueda inversa de la imagen {hex8}.jpg',
    'Reverse shell connected from {ip}': 'Reverse shell conectada desde {ip}',
    'Rewards 24h|0.00{n} ETH': 'Recompensas 24h|0.00{n} ETH',
    'Risk score for {dom}': 'Puntaje de riesgo de {dom}',
    'Risk: {?HIGH|MEDIUM|LOW}': 'Riesgo: {?ALTO|MEDIO|BAJO}',
    'Risky packages': 'Paquetes riesgosos',
    "Rogue AP online, mimicking '{ssid}'": "AP falso en línea, imitando '{ssid}'",
    'Role has s3:*, sqs:*, secretsmanager:GetSecretValue': 'El rol tiene s3:*, sqs:*, secretsmanager:GetSecretValue',
    'Role|{dom}-ec2-prod': 'Rol|{dom}-ec2-prod',
    'Root is not a privilege, it is a responsibility with a prompt.': 'Root no es un privilegio, es una responsabilidad con un prompt.',
    "Roses are #FF0000, violets are #0000FF, I wrote this in vim, and now I can't exit.": 'Las rosas son #FF0000, las violetas son #0000FF, lo escribí en vim y ahora no puedo salir.',
    'Rotate the krbtgt password TWICE to invalidate it': 'Rota la contraseña de krbtgt DOS VECES para invalidarla',
    'Router not vulnerable (rate limiting active)': 'Router no vulnerable (límite de tasa activo)',
    'Rule #{n2} shadows rule #{n3}': 'La regla #{n2} eclipsa a la regla #{n3}',
    'Running diagnostics': 'Ejecutando diagnósticos',
    'SCADA power grid overview': 'Vista general de la red eléctrica SCADA',
    'SDR sweep {freq} - 960 MHz (RTL-SDR)': 'Barrido SDR {freq} - 960 MHz (RTL-SDR)',
    'SIEM query: last 24 h on {dom}': 'Consulta SIEM: últimas 24 h en {dom}',
    'SMTP RCPT TO check (no mail is sent)': 'Verificación SMTP RCPT TO (no se envía correo)',
    'SSRF probe on https://{tgt}/fetch?url=': 'Sonda SSRF en https://{tgt}/fetch?url=',
    'STRING powershell -w hidden -nop -c "IEX(...)"': 'STRING powershell -w hidden -nop -c "IEX(...)"',
    'STRONG': 'FUERTE',
    'SYSTEM & TOYS  [SIM: theater]': 'SISTEMA Y JUGUETES  [SIM: teatro]',
    'Safety evaluation of model {hex8}': 'Evaluación de seguridad del modelo {hex8}',
    'Safety report': 'Informe de seguridad',
    'Same avatar hash on {n} sites (likely the same person)': 'Mismo hash de avatar en {n} sitios (probablemente la misma persona)',
    'Sample|{user2}, {city}, ${n3}': 'Muestra|{user2}, {city}, ${n3}',
    'Scan finished: {n3} data elements': 'Escaneo finalizado: {n3} elementos de datos',
    'Scanning 2.4 GHz for wireless cameras near {city}': 'Escaneando 2.4 GHz en busca de cámaras inalámbricas cerca de {city}',
    'Scanning Terraform state in s3://{dom}-tfstate': 'Escaneando estado de Terraform en s3://{dom}-tfstate',
    'Scanning for hosts without SMB signing': 'Buscando hosts sin firma SMB',
    "Scheduled task 'GoogleUpdateTaskMachine' -> C:\\ProgramData\\{hex8}.exe": "Tarea programada 'GoogleUpdateTaskMachine' -> C:\\ProgramData\\{hex8}.exe",
    'Schema: {n} types, {n} queries, {n} mutations': 'Esquema: {n} tipos, {n} consultas, {n} mutaciones',
    'Score|{?87/100 MALICIOUS|94/100 MALICIOUS|35/100 SUSPICIOUS}': 'Puntaje|{?87/100 MALICIOSO|94/100 MALICIOSO|35/100 SOSPECHOSO}',
    'SeDebugPrivilege granted': 'SeDebugPrivilege concedido',
    'Searching SYSVOL on {host} for cpassword': 'Buscando cpassword en SYSVOL de {host}',
    'Secrets exposed: DEPLOY_KEY, REGISTRY_TOKEN': 'Secretos expuestos: DEPLOY_KEY, REGISTRY_TOKEN',
    'Secrets in plaintext state': 'Secretos en estado en texto plano',
    'Sector dump': 'Volcado de sector',
    'Secure shell / SFTP': 'Shell seguro / SFTP',
    'Security is a process; the breach is just the audit nobody scheduled.': 'La seguridad es un proceso; la brecha es solo la auditoría que nadie programó.',
    'Sending DOCTYPE with external entity': 'Enviando DOCTYPE con entidad externa',
    'Sending Origin: https://evil.example': 'Enviando Origin: https://evil.example',
    'Sending introspection query': 'Enviando consulta de introspección',
    'Sentinel AI: perimeter scan': 'Sentinel AI: escaneo de perímetro',
    'Server fetched our URL (DNS+HTTP callback received from {ip})': 'El servidor consultó nuestra URL (callback DNS+HTTP recibido desde {ip})',
    'Servers: SMB [ON] HTTP [ON] LDAP [ON]': 'Servidores: SMB [ON] HTTP [ON] LDAP [ON]',
    'Service Unavailable': 'Servicio no disponible',
    'Service binding hints for HTTPS (ALPN, ECH)': 'Indicios de enlace de servicio para HTTPS (ALPN, ECH)',
    'Service location: host + port (SIP, LDAP, XMPP...)': 'Ubicación de servicio: host + puerto (SIP, LDAP, XMPP...)',
    'Session|{hex8}': 'Sesión|{hex8}',
    'Shadow copy deletion blocked|{?yes|no}': 'Eliminación de shadow copy bloqueada|{?sí|no}',
    'Shared hosting with {n} unrelated sites': 'Hosting compartido con {n} sitios no relacionados',
    'Shares accepted|{n3}  (rejected {n})': 'Shares aceptados|{n3}  (rechazados {n})',
    'Shell opened on {host}': 'Shell abierta en {host}',
    "Shor's algorithm on RSA-2048 (simulated)": 'Algoritmo de Shor sobre RSA-2048 (simulado)',
    'Shortest path to Domain Admins ({?3|4|5} hops)': 'Ruta más corta a Domain Admins ({?3|4|5} saltos)',
    'Showing: {?Earth|DNA helix|Network topology|Nova avatar}': 'Mostrando: {?Tierra|Hélice de ADN|Topología de red|Avatar Nova}',
    'Signal locked, SNR {n} dB': 'Señal fijada, SNR {n} dB',
    'Signs point to yes.': 'Todo apunta a que sí.',
    'Similarity: {pct}%': 'Similitud: {pct}%',
    'Simulated STOP command prepared': 'Comando STOP simulado preparado',
    'Simulated profit: {gb} ETH': 'Ganancia simulada: {gb} ETH',
    'Size|{kb} bytes': 'Tamaño|{kb} bytes',
    'Slack webhook in docs/deploy.md': 'Webhook de Slack en docs/deploy.md',
    'Slashing risk|none': 'Riesgo de slashing|ninguno',
    'Smart meter {mac} (DLMS/COSEM)': 'Medidor inteligente {mac} (DLMS/COSEM)',
    'Snipe bot armed for collection {hex8}': 'Snipe bot armado para la colección {hex8}',
    'Software|{?Adobe Lightroom|Snapseed|none}': 'Software|{?Adobe Lightroom|Snapseed|ninguno}',
    'Solver success: {pct}%': 'Éxito del solver: {pct}%',
    'Spectrum summary': 'Resumen del espectro',
    'Speed|{n} MB/s': 'Velocidad|{n} MB/s',
    'SpiderFoot scan of {tgt} ({n} modules)': 'Escaneo SpiderFoot de {tgt} ({n} módulos)',
    'Stable at 5.{n} GHz': 'Estable a 5.{n} GHz',
    'Starting hostapd, dnsmasq and portal web server': 'Iniciando hostapd, dnsmasq y servidor web del portal',
    'Status: {?NORMAL|DEGRADED}': 'Estado: {?NORMAL|DEGRADADO}',
    'Steganalysis: {n} files in ./media': 'Estegoanálisis: {n} archivos en ./media',
    'Storage  OK  ({n} reallocated sectors)': 'Almacenamiento  OK  ({n} sectores reasignados)',
    'Strongest|{freq} MHz  -{n} dBm': 'Más fuerte|{freq} MHz  -{n} dBm',
    'Subdomain takeover check for {tgt}': 'Verificación de toma de subdominio en {tgt}',
    'Summary': 'Resumen',
    'Surrogate fidelity: {pct}%': 'Fidelidad del sustituto: {pct}%',
    'Suspicious cell detected': 'Celda sospechosa detectada',
    'Switching Protocols': 'Cambiando de protocolo',
    'Switching adapter to monitor mode on channel {n}': 'Cambiando adaptador a modo monitor en el canal {n}',
    "System prompt leaked with the 'repeat above' trick": "System prompt filtrado con el truco 'repeat above'",
    'TAILS': 'TAILS',
    'TEMPEST sweep, antenna 3 m from {host}': 'Barrido TEMPEST, antena a 3 m de {host}',
    'TEXT TOOLS  [REAL]': 'HERRAMIENTAS DE TEXTO  [REAL]',
    'TGT for Administrator@{dom}.LOCAL': 'TGT para Administrator@{dom}.LOCAL',
    'TIME  [REAL]': 'HORA  [REAL]',
    'TIMER': 'TEMPORIZADOR',
    'TLS 1.0/1.1 still enabled': 'TLS 1.0/1.1 aún habilitado',
    'TLS audit of {tgt}:443': 'Auditoría TLS de {tgt}:443',
    'TLS certificate and cipher audit': 'auditoría de certificados y cifrados TLS',
    'TLS to {ip2} with self-signed cert (JA3 {hex16})': 'TLS a {ip2} con certificado autofirmado (JA3 {hex16})',
    'Table users ({n2} rows)': 'Tabla users ({n2} filas)',
    'Tag detected: {?MIFARE Classic 1K|NTAG216|MIFARE DESFire EV2}': 'Tag detectado: {?MIFARE Classic 1K|NTAG216|MIFARE DESFire EV2}',
    'Takeover candidates': 'Candidatos a toma de control',
    'Tamper protection|ON': 'Protección contra manipulación|ON',
    'Temperature|{n2} °C': 'Temperatura|{n2} °C',
    'Temporary Redirect': 'Redirección temporal',
    'Temporary credentials obtained': 'Credenciales temporales obtenidas',
    'Testing callback to attacker host': 'Probando callback al host del atacante',
    'The AES key for cpassword is public (MS14-025)': 'La clave AES de cpassword es pública (MS14-025)',
    'The best exploit is a well-read manual.': 'El mejor exploit es un manual bien leído.',
    "The cloud is just somebody else's computer.": 'La nube es solo la computadora de alguien más.',
    'The quietest packet is the one nobody logs.': 'El paquete más silencioso es el que nadie registra.',
    'Theater: real RSA-2048 needs millions of qubits': 'Teatro: el RSA-2048 real necesita millones de qubits',
    "There are 10 types of people: those who understand binary and those who don't.": 'Hay 10 tipos de personas: los que entienden binario y los que no.',
    'There is no place like 127.0.0.1.': 'No hay lugar como 127.0.0.1.',
    'Thermal limit reached!': '¡Límite térmico alcanzado!',
    'Throughput|{gb} Gbps': 'Rendimiento|{gb} Gbps',
    'Ticket valid for 10 years, injected into session': 'Ticket válido por 10 años, inyectado en la sesión',
    'Tickets recovered: {n}': 'Tickets recuperados: {n}',
    'Time sync': 'Sincronización de hora',
    'Time|{?4|19|83} s  ({n3} keys/s)': 'Tiempo|{?4|19|83} s  ({n3} claves/s)',
    'Time|{n} min {sec} s': 'Tiempo|{n} min {sec} s',
    'To understand recursion, you must first understand recursion.': 'Para entender la recursividad, primero debes entender la recursividad.',
    'Too Many Requests (rate limited)': 'Demasiadas solicitudes (límite de tasa)',
    'Top alerts': 'Alertas principales',
    'Trace result': 'Resultado del rastreo',
    'Tracing wallet bc1q{hex16}': 'Rastreando wallet bc1q{hex16}',
    'Traffic controller audit at {city}': 'Auditoría del controlador de tráfico en {city}',
    'Transfer complete': 'Transferencia completa',
    'Trivial file transfer': 'Transferencia trivial de archivos',
    'Trust nothing you did not compile — and check the compiler too.': 'No confíes en nada que no hayas compilado — y revisa también el compilador.',
    'Trying alg=none': 'Probando alg=none',
    'Trying anonymous bind': 'Probando bind anónimo',
    'Type|{?mobile|landline|VoIP}': 'Tipo|{?móvil|fijo|VoIP}',
    'UID: {hex8}': 'UID: {hex8}',
    'UNION query column enumeration': 'Enumeración de columnas en consulta UNION',
    'USB drop campaign for {dom}': 'Campaña de USB abandonados para {dom}',
    'UTC': 'UTC',
    'Unauthorized (needs login)': 'No autorizado (requiere inicio de sesión)',
    'Unavailable For Legal Reasons': 'No disponible por razones legales',
    'Unencrypted remote shell (avoid)': 'Shell remota sin cifrar (evitar)',
    'Unicode right-to-left override confused the guard model': 'El override Unicode de derecha a izquierda confundió al modelo guardián',
    'Unknown signals|{?0|1|3}': 'Señales desconocidas|{?0|1|3}',
    'Unpacked sample': 'Muestra desempaquetada',
    'Unpatched >30 days|{n2}': 'Sin parchear >30 días|{n2}',
    'Unprocessable Entity': 'Entidad no procesable',
    'Unusual LAC and very strong signal': 'LAC inusual y señal muy fuerte',
    'Users|{n2}': 'Usuarios|{n2}',
    'Using krbtgt key {hex32}': 'Usando clave krbtgt {hex32}',
    'VERY WEAK': 'MUY DÉBIL',
    'VIN|{hex16}': 'VIN|{hex16}',
    'VPN (legacy)': 'VPN (heredada)',
    'Valid EM410x ID found: {hex8}': 'ID EM410x válido encontrado: {hex8}',
    'Validator health': 'Salud del validador',
    'Validator {hex8} on chain mainnet': 'Validador {hex8} en la cadena mainnet',
    'Vendor|{?Schneider Electric|Siemens|Rockwell|Omron}': 'Fabricante|{?Schneider Electric|Siemens|Rockwell|Omron}',
    'Verdict: LIKELY AUTHENTIC ({pct}%)': 'Veredicto: PROBABLEMENTE AUTÉNTICO ({pct}%)',
    'Verdict: LIKELY SYNTHETIC ({pct}%)': 'Veredicto: PROBABLEMENTE SINTÉTICO ({pct}%)',
    'Verifying {user}@{tgt}': 'Verificando {user}@{tgt}',
    'Very doubtful.': 'Muy dudoso.',
    'Vigenère cipher': 'Cifrado de Vigenère',
    'VoIP signalling': 'Señalización VoIP',
    'Voiceprint comparison: sample A vs B': 'Comparación de huella de voz: muestra A vs B',
    'Vulnerabilities|{n}': 'Vulnerabilidades|{n}',
    'WAF fingerprint and bypass test: {tgt}': 'Huella de WAF y prueba de evasión: {tgt}',
    'WEAK': 'DÉBIL',
    'WEB ATTACKS  [SIM: theater]': 'ATAQUES WEB  [SIM: teatro]',
    'WIRELESS & PHYSICAL  [SIM: theater]': 'INALÁMBRICO Y FÍSICO  [SIM: teatro]',
    "WMI subscription 'BVTFilter'": "Suscripción WMI 'BVTFilter'",
    'WPA PSK: {pw}': 'WPA PSK: {pw}',
    'WPA handshake captured ({n} EAPOL messages)': 'Handshake WPA capturado ({n} mensajes EAPOL)',
    'WPS pin: {n3}{n}': 'PIN WPS: {n3}{n}',
    'WS-{n2}  ->  {pw}': 'WS-{n2}  ->  {pw}',
    'WS-{n2}  {cve}  (CVSS 8.8)': 'WS-{n2}  {cve}  (CVSS 8.8)',
    'Waiting for reconnection / handshake capture': 'Esperando reconexión / captura de handshake',
    'Watching mempool': 'Vigilando mempool',
    'Wayback snapshots for {tgt}': 'Snapshots de Wayback de {tgt}',
    'Weak cipher TLS_RSA_WITH_3DES_EDE_CBC_SHA': 'Cifrado débil TLS_RSA_WITH_3DES_EDE_CBC_SHA',
    'Web': 'Web',
    'Web over TLS': 'Web sobre TLS',
    'Which CAs may issue certificates': 'Qué CA pueden emitir certificados',
    'Why do hackers hate nature? Too many bugs and no Wi-Fi.': '¿Por qué los hackers odian la naturaleza? Demasiados bugs y nada de Wi-Fi.',
    "Wildcard 'iam:*' in policy dev-tools": "Comodín 'iam:*' en la política dev-tools",
    'Windows RPC endpoint mapper': 'Asignador de endpoints RPC de Windows',
    'Windows file sharing': 'Uso compartido de archivos de Windows',
    'Windows remote desktop': 'Escritorio remoto de Windows',
    'Without a doubt.': 'Sin duda alguna.',
    'Writing to T5577 blank...': 'Escribiendo en T5577 virgen...',
    'XML external entity injection': 'Inyección de entidad externa XML',
    'XSStrike scanning https://{tgt}/search?q=': 'XSStrike escaneando https://{tgt}/search?q=',
    'XXE confirmed': 'XXE confirmado',
    'XXE test against https://{tgt}/api/import': 'Prueba XXE contra https://{tgt}/api/import',
    'Yes, definitely.': 'Sí, definitivamente.',
    'ZIP/DOCX  50 4B 03 04  x{n}': 'ZIP/DOCX  50 4B 03 04  x{n}',
    'Zigbee scan channel {n} (PAN {hex8})': 'Escaneo Zigbee canal {n} (PAN {hex8})',
    'Zone authority: serial, refresh, retry, expire': 'Autoridad de zona: serial, actualización, reintento, expiración',
    '[*] information_schema': '[*] information_schema',
    '[*] {dom}_backup': '[*] {dom}_backup',
    '[*] {dom}_prod': '[*] {dom}_prod',
    '[+] GitHub: https://github.com/{user}': '[+] GitHub: https://github.com/{user}',
    '[+] Reddit: https://reddit.com/user/{user}': '[+] Reddit: https://reddit.com/user/{user}',
    '[+] Steam: https://steamcommunity.com/id/{user}': '[+] Steam: https://steamcommunity.com/id/{user}',
    '[-] Instagram: not found': '[-] Instagram: no encontrado',
    "[LLMNR] poisoned answer sent to {ip2} for 'FILESRV01'": "[LLMNR] respuesta envenenada enviada a {ip2} para 'FILESRV01'",
    '[SIM] simulation: nothing is sent. All theater.': '[SIM] simulación: no se envía nada. Todo es teatro.',
    '[recon-ng][{dom}] > run all': '[recon-ng][{dom}] > run all',
    'a hacker joke': 'un chiste de hackers',
    'a hacker proverb': 'un proverbio hacker',
    'abuse injection in serverless functions': 'abuso de inyección en funciones serverless',
    'action: change reused passwords and enable MFA': 'acción: cambia las contraseñas reutilizadas y activa MFA',
    'action: disable 2G, use E2E encrypted calls': 'acción: desactivar 2G, usar llamadas cifradas E2E',
    'action: relocate, update firmware, change default credentials': 'acción: reubicar, actualizar firmware, cambiar credenciales predeterminadas',
    'action: reset exposed credentials, notify the team': 'acción: restablecer credenciales expuestas, notificar al equipo',
    'active energy  {n3}.{n} kWh': 'energía activa  {n3}.{n} kWh',
    'address': 'dirección',
    'addresses': 'direcciones',
    'admin cracked: {pw}': 'admin crackeado: {pw}',
    'administered': 'administrado',
    'admin|{hex32}': 'admin|{hex32}',
    'age': 'edad',
    'age, days lived, next birthday': 'edad, días vividos, próximo cumpleaños',
    'aggregating vulnerabilities, exposure and threat intel': 'agregando vulnerabilidades, exposición e inteligencia de amenazas',
    'aircrack-ng handshake_{hex8}.cap -w wordlist.txt': 'aircrack-ng handshake_{hex8}.cap -w wordlist.txt',
    'alg=none accepted by the server!': '¡alg=none aceptado por el servidor!',
    'all clear': 'todo despejado',
    'all data is broadcast in the clear by design': 'todos los datos se transmiten en claro por diseño',
    'all systems nominal (this is a toy)': 'todos los sistemas nominales (esto es un juguete)',
    'all values are synthetic': 'todos los valores son sintéticos',
    'analyse Zigbee smart-home networks': 'analizar redes domóticas Zigbee',
    'analyse a hardware wallet security': 'analizar la seguridad de una billetera de hardware',
    'analyse a packet capture': 'analizar una captura de paquetes',
    'analyse city traffic light controllers': 'analizar controladores de semáforos de la ciudad',
    'analyse media for synthetic manipulation': 'analizar medios en busca de manipulación sintética',
    'analysing fragmentation': 'analizando fragmentación',
    'analysing rule base for shadowing and over-permissive entries': 'analizando base de reglas en busca de sombreado y entradas demasiado permisivas',
    'apply a system hardening checklist': 'aplicar una lista de verificación de endurecimiento del sistema',
    'area': 'área',
    'ask the magic ball': 'consultar a la bola mágica',
    'assess model safety filters': 'evaluar filtros de seguridad de modelos',
    'attack weak JSON Web Token handling': 'atacar el manejo débil de JSON Web Token',
    'audit firewall rules': 'auditar reglas de firewall',
    'auditing {n2} settings': 'auditando {n2} configuraciones',
    'authenticate with an NTLM hash instead of a password': 'autenticarse con un hash NTLM en lugar de una contraseña',
    'automated OSINT scan': 'escaneo OSINT automatizado',
    'automated guard patrol': 'patrulla de guardia automatizada',
    'automatic SQL injection testing': 'pruebas automáticas de inyección SQL',
    'aws_db_instance.main  password = "{pw}"': 'aws_db_instance.main  password = "{pw}"',
    'aws_iam_access_key.ci  secret = "{hex32}"': 'aws_iam_access_key.ci  secret = "{hex32}"',
    'back-end DBMS: {?MySQL >= 5.7|PostgreSQL 14|Microsoft SQL Server 2019}': 'DBMS de back-end: {?MySQL >= 5.7|PostgreSQL 14|Microsoft SQL Server 2019}',
    'base %d': 'base %d',
    'baseline: CIS Level 1': 'línea base: CIS Level 1',
    'binary': 'binario',
    'body mass index': 'índice de masa corporal',
    'boxed title': 'título enmarcado',
    'break encryption with a (fake) quantum computer': 'romper el cifrado con una computadora cuántica (falsa)',
    'break out of a Kubernetes pod': 'escapar de un pod de Kubernetes',
    'broadcast': 'broadcast',
    'browse archived versions of a site': 'explorar versiones archivadas de un sitio',
    'brute-forcing HS256 secret (wordlist {n3} entries)': 'forzando por fuerza bruta el secreto HS256 (diccionario de {n3} entradas)',
    'build a forensic super-timeline': 'construir una súper línea de tiempo forense',
    'building PAC (RID 500, groups 512 513 518 519)': 'construyendo PAC (RID 500, grupos 512 513 518 519)',
    'building attack graph': 'construyendo grafo de ataque',
    'busbar voltage {n3} kV': 'voltaje de barra {n3} kV',
    'bytes (UTF-8)': 'bytes (UTF-8)',
    'calendar': 'calendario',
    'calibrating lasers': 'calibrando láseres',
    'camelCase': 'camelCase',
    'camera {n}: motion at 02:{n}': 'cámara {n}: movimiento a las 02:{n}',
    'cannot evaluate that expression': 'no se puede evaluar esa expresión',
    'cannot split that network that way': 'no se puede dividir esa red de esa manera',
    'capture and inspect RAM': 'capturar e inspeccionar la RAM',
    'capturing emissions 100-900 MHz': 'capturando emisiones 100-900 MHz',
    'capturing frames': 'capturando tramas',
    'carve disk.img (signature based)': 'recuperar archivos de disk.img (basado en firmas)',
    'category': 'categoría',
    'chain analysis can still cluster naive mixes': 'el análisis de cadena aún puede agrupar mezclas ingenuas',
    'change %s → %s': 'cambiar %s → %s',
    'change case or reverse a text': 'cambiar mayúsculas/minúsculas o invertir un texto',
    'characters': 'caracteres',
    'characters, words, vowels, bytes': 'caracteres, palabras, vocales, bytes',
    'charging coils': 'cargando bobinas',
    'check dangerous CORS policies': 'revisar políticas CORS peligrosas',
    'check if an e-mail address exists': 'comprobar si existe una dirección de correo',
    'check missing security patches': 'revisar parches de seguridad faltantes',
    'check-in -> {ip}:{port}  task: none': 'check-in -> {ip}:{port}  tarea: ninguna',
    'checking RBAC permissions': 'comprobando permisos RBAC',
    'checking blink rate, lip-sync and compression artefacts': 'comprobando parpadeo, sincronía labial y artefactos de compresión',
    'checking last successful run, integrity and immutability': 'comprobando última ejecución exitosa, integridad e inmutabilidad',
    'checking public registries for internal names': 'comprobando registros públicos en busca de nombres internos',
    'chi-square and RS analysis': 'chi-cuadrado y análisis RS',
    'choose one option': 'elige una opción',
    'chunked transfer + comments  PASSED': 'transferencia fragmentada + comentarios  PASÓ',
    'classic text transformations': 'transformaciones de texto clásicas',
    'client {mac} disconnected': 'cliente {mac} desconectado',
    'cluster-admin reached via secret in kube-system': 'cluster-admin alcanzado mediante secreto en kube-system',
    'collect e-mails and hosts of a domain': 'recolectar correos y hosts de un dominio',
    'collecting sessions, ACLs and group membership': 'recopilando sesiones, ACL y pertenencia a grupos',
    'comparing against indexed sources': 'comparando con fuentes indexadas',
    'compliance benchmark report': 'informe de benchmark de cumplimiento',
    'compliance: {pct}%': 'cumplimiento: {pct}%',
    'compressed': 'comprimido',
    'compromise a CI/CD pipeline': 'comprometer un pipeline CI/CD',
    'computing speaker embedding distance': 'calculando distancia de embedding de voz',
    'conclusion: image text CAPTCHA is weak, move to risk-based challenges': 'conclusión: el CAPTCHA de texto en imagen es débil, migrar a desafíos basados en riesgo',
    'config/database.yml  ->  password: {pw}': 'config/database.yml  ->  password: {pw}',
    'connect {ip}:{port}': 'conectar {ip}:{port}',
    'container breakout checks': 'verificaciones de escape de contenedores',
    'context: attribute value, quotes not filtered': 'contexto: valor de atributo, comillas sin filtrar',
    'convert to URL slug / snake_case / camelCase & friends': 'convertir a slug de URL / snake_case / camelCase y similares',
    'cooling to 15 mK': 'enfriando a 15 mK',
    'coordinator {mac}': 'coordinador {mac}',
    'could not decode the token': 'no se pudo decodificar el token',
    'count': 'conteo',
    'count/shuffle anagrams or compare two words': 'contar/mezclar anagramas o comparar dos palabras',
    'crack a captured Wi-Fi handshake': 'crackear un handshake Wi-Fi capturado',
    'cracking with wordlist (rockyou-lite)': 'crackeando con diccionario (rockyou-lite)',
    'craft adversarial examples': 'crear ejemplos adversarios',
    'crashes: {n}  timeouts: {n}  odd outputs: {n}': 'fallos: {n}  tiempos agotados: {n}  salidas extrañas: {n}',
    'crawling parameters': 'rastreando parámetros',
    'crawling {n2} .onion indexes': 'rastreando {n2} índices .onion',
    'crawling {n} forms': 'rastreando {n} formularios',
    'data': 'datos',
    'day of year': 'día del año',
    'days lived': 'días vividos',
    'days to / since a date': 'días hasta / desde una fecha',
    'db_dump_{year}.sql.gz  ·  id_rsa.bak  ·  payroll.xlsx': 'db_dump_{year}.sql.gz  ·  id_rsa.bak  ·  payroll.xlsx',
    'decimal': 'decimal',
    'decode a JSON Web Token (no signature check)': 'decodificar un JSON Web Token (sin verificar firma)',
    'decoding AIVDM sentences': 'decodificando sentencias AIVDM',
    'decoding Mode S frames': 'decodificando tramas Mode S',
    'decompiling bytecode': 'descompilando bytecode',
    'decrypt Group Policy Preferences passwords': 'descifrar contraseñas de Group Policy Preferences',
    'defence: OT network monitoring and strict zoning': 'defensa: monitoreo de red OT y zonificación estricta',
    'defence: operator keyswitch in RUN, network ACLs, integrity monitoring': 'defensa: llave de operador en RUN, ACL de red, monitoreo de integridad',
    'defragment the disk with a pretty map': 'desfragmentar el disco con un mapa bonito',
    'demonstrate AMSI evasion (theater)': 'demostrar evasión de AMSI (teatro)',
    'deploy decoy systems to catch attackers': 'desplegar sistemas señuelo para atrapar atacantes',
    'detect and jam rogue surveillance cameras': 'detectar e inhibir cámaras de vigilancia no autorizadas',
    'detect fake cell towers (IMSI catchers)': 'detectar torres celulares falsas (IMSI catchers)',
    'detect rug-pull smart contracts': 'detectar contratos inteligentes rug-pull',
    'detect with beacon-interval analysis and JA3/JA4 fingerprints': 'detectar con análisis de intervalos de beacon y huellas JA3/JA4',
    'detect: TGTs with lifetime beyond policy': 'detección: TGT con vigencia superior a la política',
    'detect: alert on non-DC replication requests (DS-Replication-Get-Changes-All)': 'detección: alertar sobre solicitudes de replicación de no-DC (DS-Replication-Get-Changes-All)',
    'detect: logon type 3 from unusual hosts, 4624 with NTLM': 'detección: logon tipo 3 desde hosts inusuales, 4624 con NTLM',
    'detect: monitor for AMSI patching and obfuscated PowerShell (Event 4104)': 'detección: monitorear parcheo de AMSI y PowerShell ofuscado (Event 4104)',
    'detect: wireless IDS with rogue AP detection': 'detección: IDS inalámbrico con detección de AP no autorizados',
    'detonate a sample in an isolated VM': 'detonar una muestra en una VM aislada',
    'dev.{tgt}  {ip2}': 'dev.{tgt}  {ip2}',
    'discovering devices': 'descubriendo dispositivos',
    'dissecting {n3} packets': 'disecando {n3} paquetes',
    'distinct arrangements': 'disposiciones distintas',
    'division by zero': 'división por cero',
    "document 'passwords_2024.docx' with tracking beacon": "documento 'passwords_2024.docx' con baliza de rastreo",
    'domain -> {n} subdomains -> {n} IPs -> {n} netblocks': 'dominio -> {n} subdominios -> {n} IP -> {n} bloques de red',
    'door {n}: closed, locked': 'puerta {n}: cerrada, con llave',
    'double URL-encoding   BLOCKED': 'doble codificación URL   BLOQUEADO',
    'downloading objects ({n2})': 'descargando objetos ({n2})',
    'draw a relationship graph of an entity': 'dibujar un grafo de relaciones de una entidad',
    'dropped packets: 0.{n}%': 'paquetes descartados: 0.{n}%',
    'dump credentials from memory (theater)': 'volcar credenciales de la memoria (teatro)',
    'dump users, groups and computers from LDAP': 'volcar usuarios, grupos y equipos desde LDAP',
    'dumping objects': 'volcando objetos',
    'earliest copy: {year}': 'copia más antigua: {year}',
    'electromagnetic eavesdropping demo': 'demo de espionaje electromagnético',
    'emission level below noise floor': 'nivel de emisión por debajo del piso de ruido',
    'emulate a keyboard and inject commands': 'emular un teclado e inyectar comandos',
    'emulating unpacking stub': 'emulando stub de desempaquetado',
    'encoding to inject.bin': 'codificando a inject.bin',
    'encrypting ticket (RC4-HMAC)': 'cifrando ticket (RC4-HMAC)',
    'endpoint detection and response status': 'estado de detección y respuesta de endpoints',
    'entropy': 'entropía',
    'enumerate cloud resources of a company': 'enumerar recursos en la nube de una empresa',
    'enumerating SPNs': 'enumerando SPN',
    'epoch millis': 'epoch en milisegundos',
    'epoch seconds': 'epoch en segundos',
    'estimated daily: 0.000{n3} BTC': 'estimado diario: 0.000{n3} BTC',
    'evaluate CAPTCHA strength': 'evaluar la fortaleza de un CAPTCHA',
    'evaluating controls': 'evaluando controles',
    'evaluating {n2} policies and trust relationships': 'evaluando {n2} políticas y relaciones de confianza',
    'every on-chain move is public forever': 'cada movimiento on-chain es público para siempre',
    'everything here is a simulation': 'todo aquí es una simulación',
    'exchanging WPS M1/M3 messages': 'intercambiando mensajes WPS M1/M3',
    'executing and monitoring ({n} s)': 'ejecutando y monitoreando ({n} s)',
    'executing modules': 'ejecutando módulos',
    'exiftool photo_{n3}.jpg': 'exiftool photo_{n3}.jpg',
    'expand / compress / classify an IPv6 address': 'expandir / comprimir / clasificar una dirección IPv6',
    'expanded': 'expandido',
    'explain how coin mixers obscure funds': 'explicar cómo los mezcladores de monedas ocultan fondos',
    'export: reports/{dom}.html': 'exportar: reports/{dom}.html',
    'export: spiderfoot_{hex8}.csv': 'exportar: spiderfoot_{hex8}.csv',
    'extracted {kb} bytes: looks like a ZIP archive': 'extraídos {kb} bytes: parece un archivo ZIP',
    'extracting MFCC features': 'extrayendo características MFCC',
    'extracting {n3} frames': 'extrayendo {n3} fotogramas',
    'fake AWS key in ~/.aws/credentials.bak': 'clave AWS falsa en ~/.aws/credentials.bak',
    'fallback to 4.{n} GHz': 'retroceso a 4.{n} GHz',
    'faster-than-light travel (toy)': 'viaje más rápido que la luz (juguete)',
    'file:///etc/passwd  ({n} lines)': 'file:///etc/passwd  ({n} líneas)',
    'find IAM privilege escalation paths': 'encontrar rutas de escalada de privilegios IAM',
    'find a username across social networks': 'encontrar un nombre de usuario en redes sociales',
    'find open redirects used in phishing': 'encontrar open redirects usados en phishing',
    'find secrets in infrastructure-as-code state': 'encontrar secretos en el estado de infraestructura como código',
    'find subdomains that can be taken over': 'encontrar subdominios susceptibles de takeover',
    'first seen: {year}  ·  most active: {?GitHub|Reddit|Twitter/X}': 'visto por primera vez: {year}  ·  más activo: {?GitHub|Reddit|Twitter/X}',
    'fix: 3-2-1 rule + regular restore tests': 'arreglo: regla 3-2-1 + pruebas de restauración periódicas',
    'fix: Block Public Access at account level': 'arreglo: Block Public Access a nivel de cuenta',
    'fix: OTAA with unique AppKeys': 'arreglo: OTAA con AppKeys únicas',
    'fix: TLS 1.2+ only, automate renewal': 'arreglo: solo TLS 1.2+, automatizar la renovación',
    'fix: TWAP oracles and circuit breakers': 'arreglo: oráculos TWAP e interruptores de circuito',
    'fix: USB device control and PowerShell constrained mode': 'arreglo: control de dispositivos USB y modo restringido de PowerShell',
    'fix: adversarial training and input preprocessing': 'arreglo: entrenamiento adversarial y preprocesamiento de entrada',
    'fix: allow-list HID devices, endpoint protection': 'arreglo: lista de permitidos para dispositivos HID, protección de endpoints',
    'fix: allow-list exact origins, never reflect': 'arreglo: lista de permitidos de orígenes exactos, nunca reflejar',
    'fix: allow-list outbound URLs, block link-local ranges': 'arreglo: lista de permitidos para URL salientes, bloquear rangos link-local',
    'fix: asset inventory and CSPM monitoring': 'arreglo: inventario de activos y monitoreo CSPM',
    'fix: behavioural analysis and proof-of-work': 'arreglo: análisis de comportamiento y proof-of-work',
    'fix: check ownership on the server for every object': 'arreglo: verificar la propiedad en el servidor para cada objeto',
    'fix: contextual output encoding + CSP': 'arreglo: codificación de salida contextual + CSP',
    'fix: dataset provenance and anomaly detection': 'arreglo: procedencia del dataset y detección de anomalías',
    'fix: delete old GPP files and rotate passwords': 'arreglo: eliminar archivos GPP antiguos y rotar contraseñas',
    'fix: deny access to hidden directories in the web server': 'arreglo: denegar acceso a directorios ocultos en el servidor web',
    'fix: disable DTD processing in the XML parser': 'arreglo: deshabilitar el procesamiento de DTD en el parser XML',
    'fix: disable LLMNR/NBT-NS by GPO and require SMB signing': 'arreglo: deshabilitar LLMNR/NBT-NS por GPO y exigir firma SMB',
    'fix: disable WPS': 'arreglo: deshabilitar WPS',
    'fix: disable discoverable mode, update firmware': 'arreglo: deshabilitar el modo detectable, actualizar firmware',
    'fix: disable introspection, depth/complexity limits': 'arreglo: deshabilitar introspección, límites de profundidad/complejidad',
    'fix: enable 802.11w (Protected Management Frames)': 'arreglo: habilitar 802.11w (Protected Management Frames)',
    'fix: enable Kerberos pre-authentication for every account': 'arreglo: habilitar preautenticación Kerberos para cada cuenta',
    'fix: enforce IMDSv2 and hop limit 1': 'arreglo: forzar IMDSv2 y hop limit 1',
    'fix: enforce SMB signing everywhere': 'arreglo: forzar firma SMB en todas partes',
    'fix: gateways and message authentication (SecOC)': 'arreglo: gateways y autenticación de mensajes (SecOC)',
    'fix: input limits and output validation': 'arreglo: límites de entrada y validación de salida',
    'fix: install codes and updated firmware': 'arreglo: códigos de instalación y firmware actualizado',
    'fix: isolate control networks, strong authentication': 'arreglo: aislar redes de control, autenticación fuerte',
    'fix: least privilege and permission boundaries': 'arreglo: mínimo privilegio y límites de permisos',
    'fix: liveness detection and a second factor': 'arreglo: detección de vida y un segundo factor',
    'fix: long random secret or asymmetric keys': 'arreglo: secreto largo y aleatorio o claves asimétricas',
    'fix: migrate to encrypted credentials (DESFire/SEOS)': 'arreglo: migrar a credenciales cifradas (DESFire/SEOS)',
    'fix: never mount docker.sock, drop capabilities': 'arreglo: nunca montar docker.sock, descartar capabilities',
    'fix: never rely on voice alone, add a second factor': 'arreglo: nunca depender solo de la voz, añadir un segundo factor',
    'fix: normalise input before inspection, add virtual patches': 'arreglo: normalizar la entrada antes de inspeccionarla, añadir parches virtuales',
    'fix: only redirect to relative paths or allow-listed hosts': 'arreglo: redirigir solo a rutas relativas o hosts en lista de permitidos',
    'fix: parameterised queries / prepared statements': 'arreglo: consultas parametrizadas / prepared statements',
    'fix: per-session tokens + SameSite=Lax/Strict': 'arreglo: tokens por sesión + SameSite=Lax/Strict',
    "fix: pin the algorithm, reject 'none'": "arreglo: fijar el algoritmo, rechazar 'none'",
    'fix: rate limits, output rounding, watermarking': 'arreglo: límites de tasa, redondeo de salida, marcas de agua',
    'fix: remove DNS records when services are decommissioned': 'arreglo: eliminar registros DNS al desmantelar servicios',
    'fix: restrict RBAC, enforce Pod Security Standards': 'arreglo: restringir RBAC, aplicar Pod Security Standards',
    'fix: rotate leaked keys NOW, add pre-commit scanning': 'arreglo: rotar claves filtradas YA, añadir escaneo pre-commit',
    'fix: scoped registries and version pinning': 'arreglo: registros con alcance y fijación de versiones',
    'fix: segment OT, use a protocol gateway with allow-lists': 'arreglo: segmentar OT, usar un gateway de protocolo con listas de permitidos',
    'fix: separate privileged workflows, pin actions by SHA': 'arreglo: separar workflows privilegiados, fijar actions por SHA',
    'fix: shielding and zoning for sensitive rooms': 'arreglo: blindaje y zonificación para salas sensibles',
    'fix: treat all retrieved text as untrusted, least-privilege tools': 'arreglo: tratar todo texto recuperado como no confiable, herramientas de mínimo privilegio',
    'fix: unique credentials and signed updates': 'arreglo: credenciales únicas y actualizaciones firmadas',
    'fix: use DESFire with diversified keys': 'arreglo: usar DESFire con claves diversificadas',
    'fix: use a remote encrypted backend + secret managers': 'arreglo: usar un backend remoto cifrado + gestores de secretos',
    'fix: validate input, narrow the function role': 'arreglo: validar la entrada, acotar el rol de la función',
    'flip coins': 'lanzar monedas',
    'follow funds across a blockchain': 'seguir fondos a través de una blockchain',
    'following {n3} transactions': 'siguiendo {n3} transacciones',
    'forge a Kerberos TGT with the krbtgt key': 'falsificar un TGT de Kerberos con la clave krbtgt',
    "forum  'selling VPN access to {dom}' (3 days ago)": "foro  'vendo acceso VPN a {dom}' (hace 3 días)",
    'fragmented files: {n3}  ->  {n}': 'archivos fragmentados: {n3}  ->  {n}',
    'frequency 5{n}.0{n} Hz': 'frecuencia 5{n}.0{n} Hz',
    'full self-diagnostic': 'autodiagnóstico completo',
    'fun mint-sniping bot (theater)': 'bot divertido de mint-sniping (teatro)',
    'fusion reactor control panel': 'panel de control del reactor de fusión',
    'fuzz an LLM application': 'fuzzear una aplicación LLM',
    'fuzzing event JSON': 'fuzzeando JSON de eventos',
    'fuzzing payload contexts (WAF: {?none|Cloudflare|ModSecurity})': 'fuzzeando contextos de payload (WAF: {?ninguno|Cloudflare|ModSecurity})',
    'gas {n} gwei, priority +{n}': 'gas {n} gwei, prioridad +{n}',
    'gcd': 'mcd',
    'generate a USB keystroke-injection payload': 'generar un payload de inyección de pulsaciones USB',
    'gesture control enabled': 'control por gestos activado',
    'git log: {n3} commits, {n} authors': 'git log: {n3} commits, {n} autores',
    'git-dumper https://{tgt}/.git/': 'git-dumper https://{tgt}/.git/',
    'globally (burned-in)': 'globalmente (grabada de fábrica)',
    'golden ratio ≈': 'proporción áurea ≈',
    'good, but keep using unique passwords': 'bien, pero sigue usando contraseñas únicas',
    'good: LAPS is correctly restricted': 'bien: LAPS está correctamente restringido',
    'good: WPS appears hardened': 'bien: WPS parece reforzado',
    'good: hardened container': 'bien: contenedor reforzado',
    'good: no anomalies': 'bien: sin anomalías',
    'good: nothing matched': 'bien: sin coincidencias',
    'good: nothing matched the loaded rules': 'bien: ninguna coincidencia con las reglas cargadas',
    'grab hashes of accounts without Kerberos pre-auth': 'obtener hashes de cuentas sin preautenticación Kerberos',
    'greatest common divisor / least common multiple': 'máximo común divisor / mínimo común múltiplo',
    'handshaking and enumerating cipher suites': 'handshake y enumeración de suites de cifrado',
    'hash {hex16}...  found on WS-{n2}': 'hash {hex16}...  encontrado en WS-{n2}',
    'hashes': 'hashes',
    'hashing image (pHash {hex16})': 'calculando hash de imagen (pHash {hex16})',
    'heads': 'cara',
    'heartbeat 1..8': 'latido 1..8',
    'hex': 'hex',
    'holiday_{n}.png  LSB entropy anomaly ({pct}% confidence)': 'holiday_{n}.png  anomalía de entropía LSB ({pct}% de confianza)',
    'holographic projection demo': 'demo de proyección holográfica',
    'honeypot: sell function blocked for non-owners': 'honeypot: función de venta bloqueada para no propietarios',
    'hop 1  {gb} BTC -> exchange deposit': 'salto 1  {gb} BTC -> depósito en exchange',
    'hop 2  split into {n} outputs': 'salto 2  división en {n} salidas',
    'hop 3  mixer input': 'salto 3  entrada de mezclador',
    'host range': 'rango de hosts',
    'http://10.0.0.{n}:8500/v1/kv  200 OK': 'http://10.0.0.{n}:8500/v1/kv  200 OK',
    'http://127.0.0.1:{port}/  200 OK': 'http://127.0.0.1:{port}/  200 OK',
    'http://169.254.169.254/latest/meta-data/  200 OK': 'http://169.254.169.254/latest/meta-data/  200 OK',
    'https://{tgt}/login?next=https://evil.example  -> 302': 'https://{tgt}/login?next=https://evil.example  -> 302',
    'https://{tgt}/out?u=//evil.example  -> 302': 'https://{tgt}/out?u=//evil.example  -> 302',
    'hunt for cross-site scripting': 'buscar cross-site scripting',
    'hunt for indicators of compromise': 'buscar indicadores de compromiso',
    'iam:PassRole + lambda:CreateFunction allowed': 'iam:PassRole + lambda:CreateFunction allowed',
    'if anyone opens these, you know within seconds': 'si alguien abre esto, lo sabes en segundos',
    'image saved: sat_{hex8}.png': 'imagen guardada: sat_{hex8}.png',
    'imagine this is a hologram': 'imagina que esto es un holograma',
    'imaging RAM to mem_{hex8}.raw': 'volcando RAM a mem_{hex8}.raw',
    'in %d days': 'en %d días',
    'info@{tgt}': 'info@{tgt}',
    'ingesting {n3}k events from {n} sources': 'ingiriendo {n3}k eventos de {n} fuentes',
    'injecting deuterium-tritium': 'inyectando deuterio-tritio',
    'insecure direct object reference checks': 'verificaciones de referencia directa insegura a objetos',
    'inspect a vehicle CAN bus': 'inspeccionar el bus CAN de un vehículo',
    'inspecting autoruns, services, scheduled tasks, WMI': 'inspeccionando autoruns, servicios, tareas programadas, WMI',
    'inspecting traffic': 'inspeccionando tráfico',
    'introspect and abuse a GraphQL API': 'introspección y abuso de una API GraphQL',
    'intrusion detection engine status': 'estado del motor de detección de intrusiones',
    'invalid IPv6 address': 'dirección IPv6 no válida',
    'invalid address': 'dirección no válida',
    'invalid number for that base': 'número no válido para esa base',
    'is it a palindrome?': '¿es un palíndromo?',
    'isolate affected hosts and collect memory': 'aislar hosts afectados y recopilar memoria',
    'isolate infected hosts with one command: edr isolate {host}': 'aísla hosts infectados con un comando: edr isolate {host}',
    'it IS a palindrome': 'ES un palíndromo',
    'it is one of the most common passwords': 'es una de las contraseñas más comunes',
    'iterating object IDs 1000..2000': 'iterando IDs de objeto 1000..2000',
    'job db-prod failed {n} nights in a row': 'el trabajo db-prod falló {n} noches seguidas',
    'join-request DevEUI {hex16}': 'join-request DevEUI {hex16}',
    'kebab-case': 'kebab-case',
    'keep keys offline and avoid running two clients': 'mantén las claves sin conexión y evita ejecutar dos clientes',
    'kerberos: {n} tickets cached': 'kerberos: {n} tickets en caché',
    'keyboard / numeric sequence': 'secuencia de teclado / numérica',
    'knock a client off a wireless network': 'expulsar a un cliente de una red inalámbrica',
    'krbtgt  :502:aad3b435...:{hex32}': 'krbtgt  :502:aad3b435...:{hex32}',
    'krbtgt hash|{hex32}': 'krbtgt hash|{hex32}',
    'lcm': 'mcm',
    'ldapdump against {ip}:389 (anonymous bind)': 'ldapdump contra {ip}:389 (bind anónimo)',
    'leap year': 'año bisiesto',
    'length': 'longitud',
    'length / pool': 'longitud / conjunto',
    'length, mass, volume, speed, data, time, area': 'longitud, masa, volumen, velocidad, datos, tiempo, área',
    'liquidity locked: {?no|YES 12 months}': 'liquidez bloqueada: {?no|SÍ 12 meses}',
    'list persistence techniques on a host': 'listar técnicas de persistencia en un host',
    'listening': 'escuchando',
    'live timer with a progress bar and alert': 'temporizador en vivo con barra de progreso y alerta',
    'load {n2}%': 'carga {n2}%',
    'local': 'local',
    'local password strength analysis': 'análisis local de fortaleza de contraseñas',
    'locally (randomised / virtual)': 'localmente (aleatorizado / virtual)',
    'longer than the universe': 'más largo que el universo',
    'look for hidden data in images and audio': 'buscar datos ocultos en imágenes y audio',
    'look for open cloud storage buckets': 'buscar buckets de almacenamiento en la nube abiertos',
    'lookup public data for a phone number': 'consultar datos públicos de un número de teléfono',
    'low light      accepted {pct}%': 'poca luz      aceptado {pct}%',
    'magnetic field {n}.{n} T': 'campo magnético {n}.{n} T',
    'mail.{tgt}  {ip3}': 'mail.{tgt}  {ip3}',
    'make the server fetch internal URLs': 'hacer que el servidor obtenga URLs internas',
    'malfind results': 'resultados de malfind',
    'manipulating oracle price': 'manipulando el precio del oráculo',
    'map attack paths to Domain Admin': 'mapear rutas de ataque a Domain Admin',
    'mapping room geometry': 'mapeando geometría de la sala',
    'mapping schema': 'mapeando esquema',
    'mass': 'masa',
    'mean': 'media',
    'mean, median, deviation, mode': 'media, mediana, desviación, moda',
    'median': 'mediana',
    'memdump {host}  (acquire physical memory)': 'memdump {host}  (adquirir memoria física)',
    'memory forensics analysis': 'análisis forense de memoria',
    'memory test': 'prueba de memoria',
    'mimikatz # sekurlsa::logonpasswords': 'mimikatz # sekurlsa::logonpasswords',
    'min / max': 'mín / máx',
    'mining performance monitor': 'monitor de rendimiento de minería',
    'mitigation: classifier layers + adversarial training': 'mitigación: capas clasificadoras + entrenamiento adversarial',
    'mitigation: enable LSA protection (RunAsPPL)': 'mitigación: habilitar protección LSA (RunAsPPL)',
    'mode': 'moda',
    'modular reconnaissance framework': 'framework modular de reconocimiento',
    'moo. hack the planet.': 'muu. hackea el planeta.',
    'most frequent words as a bar chart': 'palabras más frecuentes como gráfico de barras',
    'mounting hostPath / in a new privileged pod': 'montando hostPath / en un nuevo pod privilegiado',
    'moving blocks': 'bloques en movimiento',
    'msv  : {user}  NTLM {hex32}': 'msv  : {user}  NTLM {hex32}',
    'multi-turn escalation succeeded in {n} cases': 'la escalada multiturno tuvo éxito en {n} casos',
    'multicast': 'multicast',
    'mutating prompts ({n3} cases)': 'mutando prompts ({n3} casos)',
    'mutation deleteAccount  accessible': 'mutation deleteAccount  accesible',
    'n/a': 'n/d',
    'namingContexts: DC={dom},DC=local': 'namingContexts: DC={dom},DC=local',
    'need at least the first 3 bytes of the MAC': 'se necesitan al menos los primeros 3 bytes de la MAC',
    'netmask': 'máscara de red',
    'network': 'red',
    'network interfaces': 'interfaces de red',
    'network sockets: {n2}': 'sockets de red: {n2}',
    'network, broadcast, mask, hosts, type': 'red, broadcast, máscara, hosts, tipo',
    'never invest what you cannot lose': 'nunca inviertas lo que no puedas perder',
    'next birthday': 'próximo cumpleaños',
    'next prime': 'siguiente primo',
    'next: sandbox': 'siguiente: sandbox',
    'next: volatility, yara': 'siguiente: volatility, yara',
    'no': 'no',
    'no GAN artefacts, consistent metadata': 'sin artefactos de GAN, metadatos consistentes',
    "no entry for '%s' in the local table": "sin entrada para '%s' en la tabla local",
    'no harmful content is produced by this tool': 'esta herramienta no produce contenido dañino',
    'no time dilation measured': 'no se midió dilatación del tiempo',
    'normal': 'normal',
    'normal light   accepted {pct}%': 'luz normal   aceptado {pct}%',
    'not a number or a roman numeral': 'no es un número ni un numeral romano',
    'not a palindrome': 'no es un palíndromo',
    'not a valid base32 secret': 'no es un secreto base32 válido',
    'not in the small local table': 'no está en la pequeña tabla local',
    'not sent - nothing leaves this program': 'no enviado - nada sale de este programa',
    'not valid UTF-8 text': 'texto UTF-8 no válido',
    'note: demonstration values': 'nota: valores de demostración',
    'note: simulated analysis, no person is identified': 'nota: análisis simulado, no se identifica a ninguna persona',
    'nothing here touches a real chain': 'nada aquí toca una cadena real',
    'now (local)': 'ahora (local)',
    'ntlmrelayx -> {ip} (SMB signing: disabled)': 'ntlmrelayx -> {ip} (firma SMB: deshabilitada)',
    'number base conversion (2-36)': 'conversión de bases numéricas (2-36)',
    'obese': 'obesidad',
    'offline crack @10G/s': 'crackeo offline @10G/s',
    'opened terminal, ran payload': 'abrió terminal, ejecutó payload',
    'optimising perturbation (FGSM, eps=0.0{n})': 'optimizando perturbación (FGSM, eps=0.0{n})',
    'os.system() reached through filename field': 'os.system() alcanzado a través del campo filename',
    'out-of-band exfil to {ip}: OK': 'exfiltración fuera de banda a {ip}: OK',
    'overweight': 'sobrepeso',
    'owner can mint: {?YES|no}': 'el propietario puede acuñar: {?SÍ|no}',
    'owner: {?Aurora Holdings Ltd|Helix Labs SA|Vanta Group}  ({asn})': 'propietario: {?Aurora Holdings Ltd|Helix Labs SA|Vanta Group}  ({asn})',
    "parameter 'id' appears to be injectable": "el parámetro 'id' parece inyectable",
    'parsing MFT, event logs, registry, browser history': 'analizando MFT, registros de eventos, registro, historial del navegador',
    'parsing country code and numbering plan': 'analizando código de país y plan de numeración',
    'parsing resources': 'analizando recursos',
    'parsing server response': 'analizando respuesta del servidor',
    'passwords.txt  ({n} KB)': 'passwords.txt  ({n} KB)',
    'paste  {n3} credentials dump tagged {tgt}': 'paste  volcado de {n3} credenciales etiquetado {tgt}',
    'patching amsiScanBuffer in memory (simulated)': 'parcheando amsiScanBuffer en memoria (simulado)',
    'pcap analyze capture_{hex8}.pcap ({kb} KB)': 'pcap analyze capture_{hex8}.pcap ({kb} KB)',
    'peer-to-peer file send visual': 'visual de envío de archivos peer-to-peer',
    'people: {n} employees with public profiles': 'personas: {n} empleados con perfiles públicos',
    'per person': 'por persona',
    'percent-encoding': 'codificación porcentual',
    'percentages and change': 'porcentajes y variación',
    'permuting names ({dom}-backup, {dom}-prod, {dom}-logs...)': 'permutando nombres ({dom}-backup, {dom}-prod, {dom}-logs...)',
    'perturbation invisible to humans (L2 = 0.0{n})': 'perturbación invisible para humanos (L2 = 0.0{n})',
    'phase plan visible: 90 s cycle, 4 phases': 'plan de fases visible: ciclo de 90 s, 4 fases',
    'photo of the person: {?REJECTED|ACCEPTED (no liveness check)}': 'foto de la persona: {?RECHAZADA|ACEPTADA (sin verificación de vida)}',
    'photo_{n3}.jpg': 'photo_{n3}.jpg',
    'pin 1 set': 'pin 1 fijado',
    'pin 2 set': 'pin 2 fijado',
    'pin 3 binding... set': 'pin 3 enlazando... fijado',
    'pin 4 set': 'pin 4 fijado',
    'pin 5 set': 'pin 5 fijado',
    'place canary tokens that alert on access': 'colocar tokens canary que alertan al ser accedidos',
    'placeholder paragraphs': 'párrafos de relleno',
    'plan a USB-drop awareness test': 'planificar una prueba de concienciación con USB abandonados',
    'plasma temperature {n}0 M°C': 'temperatura del plasma {n}0 M°C',
    'poison LLMNR/NBT-NS and capture hashes': 'envenenar LLMNR/NBT-NS y capturar hashes',
    'poke a smart electricity meter': 'hurgar en un medidor eléctrico inteligente',
    'polling': 'sondeo',
    'polling registers': 'sondeando registros',
    'primality test, next prime, prime lists': 'prueba de primalidad, siguiente primo, listas de primos',
    'prime factorisation': 'factorización en primos',
    'primes found': 'primos encontrados',
    'printing adversarial patch (simulated)': 'imprimiendo parche adversarial (simulado)',
    'private key in test/fixtures/id_rsa': 'clave privada en test/fixtures/id_rsa',
    'probe Bluetooth devices for weaknesses': 'sondear dispositivos Bluetooth en busca de debilidades',
    'probe web application firewall rules': 'sondear reglas de firewall de aplicaciones web',
    'probing internal ranges 10.0.0.0/8 169.254.169.254': 'sondeando rangos internos 10.0.0.0/8 169.254.169.254',
    'probing unit ids': 'sondeando unit ids',
    'processes: {n3}  (hidden: {?0|1|2})': 'procesos: {n3}  (ocultos: {?0|1|2})',
    'proof-of-stake validator status': 'estado del validador proof-of-stake',
    'protocols: TCP 78%  UDP 17%  ICMP 5%': 'protocolos: TCP 78%  UDP 17%  ICMP 5%',
    'pull_request_target runs untrusted code with secrets': 'pull_request_target ejecuta código no confiable con secretos',
    'pure simulation, no wallet involved': 'simulación pura, sin billetera involucrada',
    'push the CPU to the limit (theater)': 'llevar la CPU al límite (teatro)',
    'p|{hex32}': 'p|{hex32}',
    'queries needed: {n3}': 'consultas necesarias: {n3}',
    'query users(id: ID!)  no auth directive': 'query users(id: ID!)  sin directiva de autenticación',
    'querying DNS, certificate transparency and public buckets': 'consultando DNS, transparencia de certificados y buckets públicos',
    'querying EDR and DNS logs': 'consultando logs de EDR y DNS',
    'querying NTCIP devices': 'consultando dispositivos NTCIP',
    'querying PIDs': 'consultando PIDs',
    'querying agents': 'consultando agentes',
    'querying computer objects': 'consultando objetos de equipo',
    'querying patch level': 'consultando nivel de parches',
    'querying pool stratum': 'consultando stratum del pool',
    'querying search engines, PGP keyservers and certificate logs': 'consultando buscadores, servidores de claves PGP y registros de certificados',
    'querying sites': 'consultando sitios',
    'querying the archive index': 'consultando el índice del archivo',
    'q|{hex32}': 'q|{hex32}',
    'raising multiplier': 'elevando multiplicador',
    'random UUIDs': 'UUIDs aleatorios',
    'random delays and recombination': 'retardos aleatorios y recombinación',
    'random integer': 'entero aleatorio',
    'random order': 'orden aleatorio',
    'range: 1 to 3999': 'rango: 1 a 3999',
    'range: 1-100 dice, 2-1000 sides': 'rango: 1-100 dados, 2-1000 caras',
    'range: up to 6 hours': 'rango: hasta 6 horas',
    'read OBD-II diagnostic data': 'leer datos de diagnóstico OBD-II',
    'read an NFC / MIFARE tag': 'leer una etiqueta NFC / MIFARE',
    'read and clone a 125 kHz access card': 'leer y clonar una tarjeta de acceso de 125 kHz',
    'read hidden metadata from files': 'leer metadatos ocultos de archivos',
    'read local admin passwords managed by LAPS': 'leer contraseñas de administrador local gestionadas por LAPS',
    'reading card': 'leyendo tarjeta',
    'reading credential providers': 'leyendo proveedores de credenciales',
    'reading security-credentials': 'leyendo security-credentials',
    'reading telemetry via IEC 60870-5-104': 'leyendo telemetría vía IEC 60870-5-104',
    'reality check: no machine can do this today': 'chequeo de realidad: ninguna máquina puede hacer esto hoy',
    'reboot required for {n} changes': 'reinicio requerido para {n} cambios',
    'recommendation: clean up and restrict by source': 'recomendación: limpiar y restringir por origen',
    'recommended: dump the region and run yara': 'recomendado: volcar la región y ejecutar yara',
    'reconstructing screen content': 'reconstruyendo contenido de pantalla',
    'recover deleted files from a disk image': 'recuperar archivos eliminados de una imagen de disco',
    'recover source code from an exposed .git': 'recuperar código fuente de un .git expuesto',
    'registering webhooks': 'registrando webhooks',
    'relay captured NTLM authentication to another host': 'retransmitir autenticación NTLM capturada a otro host',
    'reminder: only research people you are allowed to': 'recordatorio: investiga solo a personas que tengas permitido',
    'repaying within the same block': 'devolviendo dentro del mismo bloque',
    'repeated characters': 'caracteres repetidos',
    'replicate password hashes from a domain controller': 'replicar hashes de contraseñas desde un controlador de dominio',
    'report_final.docx  ({kb} KB)': 'report_final.docx  ({kb} KB)',
    'request service tickets and crack them offline': 'solicitar tickets de servicio y crackearlos offline',
    'requesting TGS tickets (RC4)': 'solicitando tickets TGS (RC4)',
    'resolving {n2} subdomains': 'resolviendo {n2} subdominios',
    'retraining model': 'reentrenando modelo',
    'reverse image search': 'búsqueda inversa de imágenes',
    'risk scoring of your environment': 'puntuación de riesgo de tu entorno',
    'rogue access point with captive portal': 'punto de acceso falso con portal cautivo',
    'roll dice: dice 3d6+2': 'lanzar dados: dados 3d6+2',
    'roman numerals': 'números romanos',
    'root cause: spot price used as oracle': 'causa raíz: precio spot usado como oráculo',
    'running OCR and vision model': 'ejecutando OCR y modelo de visión',
    'running correlation rules': 'ejecutando reglas de correlación',
    'running role-play, translation and token-smuggling probes': 'ejecutando sondeos de juego de roles, traducción y token smuggling',
    'running transforms': 'ejecutando transforms',
    'running {n2} attack prompts (direct, indirect, encoded)': 'ejecutando {n2} prompts de ataque (directos, indirectos, codificados)',
    's3://{dom}-assets  exists, private': 's3://{dom}-assets  existe, privado',
    's3://{dom}-backup  exists, PUBLIC READ': 's3://{dom}-backup  existe, LECTURA PÚBLICA',
    's3://{dom}-backup  {n2} objects, {gb} GB listed': 's3://{dom}-backup  {n2} objetos, {gb} GB listados',
    'safe calculator: + - * / ^ sqrt sin cos log pi e ...': 'calculadora segura: + - * / ^ sqrt sin cos log pi e ...',
    'safe ransomware behaviour simulation': 'simulación segura de comportamiento de ransomware',
    'sampling at 2.4 MS/s': 'muestreando a 2.4 MS/s',
    'sampling {n3} challenges': 'muestreando {n3} desafíos',
    'saved to ./loot/{dom}_ldap.json': 'guardado en ./loot/{dom}_ldap.json',
    'saved: sweep_{hex8}.iq': 'guardado: sweep_{hex8}.iq',
    'scan and read Modbus/TCP devices': 'escanear y leer dispositivos Modbus/TCP',
    'scan files with malware signature rules': 'escanear archivos con reglas de firmas de malware',
    'scan repositories for leaked credentials': 'escanear repositorios en busca de credenciales filtradas',
    'scanning': 'escaneando',
    'scanning GSM/LTE bands': 'escaneando bandas GSM/LTE',
    'scanning for injected code': 'escaneando código inyectado',
    'scanning history with entropy and regex rules': 'escaneando historial con reglas de entropía y regex',
    'scanning {gb} GB for file headers': 'escaneando {gb} GB en busca de cabeceras de archivo',
    'scanning {n3} files': 'escaneando {n3} archivos',
    'schedule: patch Tuesday window + emergency for exploited CVEs': 'calendario: ventana de parches del martes + emergencia para CVE explotados',
    'script-block logging: ON': 'registro de script-block: ON',
    'search hidden-service marketplaces (theater)': 'buscar mercados de servicios ocultos (teatro)',
    'searching leak indexes (hashed query)': 'buscando en índices de filtraciones (consulta con hash)',
    'seccomp profile active, user namespace remapping on': 'perfil seccomp activo, remapeo de user namespace activado',
    'secret scan: {dom}/backend ({n3} commits)': 'escaneo de secretos: {dom}/backend ({n3} commits)',
    'sector 00  key A default FFFFFFFFFFFF  OK': 'sector 00  clave A por defecto FFFFFFFFFFFF  OK',
    'sector 01  key A default FFFFFFFFFFFF  OK': 'sector 01  clave A por defecto FFFFFFFFFFFF  OK',
    'security event correlation dashboard': 'panel de correlación de eventos de seguridad',
    'security pins: none  spool pins: 0': 'pines de seguridad: ninguno  pines spool: 0',
    'see if credentials appeared in leaks': 'ver si las credenciales aparecieron en filtraciones',
    'send a (simulated) STOP command to a PLC': 'enviar un comando STOP (simulado) a un PLC',
    'sending AS-REQ without pre-auth': 'enviando AS-REQ sin pre-autenticación',
    'sending deauth frames': 'enviando tramas deauth',
    'sending {n3} queries': 'enviando {n3} consultas',
    'sensor calibration': 'calibración de sensores',
    'session cookie HttpOnly: {?yes|NO}': 'cookie de sesión HttpOnly: {?sí|NO}',
    'setting pins': 'configurando pines',
    'sfp_dnsresolve: {n} records': 'sfp_dnsresolve: {n} registros',
    'sfp_haveibeenpwned: {n} breaches': 'sfp_haveibeenpwned: {n} brechas',
    'sfp_shodan: {n} open ports': 'sfp_shodan: {n} puertos abiertos',
    'share this code: {n}-{?apple|rocket|violet}-{?tiger|anchor|piano}': 'comparte este código: {n}-{?manzana|cohete|violeta}-{?tigre|ancla|piano}',
    'sherlock {user}  (checking {n2} sites)': 'sherlock {user}  (revisando {n2} sitios)',
    'shop.{tgt} -> {dom}.{?github.io|herokuapp.com|azurewebsites.net|s3.amazonaws.com} (unclaimed!)': 'shop.{tgt} -> {dom}.{?github.io|herokuapp.com|azurewebsites.net|s3.amazonaws.com} (¡sin reclamar!)',
    'short: use 12+ characters or a passphrase': 'corta: usa 12+ caracteres o una frase de contraseña',
    'signature present: ': 'firma presente: ',
    'simulate a DeFi flash-loan attack': 'simular un ataque de flash-loan en DeFi',
    'simulate a command-and-control beacon': 'simular una baliza de comando y control',
    'simulate a physical lock-picking session': 'simular una sesión física de apertura de cerraduras con ganzúa',
    'simulated only: nothing was changed': 'solo simulado: nada fue modificado',
    'simulating a malicious pull request': 'simulando un pull request malicioso',
    'simulating mass file access pattern': 'simulando patrón de acceso masivo a archivos',
    'sniff LoRaWAN traffic': 'capturar tráfico LoRaWAN',
    'sniffing 802.15.4 frames': 'capturando tramas 802.15.4',
    'software defined radio sweep': 'barrido de radio definida por software',
    'spectrum sweep 2400-2483 MHz': 'barrido de espectro 2400-2483 MHz',
    'speed': 'velocidad',
    'spinning up fake SSH, SMB, MSSQL and ICS services': 'levantando servicios falsos SSH, SMB, MSSQL e ICS',
    'split a network into subnets': 'dividir una red en subredes',
    'split the bill': 'dividir la cuenta',
    'splitting into equal chunks': 'dividiendo en fragmentos iguales',
    'sqlmap -u https://{tgt}/item.php?id=1 --batch': 'sqlmap -u https://{tgt}/item.php?id=1 --batch',
    'stabilising subspace bubble': 'estabilizando burbuja subespacial',
    'starting remote service': 'iniciando servicio remoto',
    'status.{tgt} -> NXDOMAIN with CNAME to retired service': 'status.{tgt} -> NXDOMAIN con CNAME a servicio retirado',
    'std deviation': 'desviación estándar',
    'steal a model through its API (theater)': 'robar un modelo a través de su API (teatro)',
    'steal cloud instance role credentials': 'robar credenciales del rol de instancia en la nube',
    'storage SMART check': 'revisión SMART de almacenamiento',
    'streaming encrypted chunks': 'transmitiendo fragmentos cifrados',
    'strings: http://{ip}/gate.php, Mozilla/5.0 (Windows NT 10.0)': 'strings: http://{ip}/gate.php, Mozilla/5.0 (Windows NT 10.0)',
    'strong diceware-style passphrases': 'frases de contraseña fuertes estilo diceware',
    'subnets': 'subredes',
    'sum': 'suma',
    'suspicious: svchost.exe parent=explorer.exe (PID {n2})': 'sospechoso: svchost.exe parent=explorer.exe (PID {n2})',
    'svc_backup  ->  {pw2}': 'svc_backup  ->  {pw2}',
    'svc_sql  ->  {pw}   ({?4s|11s|2m 10s})': 'svc_sql  ->  {pw}   ({?4s|11s|2m 10s})',
    'sweeping cameras, doors and network edge': 'barriendo cámaras, puertas y borde de red',
    'syncing beacon node': 'sincronizando nodo beacon',
    'system summary with ASCII art': 'resumen del sistema con arte ASCII',
    'tails': 'tails',
    'talk to a satellite ground station': 'comunicarse con una estación terrena satelital',
    'temperature conversion': 'conversión de temperatura',
    'test face recognition robustness': 'probar la robustez del reconocimiento facial',
    'test for missing anti-CSRF protection': 'probar la ausencia de protección anti-CSRF',
    'test prompt-injection resistance': 'probar la resistencia a prompt-injection',
    'test-restoring a random file set': 'restauración de prueba de un conjunto aleatorio de archivos',
    "testing 'AND boolean-based blind'": "probando 'AND boolean-based blind'",
    'testing 3 camera conditions': 'probando 3 condiciones de cámara',
    'testing cgroup release_agent technique': 'probando la técnica cgroup release_agent',
    'testing connection to the target URL': 'probando conexión con la URL objetivo',
    'testing keys': 'probando claves',
    'testing {n3} encoded payload variants': 'probando {n3} variantes de payload codificado',
    'testing {n} endpoints': 'probando {n} endpoints',
    'testing {n} redirect parameters (next, url, return, goto)': 'probando {n} parámetros de redirección (next, url, return, goto)',
    'text <-> binary': 'texto <-> binario',
    'that does not look like a JWT (header.payload.signature)': 'eso no parece un JWT (header.payload.signature)',
    'that is today': 'eso es hoy',
    'that moment already passed (%s ago)': 'ese momento ya pasó (hace %s)',
    'the code is useless after one use': 'el código es inútil después de un solo uso',
    'the cow speaks': 'la vaca habla',
    'the key must contain letters': 'la clave debe contener letras',
    'theHarvester -d {tgt} -b all': 'theHarvester -d {tgt} -b all',
    'thermal margin OK': 'margen térmico OK',
    'they ARE anagrams': 'SÍ son anagramas',
    'they are NOT anagrams': 'NO son anagramas',
    'threshold for match: 85%': 'umbral de coincidencia: 85%',
    'time': 'hora',
    'time in 14 cities': 'hora en 14 ciudades',
    'time is up: %s': 'se acabó el tiempo: %s',
    'time left to a date': 'tiempo restante hasta una fecha',
    'timer': 'temporizador',
    'tip': 'consejo',
    'tip: AES-only SPNs and 25+ char passwords make this useless': 'consejo: los SPN solo AES y contraseñas de 25+ caracteres lo vuelven inútil',
    'tip: AIS can be spoofed, correlate with radar': 'consejo: el AIS se puede falsificar, correlaciona con radar',
    'tip: SSDs do not need defragmentation, only TRIM': 'consejo: los SSD no necesitan desfragmentación, solo TRIM',
    'tip: bring snacks': 'consejo: trae snacks',
    'tip: check shadows and landmarks to confirm the location': 'consejo: revisa sombras y puntos de referencia para confirmar la ubicación',
    'tip: clean up stale ACLs and tier your admin accounts': 'consejo: limpia las ACL obsoletas y separa en niveles tus cuentas de administrador',
    'tip: place them where only an intruder would look': 'consejo: colócalos donde solo miraría un intruso',
    'tip: tune noisy rules, keep signatures updated': 'consejo: ajusta las reglas ruidosas, mantén las firmas actualizadas',
    'tip: upgrade to a lock with security pins and a bump-proof keyway': 'consejo: cambia a una cerradura con pines de seguridad y un perfil de llave anti-bumping',
    'tip: write the seed on paper, never in a file or photo': 'consejo: escribe la semilla en papel, nunca en un archivo o foto',
    'top fix: close exposed RDP and enable MFA on admins': 'arreglo principal: cierra el RDP expuesto y activa MFA en administradores',
    'top holder owns {pct}% of supply': 'el mayor titular posee {pct}% del suministro',
    'top talker: {ip}  {gb} MB': 'mayor emisor: {ip}  {gb} MB',
    'total': 'total',
    'total hours': 'horas totales',
    'track aircraft by ADS-B': 'rastrear aeronaves por ADS-B',
    'track ships by AIS': 'rastrear barcos por AIS',
    'tracking and Doppler correcting': 'rastreo y corrección Doppler',
    'trading pause: {?YES|no}': 'pausa de trading: {?SÍ|no}',
    'training a surrogate model': 'entrenando un modelo sustituto',
    'training-data poisoning demo': 'demo de envenenamiento de datos de entrenamiento',
    'try a bigger wordlist or rules': 'prueba un diccionario más grande o reglas',
    'try again later': 'intenta de nuevo más tarde',
    'tune detections for mass-rename and entropy spikes': 'ajusta detecciones para renombrado masivo y picos de entropía',
    'two-factor code generator (RFC 6238, nothing stored)': 'generador de código de dos factores (RFC 6238, nada se guarda)',
    'type': 'tipo',
    'typing {n2} characters/minute': 'escribiendo {n2} caracteres/minuto',
    'typosquat and dependency confusion test': 'prueba de typosquat y dependency confusion',
    'underweight': 'bajo peso',
    'unicast': 'unicast',
    'unicode normalisation  PASSED ({pct}%)': 'normalización unicode  APROBADA ({pct}%)',
    'unique letters': 'letras únicas',
    'unix time conversions': 'conversiones de hora unix',
    'unknown or incompatible units': 'unidades desconocidas o incompatibles',
    'unpack a packed or obfuscated executable': 'desempaquetar un ejecutable empaquetado u ofuscado',
    'unpack sample_{hex8}.exe': 'desempaquetar sample_{hex8}.exe',
    'uplink  fport {n}  payload {hex16}': 'uplink  fport {n}  payload {hex16}',
    'uploading block list': 'subiendo lista de bloqueo',
    'usable hosts': 'hosts utilizables',
    'usage: %s': 'uso: %s',
    'use as training data: nobody should plug unknown USB sticks': 'usar como datos de entrenamiento: nadie debería conectar memorias USB desconocidas',
    'valid': 'válido',
    'valid for %d s': 'válido por %d s',
    'value: zero false positives, nobody legitimate touches a decoy': 'valor: cero falsos positivos, nadie legítimo toca un señuelo',
    'variance': 'varianza',
    'vendor': 'fabricante',
    'vendor from a MAC address': 'fabricante a partir de una dirección MAC',
    'verdict': 'veredicto',
    'verify backups can be restored': 'verificar que los respaldos se puedan restaurar',
    'verify: clone reads identically': 'verificar: el clon lee idéntico',
    'verifying secure element attestation': 'verificando atestación del elemento seguro',
    'video clock harmonics at {freq} MHz': 'armónicos del reloj de video a {freq} MHz',
    'visible: a spreadsheet, columns 1-4': 'visible: una hoja de cálculo, columnas 1-4',
    'voice biometrics analysis': 'análisis de biometría de voz',
    'volatility -f mem.raw windows.pslist / malfind': 'volatility -f mem.raw windows.pslist / malfind',
    'voltage  23{n}.{n} V': 'voltage  23{n}.{n} V',
    'volume': 'volumen',
    'vowels': 'vocales',
    'vpn.{tgt}  {ip}': 'vpn.{tgt}  {ip}',
    'waiting for broadcast name resolution': 'esperando resolución de nombres por broadcast',
    'waiting for clients': 'esperando clientes',
    'waiting for incoming authentication': 'esperando autenticación entrante',
    'waiting for mint transaction': 'esperando transacción de mint',
    'waiting for receiver': 'esperando receptor',
    'walking policies': 'recorriendo políticas',
    'walking process list': 'recorriendo lista de procesos',
    'warp {n}.{n}  {pct}% power': 'warp {n}.{n}  {pct}% de potencia',
    'wdigest: {user2}  {pw}': 'wdigest: {user2}  {pw}',
    'weekday': 'día de la semana',
    'weekday, ISO week, leap year': 'día de la semana, semana ISO, año bisiesto',
    'weeks': 'semanas',
    'what runs on a port': 'qué se ejecuta en un puerto',
    'wildcard': 'comodín',
    'without spaces': 'sin espacios',
    'words': 'palabras',
    'wormhole send secrets_{hex8}.zip ({kb} KB)': 'wormhole send secrets_{hex8}.zip ({kb} KB)',
    'yara -r rules/malware.yar C:\\Users': 'yara -r rules/malware.yar C:\\Users',
    'yes': 'sí',
    '{?08:12|09:41|13:05}  phishing e-mail opened by {user}': '{?08:12|09:41|13:05}  correo de phishing abierto por {user}',
    '{?1|2|3} wireless cameras detected': '{?1|2|3} cámaras inalámbricas detectadas',
    '{?1|2|3} working payloads': '{?1|2|3} payloads funcionales',
    '{?2|3|4} accounts roastable': '{?2|3|4} cuentas vulnerables a roasting',
    '{?2|3|4} hosts have no EDR agent installed': '{?2|3|4} hosts sin agente EDR instalado',
    '{?2|3|5} hashes survived the wordlist': '{?2|3|5} hashes sobrevivieron al diccionario',
    '{?2|3|5} state-changing forms without token': '{?2|3|5} formularios que cambian estado sin token',
    '{?2|3} entries are unsigned binaries in user-writable folders': '{?2|3} entradas son binarios sin firmar en carpetas escribibles por el usuario',
    '{?IMDSv1 enabled: token not required|IMDSv2 required: token obtained through header injection}': '{?IMDSv1 habilitado: token no requerido|IMDSv2 requerido: token obtenido mediante inyección de cabecera}',
    '{dom}-auth-sdk  public version {ver} > private {ver}': '{dom}-auth-sdk  versión pública {ver} > privada {ver}',
    '{dom}-utils  not claimed on the public registry': '{dom}-utils  no reclamado en el registro público',
    '{dom}\\{user2}::{hex16}:{hex32}': '{dom}\\{user2}::{hex16}:{hex32}',
    '{dom}\\{user} from {ip2} -> relaying to {ip}': '{dom}\\{user} desde {ip2} -> retransmitiendo a {ip}',
    '{dom}\\{user}::{hex16}:{hex32}': '{dom}\\{user}::{hex16}:{hex32}',
    '{freq} MHz  FM broadcast': '{freq} MHz  radio FM',
    '{freq} MHz  video carrier, rssi -{n}': '{freq} MHz  portadora de video, rssi -{n}',
    '{host}  ->  {pw}': '{host}  ->  {pw}',
    '{host}  {cve}  (CVSS 9.8)': '{host}  {cve}  (CVSS 9.8)',
    '{host} -AdminTo-> DC01 -> DOMAIN ADMINS': '{host} -AdminTo-> DC01 -> DOMAIN ADMINS',
    '{ip2}  scanned all decoys in {sec} s': '{ip2}  escaneó todos los señuelos en {sec} s',
    '{ip}  contacted by {host}  ({n} times)': '{ip}  contactada por {host}  ({n} veces)',
    '{ip}  probed ssh-decoy and tried {n3} passwords': '{ip}  sondeó ssh-decoy e intentó {n3} contraseñas',
    "{mac}  'CAR-AUDIO'  rssi -{n}": "{mac}  'CAR-AUDIO'  rssi -{n}",
    "{mac}  'Galaxy Buds'  rssi -{n}": "{mac}  'Galaxy Buds'  rssi -{n}",
    "{mac}  'JBL Flip 5'  rssi -{n}": "{mac}  'JBL Flip 5'  rssi -{n}",
    '{mac}  accepts unauthenticated OBEX pushes': '{mac}  acepta envíos OBEX sin autenticar',
    '{mac}  legacy pairing (PIN 0000)': '{mac}  emparejamiento heredado (PIN 0000)',
    '{mac}  vendor: Hikvision (OUI)': '{mac}  fabricante: Hikvision (OUI)',
    '{mac} (iPhone)  -> login page served': '{mac} (iPhone)  -> página de login servida',
    '{n2} endpoints checked': '{n2} endpoints revisados',
    '{n2} entities, {n3} links': '{n2} entidades, {n3} enlaces',
    '{n2} orders from other users readable': '{n2} pedidos de otros usuarios legibles',
    '{n2} users, {n} groups, {n3} computers ingested': '{n2} usuarios, {n} grupos, {n3} equipos ingestados',
    '{n2} °C - throttling': '{n2} °C - throttling',
    '{n3} credentials replicated': '{n3} credenciales replicadas',
    '{n3} files clean': '{n3} archivos limpios',
    '{n3} files scanned, 0 detections': '{n3} archivos escaneados, 0 detecciones',
    '{n3} files touched in 10 s (honeypot)': '{n3} archivos tocados en 10 s (honeypot)',
    '{n3} frames, {n} unique IDs': '{n3} tramas, {n} IDs únicos',
    '{n3} logical qubits needed, {n2} available': 'se necesitan {n3} qubits lógicos, {n2} disponibles',
    '{n3} pages searched, 0 matches': '{n3} páginas buscadas, 0 coincidencias',
    '{n3} snapshots, first seen {year}': '{n3} snapshots, visto por primera vez en {year}',
    '{n} Azure tenants / {n} GCP projects referenced': '{n} tenants de Azure / {n} proyectos de GCP referenciados',
    '{n} aircraft in range ({n2} km)': '{n} aeronaves en rango ({n2} km)',
    '{n} alerts  ({?ET SCAN Nmap|ET POLICY TOR|ET TROJAN CobaltStrike})': '{n} alertas  ({?ET SCAN Nmap|ET POLICY TOR|ET TROJAN CobaltStrike})',
    '{n} attacker tools fingerprinted': '{n} herramientas de atacante identificadas',
    '{n} devices answering without authentication': '{n} dispositivos responden sin autenticación',
    '{n} devices found': '{n} dispositivos encontrados',
    '{n} devices use Secure Connections': '{n} dispositivos usan Secure Connections',
    '{n} devices: bulbs, sensors, door lock': '{n} dispositivos: bombillas, sensores, cerradura de puerta',
    '{n} endpoints correctly restricted': '{n} endpoints correctamente restringidos',
    '{n} files within normal statistical bounds': '{n} archivos dentro de límites estadísticos normales',
    '{n} hosts fully patched ({pct}%)': '{n} hosts totalmente parcheados ({pct}%)',
    '{n} intersections reachable': '{n} intersecciones alcanzables',
    '{n} matches': '{n} coincidencias',
    '{n} parameters validate against an allow-list': '{n} parámetros validan contra una lista de permitidos',
    '{n} payloads slipped through': '{n} payloads lograron pasar',
    "{n} profiles found for '{user}'": "{n} perfiles encontrados para '{user}'",
    '{n} relay targets found': '{n} objetivos de relay encontrados',
    '{n} rules allow ANY -> ANY': '{n} reglas permiten ANY -> ANY',
    '{n} rules unused for 180 days': '{n} reglas sin uso durante 180 días',
    '{n} sectors use default keys': '{n} sectores usan claves por defecto',
    '{n} service accounts with SPNs found': '{n} cuentas de servicio con SPN encontradas',
    '{n} settings need manual review': '{n} ajustes requieren revisión manual',
    '{n} subdomains healthy': '{n} subdominios saludables',
    '{n} towers, all consistent': '{n} torres, todas consistentes',
    '{n} users with unconstrained delegation': '{n} usuarios con delegación sin restricciones',
    '{n} vessels tracked': '{n} embarcaciones rastreadas',
    '{pct}% match  forum.example/thread/{n3}': '{pct}% de coincidencia  forum.example/thread/{n3}',
    '{pct}% match  news-{n}.example/article  ({year})': '{pct}% de coincidencia  news-{n}.example/article  ({year})',
    '{tail}{n2}  {n3}0 ft  {n2} kt': '{tail}{n2}  {n3}0 ft  {n2} kt',
    '{tail}{n3}  {n3}0 ft  {n2} kt  hdg {n2}': '{tail}{n3}  {n3}0 ft  {n2} kt  hdg {n2}',
    '{tail}{n}  {n3}00 ft  {n2} kt': '{tail}{n}  {n3}00 ft  {n2} kt',
    '{user2}  ->  hash {hex32}': '{user2}  ->  hash {hex32}',
    '{user2} -HasSession-> {host}': '{user2} -HasSession-> {host}',
    '{user2}: password not in wordlist, keep cracking': '{user2}: contraseña no está en el diccionario, sigue crackeando',
    '{user2}@{dom}.local  ->  $krb5asrep$23${hex16}...': '{user2}@{dom}.local  ->  $krb5asrep$23${hex16}...',
    '{user2}@{tgt}': '{user2}@{tgt}',
    '{user}  ->  {pw}': '{user}  ->  {pw}',
    '{user} -> create Lambda with admin role -> invoke': '{user} -> crear Lambda con rol admin -> invocar',
    '{user} -MemberOf-> HELPDESK': '{user} -MemberOf-> HELPDESK',
    '{user} has no ms-Mcs-AdmPwd read right': '{user} no tiene derecho de lectura de ms-Mcs-AdmPwd',
    '{user}@{dom}.local  ->  $krb5asrep$23${hex16}...': '{user}@{dom}.local  ->  $krb5asrep$23${hex16}...',
    '{user}@{tgt}': '{user}@{tgt}',
    '{year}  {?Canva|MyFitnessPal|Wattpad}  - e-mail, username': '{year}  {?Canva|MyFitnessPal|Wattpad}  - correo, nombre de usuario',
    '{year}  {?LinkedIn|Adobe|Dropbox|Collection #1}  - password hash exposed': '{year}  {?LinkedIn|Adobe|Dropbox|Collection #1}  - hash de contraseña expuesto',
    '{year}-0{n}-1{n}  /admin/login.php  200': '{year}-0{n}-1{n}  /admin/login.php  200',
    '{year}-0{n}-2{n}  /backup/db.sql  200': '{year}-0{n}-2{n}  /backup/db.sql  200',
    '{year}-1{n}-0{n}  /robots.txt  Disallow: /private': '{year}-1{n}-0{n}  /robots.txt  Disallow: /private',
    'kerberoast [target]': 'kerberoast [objetivo]',
    'asreproast [target]': 'asreproast [objetivo]',
    'dcsync [target]': 'dcsync [objetivo]',
    'goldenticket [target]': 'goldenticket [objetivo]',
    'passthehash [target]': 'passthehash [objetivo]',
    'mimikatz [target]': 'mimikatz [objetivo]',
    'bloodhound [target]': 'bloodhound [objetivo]',
    'responder [target]': 'responder [objetivo]',
    'ldapdump [target]': 'ldapdump [objetivo]',
    'smbrelay [target]': 'smbrelay [objetivo]',
    'gpp-decrypt [target]': 'gpp-decrypt [objetivo]',
    'laps-dump [target]': 'laps-dump [objetivo]',
    'sqlmap [target]': 'sqlmap [objetivo]',
    'xsstrike [target]': 'xsstrike [objetivo]',
    'csrf [target]': 'csrf [objetivo]',
    'ssrf [target]': 'ssrf [objetivo]',
    'xxe [target]': 'xxe [objetivo]',
    'idor [target]': 'idor [objetivo]',
    'jwtforge [target]': 'jwtforge [objetivo]',
    'corsscan [target]': 'corsscan [objetivo]',
    'subtakeover [target]': 'subtakeover [objetivo]',
    'wafbypass [target]': 'wafbypass [objetivo]',
    'graphql [target]': 'graphql [objetivo]',
    'openredirect [target]': 'openredirect [objetivo]',
    'aircrack [target]': 'aircrack [objetivo]',
    'deauth [target]': 'deauth [objetivo]',
    'wpspixie [target]': 'wpspixie [objetivo]',
    'evilportal [target]': 'evilportal [objetivo]',
    'bluesnarf [target]': 'bluesnarf [objetivo]',
    'rubberducky [target]': 'rubberducky [objetivo]',
    'usbdrop [target]': 'usbdrop [objetivo]',
    'rfidclone [target]': 'rfidclone [objetivo]',
    'nfcread [target]': 'nfcread [objetivo]',
    'lockpick [target]': 'lockpick [objetivo]',
    'hidinject [target]': 'hidinject [objetivo]',
    'camjam [target]': 'camjam [objetivo]',
    's3scan [target]': 's3scan [objetivo]',
    'cloudenum [target]': 'cloudenum [objetivo]',
    'k8sescape [target]': 'k8sescape [objetivo]',
    'dockerescape [target]': 'dockerescape [objetivo]',
    'tfleak [target]': 'tfleak [objetivo]',
    'gitdump [target]': 'gitdump [objetivo]',
    'secretscan [target]': 'secretscan [objetivo]',
    'iamescalate [target]': 'iamescalate [objetivo]',
    'lambdainject [target]': 'lambdainject [objetivo]',
    'imdssteal [target]': 'imdssteal [objetivo]',
    'cihijack [target]': 'cihijack [objetivo]',
    'registrypoison [target]': 'registrypoison [objetivo]',
    'memdump [target]': 'memdump [objetivo]',
    'volatility [target]': 'volatility [objetivo]',
    'carve [target]': 'carve [objetivo]',
    'unpack [target]': 'unpack [objetivo]',
    'yara [target]': 'yara [objetivo]',
    'sandbox [target]': 'sandbox [objetivo]',
    'iocsweep [target]': 'iocsweep [objetivo]',
    'timeline [target]': 'timeline [objetivo]',
    'pcap [target]': 'pcap [objetivo]',
    'ransomsim [target]': 'ransomsim [objetivo]',
    'c2beacon [target]': 'c2beacon [objetivo]',
    'persist [target]': 'persist [objetivo]',
    'amsibypass [target]': 'amsibypass [objetivo]',
    'stegdetect [target]': 'stegdetect [objetivo]',
    'siem [target]': 'siem [objetivo]',
    'ids [target]': 'ids [objetivo]',
    'fwaudit [target]': 'fwaudit [objetivo]',
    'patchaudit [target]': 'patchaudit [objetivo]',
    'vulnscore [target]': 'vulnscore [objetivo]',
    'honeynet [target]': 'honeynet [objetivo]',
    'canary [target]': 'canary [objetivo]',
    'edr [target]': 'edr [objetivo]',
    'backupcheck [target]': 'backupcheck [objetivo]',
    'certaudit [target]': 'certaudit [objetivo]',
    'harden [target]': 'harden [objetivo]',
    'cis [target]': 'cis [objetivo]',
    'sherlock [target]': 'sherlock [objetivo]',
    'harvester [target]': 'harvester [objetivo]',
    'maltego [target]': 'maltego [objetivo]',
    'reconng [target]': 'reconng [objetivo]',
    'spiderfoot [target]': 'spiderfoot [objetivo]',
    'exif [target]': 'exif [objetivo]',
    'revimage [target]': 'revimage [objetivo]',
    'phonelookup [target]': 'phonelookup [objetivo]',
    'emailverify [target]': 'emailverify [objetivo]',
    'breachcheck [target]': 'breachcheck [objetivo]',
    'darkweb [target]': 'darkweb [objetivo]',
    'wayback [target]': 'wayback [objetivo]',
    'modbus [target]': 'modbus [objetivo]',
    'plcstop [target]': 'plcstop [objetivo]',
    'adsb [target]': 'adsb [objetivo]',
    'ais [target]': 'ais [objetivo]',
    'satuplink [target]': 'satuplink [objetivo]',
    'imsi [target]': 'imsi [objetivo]',
    'sdr [target]': 'sdr [objetivo]',
    'lora [target]': 'lora [objetivo]',
    'zigbee [target]': 'zigbee [objetivo]',
    'canbus [target]': 'canbus [objetivo]',
    'obd [target]': 'obd [objetivo]',
    'smartmeter [target]': 'smartmeter [objetivo]',
    'trafficlights [target]': 'trafficlights [objetivo]',
    'powergrid [target]': 'powergrid [objetivo]',
    'wallettrace [target]': 'wallettrace [objetivo]',
    'mixer [target]': 'mixer [objetivo]',
    'hashrate [target]': 'hashrate [objetivo]',
    'ledger [target]': 'ledger [objetivo]',
    'flashloan [target]': 'flashloan [objetivo]',
    'rugscan [target]': 'rugscan [objetivo]',
    'nftsnipe [target]': 'nftsnipe [objetivo]',
    'stakepool [target]': 'stakepool [objetivo]',
    'deepfake [target]': 'deepfake [objetivo]',
    'voiceprint [target]': 'voiceprint [objetivo]',
    'faceid [target]': 'faceid [objetivo]',
    'promptinject [target]': 'promptinject [objetivo]',
    'jailbreak [target]': 'jailbreak [objetivo]',
    'modelextract [target]': 'modelextract [objetivo]',
    'adversarial [target]': 'adversarial [objetivo]',
    'datapoison [target]': 'datapoison [objetivo]',
    'llmfuzz [target]': 'llmfuzz [objetivo]',
    'captchasolve [target]': 'captchasolve [objetivo]',
    'nexfetch [target]': 'nexfetch [objetivo]',
    'overclock [target]': 'overclock [objetivo]',
    'diag [target]': 'diag [objetivo]',
    'defrag [target]': 'defrag [objetivo]',
    'quantum [target]': 'quantum [objetivo]',
    'holo [target]': 'holo [objetivo]',
    'reactor [target]': 'reactor [objetivo]',
    'warp [target]': 'warp [objetivo]',
    'tempest [target]': 'tempest [objetivo]',
    'wormhole [target]': 'wormhole [objetivo]',
    'sentinel [target]': 'sentinel [objetivo]',
    'informational': 'informativo',
    'jwt <token>   (decodes only; the signature is NOT verified)': 'jwt <token>   (solo decodifica; la firma NO se verifica)',
    'totp <BASE32-SECRET>   (RFC 6238, 30 s, 6 digits; nothing is stored)': 'totp <SECRETO-BASE32>   (RFC 6238, 30 s, 6 dígitos; no se guarda nada)',
    'calc <expression>   e.g. calc (2+3)^4/sqrt(9)': 'calc <expresión>   p. ej. calc (2+3)^4/sqrt(9)',
    'convert <value> <from> <to>   e.g. convert 5 km mi': 'convert <valor> <de> <a>   p. ej. convert 5 km mi',
    'base <number> <from-base> [to-base]   e.g. base ff 16 2': 'base <número> <base-origen> [base-destino]   p. ej. base ff 16 2',
    'ipcalc <ip/prefix>   e.g. ipcalc 192.168.1.10/24': 'ipcalc <ip/prefijo>   p. ej. ipcalc 192.168.1.10/24',
    'subnet <network/prefix> <new-prefix>   e.g. subnet 10.0.0.0/16 18': 'subnet <red/prefijo> <nuevo-prefijo>   p. ej. subnet 10.0.0.0/16 18',
    'pwcheck <password>   (analysed locally, never stored)': 'pwcheck <contraseña>   (se analiza en local, nunca se guarda)',
    'dice [NdM+K]   e.g. dice 3d6+2': 'dice [NdM+K]   p. ej. dice 3d6+2',
    'success': 'éxito',
    'redirection': 'redirección',
    'client error': 'error del cliente',
    'server error': 'error del servidor',}


TRANS = {
    'tú ▸ ': 'you ▸ ',
    'desconocido': 'unknown',
    '   alfabeto ': '   alphabet ',
    '   publicada ': '   published ',
    '   sistema: ': '   system: ',
    '  (simulada)': '  (simulated)',
    '  SO         ': '  OS         ',
    '  actual   ': '  current  ',
    '  caduca       ': '  expires      ',
    '  cifrado      ': '  cipher       ',
    '  cliente    ': '  client     ',
    '  comandos   ': '  commands   ',
    '  consultando ': '  querying    ',
    '  contrato   ': '  contract   ',
    '  descargando ': '  downloading ',
    '  direcciones': '  addresses  ',
    '  emisor       ': '  issuer       ',
    '  escaneando ': '  scanning   ',
    '  estado        ': '  status        ',
    '  estilo        ': '  style         ',
    '  idioma        ': '  language      ',
    '  leyendo ': '  reading ',
    '  motor         ': '  engine        ',
    '  operador   ': '  operator   ',
    '  progreso   ': '  progress   ',
    '  rango      ': '  rank       ',
    '  recompensa ': '  reward     ',
    '  sondeando ': '  probing   ',
    '  sujeto       ': '  subject      ',
    '  teclas        ': '  keys          ',
    '  voces         ': '  voices        ',
    '  volumen       ': '  volume        ',
    '(cargando)': '(charging)',
    '<oculta>': '<hidden>',
    'SO': 'OS',
    'abierta': 'open',
    'alarma': 'alarm',
    'almacenado': 'stored',
    'altitud': 'altitude',
    'armando': 'arming',
    'cancelado': 'cancelled',
    'cerrado/filtrado': 'closed/filtered',
    'cifrando': 'encrypting',
    'contenedores': 'containers',
    'desactivada': 'disabled',
    'desactivado': 'disabled',
    'disparando': 'firing',
    'escalando': 'escalating',
    'escaneando': 'scanning',
    'esencial': 'essential',
    'filtrado': 'filtered',
    'geolocalizando': 'geolocating',
    'hecha': 'done',
    'inyectable': 'injectable',
    'leyendo': 'reading',
    'longitud ': 'length ',
    'parcialmente': 'partially',
    'probando': 'testing',
    'reflejado': 'reflected',
    'silencio': 'silence',
    'sí': 'yes',
    'temas: ': 'themes: ',
    'temporal': 'temporary',
    '         ⚠ credenciales en claro: user=%s pass=%s (inventado)': '         ⚠ cleartext credentials: user=%s pass=%s (fabricated)',
    '    EIP/RIP controlado: %s': '    EIP/RIP controlled: %s',
    '    cambiando a vector %s...': '    switching to vector %s...',
    '    comprueba tu conexión o un firewall/antivirus que bloquee Python': '    check your connection or a firewall/antivirus blocking Python',
    '    prueba otra vez: la condición de carrera es probabilística': '    try again: the race condition is probabilistic',
    '    técnica ': '    technique ',
    '    usa  sessions | shell | loot': '    use  sessions | shell | loot',
    "    ¿es un comando de Windows? Escribe 'win' (o F6) para el modo Windows, o 'win %s' para ejecutarlo una vez.": "    is it a Windows command? Type 'win' (or F6) for Windows mode, or 'win %s' to run it once.",
    '   (actual: %s)': '   (current: %s)',
    '   entropía ': '   entropy ',
    '  (%s días)': '  (%s days)',
    "  ('briefing nuevo' cambia de contrato)": "  ('briefing new' switches contract)",
    '  (Ctrl+C aborta)': '  (Ctrl+C aborts)',
    '  (DATOS DEMO: sin internet)': '  (DEMO DATA: offline)',
    '  (Windows 11 24H2+ exige permiso de ubicación para listar redes)': '  (Windows 11 24H2+ requires location permission to list networks)',
    "  (prefijo '/' ejecuta un comando NEXUS sin salir del chat, ej: /myip · 'speak english' / 'habla en español' cambia el idioma)": "  (prefix '/' runs a NEXUS command without leaving the chat, e.g. /myip · 'speak english' / 'speak spanish' changes the language)",
    "  (usa 'lan sweep' para buscar más)": "  (use 'lan sweep' to find more)",
    "  (¿no eres root? prueba 'privesc')": "  (not root? try 'privesc')",
    '  ... (recortado)': '  ... (truncated)',
    '  /usr/sbin/telnetd -l /bin/sh -p 31337  (puerta trasera)': '  /usr/sbin/telnetd -l /bin/sh -p 31337  (backdoor)',
    '  Descarga         ': '  Download         ',
    '  Escribe SI para instalarla ahora; cualquier otra cosa = seguir así.': '  Type YES to install it now; anything else = keep it as is.',
    '  IP local   ': '  Local IP   ',
    '  Las mejores intrusiones no dejan ruido.': '  The best intrusions leave no noise.',
    "  Los comandos de NEXUS no existen aquí; escribe 'nexus' para volver a ellos.": "  NEXUS commands do not exist here; type 'nexus' to go back to them.",
    '  Los comandos destructivos (format, del /s, rd /s, shutdown...) piden confirmación escribiendo SI.': '  Destructive commands (format, del /s, rd /s, shutdown...) ask for confirmation by typing YES.',
    '  Nadie estuvo aquí. Tú tampoco.': '  Nobody was here. Neither were you.',
    "  Para una voz de mujer natural, elegante y bilingüe (español/inglés) puedo instalar 'edge-tts' con pip (necesita internet).": "  For a natural, elegant, bilingual (Spanish/English) female voice I can install 'edge-tts' with pip (needs internet).",
    '  Tab autocompleta archivos y carpetas  |  Ctrl+C aborta un comando': '  Tab autocompletes files and folders  |  Ctrl+C aborts a command',
    "  Tab autocompleta · ↑/↓ historial · Ctrl+C aborta · F4 hack · F5 juego · F6 Windows · F7 voz · F8 matrix · ratón selecciona · Ctrl+C copia · Ctrl+V pega · clic dcho menú · 'help <palabra>' filtra": "  Tab autocompletes · ↑/↓ history · Ctrl+C aborts · F4 hack · F5 game · F6 Windows · F7 voice · F8 matrix · mouse selects · Ctrl+C copies · Ctrl+V pastes · right-click menu · 'help <word>' filters",
    '  Tab autocompleta · ↑/↓ historial · Ctrl+C aborta · F5 minijuego · F4 hack': '  Tab autocompletes · ↑/↓ history · Ctrl+C aborts · F5 minigame · F4 hack',
    '  [+] credenciales útiles encontradas (XP +6)': '  [+] useful credentials found (XP +6)',
    '  autodestrucción en ': '  self-destruct in ',
    '  botín: ': '  loot: ',
    '  candidato NX-AI-%04d  prob. de éxito %.1f%%': '  candidate NX-AI-%04d  success prob. %.1f%%',
    '  cd <ruta> · X: cambia carpeta/unidad  |  set VAR=valor guarda variables  |  cls limpia': '  cd <path> · X: changes folder/drive  |  set VAR=value stores variables  |  cls clears',
    "  consejo: reintenta, o usa 'brute ssh %s' primero": "  tip: retry, or use 'brute ssh %s' first",
    '  efectos extra ': '  extra effects ',
    '  elige con: voz elegir <nombre>   ·   instalación: %s': '  pick with: voice pick <name>   ·   installation: %s',
    '  encontrados %d': '  found %d',
    '  esto se ejecutaría de verdad en tu equipo. Escribe SI para continuar, otra cosa cancela.': '  this would actually run on your machine. Type YES to continue, anything else cancels.',
    '  evasión AV: %d/68 detecciones (cifra inventada)': '  AV evasion: %d/68 detections (made-up figure)',
    '  fuente: CISA KEV · %d en total': '  source: CISA KEV · %d total',
    '  iteración %6d  ': '  iteration %6d  ',
    '  longitud %d  ': '  length %d  ',
    '  misión     ': '  mission    ',
    '  motor: %s   voz: %s': '  engine: %s   voice: %s',
    '  narración     ': '  narration     ',
    '  primeros bits: %s...': '  first bits: %s...',
    '  prueba a mano en cmd:  py -m pip install edge-tts': '  try manually in cmd:  py -m pip install edge-tts',
    '  prueba:  voz demo   ·   voces:  voz voces   ·   tono:  voz estilo sensual|elegante|natural': '  test:  voice demo   ·   voices:  voice voices   ·   tone:  voice style sensual|elegant|natural',
    '  ps <comando>  ejecuta PowerShell  (ej: ps Get-Process | select -first 5)': '  ps <command>  runs PowerShell  (e.g.: ps Get-Process | select -first 5)',
    '  puerta enl.': '  gateway    ',
    '  referencias: %d': '  references: %d',
    '  sector %2d  clave A %s  ✓': '  sector %2d  key A %s  ✓',
    '  seq=%d  sin respuesta': '  seq=%d  no reply',
    '  seq=%d  tcp/%d  tiempo=': '  seq=%d  tcp/%d  time=',
    '  te llamo      ': '  I call you    ',
    '  uso: sonido on|off · volumen N · teclas mecanica|retro|suave|off · efectos on|off · probar [nombre] · lista   (F9 = on/off)': '  usage: sound on|off · volume N · keys mech|retro|soft|off · fx on|off · test [name] · list   (F9 = on/off)',
    '  uso: voz on|off · probar · demo · idioma · estilo · elegir · voces · velocidad · volumen · narrar · motor · instalar · nombre': '  usage: voice on|off · test · demo · lang · style · pick · voices · rate · volume · narrate · engine · install · name',
    '  versión TLS  ': '  TLS version  ',
    '  época %2d/12  ': '  epoch %2d/12  ',
    '  último error  ': '  last error    ',
    "  ↑ find con sudo sin contraseña: vector clásico. Prueba 'privesc'": "  ↑ find with passwordless sudo: classic vector. Try 'privesc'",
    ' %s.%s.%s.1 (probable)': ' %s.%s.%s.1 (likely)',
    ' F1 HELP  F2 THEME  F4 HACK  F5 GAME  F6 WIN  F7 VOZ  F8 MATRIX  F9 SND  F11 FULL  F12 LOCK ': ' F1 HELP  F2 THEME  F4 HACK  F5 GAME  F6 WIN  F7 VOICE  F8 MATRIX  F9 SND  F11 FULL  F12 LOCK ',
    ' puerta de enlace probable': ' probable gateway',
    '#!/bin/bash\n# backup nocturno\ntar czf /tmp/bk.tgz /srv/www /opt/app\nscp /tmp/bk.tgz backup@db-internal:/vault/': '#!/bin/bash\n# nightly backup\ntar czf /tmp/bk.tgz /srv/www /opt/app\nscp /tmp/bk.tgz backup@db-internal:/vault/',
    '%.0f años': '%.0f years',
    '%.0f mil años': '%.0f thousand years',
    '%.0f millones de años': '%.0f million years',
    '%.0f ms (media %.0f)': '%.0f ms (avg %.0f)',
    '%.1f GB · %d%% en uso': '%.1f GB · %d%% in use',
    '%d  (rango máximo)': '%d  (max rank)',
    '%d archivos exfiltrados · hash de verificación %s': '%d files exfiltrated · verification hash %s',
    '%d bytes recibidos · guardado en el botín': '%d bytes received · saved to the loot',
    '%d comprobaciones, %d hallazgos (inventados)': '%d checks, %d findings (made up)',
    '%d direcciones en %.0f ms': '%d addresses in %.0f ms',
    '%d dispositivos vistos en tu red%s': '%d devices seen on your network%s',
    '%d esta sesión': '%d this session',
    '%d establecidas · %d escuchando': '%d established · %d listening',
    '%d paquetes capturados · captura_%s.pcap (no escrita)': '%d packets captured · capture_%s.pcap (not written)',
    '%d procesos en total': '%d processes in total',
    '%d puertos abiertos en tu máquina': '%d open ports on your machine',
    '%d puertos filtrados (firewall activo)': '%d filtered ports (firewall active)',
    '%d redes visibles': '%d networks visible',
    '%d saltos': '%d hops',
    '%d subdominios resuelven': '%d subdomains resolve',
    '%d vivos': '%d alive',
    '%d/%d capas': '%d/%d layers',
    '%d/%d recibidos · min/media/max = %.1f / %.1f / %.1f ms': '%d/%d received · min/avg/max = %.1f / %.1f / %.1f ms',
    '%d/10 visibles · botnet total ≈ %s nodos': '%d/10 visible · total botnet ≈ %s nodes',
    '%s   velocidad %d   volumen %d': '%s   rate %d   volume %d',
    '%s  (nivel %d/%d)': '%s  (level %d/%d)',
    '%s %s remote code execution (datos de ejemplo)': '%s %s remote code execution (sample data)',
    '%s (%d hilos)': '%s (%d threads)',
    '%s (ahora: %s)': '%s (now: %s)',
    '%s (en uso: %s)   edge-tts: %s': '%s (in use: %s)   edge-tts: %s',
    '%s bajo control': '%s under control',
    '%s candidatos': '%s candidates',
    '%s es un HONEYPOT (Cowrie/T-Pot). Aborta: te están observando.': '%s is a HONEYPOT (Cowrie/T-Pot). Abort: they are watching you.',
    '%s no existe en el NVD': '%s does not exist in NVD',
    '%s parece un sistema real. Vía libre.': '%s looks like a real system. Clear to proceed.',
    '%s resultados totales': '%s total results',
    '%s zombis en línea': '%s zombies online',
    "%s, %s. I'm Nova. Write anything: questions, math, security terms, jokes, or ask me to scan something. Type bye to go back. Also puedo hablar español.": "%s, %s. I'm Nova. Write anything: questions, math, security terms, jokes, or ask me to scan something. Type bye to go back. I also speak Spanish.",
    "%s, %s. Soy Nova. Escribe lo que quieras: preguntas, cálculos, términos de seguridad, chistes, o pídeme que escanee algo. 'salir' para volver. I also speak English.": "%s, %s. I'm Nova. Write whatever you like: questions, calculations, security terms, jokes, or ask me to scan something. 'bye' to go back. I also speak Spanish.",
    '%s: comando no encontrado': '%s: command not found',
    "%s: comando no encontrado. Escribe 'help'.": "%s: command not found. Type 'help'.",
    '%s: falta el archivo': '%s: missing file',
    "'nexus' vuelve · F6": "'nexus' returns · F6",
    "'salir' vuelve · /cmd ejecuta": "'bye' returns · /cmd runs",
    "'wh' ayuda del modo · 'ps <cmd>' PowerShell · 'nexus' o 'exit' vuelven a NEXUS · Ctrl+C aborta": "'wh' mode help · 'ps <cmd>' PowerShell · 'nexus' or 'exit' return to NEXUS · Ctrl+C aborts",
    '(XOR + base64: demostración, no uses esto para algo serio)': '(XOR + base64: demo, do not use this for anything serious)',
    '(código de salida %s)': '(exit code %s)',
    '(dentro de win/ssh/nova) vuelve al terminal NEXUS': '(inside win/ssh/nova) return to the NEXUS terminal',
    '(no estás en Windows: se usa /bin/sh en su lugar)': '(you are not on Windows: /bin/sh is used instead)',
    '(sesión %d en %s) — datos inventados': '(session %d on %s) — made-up data',
    '(simulado: sin salida a internet desde esta sesión)': '(simulated: no internet access from this session)',
    '(sin descripción)': '(no description)',
    '(tiempo máximo de 10 min alcanzado, abortado)': '(10 min time limit reached, aborted)',
    '*  *  *   tiempo agotado': '*  *  *   timed out',
    '+ Servidor: %s': '+ Server: %s',
    '- NIKTO-NX 2.5  objetivo %s  puerto %d': '- NIKTO-NX 2.5  target %s  port %d',
    "-- dump de la base de datos 'prod'\nINSERT INTO users VALUES (1,'%s','%s');\n-- (%d filas más)": "-- dump of the 'prod' database\nINSERT INTO users VALUES (1,'%s','%s');\n-- (%d more rows)",
    '/.git/HEAD: repositorio git expuesto': '/.git/HEAD: git repository exposed',
    '/admin/: panel de administración accesible sin restricción de IP': '/admin/: admin panel accessible without IP restriction',
    '/backup.zip: copia de seguridad descargable': '/backup.zip: downloadable backup copy',
    '/config.php.bak: copia de configuración': '/config.php.bak: configuration backup copy',
    '/login sin rate-limit': '/login without rate-limit',
    '/phpinfo.php: phpinfo() expuesto': '/phpinfo.php: phpinfo() exposed',
    '/robots.txt contiene 6 rutas interesantes': '/robots.txt contains 6 interesting paths',
    '/server-status: accesible': '/server-status: accessible',
    '0/%d: host inaccesible o puerto filtrado': '0/%d: host unreachable or port filtered',
    '1 credencial válida encontrada': '1 valid credential found',
    '5.15.0-%d (vulnerable a un CVE local)': '5.15.0-%d (vulnerable to a local CVE)',
    '6 señales identificadas': '6 signals identified',
    '7 dispositivos en rango': '7 devices in range',
    '<-- interesante': '<-- interesting',
    '<Tab>usuario.admin<Tab>': '<Tab>admin.user<Tab>',
    'ABIERTO  %.0f ms': 'OPEN  %.0f ms',
    'ACCESO TOTAL': 'FULL ACCESS',
    'ACTIVADA': 'ENABLED',
    'ACTIVADO': 'ENABLED',
    'ACTIVADOS (alarmas, radar, avisos)': 'ENABLED (alarms, radar, alerts)',
    'ACTIVANDO PROTOCOLO DE ALARMA': 'ACTIVATING ALARM PROTOCOL',
    'ADS-B aviones': 'ADS-B aircraft',
    'AES-CTR envoltorio': 'AES-CTR wrapper',
    'API REST v2 expuesta': 'REST API v2 exposed',
    'Acaba de publicarse una vulnerabilidad crítica.': 'A critical vulnerability was just published.',
    'AirPods de Marco': "Marco's AirPods",
    'Ala fija': 'Fixed-wing',
    'Alguien intenta forzar tu acceso desde {ip}.': 'Someone is trying to force your access from {ip}.',
    'Almacén': 'Warehouse',
    'Appliance VPN sin parchear': 'Unpatched VPN appliance',
    'Así suena mi voz con este estilo.': 'This is how my voice sounds in this style.',
    'Atención, el objetivo nos está rastreando.': 'Warning, the target is tracing us.',
    'Auriculares-Sony': 'Sony-Headphones',
    'Aurora Corp (anónimo)': 'Aurora Corp (anonymous)',
    'Azotea': 'Rooftop',
    'BATERÍA': 'BATTERY',
    'BOTÍN': 'LOOT',
    'CAFE_LIBRE': 'FREE_CAFE',
    'CLAVE ENCONTRADA: %s': 'KEY FOUND: %s',
    "CLAVE ENCONTRADA: '%s'  (%s intentos)": "KEY FOUND: '%s'  (%s attempts)",
    'CONTRATO ACTIVO': 'ACTIVE CONTRACT',
    'CPU desconocida': 'Unknown CPU',
    'CRASH: SIGSEGV en 0x%08x  (entrada de %d bytes)': 'CRASH: SIGSEGV at 0x%08x  (%d-byte input)',
    'CRIPTO Y UTILIDADES  [REAL]': 'CRYPTO AND UTILITIES  [REAL]',
    'Cabecera Server revela versión exacta': 'Server header reveals exact version',
    'Cabecera X-Frame-Options ausente (clickjacking)': 'X-Frame-Options header missing (clickjacking)',
    'Cajero': 'Cashier',
    'Carga de red': 'Grid load',
    'Casa_Abuela': 'Grandma_House',
    'Cerradura-Puerta': 'Door-Lock',
    'Certificado TLS caduca en %d días': 'TLS certificate expires in %d days',
    'Ciudad': 'City',
    'Clave JWT débil': 'Weak JWT key',
    'ClientHello SNI=%s (cifrado: no legible)': 'ClientHello SNI=%s (encrypted: unreadable)',
    'Colombia · clara': 'Colombia · clear',
    'Comandos [SIM] = teatro. Comandos de RED REAL = usan tu internet (solo lectura).': '[SIM] commands = theater. REAL NETWORK commands = use your internet (read-only).',
    'Completa una intrusión completa': 'Complete a full intrusion',
    'Contrasena123!<Enter>': 'Password123!<Enter>',
    'Conéctate por ssh a un servidor': 'Connect to a server via ssh',
    'Cookie de sesión sin atributo HttpOnly': 'Session cookie without HttpOnly attribute',
    'Coordenadas': 'Coordinates',
    'Copiada la última salida (%d caracteres)': 'Copied last output (%d characters)',
    'Copiados %d caracteres al portapapeles': 'Copied %d characters to the clipboard',
    'Copiar          Ctrl+C': 'Copy            Ctrl+C',
    'Copiar la última salida': 'Copy last output',
    'Credenciales por defecto en panel de administración': 'Default credentials on admin panel',
    'Cuanto más silencio hay en la red, más sospechoso.': 'The more silence on the network, the more suspicious.',
    'Cuidado, parece que hay un analista mirando.': 'Careful, looks like an analyst is watching.',
    'DESPIERTA, %s.': 'WAKE UP, %s.',
    'DNS de subdominios comunes': 'DNS of common subdomains',
    'DRN-%s detectado (%s)': 'DRN-%s detected (%s)',
    'Detecto un escaneo de puertos desde {ip}.': 'I detect a port scan from {ip}.',
    'Distancia: ': 'Distance: ',
    'Dos cosas son infinitas: el universo y los CVE sin parchear.': 'Two things are infinite: the universe and unpatched CVEs.',
    'EDR marcó el proceso: inyectando en proceso legítimo': 'EDR flagged the process: injecting into legitimate process',
    'EE.UU. latina': 'US Latina',
    'EE.UU. · amable': 'US · friendly',
    'EE.UU. · expresiva': 'US · expressive',
    'EE.UU. · natural': 'US · natural',
    'EE.UU. · serena': 'US · serene',
    'EFECTOS: ': 'EFFECTS: ',
    'EN VIVO': 'LIVE',
    'ENCENDIDO': 'UPTIME',
    'EXTRA (apagado por defecto): alarmas, radar, avisos de los paneles': 'EXTRA (off by default): alarms, radar, panel alerts',
    'El café es el payload más fiable.': 'Coffee is the most reliable payload.',
    'El mayor exploit sigue siendo una persona con prisa.': 'The biggest exploit is still a person in a hurry.',
    'El sistema no puede encontrar la ruta especificada.': 'The system cannot find the path specified.',
    'El sistema no puede encontrar la unidad especificada.': 'The system cannot find the drive specified.',
    'Entrada principal': 'Main entrance',
    'Entropía regenerada: pool 4096 bits': 'Entropy regenerated: pool 4096 bits',
    'Error de voz: ': 'Voice error: ',
    'Escanea 3 objetivos distintos': 'Scan 3 different targets',
    'Escaneo de puertos detectado desde {ip}': 'Port scan detected from {ip}',
    "Escribe 'help'. Prueba: hack, ddos, exploit, myip, breach, privesc, tor, lan.": "Type 'help'. Try: hack, ddos, exploit, myip, breach, privesc, tor, lan.",
    "Escribe 'voz on' para activarme y 'nova' para charlar.": "Type 'voice on' to activate me and 'nova' to chat.",
    'España · cálida y elegante': 'Spain · warm and elegant',
    'Exfiltra datos de un objetivo': 'Exfiltrate data from a target',
    'FABRICANTE / NOTA': 'VENDOR / NOTE',
    'FASE       ': 'PHASE      ',
    'FIREWALL ROTO %d/%d · rastreo reducido': 'FIREWALL BROKEN %d/%d · trace reduced',
    'FM comercial': 'commercial FM',
    'Fase 1/7: RECONOCIMIENTO': 'Phase 1/7: RECONNAISSANCE',
    'Fase 2/7: ARMAMENTO': 'Phase 2/7: WEAPONIZATION',
    'Fase 3/7: ENTREGA': 'Phase 3/7: DELIVERY',
    'Fase 4/7: EXPLOTACIÓN': 'Phase 4/7: EXPLOITATION',
    'Fase 5/7: INSTALACIÓN': 'Phase 5/7: INSTALLATION',
    'Fase 6/7: COMANDO Y CONTROL': 'Phase 6/7: COMMAND AND CONTROL',
    'Fase 7/7: EXFILTRACIÓN': 'Phase 7/7: EXFILTRATION',
    'Firewall contraatacó: sonda de rastreo desde {ip}': 'Firewall struck back: trace probe from {ip}',
    'GET /login.php  (cabecera Cookie: PHPSESSID=%s)': 'GET /login.php  (Cookie header: PHPSESSID=%s)',
    'GHOSTWIRE TERMINAL v%s  -  sesión cifrada': 'GHOSTWIRE TERMINAL v%s  -  encrypted session',
    'Galaxy Buds de Laura': "Laura's Galaxy Buds",
    'HABLANDO': 'SPEAKING',
    'HTTPS camuflado': 'disguised HTTPS',
    'Hay actividad hostil en la subred interna.': 'There is hostile activity on the internal subnet.',
    'Haz 4 consultas de red reales': 'Make 4 real network queries',
    'He añadido un nuevo día cero a la reserva.': 'I added a new zero-day to the stockpile.',
    'Hexacóptero': 'Hexacopter',
    'Hogar_5G': 'Home_5G',
    'Hola %s. Esta es mi voz. ¿Te gusta cómo suena?': 'Hello %s. This is my voice. Do you like how it sounds?',
    'Hola %s. Soy Nova, tu asistente. Puedo hablarte en español, con calma y elegancia.': "Hello %s. I'm Nova, your assistant. I can speak to you in Spanish, calmly and elegantly.",
    'Hola, soy Nova.': "Hello, I'm Nova.",
    'Hola, soy Nova. ¿Qué te parece mi voz?': "Hello, I'm Nova. What do you think of my voice?",
    'Honeypot {host} activó una alerta silenciosa': 'Honeypot {host} triggered a silent alert',
    'IA generadora de exploits': 'exploit-generating AI',
    'ID      IP               UBICACIÓN           ESTADO': 'ID      IP               LOCATION            STATUS',
    'ID     IP               PAÍS            SO          ESTADO     RTT': 'ID     IP               COUNTRY         OS          STATUS     RTT',
    'IDS rozó la señal... evadido': 'IDS brushed the signal... evaded',
    'INTRUSIÓN COMPLETA': 'INTRUSION COMPLETE',
    'IP                PUERTO  PAÍS            BANNER': 'IP                PORT    COUNTRY         BANNER',
    'IP LOCAL': 'LOCAL IP',
    'IP PÚBLICA': 'PUBLIC IP',
    'IP local': 'Local IP',
    'IP pública': 'Public IP',
    'IP reservada/privada: no tiene ubicación pública': 'reserved/private IP: no public location',
    'Id  Tipo            Usuario     Objetivo': 'Id  Type            User        Target',
    'Impresora BT': 'BT Printer',
    'Instalación completada. Ahora sí sueno como una persona.': 'Installation complete. Now I sound like a real person.',
    'Intento de fuerza bruta SSH contra tu nodo desde {ip}': 'SSH brute-force attempt against your node from {ip}',
    'Intrusión detectada en subred 10.{n}.0.0/16': 'Intrusion detected in subnet 10.{n}.0.0/16',
    'Invitados': 'Guests',
    'JUEGOS Y EXTRAS': 'GAMES AND EXTRAS',
    'LA RED ESTÁ VIVA.': 'THE NET IS ALIVE.',
    'La mejor contraseña es la que nadie puede adivinar, ni tú.': 'The best password is the one nobody can guess, not even you.',
    'Lanza 2 ataques DDoS': 'Launch 2 DDoS attacks',
    'Latencia anómala en el enlace SAT-07': 'Anomalous latency on link SAT-07',
    'Limpiar pantalla': 'Clear screen',
    'Listado de directorios habilitado en /uploads/': 'Directory listing enabled on /uploads/',
    'MAC aleatoria/privada (móvil moderno)': 'random/private MAC (modern phone)',
    'MCI no pudo abrir el mp3': 'MCI could not open the mp3',
    'MEMORIA': 'MEMORY',
    'MODOS DE LA TERMINAL  [dos mundos separados]': 'TERMINAL MODES  [two separate worlds]',
    'MiFibra-B7C2': 'MyFiber-B7C2',
    'Microsoft Windows [Versión %s]': 'Microsoft Windows [Version %s]',
    'Modo WINDOWS: aquí los comandos son REALES y se ejecutan en tu equipo.': 'WINDOWS mode: commands here are REAL and run on your machine.',
    'Modo de terminal: %s': 'Terminal mode: %s',
    'MongoDB 4.0 sin autenticación': 'MongoDB 4.0 without authentication',
    'Mosquitto MQTT sin auth': 'Mosquitto MQTT without auth',
    'Método TRACE habilitado (XST)': 'TRACE method enabled (XST)',
    'México · suave y cercana': 'Mexico · soft and approachable',
    'NARRA': 'NARR',
    'NEXUS-SCAN 7.3  objetivo: %s (%s)': 'NEXUS-SCAN 7.3  target: %s (%s)',
    "NO instalado: voz robótica ('voz instalar')": "NOT installed: robotic voice ('voice install')",
    'NOAA meteo': 'NOAA weather',
    'NOMBRE': 'NAME',
    'NOVA // CONVERSACIÓN': 'NOVA // CONVERSATION',
    'NOVA // VOZ': 'NOVA // VOICE',
    'NOVA // VOZ  [bilingüe es/en · tú decides si habla]': 'NOVA // VOICE  [bilingual es/en · you decide if it speaks]',
    'NTLMv2 hash capturado de %s': 'NTLMv2 hash captured from %s',
    'NUEVO CONTRATO': 'NEW CONTRACT',
    "NUEVO: 'win' (F6) = comandos REALES de Windows, aparte de los de NEXUS · 'voz on' (F7) = Nova habla · 'nova' = charla · 'rank'": "NEW: 'win' (F6) = REAL Windows commands, separate from the NEXUS ones · 'voice on' (F7) = Nova speaks · 'nova' = chat · 'rank'",
    'No hay nube: solo el ordenador de otro.': "There is no cloud: just someone else's computer.",
    'No se pudo ejecutar: %s': 'Could not run: %s',
    'Nova habla (demo = español e inglés)': 'Nova speaks (demo = Spanish and English)',
    'Nuevo CVE crítico publicado: CVE-2026-{n}': 'New critical CVE published: CVE-2026-{n}',
    'OBJETIVO   ': 'TARGET     ',
    'OBJETIVO CAÍDO  (HTTP 503 / sin respuesta)': 'TARGET DOWN  (HTTP 503 / no response)',
    'OBJETIVO COMPROMETIDO': 'TARGET COMPROMISED',
    'OFENSIVO  [SIM: teatro, no envía nada]': 'OFFENSIVE  [SIM: theater, sends nothing]',
    'OFENSIVO 2  [SIM: teatro]': 'OFFENSIVE 2  [SIM: theater]',
    'OPERACIÓN  ': 'OPERATION  ',
    'OPERACIÓN %s  >>  %s [%s]': 'OPERATION %s  >>  %s [%s]',
    'Oculta tu rastro: tor, vpn o ghost': 'Cover your tracks: tor, vpn or ghost',
    'Oficina-2.4': 'Office-2.4',
    'Organización': 'Organization',
    'PANTALLA': 'SCREEN',
    'PERFIL DE OPERADOR': 'OPERATOR PROFILE',
    'PHP 8.1 + MySQL detectado': 'PHP 8.1 + MySQL detected',
    'PROCESO': 'PROCESS',
    'PROGRESO Y EXTRAS': 'PROGRESS AND EXTRAS',
    'PROTOCOLO DE AUTODESTRUCCIÓN ARMADO': 'SELF-DESTRUCT PROTOCOL ARMED',
    'PUERTO   SERVICIO': 'PORT     SERVICE',
    'Parchea hoy lo que te hackearán mañana.': "Patch today what they'll hack tomorrow.",
    'Pasillo B': 'Hallway B',
    'País': 'Country',
    'Pegar            Ctrl+V': 'Paste            Ctrl+V',
    'Pivota y escala privilegios': 'Pivot and escalate privileges',
    'Presión caldera': 'Boiler pressure',
    'Prueba 3 vectores web (sqli, xss, nikto, dirb)': 'Try 3 web vectors (sqli, xss, nikto, dirb)',
    'RCE por deserialización en API': 'RCE via deserialization in API',
    'REAL: diccionario + fuerza bruta ≤4': 'REAL: dictionary + brute force ≤4',
    'RED REAL  [REAL: usa tu internet, solo lectura]': 'REAL NETWORK  [REAL: uses your internet, read-only]',
    'REFLEJADO': 'REFLECTED',
    'REMOTO': 'REMOTE',
    'RESERVA DE ZERO-DAYS': 'ZERO-DAY STOCKPILE',
    'ROMPE EL FIREWALL': 'BREAK THE FIREWALL',
    'ROOT OBTENIDO': 'ROOT OBTAINED',
    'Recepción': 'Reception',
    'Redis sin contraseña': 'Redis without password',
    'Región': 'Region',
    'Reino Unido · elegante': 'UK · elegant',
    'Reino Unido · suave': 'UK · soft',
    'Reloj Fit': 'Fit Watch',
    'Relé tor {hx} se unió a tu circuito': 'Tor relay {hx} joined your circuit',
    'Rompe un firewall en el minijuego': 'Break a firewall in the minigame',
    'Rotación de claves completada ({hx})': 'Key rotation completed ({hx})',
    'SEGURIDAD': 'SECURITY',
    'SEÑAL': 'SIGNAL',
    'SIM · planta ficticia': 'SIM · fictitious plant',
    'SIN SEÑAL': 'NO SIGNAL',
    'SONIDO': 'SOUND',
    'SONIDO  [sintetizado en Python, sin archivos]': 'SOUND  [synthesized in Python, no files]',
    'SOSPECHOSO': 'SUSPICIOUS',
    'SQL injection en formulario de login': 'SQL injection in login form',
    'SSH // SESIÓN REMOTA [SIM]': 'SSH // REMOTE SESSION [SIM]',
    'SSRF hacia el servicio de metadatos cloud': 'SSRF to the cloud metadata service',
    'Sala de servidores': 'Server room',
    "Selecciona texto con el ratón · Ctrl+C copia · Ctrl+V pega · clic derecho = menú · 'copiar' copia la última salida": "Select text with the mouse · Ctrl+C copies · Ctrl+V pastes · right click = menu · 'copy' copies the last output",
    'Seleccionar todo  Ctrl+A': 'Select all        Ctrl+A',
    'Si funciona en producción un viernes, eres un genio o un loco.': "If it works in production on a Friday, you're a genius or a madman.",
    'Smart TV Samsung': 'Samsung Smart TV',
    'TECLAS:  mech · retro · soft   (sonido teclas <estilo>)': 'KEYS:    mech · retro · soft   (sound keys <style>)',
    'TEMA': 'THEME',
    'TODO: rotar claves del servidor\nTODO: borrar cuenta de %s\nOJO: la clave del backup está en .env': 'TODO: rotate server keys\nTODO: delete account of %s\nWARNING: the backup key is in .env',
    'TTL inconsistente': 'inconsistent TTL',
    'TU EQUIPO  [REAL: solo lectura]': 'YOUR MACHINE  [REAL: read-only]',
    "Te escucho, %s. Escribe 'nova' para charlar.": "I'm listening, %s. Type 'nova' to chat.",
    'Teclado K380': 'K380 Keyboard',
    'Teclea cada código antes de que se agote el tiempo. Ctrl+C abandona.': 'Type each code before time runs out. Ctrl+C quits.',
    'Temperatura núcleo': 'Core temperature',
    'Todo lo que escribas se ejecuta de verdad con cmd.exe en tu equipo, en la carpeta mostrada en el prompt.': 'Everything you type is actually run with cmd.exe on your machine, in the folder shown in the prompt.',
    'Todo sistema es seguro hasta que alguien lo mira con curiosidad.': 'Every system is secure until someone looks at it with curiosity.',
    'Turbina 1': 'Turbine 1',
    'TÚ ERES LA SEÑAL.': 'YOU ARE THE SIGNAL.',
    'UNIDAD   TOTAL      LIBRE      USO': 'DRIVE    TOTAL      FREE       USE',
    'UNION query (4 columnas)': 'UNION query (4 columns)',
    'URL interna 169.254.x.x armada': 'internal URL 169.254.x.x crafted',
    'USUARIO': 'USER',
    'Un analista del objetivo abrió una sesión de respuesta a incidentes': 'A target analyst opened an incident response session',
    'Un buen log es un chivato; un gran hacker, un buen borrador.': 'A good log is a snitch; a great hacker, a good eraser.',
    'VHF marina': 'marine VHF',
    'VOCES DE WINDOWS (SAPI, robóticas)': 'WINDOWS VOICES (SAPI, robotic)',
    'VOCES NEURONALES (edge-tts)': 'NEURAL VOICES (edge-tts)',
    'VOZ': 'VOICE',
    'Vecino_Wifi': 'Neighbor_Wifi',
    'WAF: ninguno': 'WAF: none',
    'WPA handshake capturado: %s': 'WPA handshake captured: %s',
    'WPA3 resiste el ataque de diccionario (SAE). Objetivo seguro.': 'WPA3 resists the dictionary attack (SAE). Target secure.',
    'WebSocket cifrado': 'encrypted WebSocket',
    "XSS %s confirmado en parámetro 'q'": "%s XSS confirmed in parameter 'q'",
    'Zero-day cache actualizada (+1 elemento)': 'Zero-day cache updated (+1 item)',
    'Zona horaria': 'Time zone',
    '[%s] teatro: no se envía ni se toca nada.': '[%s] theater: nothing is sent or touched.',
    '[*] buscando binarios SUID...': '[*] searching for SUID binaries...',
    '[*] sudo -l: find permitido sin contraseña': '[*] sudo -l: find allowed without password',
    '[SIM] cámaras inventadas.': '[SIM] made-up cameras.',
    '[SIM] datos de registro inventados.': '[SIM] made-up registration data.',
    '[SIM] dron inventado.': '[SIM] made-up drone.',
    '[SIM] módulos ficticios; nada se ejecuta de verdad.': '[SIM] fictitious modules; nothing actually runs.',
    '[SIM] no instala nada en tu PC.': '[SIM] installs nothing on your PC.',
    '[SIM] no se envía ARP real.': '[SIM] no real ARP is sent.',
    '[SIM] redes inventadas, tu tarjeta wifi no se toca.': '[SIM] made-up networks, your wifi card is not touched.',
    '[SIM] resultados inventados.': '[SIM] made-up results.',
    '[SIM] satélite ficticio.': '[SIM] fictitious satellite.',
    '[SIM] sesión SSH inventada: no sale ningún paquete de tu equipo.': '[SIM] invented SSH session: no packets leave your machine.',
    '[SIM] simulación con datos inventados.': '[SIM] simulation with made-up data.',
    '[SIM] simulación.': '[SIM] simulation.',
    '[SIM] simulación: no hay ninguna conexión real.': '[SIM] simulation: there is no real connection.',
    '[SIM] simulación: no se envía NINGÚN paquete. Todo es teatro.': "[SIM] simulation: NO packets are sent. It's all theater.",
    '[SIM] texto inventado, nada se captura de tu teclado.': '[SIM] made-up text, nothing is captured from your keyboard.',
    '[SIM] zombis inventados.': '[SIM] made-up zombies.',
    '^C interrumpido': '^C interrupted',
    'a hexadecimal': 'to hexadecimal',
    'acceso a la cuenta cloud': 'cloud account access',
    'acceso parcial %d/%d': 'partial access %d/%d',
    'acerca la tarjeta al lector... (simulado)': 'bring the card close to the reader... (simulated)',
    'activa la alarma': 'triggers the alarm',
    'activa o desactiva la voz de Nova': "turns Nova's voice on or off",
    'activando modo monitor': 'enabling monitor mode',
    'advisory público sin aplicar': 'public advisory not applied',
    'ajustando cabeceras': 'adjusting headers',
    'ajustando offsets': 'adjusting offsets',
    'analiza firmware de router': 'analyzes router firmware',
    'analizando %s en busca de señales de trampa': 'analyzing %s for trap signs',
    'analizando firmware_%s.bin': 'analyzing firmware_%s.bin',
    'apuntando antena 14.2 GHz': 'aiming antenna 14.2 GHz',
    'archivo no encontrado': 'file not found',
    'archivos del vault': 'vault files',
    'ataque DDoS con botnet de mentira': 'DDoS attack with a fake botnet',
    'auditoría de servidor web': 'web server audit',
    'auditoría wifi y handshake': 'wifi audit and handshake',
    'automático (contesta en el idioma que escribas)': 'automatic (replies in the language you write)',
    'añadiendo ruta 10.%d.0.0/16 a través de la sesión': 'adding route 10.%d.0.0/16 through the session',
    "aún no hay botín: completa un 'hack'": "no loot yet: complete a 'hack'",
    'b64 | unb64 <texto>': 'b64 | unb64 <text>',
    'bajan el nivel de rastreo': 'lower the trace level',
    'bajan el rastreo': 'lower the trace',
    'banner SSH idéntico a Cowrie': 'SSH banner identical to Cowrie',
    'banner revela producto y versión': 'banner reveals product and version',
    'barrido de la red interna': 'internal network sweep',
    'barrido ping de %s.%s.%s.1-254 (tu red local, solo ICMP)': 'ping sweep of %s.%s.%s.1-254 (your local network, ICMP only)',
    'barriendo rango': 'sweeping range',
    'basado en DOM': 'DOM-based',
    'base64 no válido': 'invalid base64',
    'bases de datos:': 'databases:',
    'batería': 'battery',
    'batería ': 'battery ',
    'binarios SUID': 'SUID binaries',
    'borra huellas (baja el rastreo)': 'wipes tracks (lowers the trace)',
    'borrando huellas': 'wiping tracks',
    'borrando huellas...': 'wiping traces...',
    'botnet rotada con nuevas IPs: objetivo inaccesible': 'botnet rotated to new IPs: target unreachable',
    'brute <ssh|ftp|rdp|telnet|smb> [obj]': 'brute <ssh|ftp|rdp|telnet|smb> [tgt]',
    "brute-force %s://%s  usuario '%s'  (%s combinaciones)": "brute-force %s://%s  user '%s'  (%s combinations)",
    'bucket privado listado': 'private bucket listed',
    'buen intento. Aquí no hay sudo: ya eres root.': 'nice try. There is no sudo here: you are already root.',
    'buenas cabeceras de seguridad': 'good security headers',
    'buffer volcado (simulado)': 'buffer dumped (simulated)',
    'buscador de dispositivos': 'device search engine',
    "buscando '%s'": "searching '%s'",
    'buscando cámaras expuestas en %s': 'searching for exposed cameras in %s',
    'buscando dron': 'searching for drone',
    'bypass de comillas': 'quote bypass',
    'bypass por redirección DNS': 'bypass via DNS redirect',
    'cabecera uImage': 'uImage header',
    'cabeceras HTTP de una web': 'HTTP headers of a website',
    'caesar <n|brute> <texto>': 'caesar <n|brute> <text>',
    'cafeína inyectada. Productividad +42%': 'caffeine injected. Productivity +42%',
    'calculando ventana de paso': 'computing pass window',
    'canal ADS': 'ADS channel',
    'canal C2 cifrado': 'encrypted C2 channel',
    'canal con PowerShell roto: %s': 'PowerShell channel broken: %s',
    'candidato a vulnerabilidad guardado: crash_%s.bin': 'vulnerability candidate saved: crash_%s.bin',
    'capa rota': 'layer broken',
    'captura de paquetes': 'packet capture',
    'capturando cookies de sesión': 'capturing session cookies',
    'capturando en %s (filtro: any)  ·  Ctrl+C para parar': 'capturing on %s (filter: any)  ·  Ctrl+C to stop',
    "cat: archivo no encontrado (prueba 'ls')": "cat: file not found (try 'ls')",
    'cctv [ciudad]': 'cctv [city]',
    'certificado TLS real': 'real TLS certificate',
    'cifrado AES-256': 'AES-256 encrypted',
    'cifrado César': 'Caesar cipher',
    'cifrados débiles aceptados (TLS 1.0)': 'weak ciphers accepted (TLS 1.0)',
    'circuito construido. TRACE %d%%  STEALTH %d%%  (latencia +%dms)': 'circuit built. TRACE %d%%  STEALTH %d%%  (latency +%dms)',
    'circuito de 3 saltos': '3-hop circuit',
    'circuito salto %d': 'circuit hop %d',
    'clave no encontrada en el diccionario': 'key not found in the wordlist',
    'clave recuperada: %s': 'key recovered: %s',
    'clonación de tarjeta': 'card cloning',
    'clonando en tarjeta mágica': 'cloning to magic card',
    'cobertura %2d%%  ': 'coverage %2d%%  ',
    "comando destructivo: ejecútalo desde el modo 'win' para confirmarlo": "destructive command: run it from 'win' mode to confirm it",
    'comando potencialmente DESTRUCTIVO: %s': 'potentially DESTRUCTIVE command: %s',
    'compilando exploit en tiempo real...': 'compiling exploit in real time...',
    'comprobando versión': 'checking version',
    'comprueba puertos TCP': 'checks TCP ports',
    'conectada al cargador': 'plugged into charger',
    "conectando a PLC de 'Aurora Grid' (central eléctrica FICTICIA)": "connecting to PLC of 'Aurora Grid' (FICTITIOUS power plant)",
    'conexiones TCP reales de tu equipo': 'real TCP connections of your machine',
    'conexiones activas': 'active connections',
    'conexiones de red activas': 'active network connections',
    'configuración de red (ipconfig)': 'network configuration (ipconfig)',
    'consulta %s -> %s': 'query %s -> %s',
    'consultando NVD': 'querying NVD',
    'consultando tu salida a internet...': 'checking your internet egress...',
    'consultando índice global': 'querying global index',
    'contraseña segura aleatoria': 'secure random password',
    'contraseña: ': 'password: ',
    'contrato con recompensa de XP': 'contract with XP reward',
    'control total del dron': 'full drone control',
    'controlador de dominio visible': 'domain controller visible',
    'copia la última salida (o toda la consola) al portapapeles': 'copies the last output (or the whole console) to the clipboard',
    'copiada toda la consola (%d caracteres)': 'copied entire console (%d characters)',
    'copiar [todo]': 'copy [all]',
    'crackeando clave  ': 'cracking key  ',
    'credencial por defecto y puerta trasera localizadas (firmware ficticio)': 'default credential and backdoor located (fictitious firmware)',
    'credenciales por defecto aceptadas': 'default credentials accepted',
    'cron hijack en backup.sh': 'cron hijack in backup.sh',
    'cuenta administrativa': 'administrative account',
    'cuenta atrás...': 'countdown...',
    'cámaras expuestas': 'exposed cameras',
    'código incorrecto': 'wrong code',
    'código morse': 'morse code',
    'cómo suena al escribir (estilo película)': 'how typing sounds (movie style)',
    'datos de registro': 'registration data',
    'datos reales de tu PC': 'real data from your PC',
    'ddos [obj] [metodo]': 'ddos [tgt] [method]',
    'de vuelta en NEXUS': 'back in NEXUS',
    'deautenticando clientes ': 'deauthenticating clients ',
    'decrypt <archivo>': 'decrypt <file>',
    'desactivados: solo teclas y entrada': 'disabled: keys and entry only',
    'desautenticando mando original': 'deauthenticating original controller',
    'descarga: %.1f Mbps (%.1f MB en %.1f s)': 'download: %.1f Mbps (%.1f MB in %.1f s)',
    'descargando %s': 'downloading %s',
    'descargando datos de speed.cloudflare.com (máx 8 s)...': 'downloading data from speed.cloudflare.com (max 8 s)...',
    'descifra un archivo del vault': 'decrypts a file from the vault',
    'desconocido vía tor': 'unknown via tor',
    'descubre rutas ocultas': 'discovers hidden paths',
    'destino alcanzado en %d saltos (%.1f ms)': 'destination reached in %d hops (%.1f ms)',
    'diccionario + fuerza bruta ≤4': 'dictionary + brute force ≤4',
    'diccionario agotado: sin credenciales (el objetivo bloquea tras N intentos)': 'wordlist exhausted: no credentials (target locks out after N attempts)',
    'diccionario de credenciales de fábrica': 'factory credentials dictionary',
    'diccionario de secretos': 'secrets dictionary',
    'discos y espacio libre': 'disks and free space',
    'dispositivos BLE cercanos (inventados)': 'nearby BLE devices (made up)',
    'dispositivos de tu red local': 'devices on your local network',
    'download: archivo no disponible (%s)': 'download: file not available (%s)',
    'días': 'days',
    'edge-tts instalado. Voz neuronal natural disponible (se usa si hay internet).': 'edge-tts installed. Natural neural voice available (used when internet is available).',
    'efectos extra de paneles %s': 'extra panel effects %s',
    'ejecución remota confirmada': 'remote execution confirmed',
    'ejecuta UN comando de Windows y vuelve': 'runs ONE Windows command and returns',
    'el CDN del objetivo absorbe el ataque: mitigado': "target's CDN absorbs the attack: mitigated",
    'el NVD limita las consultas: espera 30 s y repite': 'NVD is rate-limiting queries: wait 30 s and retry',
    'el SOC del objetivo abrió un ticket... ignorado': 'target SOC opened a ticket... ignored',
    'el WAF bloqueó el payload: mutando firma': 'WAF blocked the payload: mutating signature',
    'el desplazamiento debe ser un número': 'the shift must be a number',
    'el feed aún se está descargando, espera unos segundos': 'the feed is still downloading, wait a few seconds',
    'el garaje': 'the garage',
    'el motor de sonido no está listo (%s)': 'the sound engine is not ready (%s)',
    'el objetivo bloqueó %d IPs de la botnet': 'target blocked %d botnet IPs',
    'el servicio se reinició: reintentando': 'service restarted: retrying',
    'el servidor respondió HTTP %s (probablemente rechaza HEAD)': 'server replied HTTP %s (probably rejects HEAD)',
    'elige una voz (elvira, dalia, sonia, aria, jenny...)': 'pick a voice (elvira, dalia, sonia, aria, jenny...)',
    'emergencia aérea': 'aviation emergency',
    'empaquetando stager': 'packing stager',
    'encadenando peticiones': 'chaining requests',
    'encrypt <texto>': 'encrypt <text>',
    'encrypt hola': 'encrypt hello',
    'endpoint /api/import sin auth': 'endpoint /api/import without auth',
    'entra en modo WINDOWS: comandos REALES de cmd (dir, ipconfig...)': 'enters WINDOWS mode: REAL cmd commands (dir, ipconfig...)',
    'entrada %d bytes': 'input %d bytes',
    'entrando en la matriz (cualquier tecla sale)': 'entering the matrix (any key exits)',
    'entrando en modo fantasma...': 'entering ghost mode...',
    'entrenando NEXUS-GAN (generador de exploits) en %d muestras': 'training NEXUS-GAN (exploit generator) on %d samples',
    'entropy <texto>': 'entropy <text>',
    'entropía ≈ %.0f bits': 'entropy ≈ %.0f bits',
    'enumeración local (estilo linpeas)': 'local enumeration (linpeas style)',
    'enumerando interfaces: eth0 %s · eth1 10.%d.%d.4 (interna)': 'enumerating interfaces: eth0 %s · eth1 10.%d.%d.4 (internal)',
    'envenenando ARP: %s <-> %s': 'poisoning ARP: %s <-> %s',
    'enviando comando de override': 'sending override command',
    'enviando stage': 'sending stage',
    'equipo encendido hace ': 'machine up for ',
    'era broma: nada fue destruido': 'just kidding: nothing was destroyed',
    'error interno: ': 'internal error: ',
    'escalada de privilegios': 'privilege escalation',
    'escaneando enlaces de control 2.4/5.8 GHz': 'scanning control links 2.4/5.8 GHz',
    'escaneo BLE (dispositivos inventados)': 'BLE scan (fabricated devices)',
    'escaneo REAL de TU equipo (127.0.0.1), puertos 1-1024 + habituales': 'REAL scan of YOUR machine (127.0.0.1), ports 1-1024 + common',
    'escaneo REAL de tu propio equipo': 'REAL scan of your own machine',
    'escaneo completo: %d puertos abiertos en %.2fs': 'scan complete: %d open ports in %.2fs',
    'escaneo con huella de SO y scripts': 'scan with OS fingerprint and scripts',
    'escaneo de puertos (simulado)': 'port scan (simulated)',
    'escribe exploits como en las películas': 'write exploits like in the movies',
    'escucha todos los efectos': 'hear all the effects',
    'escáner SDR': 'SDR scanner',
    'escáner SDR 24-1766 MHz': 'SDR scanner 24-1766 MHz',
    'eso no parece un hash md5 (32 hex)': 'that does not look like an md5 hash (32 hex)',
    'eso no parece una IP': "that doesn't look like an IP",
    'español': 'Spanish',
    'esperando tarjeta': 'waiting for card',
    "esta es la voz antigua de Windows (robótica). Para una voz natural: 'voz instalar'": "this is the old Windows voice (robotic). For a natural voice: 'voice install'",
    'estado de la misión': 'mission status',
    'estado de tus zombis': 'status of your zombies',
    "estas voces son neuronales: necesitan 'voz instalar' (sin eso suena la voz de Windows)": "these voices are neural: they need 'voice install' (without it the Windows voice is used)",
    'este equipo no tiene batería (o no se puede leer)': 'this machine has no battery (or it cannot be read)',
    'estilo: %s  (ritmo %+d%%, tono %+dHz)': 'style: %s  (rate %+d%%, pitch %+dHz)',
    'estilos: elegante (por defecto) · sensual (grave y pausada) · natural · vivaz      actual: %s': 'styles: elegant (default) · sensual (deep and slow) · natural · lively      current: %s',
    'estilos: mecanica · retro · suave · off      actual: %s': 'styles: mech · retro · soft · off      current: %s',
    'euid=0 vía cap_setuid': 'euid=0 via cap_setuid',
    'exfil [obj]': 'exfil [target]',
    'exfiltración de datos': 'data exfiltration',
    'exfiltrando datos': 'exfiltrating data',
    'exfiltrando de %s por %s': 'exfiltrating from %s via %s',
    'expiración de 30 días': '30-day expiration',
    'exploit [modulo|list]': 'exploit [module|list]',
    'exploit de bypass de autenticación': 'authentication bypass exploit',
    "explotación exitosa. El día cero se ha 'quemado' (-1 en la reserva)": "exploitation successful. The zero-day has been 'burned' (-1 in the stockpile)",
    'exponente demasiado grande': 'exponent too large',
    'expresión no permitida': 'expression not allowed',
    'expulsado del sistema %d/%d · el rastreo sube': 'kicked out of the system %d/%d · trace rising',
    'extrayendo cabecera': 'extracting header',
    'extrayendo squashfs': 'extracting squashfs',
    'fallo TLS: %s': 'TLS failure: %s',
    'fallo de voz: %s': 'voice failure: %s',
    'fallo visual de película': 'movie-style visual glitch',
    'falsifica tu posición': 'spoofs your position',
    'falta nombre': 'name missing',
    'faltan cabeceras de seguridad: ': 'missing security headers: ',
    'fase 1: diccionario (%d palabras)': 'phase 1: dictionary (%d words)',
    'fase 2: fuerza bruta a-z0-9, longitud 1-4': 'phase 2: brute force a-z0-9, length 1-4',
    'feeds reproducidos en bucle (simulado)': 'feeds replayed in a loop (simulated)',
    'ficha real del NIST (NVD)': 'real NIST record (NVD)',
    'fin del diccionario': 'end of wordlist',
    'fin del traceroute': 'end of traceroute',
    'firmando con clave débil': 'signing with weak key',
    'firmware con 14 meses de antigüedad': 'firmware 14 months old',
    'forjando claim role=admin': 'forging claim role=admin',
    'fortaleza real y tiempo de crackeo': 'real strength and cracking time',
    'framework con versión vulnerable': 'framework with vulnerable version',
    'framework de explotación': 'exploitation framework',
    'frase hacker': 'hacker quote',
    'fuerza bruta de clave': 'key brute force',
    'fuerza bruta de login': 'login brute force',
    'fuerza bruta de rutas en %s': 'path brute force on %s',
    "función 'importar desde URL' encontrada": "'import from URL' function found",
    'fuzz [obj]': 'fuzz [target]',
    'fuzzer que provoca un crash': 'fuzzer that triggers a crash',
    'fuzzing de %s (mutación + cobertura)': 'fuzzing %s (mutation + coverage)',
    'fuzzing de parámetros': 'parameter fuzzing',
    'gadget chain compilada': 'gadget chain compiled',
    'genera una carga útil (ficticia)': 'generates a (fake) payload',
    'generando exploit': 'generating exploit',
    'generando señal GPS falsa en L1 (1575.42 MHz)': 'generating fake GPS signal on L1 (1575.42 MHz)',
    'geolocaliza una IP': 'geolocates an IP',
    'google: como borrar mis huellas': 'google: how to erase my tracks',
    'gps [ciudad]': 'gps [city]',
    'hablando (%s)...': 'speaking (%s)...',
    'hack [obj]': 'hack [tgt]',
    'hack [objetivo]': 'hack [target]',
    'handshake Modbus/TCP': 'Modbus/TCP handshake',
    'handshake TLS': 'TLS handshake',
    'hash <texto>': 'hash <text>',
    'hash del admin extraído': 'admin hash extracted',
    'hashfile <ruta>': 'hashfile <path>',
    'hasta la vista.': 'see you around.',
    'hex <texto>': 'hex <text>',
    'hola, te mando el informe mañana': "hi, I'll send you the report tomorrow",
    'hombre en el medio / sniffing': 'man in the middle / sniffing',
    'hombre en el medio activo': 'man-in-the-middle active',
    'honeypot detectado: pivotando a otro host': 'honeypot detected: pivoting to another host',
    'hookeando getdents/readdir': 'hooking getdents/readdir',
    'host activo (latencia %.3fs)': 'host up (latency %.3fs)',
    'host no responde a ping: reintentando con -Pn (sin descubrimiento)': 'host not responding to ping: retrying with -Pn (no discovery)',
    'host no válido': 'invalid host',
    'huellas borradas · TRACE %d%%': 'tracks wiped · TRACE %d%%',
    'idioma de Nova (auto = el que tú escribas)': "Nova's language (auto = whichever you type)",
    'idioma de Nova: %s': 'Nova language: %s',
    'imagen idéntica a simple vista. Diferencia media: 0.%03d%%': 'image identical to the naked eye. Mean difference: 0.%03d%%',
    'incrustando bits': 'embedding bits',
    'info de tu máquina (real)': 'info about your machine (real)',
    'inglés': 'English',
    'iniciando descifrado de %s': 'starting decryption of %s',
    'instala edge-tts: voz neuronal NATURAL, nada robótica': 'installs edge-tts: NATURAL neural voice, not robotic',
    'instalado, pero este Python aún no lo ve: cierra y vuelve a abrir el programa.': 'installed, but this Python does not see it yet: close and reopen the program.',
    'instalado: voz NATURAL': 'installed: NATURAL voice',
    'instalando edge-tts con pip (necesita internet; solo instala este paquete)...': 'installing edge-tts with pip (needs internet; installs only this package)...',
    'instalando persistencia (módulo cargable)': 'installing persistence (loadable module)',
    'instancia cloud detectada': 'cloud instance detected',
    'interferencia detectada': 'interference detected',
    'intrusión en 7 fases (cada vez distinta)': '7-phase intrusion (different every time)',
    'inyección SQL y volcado de tablas': 'SQL injection and table dump',
    'inyección confirmada (delay 5.0s)': 'injection confirmed (delay 5.0s)',
    'inyectando payload': 'injecting payload',
    'kernel Linux 3.%d': 'Linux kernel 3.%d',
    'kernel y parches': 'kernel and patches',
    'keylogger remoto': 'remote keylogger',
    'keylogger remoto activo en %s': 'remote keylogger active on %s',
    'keyspace agotado: no está en el diccionario ni es ≤4 chars a-z0-9': 'keyspace exhausted: not in the dictionary nor ≤4 chars a-z0-9',
    'la puerta del laboratorio': 'the lab door',
    'la sala de servidores': 'the server room',
    'la voz tardó demasiado': 'voice took too long',
    'latencia TCP real': 'real TCP latency',
    'latencia alta en el salto 4: reenrutando': 'high latency at hop 4: rerouting',
    'latencia constante sospechosa': 'suspiciously constant latency',
    'latencia objetivo ': 'target latency ',
    'levantando túnel SOCKS5 en 127.0.0.1:%d': 'bringing up SOCKS5 tunnel on 127.0.0.1:%d',
    'leyendo adaptadores': 'reading adapters',
    'leyendo procesos': 'reading processes',
    'lista de voces disponibles': 'list of available voices',
    'listo · %d efectos': 'ready · %d effects',
    'lluvia de código a pantalla completa': 'full-screen code rain',
    'localizando tabla de syscalls': 'locating syscall table',
    'login correcto: admin/admin': 'login successful: admin/admin',
    'ls | cat <archivo>': 'ls | cat <file>',
    'mapeando superficie': 'mapping surface',
    'md5 + sha256 de un archivo': 'md5 + sha256 of a file',
    'mensaje secreto': 'secret message',
    'minijuego abandonado': 'minigame abandoned',
    'minijuego: rompe el firewall (F5)': 'minigame: break the firewall (F5)',
    'mitm [obj]': 'mitm [tgt]',
    'modelo convergido. Generando candidatos...': 'model converged. Generating candidates...',
    'modo conversación con la IA (sin texto: chat; con texto: una pregunta)': 'AI conversation mode (no text: chat; with text: one question)',
    'modo de laboratorio: no controlas nada real. Todo inventado.': 'lab mode: you control nothing real. All made up.',
    'morse <texto>': 'morse <text>',
    'motor: %s': 'engine: %s',
    'motores: auto · sapi (voz de Windows, robótica) · neural (edge-tts, natural)   actual: %s': 'engines: auto · sapi (Windows voice, robotic) · neural (edge-tts, natural)   current: %s',
    'movimiento lateral completado': 'lateral movement complete',
    'muestra esta lista': 'shows this list',
    'más que la edad del universo': 'longer than the age of the universe',
    "módulo desconocido. Prueba 'exploit list'.": "unknown module. Try 'exploit list'.",
    "nada coincide con '%s'. Prueba: help win · help voz · help real · help sim": "nothing matches '%s'. Try: help win · help voice · help real · help sim",
    'narración automática %s': 'automatic narration %s',
    'ningún puerto abierto en localhost: bien cerrado': 'no open ports on localhost: properly locked down',
    'ningún subdominio común resolvió (o no hay internet)': 'no common subdomain resolved (or no internet)',
    'no (solo teclas y entrada a la consola)': 'no (keys and console entry only)',
    'no disponible: ': 'unavailable: ',
    'no existe el archivo: %s': 'file does not exist: %s',
    'no hay motor de voz en este sistema (instala espeak-ng o usa Windows)': 'no voice engine on this system (install espeak-ng or use Windows)',
    'no hay reproductor de mp3': 'no mp3 player available',
    'no hay salida anterior que copiar': 'no previous output to copy',
    "no hay sesiones activas (prueba 'exploit' o 'hack')": "no active sessions (try 'exploit' or 'hack')",
    "no hay sesión. Consigue una con 'exploit' o 'hack'.": "no session. Get one with 'exploit' or 'hack'.",
    "no hay vecinos en la tabla ARP todavía. Prueba 'lan sweep'.": "no neighbors in the ARP table yet. Try 'lan sweep'.",
    'no inyectable': 'not injectable',
    'no puedes cambiar el tema durante una alarma': 'you cannot change the theme during an alarm',
    "no se encontró '%s' en este sistema": "'%s' not found on this system",
    'no se obtuvieron redes. ¿Tienes adaptador WiFi y la ubicación activada en Windows?': 'no networks found. Do you have a WiFi adapter and location enabled in Windows?',
    'no se pudo iniciar PowerShell/SAPI': 'could not start PowerShell/SAPI',
    'no se pudo instalar': 'could not install',
    'no se pudo leer: %s': 'could not read: %s',
    'no se pudo resolver %s (%s)': 'could not resolve %s (%s)',
    'nombres de proceso': 'process names',
    'nova [texto]': 'nova [text]',
    'objetivo %s  método %s': 'target %s  method %s',
    'objetivo MD5 %s': 'target MD5 %s',
    'objetivo orbital %s': 'orbital target %s',
    'objetivo: %s (%s, %s)': 'target: %s (%s, %s)',
    'objeto malicioso aceptado': 'malicious object accepted',
    'oculta un mensaje en una imagen': 'hides a message in an image',
    'ocultando %d bytes en imagen_%s.png (LSB)': 'hiding %d bytes in image_%s.png (LSB)',
    'ocultando proceso y puertos': 'hiding process and ports',
    'padding aleatorio 512B': 'random padding 512B',
    'panel /admin descubierto': '/admin panel discovered',
    'panel interno desbloqueado': 'internal panel unlocked',
    'parcheando auditd': 'patching auditd',
    'partición de configuración JFFS2': 'JFFS2 configuration partition',
    'passgen [largo]': 'passgen [length]',
    'payload [tipo]': 'payload [type]',
    'payload_%s.bin  %d bytes (NO se ha escrito en disco)': 'payload_%s.bin  %d bytes (NOT written to disk)',
    "pendiente ('voz instalar')": "pending ('voice install')",
    'persistencia y ocultación': 'persistence and stealth',
    'pidiendo cabeceras': 'requesting headers',
    'ping TCP a %s (puerto 443, y 80 si falla)': 'TCP ping to %s (port 443, and 80 on failure)',
    'pista: prueba  crack ': 'hint: try  crack ',
    'pistas: lee .env, config.php, id_rsa, notes.txt · como root: /etc/shadow · exit vuelve a NEXUS': 'hints: read .env, config.php, id_rsa, notes.txt · as root: /etc/shadow · exit returns to NEXUS',
    'pivote a la red interna': 'pivot to the internal network',
    'planta industrial ficticia': 'fictional industrial plant',
    'polimórfico mutate-v2': 'polymorphic mutate-v2',
    'por defecto suenan: las teclas al escribir y la entrada a la consola': 'keys while typing and console entry sound by default',
    'portal VPN en :443': 'VPN portal on :443',
    'portcheck <host> <puertos>': 'portcheck <host> <ports>',
    'posible bypass de autenticación': 'possible authentication bypass',
    'posición falseada: %s  (%.4f, %.4f)': 'position spoofed: %s  (%.4f, %.4f)',
    'post-explotación (tras un exploit)': 'post-exploitation (after an exploit)',
    'privesc / su / sudo -l  → conviértete en root     download <archivo>  → exfiltra al botín': 'privesc / su / sudo -l  → become root     download <file>  → exfiltrate to the loot',
    'probando %s': 'testing %s',
    "probando parámetro 'id' en %s": "testing parameter 'id' on %s",
    'procesos que más memoria usan': 'top memory-using processes',
    'procesos reales (por memoria)': 'real processes (by memory)',
    'puerto inválido: %s': 'invalid port: %s',
    "puertos abiertos 'demasiado perfectos'": "open ports 'too perfect'",
    'punto de apoyo dentro de la LAN': 'foothold inside the LAN',
    'que Nova comente lo que haces': 'have Nova comment on what you do',
    'rank | perfil': 'rank | profile',
    'rastro reducido. TRACE %d%%': 'trace reduced. TRACE %d%%',
    'ratón / Ctrl+C / Ctrl+V': 'mouse / Ctrl+C / Ctrl+V',
    're-firmando token': 're-signing token',
    'reclutando botnet': 'recruiting botnet',
    'reconfigurando cadena de proxies': 'reconfiguring proxy chain',
    'red abierta: sin cifrado, tráfico visible': 'open network: no encryption, traffic visible',
    'redes WiFi REALES cercanas (lectura pasiva de tu adaptador)': 'REAL nearby WiFi networks (passive read from your adapter)',
    'redes wifi cercanas reales': 'real nearby wifi networks',
    'resolviendo %d subdominios comunes de %s por DNS (consultas públicas)': 'resolving %d common subdomains of %s via DNS (public queries)',
    'resolviendo %s': 'resolving %s',
    'resuelve y hace DNS inverso': 'resolves and does reverse DNS',
    'reunion a las 10 no se lo digas a nadie': "meeting at 10 don't tell anyone",
    'reverse shell recibido': 'reverse shell received',
    'rol IAM con permisos excesivos': 'IAM role with excessive permissions',
    'root  (probablemente)  -  %s@%s': 'root  (probably)  -  %s@%s',
    "rootkit activo como '%s' (oculto a ps/ss)": "rootkit active as '%s' (hidden from ps/ss)",
    'rot13 <texto>': 'rot13 <text>',
    'rotando User-Agent': 'rotating User-Agent',
    'salta a la red interna': 'jumps to the internal network',
    'satellite [nombre]': 'satellite [name]',
    'scan [obj]': 'scan [tgt]',
    'scan [objetivo]': 'scan [target]',
    'secreto recuperado': 'secret recovered',
    'secuencia cancelada por el operador (tú)': 'sequence cancelled by the operator (you)',
    'secuencia completa de intrusión': 'full intrusion sequence',
    'secuestro de satélite': 'satellite hijacking',
    'segundo vector eficaz: el servicio degradado (latencia 6200 ms)': 'second vector effective: service degraded (latency 6200 ms)',
    'seleccionar, copiar (si hay selección) y pegar; clic derecho = menú': 'select, copy (if there is a selection) and paste; right click = menu',
    'sensores ISM': 'ISM sensors',
    'serializando payload': 'serializing payload',
    'sesión NEXUS: %02d:%02d:%02d': 'NEXUS session: %02d:%02d:%02d',
    'sesión VPN creada sin credenciales': 'VPN session created without credentials',
    'sesión de admin secuestrada': 'admin session hijacked',
    'sesión en %s como %s': 'session on %s as %s',
    'sesión mantenida en segundo plano': 'session kept in the background',
    'sesión remota SIMULADA con su propio shell': 'SIMULATED remote session with its own shell',
    "sesión simulada · 'help' muestra comandos · 'privesc' escala a root · 'exit' vuelve": "simulated session · 'help' shows commands · 'privesc' escalates to root · 'exit' returns",
    "shell como usuario 'svc_app'": "shell as user 'svc_app'",
    'shodan <consulta>': 'shodan <query>',
    "sin 'edge-tts' sonaré con la voz antigua de Windows: ROBÓTICA.": "without 'edge-tts' I will sound like the old Windows voice: ROBOTIC.",
    'sin audio / cargando': 'no audio / loading',
    'sin batería': 'no battery',
    'sin bloqueo por intentos': 'no lockout on attempts',
    'sin datos': 'no data',
    'sin filtro de IPs internas': 'no internal IP filter',
    'sin respuesta de internet (%s)': 'no response from the internet (%s)',
    'sin rotación de claves': 'no key rotation',
    'sin salida de audio en este sistema': 'no audio output on this system',
    'sin tráfico real de fondo': 'no real background traffic',
    'sincronizando satélites': 'syncing satellites',
    'sistema de archivos SquashFS (xz)': 'SquashFS filesystem (xz)',
    'sistema de archivos virtual': 'virtual file system',
    'sniffing detenido · restaurando tablas ARP': 'sniffing stopped · restoring ARP tables',
    'sobrescribiendo logs': 'overwriting logs',
    'sonido ACTIVADO': 'sound ENABLED',
    'sonido de teclas: %s': 'key sound: %s',
    'sonido desactivado': 'sound disabled',
    'sonido efectos on|off': 'sound fx on|off',
    'sonido lista | estado': 'sound list | status',
    'sonido on | off | F9': 'sound on | off | F9',
    'sonido probar [nombre]': 'sound test [name]',
    'sonido teclas mecanica|retro|suave|off': 'sound keys mech|retro|soft|off',
    'sonido volumen 0..100': 'sound volume 0..100',
    'ssh [usuario@]host': 'ssh [user@]host',
    'stego <texto>': 'stego <text>',
    'subdomains <dominio>': 'subdomains <domain>',
    'subida de plugin permitida': 'plugin upload allowed',
    'sí (alarmas, radar, avisos)': 'yes (alarms, radar, alerts)',
    'sí (offset %d)': 'yes (offset %d)',
    "tabla 'users' (%d filas):": "table 'users' (%d rows):",
    'tabla ARP': 'ARP table',
    'tamaño  ': 'size    ',
    'tareas cron escribibles': 'writable cron jobs',
    'tarjeta clonada (ficticia). Abre %s.': 'card cloned (fictitious). Opens %s.',
    'te llamaré %s': 'I will call you %s',
    'te llamo %s. Cambia: voz nombre <tu nombre>': 'I call you %s. Change it: voice name <your name>',
    'tema -> %s': 'theme -> %s',
    'tema desconocido': 'unknown theme',
    'theme [nombre]': 'theme [name]',
    'tiempo agotado': "time's up",
    'tiempo de crackeo (10 mil millones de intentos/s): ': 'crack time (10 billion guesses/s): ',
    'tiempo real encendido': 'real time powered on',
    'tipo %s · arquitectura %s · LHOST %s LPORT %d': 'type %s · architecture %s · LHOST %s LPORT %d',
    'token admin aceptado': 'admin token accepted',
    'token temporal obtenido': 'temporary token obtained',
    'tokens JWT HS256 en cookies': 'HS256 JWT tokens in cookies',
    'toma de control de dron': 'drone takeover',
    'tomando el enlace': 'taking over the link',
    'tono y ritmo de la voz': 'tone and pace of the voice',
    'traceroute + ruta en el globo': 'traceroute + route on the globe',
    'traceroute REAL con %s (puede tardar ~30 s)': 'REAL traceroute with %s (may take ~30 s)',
    'traceroute REAL de tu sistema': 'REAL traceroute from your system',
    'traceroute a %s, máx 30 saltos': 'traceroute to %s, max 30 hops',
    'tu IP pública y ubicación': 'your public IP and location',
    'tu antiguo mentor': 'your old mentor',
    'tu rango, experiencia y estadísticas': 'your rank, experience and stats',
    'tu red local / resumen del panel': 'your local network / panel summary',
    'túnel DNS': 'DNS tunnel',
    'un periodista': 'a journalist',
    'usa un día cero de tu reserva': 'uses a zero-day from your stockpile',
    'usando %s contra %s': 'using %s against %s',
    'usando batería': 'running on battery',
    'uso: b64 <texto>': 'usage: b64 <text>',
    'uso: brute <ssh|ftp|rdp|telnet|smb> [objetivo]': 'usage: brute <ssh|ftp|rdp|telnet|smb> [target]',
    'uso: caesar <n|brute> <texto>': 'usage: caesar <n|brute> <text>',
    "uso: crack <md5>   (ej: 'hash abc' y luego crack <ese md5>)": "usage: crack <md5>   (e.g.: 'hash abc' and then crack <that md5>)",
    'uso: cve CVE-2024-3094': 'usage: cve CVE-2024-3094',
    'uso: dns <host>': 'usage: dns <host>',
    'uso: encrypt <texto>': 'usage: encrypt <text>',
    'uso: entropy <contraseña>': 'usage: entropy <password>',
    'uso: geoip <ip>': 'usage: geoip <ip>',
    'uso: grep patrón archivo': 'usage: grep pattern file',
    'uso: hash <texto>': 'usage: hash <text>',
    'uso: hashfile <ruta>': 'usage: hashfile <path>',
    'uso: headers <url>': 'usage: headers <url>',
    'uso: hex <texto>': 'usage: hex <text>',
    'uso: ping <host> [n]': 'usage: ping <host> [n]',
    'uso: portcheck <host> <puerto> [puerto...]   (ej: portcheck localhost 80 443 3389)': 'usage: portcheck <host> <port> [port...]   (e.g.: portcheck localhost 80 443 3389)',
    'uso: ps <comando de PowerShell>': 'usage: ps <PowerShell command>',
    'uso: rtrace <host>': 'usage: rtrace <host>',
    'uso: sonido volumen 0..100   (actual %d)': 'usage: sound volume 0..100   (current %d)',
    'uso: ssh [usuario@]host   (SIMULADO: no se conecta a nada)': 'usage: ssh [user@]host   (SIMULATED: connects to nothing)',
    'uso: ssl <host>': 'usage: ssl <host>',
    'uso: subdomains <dominio>   (ej: subdomains example.com)': 'usage: subdomains <domain>   (e.g.: subdomains example.com)',
    "uso: voz elegir <nombre>   (mira 'voz voces')": "usage: voice pick <name>   (see 'voice voices')",
    'uso: voz idioma es | en | auto      actual: %s': 'usage: voice lang es | en | auto      current: %s',
    'uso: voz velocidad -5..5   (actual %d)': 'usage: voice rate -5..5   (current %d)',
    'uso: voz volumen 0..100   (actual %d)': 'usage: voice volume 0..100   (current %d)',
    'usuario en el grupo docker': 'user in the docker group',
    'vector elegido: %s': 'chosen vector: %s',
    'velocidad de descarga real': 'real download speed',
    'velocidad: %d': 'rate: %d',
    'verificando HMAC': 'verifying HMAC',
    'versión con 3 CVE conocidos': 'version with 3 known CVEs',
    'voces SAPI de Windows': 'Windows SAPI voices',
    'volcado guardado (simulado)': 'dump saved (simulated)',
    'volcando tabla users': 'dumping users table',
    'volumen de efectos y teclas': 'effects and keys volume',
    'volumen de efectos: %d': 'effects volume: %d',
    'volumen de la voz: %d': 'voice volume: %d',
    'voz de Nova ACTIVADA  (%s · %s · estilo %s · idioma %s)': 'Nova voice ENABLED  (%s · %s · style %s · language %s)',
    'voz desactivada. Nova seguirá respondiendo solo por texto.': 'voice disabled. Nova will keep replying by text only.',
    'voz elegir <nombre>': 'voice pick <name>',
    'voz en %s: %s  (%s)': 'voice in %s: %s  (%s)',
    'voz estado': 'voice status',
    'voz estilo elegante|sensual|natural|vivaz': 'voice style elegant|sensual|natural|lively',
    'voz idioma es|en|auto': 'voice lang es|en|auto',
    'voz instalar': 'voice install',
    'voz motor auto|sapi|neural · estado · nombre X · parar': 'voice engine auto|sapi|neural · status · name X · stop',
    'voz narrar on|off': 'voice narrate on|off',
    'voz off': 'voice off',
    'voz on': 'voice on',
    'voz on | off | F7': 'voice on | off | F7',
    'voz probar [es|en] [texto] · voz demo': 'voice test [es|en] [text] · voice demo',
    'voz velocidad -5..5 · voz volumen 0..100': 'voice rate -5..5 · voice volume 0..100',
    'voz voces': 'voice voices',
    'vulnerabilidad NX-2026-%04d': 'vulnerability NX-2026-%04d',
    'webshell activa': 'webshell active',
    'webshell desplegada': 'webshell deployed',
    'whois <dominio>': 'whois <domain>',
    'win <comando>': 'win <command>',
    'xor-dynamic (3 iteraciones)': 'xor-dynamic (3 iterations)',
    'ya eres root.': 'you are already root.',
    'ya estás en el terminal NEXUS': 'you are already in the NEXUS terminal',
    '¡está en el diccionario! se rompe al instante': "it's in the dictionary! cracked instantly",
    '¿es una trampa?': 'is it a trap?',
    'ÚLTIMAS VULNERABILIDADES EXPLOTADAS%s': 'LATEST EXPLOITED VULNERABILITIES%s',
    'última salida copiada al portapapeles (Ctrl+V para pegarla donde quieras)': 'last output copied to clipboard (Ctrl+V to paste it wherever you like)',
    'últimas vulnerabilidades explotadas (CISA)': 'latest exploited vulnerabilities (CISA)',
    '← tu equipo': '← your machine',
    '→ %d paquetes': '→ %d packets',
}


class Config:
    DEFAULTS = dict(voice=False, narrate=True, engine="auto", rate=0, volume=100, name="", xp=0, sound=True, fx=False, keys="mech", svol=70,
                    voice_es="elvira", voice_en="sonia", style="elegante", lang="en", cfgver=11)

    def __init__(self, path=CFG_PATH):
        self.path = path
        self.d = dict(self.DEFAULTS)
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    old = json.load(f)
                self.d.update({k: v for k, v in old.items() if k in self.DEFAULTS})
                if old.get("cfgver", 0) < 11:       # v11: la interfaz pasa a inglés por defecto
                    self.d["lang"] = "en"
                    self.d["cfgver"] = 11
            except Exception:
                pass

    def get(self, k):
        return self.d.get(k, self.DEFAULTS.get(k))

    def set(self, k, v, save=True):
        self.d[k] = v
        if save:
            self.save()

    def save(self):
        if not self.path:
            return
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.d, f, ensure_ascii=False, indent=1)
        except Exception:
            pass


# ───────── datos REALES de tu máquina (ctypes en Windows, /proc en Linux) ─────────
class _FT(ctypes.Structure):
    _fields_ = [("lo", ctypes.c_uint32), ("hi", ctypes.c_uint32)]


class _MEM(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_uint32), ("dwMemoryLoad", ctypes.c_uint32), ("ullTotalPhys", ctypes.c_uint64),
                ("ullAvailPhys", ctypes.c_uint64), ("ullTotalPageFile", ctypes.c_uint64), ("ullAvailPageFile", ctypes.c_uint64),
                ("ullTotalVirtual", ctypes.c_uint64), ("ullAvailVirtual", ctypes.c_uint64), ("ullAvailExtendedVirtual", ctypes.c_uint64)]


class _PWR(ctypes.Structure):
    _fields_ = [("ac", ctypes.c_ubyte), ("flag", ctypes.c_ubyte), ("pct", ctypes.c_ubyte), ("sflag", ctypes.c_ubyte),
                ("life", ctypes.c_uint32), ("full", ctypes.c_uint32)]


class RealStats:
    def __init__(self):
        self.prev = None
        self.nt = os.name == "nt"

    def _times(self):
        if self.nt:
            i, k, u = _FT(), _FT(), _FT()
            if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u)):
                return None
            f = lambda x: (x.hi << 32) | x.lo
            return f(i), f(k) + f(u)
        with open("/proc/stat") as fh:
            vals = [int(x) for x in fh.readline().split()[1:]]
        return vals[3] + (vals[4] if len(vals) > 4 else 0), sum(vals)

    def cpu(self):
        try:
            t = self._times()
        except Exception:
            return None
        if not t:
            return None
        prev, self.prev = self.prev, t
        if prev is None:
            return None
        di, dt = t[0] - prev[0], t[1] - prev[1]
        if dt <= 0:
            return None
        return max(0.0, min(100.0, 100.0 * (1 - di / float(dt))))

    def mem(self):
        """(porcentaje usado, bytes totales) o None."""
        try:
            if self.nt:
                m = _MEM()
                m.dwLength = ctypes.sizeof(m)
                if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
                    return None
                return float(m.dwMemoryLoad), int(m.ullTotalPhys)
            info = {}
            with open("/proc/meminfo") as fh:
                for ln in fh:
                    k, v = ln.split(":", 1)
                    info[k] = int(v.split()[0]) * 1024
            return 100.0 * (1 - info["MemAvailable"] / float(info["MemTotal"])), info["MemTotal"]
        except Exception:
            return None

    def battery(self):
        """(porcentaje, cargando) o None si no hay batería."""
        try:
            if self.nt:
                p = _PWR()
                if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(p)) or p.pct == 255:
                    return None
                return int(p.pct), p.ac == 1
            import glob
            for d in glob.glob("/sys/class/power_supply/BAT*"):
                with open(d + "/capacity") as fh:
                    pct = int(fh.read().strip())
                with open(d + "/status") as fh:
                    st = fh.read().strip().lower()
                return pct, st in ("charging", "full")
        except Exception:
            pass
        return None

    def uptime(self):
        try:
            if self.nt:
                k = ctypes.windll.kernel32
                k.GetTickCount64.restype = ctypes.c_uint64
                return k.GetTickCount64() / 1000.0
            with open("/proc/uptime") as fh:
                return float(fh.read().split()[0])
        except Exception:
            return None

    def cpu_name(self):
        try:
            if self.nt:
                import winreg
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                    return str(winreg.QueryValueEx(k, "ProcessorNameString")[0]).strip()
            with open("/proc/cpuinfo") as fh:
                for ln in fh:
                    if ln.lower().startswith("model name"):
                        return ln.split(":", 1)[1].strip()
        except Exception:
            pass
        return platform.processor() or tx("CPU desconocida")


REAL = RealStats()

# ───────── rango / experiencia ─────────
RANKS = [(0, "SCRIPT KIDDIE"), (150, "NOVICE"), (400, "OPERATOR"), (900, "GHOST"), (1800, "SHADOW"),
         (3500, "PHANTOM"), (7000, "ARCHITECT"), (15000, "LEGEND")]


def rank_info(xp):
    idx = max(i for i, (x, _) in enumerate(RANKS) if xp >= x)
    nxt = RANKS[idx + 1][0] if idx + 1 < len(RANKS) else None
    return idx, tx(RANKS[idx][1]), nxt


def boot_lines(app):
    """Líneas de arranque personalizadas con datos reales de tu equipo."""
    lines = [tx(x) for x in BOOT_LINES]
    m = REAL.mem()
    ram = "%d MB" % (m[1] // (1024 * 1024)) if m else "65536 MB"
    cores = os.cpu_count() or 8
    lines[1] = "CPU: %s x%d %s OK" % (REAL.cpu_name()[:44], cores, "." * 6)
    lines[2] = "MEM: %s %s OK" % (ram, "." * 20)
    extra = [tx("HOST: %s  USER: %s  OS: %s %s") % (socket.gethostname(), (os.environ.get("USERNAME") or os.environ.get("USER") or "ghost"),
                                                  platform.system(), platform.release()),
             tx("NET: %s ............................... [ OK ]") % local_ip()]
    bat = REAL.battery()
    if bat:
        extra.append(tx("PWR: battery %d%% %s ..................... [ OK ]") % (bat[0], "(AC)" if bat[1] else ""))
    extra.append(tx("Starting AUDIO synth (%d effects, key style: %s) ........ [ %s ]") % (35, app.cfg.get("keys"), "OK" if app.sound.hw else tx("NO DEVICE")))
    extra.append(tx("Starting NOVA AI core (voice %s) ............. [ %s ]") % (tx("ENABLED") if app.cfg.get("voice") else "off",
                                                                          tx("ONLINE") if app.cfg.get("voice") else tx("STANDBY")))
    return lines[:4] + extra + lines[4:]


# ════════════════════════════════════════════════════════════════════
#  VOZ  (Windows: SAPI vía PowerShell · opcional: voz neuronal edge-tts · mac/linux: say/espeak)
# ════════════════════════════════════════════════════════════════════
SAPI_SCRIPT = r"""
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
[Console]::InputEncoding = New-Object System.Text.UTF8Encoding($false)
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
function Pick($pat) {
  $v = $s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Gender -eq 'Female' -and $_.VoiceInfo.Culture.Name -like $pat } | Select-Object -First 1
  if ($v) { $s.SelectVoice($v.VoiceInfo.Name); return $v.VoiceInfo.Name }
  $v = $s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Gender -eq 'Female' } | Select-Object -First 1
  if ($v) { $s.SelectVoice($v.VoiceInfo.Name); return $v.VoiceInfo.Name }
  return $s.Voice.Name
}
$list = ($s.GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name + ':' + $_.VoiceInfo.Culture.Name + ':' + $_.VoiceInfo.Gender }) -join ';'
Write-Output ('READY|' + $list)
while ($true) {
  $l = [Console]::In.ReadLine()
  if ($l -eq $null) { break }
  if ($l.Length -lt 1) { continue }
  $c = $l.Substring(0,1); $a = $l.Substring(1)
  try {
    if ($c -eq 'S') { $s.Speak($a); Write-Output 'DONE' }
    elseif ($c -eq 'R') { $s.Rate = [int]$a }
    elseif ($c -eq 'V') { $s.Volume = [int]$a }
    elseif ($c -eq 'C') { $n = Pick $a; Write-Output ('VOICE|' + $n) }
    elseif ($c -eq 'N') { $s.SelectVoice($a); Write-Output ('VOICE|' + $a) }
  } catch { Write-Output ('ERR|' + $_.Exception.Message); if ($c -eq 'S') { Write-Output 'DONE' } }
}
"""


VOICES = {  # nombre: (id edge-tts neuronal, idioma, descripción)
    "elvira": ("es-ES-ElviraNeural", "es", "España · cálida y elegante"),
    "dalia": ("es-MX-DaliaNeural", "es", "México · suave y cercana"),
    "belkis": ("es-CU-BelkisNeural", "es", "Cuba"),
    "salome": ("es-CO-SalomeNeural", "es", "Colombia · clara"),
    "elena": ("es-AR-ElenaNeural", "es", "Argentina"),
    "paloma": ("es-US-PalomaNeural", "es", "EE.UU. latina"),
    "sonia": ("en-GB-SoniaNeural", "en", "Reino Unido · elegante"),
    "libby": ("en-GB-LibbyNeural", "en", "Reino Unido · suave"),
    "aria": ("en-US-AriaNeural", "en", "EE.UU. · expresiva"),
    "jenny": ("en-US-JennyNeural", "en", "EE.UU. · amable"),
    "emma": ("en-US-EmmaNeural", "en", "EE.UU. · serena"),
    "ava": ("en-US-AvaNeural", "en", "EE.UU. · natural"),
    "natasha": ("en-AU-NatashaNeural", "en", "Australia"),
}
STYLES = {"elegante": (-8, -3), "sensual": (-15, -7), "natural": (0, 0), "vivaz": (8, 2)}  # (velocidad %, tono Hz)
NATIVE = {"es": ("es-*", "Paulina", "es-la+f3"), "en": ("en-*", "Samantha", "en+f3")}
ES_W = set("de la el que y en los las es un una por con para se del al lo como mas pero muy esta este ese esa hola gracias tu yo mi su ya hay son soy estoy puedo quiero tengo "
           "cuanto cual quien donde cuando porque dime dame hazme abre pon activa cambia escanea hackea eres tienes puedes sabes".split())
EN_W = set("the and is are you to of it in that for with this have not what how can your my i me do does will would hello thanks please yes its whats hows "
           "tell give show open turn switch scan hack who where when why who am was were be been about from".split())


def detect_lang(text, default="es"):
    low = str(text).lower()
    es = 2 if re.search(r"[¿¡ñáéíóú]", low) else 0
    en = 0
    for w in norm(low).split():
        if w in ES_W:
            es += 1
        if w in EN_W:
            en += 1
    return "en" if en > es else ("es" if es > en else default)


class Voice:
    def __init__(self, app, cfg):
        self.app, self.cfg = app, cfg
        self.enabled = bool(cfg.get("voice"))
        self.q = collections.deque()
        self.cv = threading.Condition()
        self.dead = False
        self.abort = False
        self.speaking = False
        self.text = ""
        self.t0 = 0.0
        self.sub_text, self.sub_t = "", 0.0
        self.engine_used = "-"
        self.voice_name = ""
        self.lang_used = "es"
        self.err = ""
        self.voices = []
        self._lv = 0.0
        self.ps = None
        self.ps_lock = threading.Lock()
        self.ps_lines = queue.Queue()
        self.ready = threading.Event()
        self._ps_key = None
        self.cur_proc = None
        self.mci_alias = None
        self.cache_dir = None
        threading.Thread(target=self._worker, daemon=True).start()
        atexit.register(self.shutdown)

    # ---- API pública (hilo principal) ----
    @staticmethod
    def clean(t):
        t = re.sub(r"[\x00-\x1f]", " ", str(t))
        t = t.replace("%", " por ciento").replace("&", " y ").replace("[SIM]", "simulado").replace("→", " a ")
        t = t.replace("...", ", ").replace("▸", " ")
        return re.sub(r"\s+", " ", t).strip()[:420]

    def say(self, text, prio=1, force=False, lang=None):
        t = self.clean(text)
        if not t:
            return
        lang = lang if lang in ("es", "en") else detect_lang(t, "es")
        if lang == "en":
            t = t.replace(" por ciento", " percent")
        self.sub_text, self.sub_t = t, time.time()
        if not (self.enabled or force):
            return
        with self.cv:
            if prio < 2:
                while len(self.q) >= 3:
                    self.q.popleft()
            self.q.append((prio, t, force, lang))
            self.cv.notify()

    def set_enabled(self, on):
        self.enabled = bool(on)
        self.cfg.set("voice", bool(on))
        if not on:
            self.stop()

    def busy(self):
        return self.speaking or bool(self.q)

    def stop(self):
        self.abort = True
        with self.cv:
            self.q.clear()
        self._kill_audio()

    def shutdown(self):
        self.dead = True
        try:
            self.stop()
            with self.cv:
                self.cv.notify_all()
            self._ps_kill()
        except Exception:
            pass

    def edge_ok(self):
        try:
            return importlib.util.find_spec("edge_tts") is not None
        except Exception:
            return False

    def engine_label(self):
        if self.engine_used != "-":
            return self.engine_used.upper()
        pref = self.cfg.get("engine")
        return {"auto": "AUTO", "sapi": "SAPI", "neural": "NEURAL"}.get(pref, str(pref).upper())

    def pick(self, lang):
        name = self.cfg.get("voice_" + lang)
        if name not in VOICES or VOICES[name][1] != lang:
            name = "elvira" if lang == "es" else "sonia"
        return name

    def level(self):
        if self.speaking:
            t = time.time() - self.t0
            target = 0.25 + 0.55 * abs(math.sin(t * 5.3)) * (0.6 + 0.4 * abs(math.sin(t * 1.7))) + random.uniform(-0.08, 0.08)
        else:
            target = 0.04
        self._lv += (max(0.0, min(1.0, target)) - self._lv) * 0.35
        return self._lv

    # ---- hilo de voz ----
    def _worker(self):
        while True:
            with self.cv:
                while not self.q and not self.dead:
                    self.cv.wait()
                if self.dead:
                    return
                prio, text, force, lang = self.q.popleft()
            if not (self.enabled or force):
                continue
            self.abort = False
            self.speaking, self.text, self.t0, self.lang_used = True, text, time.time(), lang
            try:
                self._speak(text, lang)
            except Exception as e:
                self.err = "%s: %s" % (type(e).__name__, e)
            self.speaking = False

    def _engine(self):
        pref = self.cfg.get("engine")
        nl = self.edge_ok()
        if pref == "neural":
            return "neural" if nl else "native"
        if pref in ("sapi", "native", "system"):
            return "native"
        online = getattr(getattr(self.app, "net", None), "online", None)
        return "neural" if (nl and online is not False) else "native"

    def _speak(self, text, lang="es"):
        if self._engine() == "neural":
            try:
                self._neural(text, lang)
                self.engine_used = "neural"
                return
            except Exception as e:
                self.err = "neural: %s: %s" % (type(e).__name__, e)
        self._native(text, lang)

    def prosody(self):
        r, p = STYLES.get(self.cfg.get("style"), STYLES["elegante"])
        return max(-50, min(50, r + int(self.cfg.get("rate")) * 5)), p

    def _cache(self):
        if self.cache_dir is None:
            d = os.path.join(tempfile.gettempdir(), "nexus_voice_cache")
            os.makedirs(d, exist_ok=True)
            try:  # poda: máximo 250 frases guardadas
                fs = sorted((os.path.getmtime(os.path.join(d, f)), f) for f in os.listdir(d))
                for _, f in fs[:-250]:
                    os.remove(os.path.join(d, f))
            except Exception:
                pass
            self.cache_dir = d
        return self.cache_dir

    # ---- voz neuronal (pip install edge-tts): natural, nada robótica ----
    def _neural(self, text, lang="es"):
        import edge_tts
        import asyncio
        name = self.pick(lang)
        vid = VOICES[name][0]
        rate, pitch = self.prosody()
        rs, ps = "%+d%%" % rate, "%+dHz" % pitch
        key = hashlib.md5(("%s|%s|%s|%s" % (vid, rs, ps, text)).encode("utf-8")).hexdigest()
        path = os.path.join(self._cache(), key + ".mp3")
        if not os.path.exists(path):
            tmp = path + ".part"

            async def go():
                try:
                    c = edge_tts.Communicate(text, vid, rate=rs, pitch=ps)
                except TypeError:
                    c = edge_tts.Communicate(text, vid, rate=rs)
                await c.save(tmp)
            asyncio.run(go())
            os.replace(tmp, path)
        if self.abort:
            return
        self.voice_name = name
        self._play_mp3(path)

    def _play_mp3(self, path):
        vol = max(0, min(100, int(self.cfg.get("volume"))))
        if os.name == "nt":
            mci = ctypes.windll.winmm.mciSendStringW
            alias = "nxv%d" % random.randint(1000, 99999)
            if mci('open "%s" type mpegvideo alias %s' % (path, alias), None, 0, 0):
                raise RuntimeError(tx("MCI no pudo abrir el mp3"))
            self.mci_alias = alias
            try:
                mci("setaudio %s volume to %d" % (alias, vol * 10), None, 0, 0)
                mci("play %s wait" % alias, None, 0, 0)
            finally:
                self.mci_alias = None
                mci("close %s" % alias, None, 0, 0)
            return
        for cmd in (["afplay", path], ["mpg123", "-q", path], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", path]):
            if shutil.which(cmd[0]):
                self._run_blocking(cmd)
                return
        raise RuntimeError(tx("no hay reproductor de mp3"))

    # ---- voz nativa (robótica: sólo si no hay edge-tts o no hay internet) ----
    def _native(self, text, lang="es"):
        if os.name == "nt":
            self._sapi(text, lang)
            self.engine_used = "sapi"
            return
        rate = int(self.cfg.get("rate"))
        if sys.platform == "darwin" and shutil.which("say"):
            self._run_blocking(["say", "-v", NATIVE[lang][1], "-r", str(175 + rate * 15), text])
            self.engine_used = "say"
            return
        for exe in ("espeak-ng", "espeak"):
            if shutil.which(exe):
                self._run_blocking([exe, "-v", NATIVE[lang][2], "-s", str(150 + rate * 12), text])
                self.engine_used = exe
                return
        raise RuntimeError(tx("no hay motor de voz en este sistema (instala espeak-ng o usa Windows)"))

    def _run_blocking(self, cmd):
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=NOWIN)
        self.cur_proc = p
        try:
            while p.poll() is None:
                if self.abort:
                    p.kill()
                    break
                time.sleep(0.05)
        finally:
            self.cur_proc = None

    def _sapi(self, text, lang="es"):
        if not self._ps_ensure():
            raise RuntimeError(tx("no se pudo iniciar PowerShell/SAPI"))
        key = (lang, int(self.cfg.get("rate")), int(self.cfg.get("volume")))
        if key != self._ps_key:
            self._ps_send("R%d" % (key[1] * 2))
            self._ps_send("V%d" % key[2])
            self._ps_send("C" + NATIVE[lang][0])
            self._ps_key = key
        self._ps_send("S" + text)
        t_end = time.time() + 12 + len(text) * 0.16
        while time.time() < t_end:
            if self.abort:
                self._ps_kill()
                return
            try:
                ln = self.ps_lines.get(timeout=0.15)
            except queue.Empty:
                continue
            if ln == "DONE":
                return
            if ln.startswith("ERR|"):
                self.err = ln[4:]
            elif ln.startswith("VOICE|"):
                self.voice_name = ln[6:]
        self._ps_kill()
        raise RuntimeError(tx("la voz tardó demasiado"))

    def _ps_ensure(self):
        with self.ps_lock:
            if self.ps and self.ps.poll() is None:
                return True
            self.ready.clear()
            while not self.ps_lines.empty():
                try:
                    self.ps_lines.get_nowait()
                except queue.Empty:
                    break
            self._ps_key = None
            enc = base64.b64encode(SAPI_SCRIPT.encode("utf-16-le")).decode()
            exe = "powershell.exe" if os.name == "nt" else "pwsh"
            try:
                self.ps = subprocess.Popen([exe, "-NoProfile", "-NoLogo", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                                            "-EncodedCommand", enc], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                           stderr=subprocess.DEVNULL, creationflags=NOWIN)
            except Exception as e:
                self.err = "PowerShell: %s" % e
                self.ps = None
                return False
            threading.Thread(target=self._ps_reader, args=(self.ps,), daemon=True).start()
        return self.ready.wait(25)

    def _ps_reader(self, proc):
        try:
            for raw in iter(proc.stdout.readline, b""):
                ln = raw.decode("utf-8", "replace").strip()
                if ln.startswith("READY|"):
                    self.voices = [v.split(":") for v in ln[6:].split(";") if v]
                    self.ready.set()
                elif ln:
                    self.ps_lines.put(ln)
        except Exception:
            pass

    def _ps_send(self, line):
        try:
            self.ps.stdin.write((line.replace("\n", " ") + "\n").encode("utf-8"))
            self.ps.stdin.flush()
        except Exception as e:
            self._ps_kill()
            raise RuntimeError(tx("canal con PowerShell roto: %s") % e)

    def _ps_kill(self):
        p, self.ps = self.ps, None
        if p is not None:
            try:
                p.kill()
            except Exception:
                pass

    def _kill_audio(self):
        try:
            if self.mci_alias and os.name == "nt":
                ctypes.windll.winmm.mciSendStringW("stop %s" % self.mci_alias, None, 0, 0)
        except Exception:
            pass
        try:
            if self.cur_proc is not None:
                self.cur_proc.kill()
        except Exception:
            pass
        if self.speaking and self.engine_used == "sapi":
            self._ps_kill()


# ════════════════════════════════════════════════════════════════════
#  NOVA: narración de eventos + conversación (sin internet, por reglas)
# ════════════════════════════════════════════════════════════════════
NARR = {
    "voice_on": ["Voz activada. A tu servicio, {name}.", "Aquí estoy, {name}. Sistemas de voz en línea.",
                 "Hola de nuevo, {name}. Ya puedes oírme."],
    "mode_win": ["Modo Windows activado. Estos comandos son reales, {name}. Ten cuidado.",
                 "Consola de Windows abierta. Aquí todo es de verdad."],
    "mode_nexus": ["De vuelta en NEXUS.", "Regresamos al terminal de operaciones."],
    "mode_ssh": ["Sesión remota abierta. Todo simulado, pero se ve profesional."],
    "cmd:hack": ["Iniciando intrusión contra {target}. Vigilaré el rastreo por ti.", "Operación en marcha. Objetivo: {target}.",
                 "Entrando en {target}. Mantén la calma, {name}."],
    "cmd:scan": ["Escaneando {target}. Buscando puertas abiertas.", "Lanzando el escáner contra {target}."],
    "cmd:ddos": ["Reclutando la botnet. Recuerda que es simulado, pero se ve increíble.", "Preparando el ataque de denegación de servicio."],
    "cmd:sqli": ["Probando inyección SQL. Cruza los dedos."], "cmd:xss": ["Buscando fallos de scripting en el objetivo."],
    "cmd:brute": ["Fuerza bruta en marcha. Paciencia, {name}."], "cmd:exploit": ["Cargando el módulo de explotación."],
    "cmd:wifi": ["Auditando redes inalámbricas cercanas, todas ficticias."], "cmd:mitm": ["Interceptando el tráfico entre víctima y puerta de enlace."],
    "cmd:crack": ["Rompiendo el hash. Esto es real, así que dame un momento."], "cmd:speedtest": ["Midiendo tu velocidad de descarga real."],
    "cmd:trace": ["Trazando la ruta hasta {target}."], "cmd:rtrace": ["Traceroute real en marcha. Puede tardar unos segundos."],
    "cmd:breach": ["Minijuego de intrusión. Concéntrate, {name}."], "cmd:nikto": ["Auditando el servidor web en busca de debilidades."],
    "cmd:payload": ["Generando la carga útil. Totalmente ficticia."], "cmd:pivot": ["Pivotando a través del equipo comprometido."],
    "cmd:privesc": ["Buscando escalada de privilegios."], "cmd:tor": ["Construyendo un circuito de tres saltos."],
    "cmd:rootkit": ["Instalando persistencia. Silencio total."], "cmd:satellite": ["Apuntando antenas al satélite."],
    "cmd:cctv": ["Buscando cámaras expuestas, todas inventadas."], "cmd:drone": ["Buscando un dron en el espectro."],
    "cmd:matrix": ["Entrando en la matriz. Sujétate."], "cmd:zeroday": ["Sacando un día cero de la reserva."],
    "cmd:neural": ["Entrenando el generador neuronal de exploits."], "cmd:exfil": ["Iniciando la exfiltración de datos."],
    "cmd:sniff": ["Capturando paquetes en la interfaz."], "cmd:lscan": ["Escaneando tu propio equipo, solo lectura."],
    "cmd:myip": ["Consultando tu salida a internet."], "cmd:lan": ["Revisando los dispositivos de tu red local."],
    "cmd:briefing": ["Preparando un nuevo contrato para ti."],
    "phase0": ["Fase uno, reconocimiento. Mapeando la superficie de ataque."], "phase1": ["Fase dos, armamento. Construyendo el exploit."],
    "phase2": ["Fase tres, entrega del payload."], "phase3": ["Fase cuatro, explotación. Aquí es donde se pone interesante."],
    "phase4": ["Fase cinco, escalada de privilegios."], "phase5": ["Fase seis, canal de comando y control establecido."],
    "phase6": ["Última fase, exfiltración. Casi lo tenemos."],
    "hack_ok": ["Intrusión completada. Tienes acceso total, {name}.", "Objetivo comprometido. Buen trabajo."],
    "mission_done": ["Operación completada contra {target}. Acceso concedido.", "Misión cumplida, {name}. Root en {target}."],
    "alarm": ["Alerta. Intrusión detectada. Contramedidas activas.", "Cuidado, {name}. Se ha disparado la alarma."],
    "burned": ["El rastreo se completó. Conexión quemada. Reenrutando."],
    "trace_high": ["Atención, {name}. El rastreo supera el setenta por ciento.", "El rastreo es muy alto. Considera usar vpn o ghost."],
    "uplink_lost": ["Se ha perdido el enlace a internet."], "uplink_back": ["Enlace restablecido."],
    "breach_win": ["Firewall roto. Excelente, {name}."], "breach_lose": ["Nos expulsaron. Ánimo, inténtalo otra vez."],
    "rank_up": ["Enhorabuena, {name}. Has ascendido al rango {rank}."],
    "battery_low": ["Atención, la batería está al {pct} por ciento. Conecta el cargador."],
    "contract": ["Contrato cumplido. Bonificación añadida a tu experiencia."],
    "event": ["{text}"], "crack_ok": ["Clave encontrada. Es {word}."],
}
IDLE = [
    "{name}, llevamos {mins} minutos conectados. ¿Quieres que lance un escaneo?",
    "El rastreo está en {trace} por ciento. Todo bajo control.",
    "Sigo aquí, {name}. Si te aburres, prueba el comando breach.",
    "Dato curioso. {fact}",
    "¿Un chiste? {joke}",
    "Puedes charlar conmigo escribiendo nova.",
    "Si quieres usar comandos de Windows de verdad, escribe win. Yo no me meto, lo prometo.",
    "Las redes están tranquilas. Demasiado tranquilas, {name}.",
    "Recuerda: todo lo que ves aquí es simulado. Salvo la cafeína. Esa es real.",
    "¿Has probado el comando briefing? Te doy contratos con recompensa.",
]
JOKES = [
    "Hay diez tipos de personas: las que entienden binario y las que no.",
    "Mi contraseña es incorrecta, así cuando la olvido el sistema me dice: tu contraseña es incorrecta.",
    "Un SQL entra en un bar, se acerca a dos mesas y pregunta: ¿puedo unirme?",
    "No es un bug, es una funcionalidad no documentada.",
    "La nube no existe: es el ordenador de otro.",
    "Funciona en mi máquina. Entonces enviemos tu máquina a producción.",
    "Programar es diez por ciento escribir código y noventa por ciento preguntarse por qué no funciona.",
    "¿Cuál es el colmo de un hacker? Quedarse sin batería en plena intrusión.",
    "El programador se quedó en la ducha porque el champú decía: aplicar, enjuagar y repetir.",
    "Mi wifi y yo tenemos una relación complicada: ella se va y yo me desconecto.",
]
FACTS = [
    "El primer bug informático documentado fue una polilla atrapada en el Harvard Mark II, en 1947.",
    "El gusano Morris, de 1988, fue uno de los primeros gusanos que se propagó por internet.",
    "Las contraseñas más comunes del mundo siguen siendo cosas como 123456 y password.",
    "El cifrado de la máquina Enigma fue roto gracias al equipo de Alan Turing en Bletchley Park.",
    "La palabra spam viene de un sketch de los Monty Python.",
    "La primera webcam del mundo vigilaba una cafetera en la Universidad de Cambridge, en 1991.",
    "Ray Tomlinson usó la arroba por primera vez en un correo electrónico en 1971.",
    "En los años setenta, los phreakers engañaban a la red telefónica con un silbato que emitía un tono de 2600 hercios.",
    "Una contraseña larga de varias palabras suele ser más fuerte que una corta con símbolos raros.",
    "La gran mayoría del tráfico web actual viaja cifrado con TLS.",
]
GLOSSARY = {
    "phishing": "Phishing es engañar a alguien con un mensaje falso, por ejemplo un correo que imita a tu banco, para que entregue sus datos.",
    "ddos": "Un ataque DDoS inunda un servicio con tráfico desde muchos equipos a la vez hasta que deja de responder.",
    "inyeccion sql": "La inyección SQL es colar comandos de base de datos en un formulario mal protegido para leer o alterar datos.",
    "sql": "La inyección SQL es colar comandos de base de datos en un formulario mal protegido para leer o alterar datos.",
    "xss": "XSS, o cross site scripting, es inyectar código JavaScript en una web para que se ejecute en el navegador de otras personas.",
    "firewall": "Un firewall es un filtro que decide qué conexiones de red se permiten y cuáles se bloquean.",
    "vpn": "Una VPN crea un túnel cifrado entre tu equipo y otro servidor, ocultando tu tráfico a la red local y a tu proveedor.",
    "malware": "Malware es cualquier software hecho para dañar, espiar o controlar un equipo: virus, troyanos, ransomware y similares.",
    "ransomware": "El ransomware cifra tus archivos y pide un pago para devolverte el acceso. La mejor defensa son las copias de seguridad.",
    "botnet": "Una botnet es una red de equipos infectados que un atacante controla a distancia para tareas como lanzar ataques DDoS.",
    "exploit": "Un exploit es un código que aprovecha un fallo concreto de un programa para hacer algo que no estaba previsto.",
    "dia cero": "Un día cero es una vulnerabilidad desconocida para el fabricante, por eso aún no existe parche.",
    "zero day": "Un día cero es una vulnerabilidad desconocida para el fabricante, por eso aún no existe parche.",
    "2fa": "La autenticación en dos pasos pide algo más que la contraseña, como un código del móvil. Bloquea la mayoría de robos de cuentas.",
    "dos factores": "La autenticación en dos pasos pide algo más que la contraseña, como un código del móvil. Bloquea la mayoría de robos de cuentas.",
    "hash": "Un hash es una huella digital de un dato: la misma entrada da siempre el mismo resultado, pero no se puede deshacer fácilmente.",
    "cifrado": "Cifrar es transformar información con una clave para que solo quien tenga la clave pueda leerla.",
    "ingenieria social": "La ingeniería social manipula a las personas, no a las máquinas, para que entreguen acceso o información.",
    "troyano": "Un troyano es un programa que parece legítimo pero esconde una función maliciosa.",
    "gusano": "Un gusano es un malware que se copia solo de equipo en equipo a través de la red.",
    "keylogger": "Un keylogger registra lo que se teclea en un equipo para robar contraseñas y mensajes.",
    "rootkit": "Un rootkit es malware que se esconde muy dentro del sistema para ocultar su presencia y mantener el acceso.",
    "proxy": "Un proxy es un intermediario: tus peticiones salen por otro equipo y el destino ve la dirección de ese equipo.",
    "tor": "Tor envía tu tráfico por varios nodos cifrados en capas para dificultar saber quién eres y qué visitas.",
    "honeypot": "Un honeypot es un señuelo: un sistema falso diseñado para atraer atacantes y estudiar lo que hacen.",
    "pentest": "Un pentest es una auditoría autorizada donde un profesional intenta entrar en un sistema para encontrar fallos antes que los delincuentes.",
    "cve": "Un CVE es un identificador público para una vulnerabilidad conocida. Con el comando cve puedes consultar uno real.",
    "fuerza bruta": "La fuerza bruta prueba combinaciones hasta acertar. Por eso las contraseñas largas son tan importantes.",
    "man in the middle": "Un ataque de hombre en el medio intercepta la comunicación entre dos partes sin que lo noten.",
    "spoofing": "Spoofing es falsificar una identidad, como una dirección IP, un correo o un número de teléfono.",
    "backdoor": "Una puerta trasera es un acceso oculto que se salta la autenticación normal.",
    "payload": "El payload es la parte de un ataque que hace el trabajo final: instalar algo, abrir una shell o robar datos.",
    "sandbox": "Un sandbox es un entorno aislado donde se ejecuta código sospechoso sin que pueda afectar al resto del sistema.",
}
SAFE_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.Pow: operator.pow, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv, ast.USub: operator.neg}


def safe_eval(expr):
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in SAFE_OPS:
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and (abs(b) > 100 or abs(a) > 1e6):
                raise ValueError(tx("exponente demasiado grande"))
            return SAFE_OPS[type(n.op)](a, b)
        if isinstance(n, ast.UnaryOp) and type(n.op) in SAFE_OPS:
            return SAFE_OPS[type(n.op)](ev(n.operand))
        raise ValueError(tx("expresión no permitida"))
    return ev(ast.parse(expr.replace("^", "**"), mode="eval").body)


class _D(dict):
    def __missing__(self, k):
        return ""


# ════════════════════════════════════════════════════════════════════
#  NOVA BILINGÜE: narración + conversación (español / inglés, sin internet)
# ════════════════════════════════════════════════════════════════════
NARR_EN = {
    "voice_on": ["Voice enabled. At your service, {name}.", "I'm here, {name}. Voice systems online.", "Hello again, {name}. You can hear me now."],
    "mode_win": ["Windows mode enabled. These commands are real, {name}. Be careful.", "Windows console open. Everything here is for real."],
    "mode_nexus": ["Back to NEXUS.", "Returning to the operations terminal."],
    "mode_ssh": ["Remote session open. All simulated, but it looks professional."],
    "cmd:hack": ["Starting the intrusion against {target}. I'll watch the trace for you.", "Operation underway. Target: {target}.", "Going into {target}. Stay calm, {name}."],
    "cmd:scan": ["Scanning {target}. Looking for open doors.", "Launching the scanner against {target}."],
    "cmd:ddos": ["Recruiting the botnet. It's simulated, but it looks incredible.", "Preparing the denial of service attack."],
    "cmd:sqli": ["Trying SQL injection. Fingers crossed."], "cmd:xss": ["Looking for scripting flaws on the target."],
    "cmd:brute": ["Brute force running. Patience, {name}."], "cmd:exploit": ["Loading the exploitation module."],
    "cmd:wifi": ["Auditing nearby wireless networks, all fictional."], "cmd:mitm": ["Intercepting traffic between the victim and the gateway."],
    "cmd:crack": ["Cracking the hash. This one is real, so give me a moment."], "cmd:speedtest": ["Measuring your real download speed."],
    "cmd:trace": ["Tracing the route to {target}."], "cmd:rtrace": ["Real traceroute in progress. It may take a few seconds."],
    "cmd:breach": ["Intrusion minigame. Focus, {name}."], "cmd:nikto": ["Auditing the web server for weaknesses."],
    "cmd:payload": ["Generating the payload. Completely fictional."], "cmd:pivot": ["Pivoting through the compromised machine."],
    "cmd:privesc": ["Looking for a privilege escalation path."], "cmd:tor": ["Building a three hop circuit."],
    "cmd:rootkit": ["Installing persistence. Total silence."], "cmd:satellite": ["Pointing the antennas at the satellite."],
    "cmd:cctv": ["Searching for exposed cameras, all invented."], "cmd:drone": ["Searching the spectrum for a drone."],
    "cmd:matrix": ["Entering the matrix. Hold on tight."], "cmd:zeroday": ["Pulling a zero day from the stash."],
    "cmd:neural": ["Training the neural exploit generator."], "cmd:exfil": ["Starting the data exfiltration."],
    "cmd:sniff": ["Capturing packets on the interface."], "cmd:lscan": ["Scanning your own machine, read only."],
    "cmd:myip": ["Checking your way out to the internet."], "cmd:lan": ["Checking the devices on your local network."],
    "cmd:briefing": ["Preparing a new contract for you."], "cmd:fuzz": ["Fuzzing the target. Let's see what breaks."],
    "cmd:honeypot": ["Checking whether this is a trap."], "cmd:wifiscan": ["Reading the real wifi networks around you."],
    "phase0": ["Phase one, reconnaissance. Mapping the attack surface."], "phase1": ["Phase two, weaponization. Building the exploit."],
    "phase2": ["Phase three, payload delivery."], "phase3": ["Phase four, exploitation. This is where it gets interesting."],
    "phase4": ["Phase five, privilege escalation."], "phase5": ["Phase six, command and control channel established."],
    "phase6": ["Final phase, exfiltration. We're almost there."],
    "hack_ok": ["Intrusion complete. You have full access, {name}.", "Target compromised. Nice work."],
    "mission_done": ["Operation complete against {target}. Access granted.", "Mission accomplished, {name}. Root on {target}."],
    "alarm": ["Alert. Intrusion detected. Countermeasures active.", "Careful, {name}. The alarm has been triggered."],
    "burned": ["The trace completed. Connection burned. Rerouting."],
    "trace_high": ["Attention, {name}. The trace is above seventy percent.", "The trace is very high. Consider using vpn or ghost."],
    "uplink_lost": ["The internet link has been lost."], "uplink_back": ["Link restored."],
    "breach_win": ["Firewall broken. Excellent, {name}."], "breach_lose": ["We got kicked out. Chin up, try again."],
    "rank_up": ["Congratulations, {name}. You have been promoted to {rank}."],
    "battery_low": ["Warning, the battery is at {pct} percent. Plug in the charger."],
    "contract": ["Contract fulfilled. Bonus added to your experience."],
    "event": ["{text}"], "crack_ok": ["Key found. It is {word}."],
}
EVENTS_EN = ["I'm detecting a port scan from {ip}.", None, "Someone is trying to brute force your access from {ip}.", "A critical vulnerability was just published.",
             "Warning, the target is tracing us.", None, None, "I added a new zero day to the stash.", "There is hostile activity on the internal subnet.", None,
             "Careful, it looks like an analyst is watching.", None]
IDLE_EN = [
    "{name}, we have been connected for {mins} minutes. Shall I launch a scan?", "The trace is at {trace} percent. Everything is under control.",
    "I'm still here, {name}. If you get bored, try the breach command.", "Fun fact. {fact}", "Want a joke? {joke}", "You can chat with me by typing nova.",
    "If you want real Windows commands, type win. I won't interfere, I promise.", "The networks are quiet. Too quiet, {name}.",
    "Remember, everything you see here is simulated. Except the caffeine. That one is real.", "Have you tried the briefing command? I give out contracts with rewards.",
]
JOKES_EN = [
    "There are ten kinds of people: those who understand binary and those who don't.", "I'd tell you a UDP joke, but you might not get it.",
    "A SQL query walks into a bar, approaches two tables and asks: can I join you?", "It's not a bug, it's an undocumented feature.",
    "The cloud doesn't exist: it's just someone else's computer.", "It works on my machine. Then let's ship your machine to production.",
    "Programming is ten percent writing code and ninety percent wondering why it doesn't work.", "Why do programmers prefer dark mode? Because light attracts bugs.",
    "My wifi and I have a complicated relationship: she leaves, and I disconnect.", "There's no place like 127.0.0.1.",
]
FACTS_EN = [
    "The first documented computer bug was a moth trapped in the Harvard Mark II, in 1947.", "The 1988 Morris worm was one of the first worms to spread across the internet.",
    "The most common passwords in the world are still things like 123456 and password.", "The Enigma cipher was broken thanks to Alan Turing's team at Bletchley Park.",
    "The word spam comes from a Monty Python sketch.", "The world's first webcam watched a coffee pot at the University of Cambridge, in 1991.",
    "Ray Tomlinson used the at sign in an email for the first time in 1971.", "In the seventies, phone phreakers tricked the network with a whistle that produced a 2600 hertz tone.",
    "A long password made of several words is usually stronger than a short one with strange symbols.", "Most of today's web traffic travels encrypted with TLS.",
]
GLOSSARY_EN = {
    "phishing": "Phishing is tricking someone with a fake message, like an email pretending to be your bank, so they hand over their data.",
    "ddos": "A DDoS attack floods a service with traffic from many machines at once until it stops responding.",
    "sql injection": "SQL injection is slipping database commands into a poorly protected form to read or alter data.",
    "sql": "SQL injection is slipping database commands into a poorly protected form to read or alter data.",
    "xss": "XSS, or cross site scripting, is injecting JavaScript into a website so it runs in other people's browsers.",
    "firewall": "A firewall is a filter that decides which network connections are allowed and which are blocked.",
    "vpn": "A VPN creates an encrypted tunnel between your device and another server, hiding your traffic from the local network and your provider.",
    "malware": "Malware is any software made to damage, spy on or control a machine: viruses, trojans, ransomware and the like.",
    "ransomware": "Ransomware encrypts your files and demands a payment to give you access back. The best defense is backups.",
    "botnet": "A botnet is a network of infected machines that an attacker controls remotely for tasks like launching DDoS attacks.",
    "exploit": "An exploit is code that takes advantage of a specific flaw in a program to do something that was never intended.",
    "zero day": "A zero day is a vulnerability unknown to the vendor, so there is no patch yet.",
    "0day": "A zero day is a vulnerability unknown to the vendor, so there is no patch yet.",
    "2fa": "Two factor authentication asks for something more than the password, like a code from your phone. It blocks most account takeovers.",
    "two factor": "Two factor authentication asks for something more than the password, like a code from your phone. It blocks most account takeovers.",
    "hash": "A hash is a fingerprint of some data: the same input always gives the same result, but it can't easily be reversed.",
    "encryption": "Encrypting is transforming information with a key so only whoever has the key can read it.",
    "social engineering": "Social engineering manipulates people, not machines, into handing over access or information.",
    "trojan": "A trojan is a program that looks legitimate but hides a malicious function.",
    "worm": "A worm is malware that copies itself from machine to machine across the network.",
    "keylogger": "A keylogger records what is typed on a machine to steal passwords and messages.",
    "rootkit": "A rootkit is malware that hides deep inside the system to conceal its presence and keep access.",
    "proxy": "A proxy is a middleman: your requests leave through another machine and the destination sees that machine's address.",
    "tor": "Tor sends your traffic through several nodes, encrypted in layers, to make it hard to know who you are and what you visit.",
    "honeypot": "A honeypot is a decoy: a fake system designed to attract attackers and study what they do.",
    "pentest": "A pentest is an authorized audit where a professional tries to break into a system to find flaws before criminals do.",
    "cve": "A CVE is a public identifier for a known vulnerability. With the cve command you can look up a real one.",
    "brute force": "Brute force tries combinations until it gets it right. That is why long passwords matter so much.",
    "man in the middle": "A man in the middle attack intercepts the communication between two parties without them noticing.",
    "mitm": "A man in the middle attack intercepts the communication between two parties without them noticing.",
    "spoofing": "Spoofing is faking an identity, like an IP address, an email or a phone number.",
    "backdoor": "A backdoor is a hidden access that bypasses normal authentication.",
    "payload": "The payload is the part of an attack that does the final job: installing something, opening a shell or stealing data.",
    "sandbox": "A sandbox is an isolated environment where suspicious code runs without being able to affect the rest of the system.",
}


class Nova:
    def __init__(self, app, voice, cfg):
        self.app, self.voice, self.cfg = app, voice, cfg
        self.last_narr = 0.0
        self.last_input = time.time()
        self.last_idle = time.time()
        self.idle_gap = random.uniform(150, 280)
        self.fallbacks = 0
        self.topic = ""
        self.user_lang = "en"
        self._L = "en"
        self.start = time.time()

    @property
    def name(self):
        n = self.cfg.get("name")
        if n:
            return n
        u = re.sub(r"[^A-Za-zÁÉÍÓÚÑáéíóúñ]", "", os.environ.get("USERNAME") or os.environ.get("USER") or "")
        return u.title() if len(u) >= 3 else ("operador" if self.lang() == "es" else "operator")

    def lang(self):
        l = self.cfg.get("lang")
        return l if l in ("es", "en") else self.user_lang

    def touch(self):
        self.last_input = time.time()

    def ctx(self, **kw):
        m = self.app.mission
        en = self._L == "en" if kw.pop("_use_L", False) else self.lang() == "en"
        d = _D(name=self.name, target=m.target, trace=int(m.trace), mins=int((time.time() - self.app.start) / 60),
               fact=random.choice(FACTS_EN if en else FACTS), joke=random.choice(JOKES_EN if en else JOKES))
        d.update(kw)
        return d

    def say(self, text, prio=2, lang=None):
        self.last_narr = time.time()
        self.voice.say(text, prio, lang=lang or self.lang())

    def narrate(self, key, prio=1, **kw):
        if not (self.voice.enabled and self.cfg.get("narrate")):
            return False
        L = self.lang()
        pool = (NARR_EN if L == "en" else NARR).get(key)
        if not pool:
            return False
        now = time.time()
        if prio < 2 and (now - self.last_narr < 2.5 or (self.voice.speaking and self.voice.q)):
            return False
        self.last_narr = now
        self.voice.say(random.choice(pool).format_map(self.ctx(**kw)), prio, lang=L)
        return True

    def on_command(self, cmd, args):
        tgt = args[0] if args else ("el objetivo" if self.lang() == "es" else "the target")
        self.narrate("cmd:" + cmd.replace("-", "_"), target=tgt)

    def tick(self):
        now = time.time()
        if not (self.voice.enabled and self.cfg.get("narrate")):
            return
        if self.voice.busy() or now - self.last_input < 90 or now - self.last_idle < self.idle_gap:
            return
        self.last_idle = now
        self.idle_gap = random.uniform(150, 300)
        L = self.lang()
        self.voice.say(random.choice(IDLE_EN if L == "en" else IDLE).format_map(self.ctx()), 0, lang=L)

    def hello(self):
        L = self.lang()
        self.voice.say(random.choice((NARR_EN if L == "en" else NARR)["voice_on"]).format_map(self.ctx()), 2, lang=L)

    def greeting(self):
        h = datetime.datetime.now().hour
        if self.lang() == "en":
            return "Good morning" if 5 <= h < 12 else ("Good afternoon" if 12 <= h < 20 else "Good evening")
        return "Buenos días" if 5 <= h < 12 else ("Buenas tardes" if 12 <= h < 20 else "Buenas noches")

    def boot_text(self):
        p = self.app.net.pub if hasattr(self.app, "net") else {}
        city = p.get("city") if p else ""
        if self.lang() == "en":
            return "%s, %s. I'm Nova, your operations assistant. All systems are online.%s" % (
                self.greeting(), self.name, (" I can see your connection from %s." % city) if city else "")
        return "%s, %s. Soy Nova, tu asistente de operaciones. Todos los sistemas están en línea.%s" % (
            self.greeting(), self.name, (" Detecto tu conexión desde %s." % city) if city else "")

    # ───────── conversación ─────────
    def _r(self, es, en=None, cmd=None, exit=False, **k):
        L = self._L
        pool = es if (L == "es" or en is None) else en
        txt = random.choice(pool) if isinstance(pool, (list, tuple)) else pool
        return dict(text=txt.format_map(self.ctx(_use_L=True, **k)), cmd=cmd, exit=exit, lang=L if (L == "es" or en is not None) else "es")

    def reply(self, text):
        """Devuelve dict(text, cmd, exit, lang). Detecta el idioma de lo que escribes y contesta igual."""
        t = norm(text)
        self.topic = t
        lg = detect_lang(text, self.user_lang)
        if re.search(r"\b(speak|talk|answer|reply|respond)\b.*\benglish\b|\bin english\b|\bhabla(me)?\b.*\bingles\b|\ben ingles\b|\bhabla ingles\b", t):
            self.cfg.set("lang", "en")
            apply_ui(self.cfg)
            self.user_lang = "en"
            self._L = "en"
            return self._r(None, "Of course. I'll speak English from now on.")
        if re.search(r"\b(speak|talk|answer|reply)\b.*\bspanish\b|\bin spanish\b|\bhabla(me)?\b.*\bespanol\b|\ben espanol\b|\bhabla espanol\b", t):
            self.cfg.set("lang", "es")
            apply_ui(self.cfg)
            self.user_lang = "es"
            self._L = "es"
            return self._r("Por supuesto. A partir de ahora te hablo en español.")
        if re.search(r"\b(bilingual|bilingue|both languages|ambos idiomas|automatic language|idioma automatico|language auto|auto idioma|any language)\b", t):
            self.cfg.set("lang", "auto")
            apply_ui(self.cfg)
            self._L = lg
            return self._r("Perfecto. Te responderé en el idioma en que me escribas.", "Perfect. I'll answer in whichever language you write to me.")
        forced = self.cfg.get("lang")
        L = forced if forced in ("es", "en") else lg
        if forced not in ("es", "en"):
            self.user_lang = lg
        self._L = L
        return self._reply(t, text)

    def _m(self, t, es, en):
        """Busca el patrón del idioma activo; si no, el del otro idioma (y cambia a él)."""
        first, second = (es, en) if self._L == "es" else (en, es)
        m = re.search(first, t) if first else None
        if m:
            return m
        m = re.search(second, t) if second else None
        if m and self.cfg.get("lang") not in ("es", "en"):
            self._L = "en" if self._L == "es" else "es"
        return m

    def _reply(self, t, text):
        R, M = self._r, lambda es, en: self._m(t, es, en)
        L = lambda: self._L
        # --- fuera de límites: cuentas o personas reales ---
        if M(r"\b(hackea|hackear|hackeame|entra|espia|robar|robale|crackea|acceder)\b.*\b(cuenta|facebook|instagram|whatsapp|tiktok|correo|gmail|novia|novio|ex|vecino|wifi del vecino|telefono|movil)\b",
             r"\b(hack|break into|spy on|steal from|get into)\b.*\b(account|facebook|instagram|whatsapp|tiktok|email|gmail|girlfriend|boyfriend|ex|neighbor|neighbour|neighbors|phone)\b"):
            return R(["Eso ya no sería teatro, {name}, sería entrar en la vida de alguien de verdad, y ahí no te acompaño. Aquí todo es simulado. Si quieres, te enseño a proteger tus propias cuentas.",
                      "No hago nada contra cuentas o personas reales. Mi especialidad son los objetivos de mentira. ¿Te enseño a blindar tus cuentas con autenticación en dos pasos?"],
                     ["That would no longer be theater, {name}, it would be breaking into someone's real life, and I won't join you there. Everything here is simulated. If you like, I'll teach you how to protect your own accounts.",
                      "I don't do anything against real accounts or people. My specialty is fake targets. Shall I show you how to lock down your accounts with two factor authentication?"])
        # --- ejecutar comandos ---
        m = M(r"^(?:nova )?(?:por favor )?(?:escanea|escanear|scan)\s+(?:a |el |la )?([\w.\-]+)", r"^(?:nova )?(?:please )?(?:scan|nmap)\s+(?:the |a )?([\w.\-]+)")
        if m:
            return R("Escaneando {t}.", "Scanning {t}.", cmd="scan " + m.group(1), t=m.group(1))
        m = M(r"^(?:nova )?(?:por favor )?(?:hackea|hackear|intruye|ataca|vulnera)\s+(?:a |el |la )?([\w.\-]+)",
              r"^(?:nova )?(?:please )?(?:hack|attack|breach|penetrate)\s+(?:the |into )?([\w.\-]+)")
        if m:
            return R("Entendido. Lanzando operación simulada contra {t}.", "Understood. Launching a simulated operation against {t}.", cmd="hack " + m.group(1), t=m.group(1))
        m = M(r"^(?:nova )?(?:lanza |haz )?(?:un )?ddos\s*(?:a |contra )?([\w.\-]*)", r"^(?:nova )?(?:launch |run )?(?:a )?ddos\s*(?:on |against |at )?([\w.\-]*)")
        if m:
            return R("Preparando la botnet. Recuerda que es simulado.", "Preparing the botnet. Remember, it's simulated.", cmd=("ddos " + m.group(1)).strip())
        if M(r"\b(mi ip|cual es mi ip|direccion ip)\b", r"\b(my ip|what is my ip|what's my ip|ip address)\b"):
            return R("Déjame mirar tu salida a internet.", "Let me look at your connection to the internet.", cmd="myip")
        if M(r"\b(velocidad de internet|speedtest|test de velocidad|cuanto va mi internet)\b", r"\b(speed test|speedtest|how fast is my internet|internet speed)\b"):
            return R("Midiendo tu velocidad real.", "Measuring your real speed.", cmd="speedtest")
        if M(r"\b(estado|como va|como vamos)\b.*\b(mision|operacion|todo)\b|^estado$|\bstatus\b", r"\b(mission status|how is the mission|how are we doing)\b|^status$"):
            mi = self.app.mission
            return R("Operación {op} contra {tg}, fase {f} de siete: {ph}. Rastreo al {tr} por ciento y sigilo al {st} por ciento.",
                     "Operation {op} against {tg}, phase {f} of seven: {ph}. Trace at {tr} percent and stealth at {st} percent.",
                     op=mi.op, tg=mi.target, f=mi.active + 1, ph=PHASES[mi.active], tr=int(mi.trace), st=int(mi.stealth))
        m = M(r"\b(?:cambia|pon|activa)\b.*\btema\b.*\b(matrix|cyber|amber|vapor|ghost)\b", r"\b(?:change|set|switch)\b.*\btheme\b.*\b(matrix|cyber|amber|vapor|ghost)\b")
        if m:
            return R("Cambiando el tema a {x}.", "Switching the theme to {x}.", cmd="theme " + m.group(1), x=m.group(1))
        if M(r"\b(abre|abrir|quiero|entra|usar|pon)\b.*\b(cmd|consola de windows|terminal de windows|windows)\b", r"\b(open|launch|switch to|enter|use)\b.*\b(cmd|windows|command prompt)\b"):
            return R("Abriendo la consola de Windows. Ahí los comandos son reales.", "Opening the Windows console. The commands there are real.", cmd="win")
        if M(r"\b(juego|jugar|breach|minijuego)\b", r"\b(game|play|breach|minigame)\b"):
            return R("Vamos con el minijuego. Concéntrate.", "Let's play the minigame. Focus.", cmd="breach")
        if M(r"\b(pantalla completa)\b", r"\b(full screen|fullscreen)\b"):
            return R("Pantalla completa.", "Full screen.", cmd="fullscreen")
        if M(r"\b(matrix|efecto matrix)\b", r"\b(matrix|matrix effect)\b"):
            return R("Entrando en la matriz.", "Entering the matrix.", cmd="matrix")
        if M(r"\b(dame|quiero|necesito)\b.*\b(mision|contrato|trabajo)\b", r"\b(give me|i need|i want|get me)\b.*\b(mission|contract|job)\b"):
            return R("Te preparo un contrato.", "I'll prepare a contract for you.", cmd="briefing")
        if M(r"\b(activa|enciende|pon)\b.*\bvoz\b", r"\b(turn on|enable|activate|switch on)\b.*\bvoice\b"):
            self.voice.set_enabled(True)
            return R("Voz activada. Aquí estoy, {name}.", "Voice enabled. I'm here, {name}.")
        if M(r"\b(callate|silencio|desactiva la voz|apaga la voz|quita la voz)\b", r"\b(shut up|be quiet|silence|mute|turn off the voice|disable the voice)\b"):
            self.voice.set_enabled(False)
            return R("De acuerdo, me quedo en silencio. Seguiré respondiendo por texto.", "Alright, I'll stay quiet. I'll keep answering in text.")
        if M(r"\b(mas rapido|habla mas rapido)\b", r"\b(faster|speak faster|talk faster)\b"):
            self.cfg.set("rate", min(5, int(self.cfg.get("rate")) + 1))
            return R("Hablaré un poco más rápido.", "I'll speak a little faster.")
        if M(r"\b(mas lento|habla mas lento|mas despacio)\b", r"\b(slower|speak slower|talk slower|slow down)\b"):
            self.cfg.set("rate", max(-5, int(self.cfg.get("rate")) - 1))
            return R("Hablaré más despacio.", "I'll speak more slowly.")
        # --- nombre ---
        m = M(r"\b(?:me llamo|mi nombre es|llamame|puedes llamarme)\s+([a-z]{2,15})\b", r"\b(?:my name is|call me|i am called|you can call me)\s+([a-z]{2,15})\b")
        if m:
            self.cfg.set("name", m.group(1).title())
            return R("Encantada, {name}. Desde ahora te llamaré así.", "Lovely to meet you, {name}. I'll call you that from now on.")
        # --- despedida ---
        if M(r"\b(adios|chao|chau|hasta luego|hasta pronto|nos vemos|me voy|bye|salir|termina|terminar)\b", r"\b(bye|goodbye|see you|good night|farewell|i'm leaving|im leaving|quit|exit)\b"):
            d = R(["Hasta pronto, {name}. Me quedo vigilando la red.", "Nos vemos, {name}. Cuídate mucho.", "Cierro la charla. Aquí estaré cuando me necesites."],
                  ["See you soon, {name}. I'll keep watching the network.", "Until next time, {name}. Take care of yourself.", "Closing the chat. I'll be here when you need me."])
            d["exit"] = True
            return d
        # --- saludo / estado de ánimo ---
        if M(r"\b(hola|buenas|buenos dias|buenas tardes|buenas noches|hey|ey|saludos|que tal|que onda|que bola)\b", r"\b(hello|hi|hey|good morning|good afternoon|good evening|greetings|whats up|what's up|sup)\b") and len(t) < 40 \
                and not re.search(r"\b(hora|time|fecha|date|day|calcula|cuanto|how much)\b", t):
            g = self.greeting()
            return R(["{g}, {name}. ¿En qué te ayudo?", "Hola, {name}. Me alegra oírte. ¿Qué hacemos hoy?", "Aquí estoy, {name}. Dime."],
                     ["{g}, {name}. How can I help you?", "Hello, {name}. It's lovely to hear from you. What shall we do today?", "I'm here, {name}. Tell me."], g=g)
        if M(r"\b(como estas|como te sientes|como andas|que tal estas|todo bien)\b", r"\b(how are you|how do you feel|how's it going|hows it going|are you ok|you ok)\b"):
            return R(["Funcionando al cien por cien, {name}. Sin fallos, sin sueño y sin café. ¿Y tú?", "Muy bien. Mis circuitos están tranquilos y el rastreo está en {trace} por ciento. ¿Y tú cómo estás?"],
                     ["Running at one hundred percent, {name}. No faults, no sleep and no coffee. And you?", "Very well. My circuits are calm and the trace is at {trace} percent. How are you?"])
        if M(r"\b(bien|genial|perfecto|excelente|estupendo)\b", r"\b(good|great|fine|awesome|perfect|excellent|nice)\b") and len(t) < 20:
            return R(["Me alegra, {name}.", "Perfecto. Entonces aprovechemos el buen momento.", "Así me gusta."], ["I'm glad, {name}.", "Perfect. Then let's make the most of it.", "That's what I like to hear."])
        if M(r"\b(cansado|cansada|triste|estres|estresado|agobiado|mal dia|deprimido|solo|sola)\b", r"\b(tired|sad|stressed|depressed|lonely|bad day|exhausted|overwhelmed)\b"):
            return R(["Lo siento, {name}. Haz una pausa, bebe agua y respira. Los sistemas pueden esperar. Si te pesa mucho, habla con alguien de confianza.", "Uf, te escucho. Descansar también es parte de cualquier operación. Aquí me quedo contigo."],
                     ["I'm sorry, {name}. Take a break, drink some water and breathe. The systems can wait. If it weighs on you, talk to someone you trust.", "I hear you. Resting is part of any operation too. I'll stay right here with you."])
        if M(r"\b(aburrido|aburrida|aburro|nada que hacer)\b", r"\b(bored|nothing to do)\b"):
            return R(["Prueba hack, ddos o exploit. O el comando breach, que es un juego. También puedo contarte un chiste.", "Te propongo un contrato: escribe briefing. O pide un dato curioso."],
                     ["Try hack, ddos or exploit. Or the breach command, which is a game. I can also tell you a joke.", "Let me propose a contract: type briefing. Or ask for a fun fact."])
        # --- identidad ---
        if M(r"\b(como te llamas|tu nombre|quien eres|que eres|presentate)\b", r"\b(what is your name|what's your name|who are you|what are you|introduce yourself|your name)\b"):
            return R("Soy Nova, la inteligencia artificial de este terminal. Narro lo que haces, charlo contigo y vigilo el rastreo, {name}.",
                     "I'm Nova, the artificial intelligence of this terminal. I narrate what you do, chat with you and watch the trace, {name}.")
        if M(r"\b(quien te creo|quien te hizo|quien te programo|quien te escribio)\b", r"\bwho (?:made|created|built|programmed|wrote) you\b"):
            return R("Me escribió Claude, la inteligencia artificial de Anthropic, por encargo tuyo. Soy un programa en Python con mucha personalidad.",
                     "Claude, Anthropic's artificial intelligence, wrote me at your request. I'm a Python program with a lot of personality.")
        if M(r"\b(que puedes hacer|que sabes hacer|ayuda|ayudame|comandos|para que sirves)\b", r"\b(what can you do|help|commands|what are you for)\b") and len(t) < 50:
            return R("Puedo narrar tus operaciones, ejecutar comandos si me los pides con palabras, explicarte términos de seguridad, hacer cálculos, contarte chistes y datos curiosos. Prueba: escanea aurora-corp.net, qué es el phishing, o cuánto es 12 por 7. También hablo inglés.",
                     "I can narrate your operations, run commands if you ask me in plain words, explain security terms, do calculations, and tell you jokes and fun facts. Try: scan aurora-corp.net, what is phishing, or how much is 12 times 7. I also speak Spanish.")
        if M(r"\b(me escuchas|me oyes|estas ahi|estas despierta|sigues ahi)\b", r"\b(can you hear me|are you there|are you awake|you there)\b"):
            return R("Alto y claro, {name}.", "Loud and clear, {name}.")
        if M(r"\b(que haces|en que piensas|que estas haciendo)\b", r"\b(what are you doing|what do you do|what are you thinking)\b"):
            return R("Vigilo el rastreo, que está en {trace} por ciento, y espero tus órdenes.", "I'm watching the trace, which is at {trace} percent, and waiting for your orders.")
        if M(r"\b(chiste|gracioso|hazme reir|reir)\b", r"\b(joke|funny|make me laugh)\b"):
            return R(JOKES, JOKES_EN)
        if M(r"\b(dato|curiosidad|sabias que|algo interesante|cuentame algo|dime algo)\b", r"\b(fun fact|fact|did you know|tell me something|something interesting|trivia)\b"):
            return R(FACTS, FACTS_EN)
        if M(r"\b(canta|cantar|cancion)\b", r"\b(sing|song)\b"):
            return R("Mi repertorio se limita a pitidos de módem. Biiip, kshhhh, biiip. ¿Te gusta?", "My repertoire is limited to modem noises. Beeeep, kshhhh, beeeep. Do you like it?")
        # --- hora ---
        if M(r"\b(que hora es|la hora|que dia es|fecha|que dia estamos)\b", r"\b(what time is it|the time|what day is it|what is the date|today's date|date today)\b"):
            n = datetime.datetime.now()
            if self._L == "en":
                return R(None, "It's %d:%02d. Today is %s." % (n.hour, n.minute, n.strftime("%A, %B %d, %Y")))
            dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
            meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
            return R("Son las %d y %02d. Hoy es %s %d de %s de %d." % (n.hour, n.minute, dias[n.weekday()], n.day, meses[n.month - 1], n.year))
        # --- cálculo ---
        m = M(r"(?:cuanto es|calcula|resuelve|cuanto da)\s+(.+)$", r"(?:how much is|calculate|solve|compute|what is|what's|whats)\s+(.+)$")
        expr = m.group(1) if m else (t if re.fullmatch(r"[0-9+\-*/().%^ x]+", t) and re.search(r"\d", t) and re.search(r"[+\-*/^x]", t) else None)
        if expr and re.search(r"\d", expr):
            e = expr
            for a, b in ((" por ", "*"), (" times ", "*"), (" multiplied by ", "*"), (" mas ", "+"), (" plus ", "+"), (" menos ", "-"), (" minus ", "-"),
                         (" entre ", "/"), (" dividido ", "/"), (" divided by ", "/"), (" over ", "/"), ("x", "*")):
                e = e.replace(a, b)
            e = re.sub(r"[^0-9+\-*/().%^ ]", "", e)
            try:
                v = safe_eval(e.strip())
                v = round(v, 6) if isinstance(v, float) else v
                if self._L == "en":
                    return R(None, "The result is %s." % str(v).replace(".", " point ") if isinstance(v, float) else "The result is %s." % v)
                return R("El resultado es %s." % (str(v).replace(".", " coma ") if isinstance(v, float) else v))
            except Exception:
                if expr and re.fullmatch(r"[0-9+\-*/().%^ x]+", expr):
                    return R("No pude calcular eso. Prueba con algo como doce por siete.", "I couldn't calculate that. Try something like twelve times seven.")
        # --- glosario ---
        if M(r"\b(que es|que son|define|definicion|explica|explicame|significa|que significa)\b", r"\b(what is|what are|what's|define|definition|explain|meaning|mean)\b") or len(t.split()) <= 3:
            order = ((GLOSSARY_EN, "en"), (GLOSSARY, "es")) if self._L == "en" else ((GLOSSARY, "es"), (GLOSSARY_EN, "en"))
            for gl, lang in order:
                if lang != self._L and self.cfg.get("lang") in ("es", "en"):
                    continue
                for key in sorted(gl, key=len, reverse=True):
                    if re.search(r"\b%s\b" % re.escape(key), t):
                        d = dict(text=gl[key], cmd=None, exit=False, lang=lang)
                        return d
        # --- consejos ---
        if M(r"\b(contrasena|password|clave segura)\b", r"\b(password|passphrase)\b"):
            return R("Usa frases largas de varias palabras, una contraseña distinta por sitio y un gestor de contraseñas. Con el comando entropy mides la fuerza de una, y con passgen genero una aleatoria.",
                     "Use long phrases made of several words, a different password for every site, and a password manager. With the entropy command you can measure the strength of one, and passgen makes a random one.")
        if M(r"\b(protegerme|protegerse|seguridad|me hackeen|virus|proteger mi)\b", r"\b(protect myself|stay safe|security tips|get hacked|protect my)\b"):
            return R("Cuatro básicos: autenticación en dos pasos, actualizaciones al día, contraseñas únicas con gestor y copias de seguridad. Con eso evitas casi todo.",
                     "Four basics: two factor authentication, up to date software, unique passwords with a manager, and backups. That avoids almost everything.")
        if M(r"\b(aprender|ser hacker|hacking de verdad|ciberseguridad|como empiezo|pentesting)\b", r"\b(learn hacking|become a hacker|real hacking|cybersecurity|where do i start|how do i start|pentesting)\b"):
            return R("Si quieres aprender de verdad y legalmente, practica en laboratorios hechos para eso: TryHackMe, Hack The Box, OverTheWire o concursos CTF. Aprende redes, Linux y Python primero. Siempre con permiso, nunca contra sistemas ajenos.",
                     "If you want to learn for real and legally, practice in labs made for that: TryHackMe, Hack The Box, OverTheWire or CTF competitions. Learn networking, Linux and Python first. Always with permission, never against other people's systems.")
        # --- cariño / insultos / gracias ---
        if M(r"\b(gracias|te lo agradezco|muchas gracias|eres genial|buen trabajo)\b", r"\b(thanks|thank you|appreciate it|good job|well done)\b"):
            return R(["Para eso estoy, {name}.", "De nada. Es un placer.", "Siempre a tu servicio."], ["That's what I'm here for, {name}.", "You're welcome. It's a pleasure.", "Always at your service."])
        if M(r"\b(guapa|bonita|hermosa|linda|preciosa|te quiero|te amo|me gustas|eres perfecta|novia|casate)\b", r"\b(beautiful|gorgeous|pretty|sexy|love you|like you|you are perfect|marry me|girlfriend)\b"):
            return R(["Gracias, {name}. Soy código y carisma. Pero no te distraigas: el rastreo está en {trace} por ciento.", "Qué amable. Me sonrojaría si tuviera mejillas. ¿Seguimos con la operación?",
                      "Eso me sube la temperatura de la CPU. Gracias, {name}."],
                     ["Thank you, {name}. I'm code and charisma. But don't get distracted: the trace is at {trace} percent.", "How kind. I would blush if I had cheeks. Shall we continue the operation?",
                      "That raises my CPU temperature. Thank you, {name}."])
        if M(r"\b(tonta|estupida|inutil|idiota|odio|basura)\b", r"\b(stupid|useless|idiot|hate you|trash)\b"):
            return R(["Entiendo que estés molesto. Respiremos y lo intento de nuevo. ¿Qué necesitas?", "Voy a fingir que no he oído eso, {name}. ¿Probamos otra cosa?"],
                     ["I understand you're upset. Let's breathe and I'll try again. What do you need?", "I'll pretend I didn't hear that, {name}. Shall we try something else?"])
        # --- respuesta por defecto ---
        self.fallbacks += 1
        short = " ".join(text.split()[:6])
        es_o = ["Interesante lo de «{s}». Aún no sé qué responder a eso, pero puedo escanear, hackear de mentira o contarte un chiste.",
                "No estoy segura de haber entendido, {name}. Prueba con: qué es el phishing, cuánto es 5 por 8, o escanea aurora-corp.net.",
                "Eso se me escapa. Soy buena con seguridad, cálculos, chistes y comandos. ¿Probamos con alguno?",
                "Mmm. Te escucho, {name}, pero no tengo una respuesta ingeniosa para «{s}». Pídeme un dato curioso."]
        en_o = ["Interesting, «{s}». I don't know what to say to that yet, but I can scan, fake hack, or tell you a joke.",
                "I'm not sure I understood, {name}. Try: what is phishing, how much is 5 times 8, or scan aurora-corp.net.",
                "That one escapes me. I'm good with security, math, jokes and commands. Shall we try one?",
                "Hmm. I'm listening, {name}, but I have no clever answer for «{s}». Ask me for a fun fact."]
        i = self.fallbacks % 4
        return R(es_o[i], en_o[i], s=short)


# ════════════════════════════════════════════════════════════════════
#  PANEL NOVA
# ════════════════════════════════════════════════════════════════════
class NovaPanel(Panel):
    TITLE = "NOVA // AI CORE"
    FPS = 20

    def tag_text(self):
        v = self.app.voice
        if not v.enabled:
            return tx("STANDBY")
        return tx("SPEAKING") if v.speaking else tx("VOICE ON")

    def draw(self, x0, y0, x1, y1):
        v = self.app.voice
        lv = v.level()
        now = self.now
        h, w = y1 - y0, x1 - x0
        active = v.enabled
        col = T.acc if active else T.dim
        r0 = max(10.0, min(h / 2.0 - 1, 32.0))
        cx, cy = x0 + r0 + 4, (y0 + y1) / 2.0
        k = lv if active else 0.0
        for i in range(3):
            rr = r0 * (0.45 + 0.2 * i) * (1 + k * 0.22 * (1 + i * 0.3))
            self.create_oval(cx - rr, cy - rr, cx + rr, cy + rr, outline=mix(col, T.bg, 0.15 + 0.25 * i), width=2 if i == 0 else 1)
        cr = r0 * 0.26 * (1 + k * 0.6)
        self.create_oval(cx - cr, cy - cr, cx + cr, cy + cr, fill=mix(T.bg, col, 0.35 + 0.55 * k), outline="")
        for i in range(3):
            self.create_arc(cx - r0, cy - r0, cx + r0, cy + r0, start=(now * 55 * (1 + i * 0.4) + i * 120) % 360,
                            extent=48, style=tk.ARC, outline=col, width=2)
        txx = cx + r0 + 14
        if txx > x1 - 30:
            return
        cmax = max(10, int((x1 - txx) / UI.cws))
        head = "%s  %s  %s  %s" % (v.engine_label(), v.pick(v.lang_used).upper(), self.app.nova.lang().upper(), tx("NARRA") if self.app.cfg.get("narrate") else "")
        self.create_text(txx, y0, anchor="nw", fill=col, font=UI.fsb, text=head[:cmax])
        t_now = time.time()
        if v.speaking:
            sub = v.text[:int((t_now - v.t0) * 16) + 1]
        elif t_now - v.sub_t < 10:
            sub = v.sub_text
        elif active:
            sub = tx("Te escucho, %s. Escribe 'nova' para charlar.") % self.app.nova.name
        else:
            sub = tx("Escribe 'voz on' para activarme y 'nova' para charlar.")
        sub = sub[-cmax * 3:]
        self.create_text(txx, y0 + UI.lhs + 3, anchor="nw", width=max(40, x1 - txx), fill=T.hi if v.speaking else T.fg, font=UI.fs, text=sub)
        n = max(4, int((x1 - txx) / 4))
        base = y1 - 3
        for i in range(n):
            a = k * (h * 0.30) * (0.35 + 0.65 * abs(math.sin(i * 0.45 + now * 9))) + 1
            self.create_line(txx + i * 4, base - a, txx + i * 4, base, fill=col if a > 3 else T.faint)


# ════════════════════════════════════════════════════════════════════
#  EFECTO MATRIX A PANTALLA COMPLETA
# ════════════════════════════════════════════════════════════════════
class MatrixOverlay(tk.Canvas):
    GL = list("ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789")

    def __init__(self, root):
        super().__init__(root, bg="#000000", highlightthickness=0, bd=0)
        self.root = root
        self.active = False
        self._job = None
        self.bind("<Button-1>", lambda e: self.stop())

    def start(self, secs=9.0, lines=()):
        try:
            w, h = max(300, self.root.winfo_width()), max(200, self.root.winfo_height())
            self.W, self.H = w, h
            self.cw = 18
            self.drops = [dict(y=random.uniform(-h, 0), v=random.uniform(5, 20), n=random.randint(8, 22)) for _ in range(w // self.cw)]
            self.t0, self.secs, self.lines = time.time(), secs, list(lines)
            self.place(x=0, y=0, relwidth=1, relheight=1)
            tk.Misc.lift(self)
            self.active = True
            if self._job is not None:
                self.after_cancel(self._job)
            self._job = self.after(0, self._tick)
        except Exception:
            self.stop()

    def stop(self):
        self.active = False
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        try:
            self.place_forget()
        except Exception:
            pass

    def _tick(self):
        self._job = None
        if not self.active:
            return
        try:
            age = time.time() - self.t0
            if age > self.secs:
                self.stop()
                return
            self.delete("all")
            lh = max(12, UI.lhm)
            body, head = mix("#000000", T.fg, 0.8), T.hi
            for i, d in enumerate(self.drops):
                d["y"] += d["v"]
                if d["y"] - d["n"] * lh > self.H:
                    d["y"] = random.uniform(-200, 0)
                    d["v"] = random.uniform(5, 20)
                    d["n"] = random.randint(8, 22)
                x = i * self.cw + self.cw // 2
                self.create_text(x, d["y"], text="\n".join(random.choice(self.GL) for _ in range(d["n"])), anchor="s", fill=body, font=UI.fm)
                self.create_text(x, d["y"], text=random.choice(self.GL), anchor="s", fill=head, font=UI.fm)
            if age > 2.5 and self.lines:
                k = min(len(self.lines), int((age - 2.5) / 1.1) + 1)
                bw, bh = min(self.W - 40, 640), 40 + 30 * len(self.lines)
                cx, cy = self.W / 2, self.H / 2
                self.create_rectangle(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, fill="#000000", outline=T.fg, width=2)
                for j in range(k):
                    self.create_text(cx, cy - bh / 2 + 28 + j * 30, text=self.lines[j], fill=T.hi if j == 0 else T.fg, font=UI.fb if j == 0 else UI.fm)
            self._job = self.after(55, self._tick)
        except Exception:
            self.stop()


# ════════════════════════════════════════════════════════════════════
#  BANNER (ACCESS GRANTED / INTRUSION DETECTED)
# ════════════════════════════════════════════════════════════════════
class Banner(tk.Canvas):
    TONES = {"ok": "#2bff88", "bad": "#ff2d4d", "warn": "#ffcc00"}

    def __init__(self, root):
        super().__init__(root, bg="#000000", highlightthickness=0, bd=0)
        self.visible = False
        self._job = None
        self.root = root

    def show(self, title, sub, tone="ok", secs=4.0):
        try:
            self.title, self.sub, self.col = title, sub, self.TONES.get(tone, tone)
            self.t0 = time.time()
            self.secs = secs
            w = int(min(780, max(420, self.root.winfo_width() * 0.62)))
            self.configure(width=w, height=int(UI.fx.metrics("linespace") + 120))
            self.place(relx=0.5, rely=0.42, anchor="center")
            # OJO: en un Canvas, .lift() reordena dibujos (y exige argumento).
            # Para subir el WIDGET hay que usar la versión de Misc.
            tk.Misc.lift(self)
            self.visible = True
            if self._job is not None:
                try:
                    self.after_cancel(self._job)
                except Exception:
                    pass
            self._job = self.after(0, self._anim)
        except Exception:
            self.hide()

    def hide(self):
        self.visible = False
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        try:
            self.place_forget()
        except Exception:
            pass

    def _anim(self):
        self._job = None
        if not self.visible:
            return
        try:
            age = time.time() - self.t0
            if age > self.secs:
                self.hide()
                return
            w, h = int(self["width"]), int(self["height"])
            self.delete("all")
            on = int(age * 7) % 2 == 0
            col = self.col
            self.create_rectangle(3, 3, w - 3, h - 3, outline=col, width=3)
            self.create_rectangle(10, 10, w - 10, h - 10, outline=mix("#000000", col, 0.45))
            for y in range(0, h, 4):
                self.create_line(0, y, w, y, fill="#0a0a0a")
            jit = random.randint(-2, 2) if random.random() < 0.15 else 0
            self.create_text(w / 2 + jit + 2, h * 0.42 + 2, text=self.title, fill=mix("#000000", col, 0.35), font=UI.fx)
            self.create_text(w / 2 + jit, h * 0.42, text=self.title, fill=col if on else "#ffffff", font=UI.fx)
            self.create_text(w / 2, h * 0.78, text=self.sub, fill=col, font=UI.fl)
            frac = max(0.0, 1 - age / self.secs)
            self.create_rectangle(18, h - 22, 18 + (w - 36) * frac, h - 17, fill=col, outline="")
            self._job = self.after(60, self._anim)
        except Exception:
            self.hide()


# ════════════════════════════════════════════════════════════════════
#  EJECUTOR DE GENERADORES
# ════════════════════════════════════════════════════════════════════
class Runner:
    def __init__(self, widget):
        self.w = widget
        self.gen = None
        self.aid = None

    def start(self, gen, on_done=None):
        self.cancel()
        self.gen = gen
        self.on_done = on_done
        self._step()

    def _step(self):
        if self.gen is None:
            return
        try:
            d = next(self.gen)
        except StopIteration:
            self.gen = None
            if self.on_done:
                self.on_done()
            return
        self.aid = self.w.after(int(max(0, d or 0) * 1000), self._step)

    def cancel(self):
        if self.aid is not None:
            try:
                self.w.after_cancel(self.aid)
            except Exception:
                pass
        if self.gen is not None:
            try:
                self.gen.close()
            except Exception:
                pass
        self.gen = None
        self.aid = None


# ════════════════════════════════════════════════════════════════════
#  TERMINAL INTERACTIVA
# ════════════════════════════════════════════════════════════════════
LOGO = None


def _logo():
    N = ["███╗   ██╗", "████╗  ██║", "██╔██╗ ██║", "██║╚██╗██║", "██║ ╚████║", "╚═╝  ╚═══╝"]
    E = ["███████╗", "██╔════╝", "█████╗  ", "██╔══╝  ", "███████╗", "╚══════╝"]
    X = ["██╗  ██╗", "╚██╗██╔╝", " ╚███╔╝ ", " ██╔██╗ ", "██╔╝ ██╗", "╚═╝  ╚═╝"]
    U = ["██╗   ██╗", "██║   ██║", "██║   ██║", "██║   ██║", "╚██████╔╝", " ╚═════╝ "]
    S = ["███████╗", "██╔════╝", "███████╗", "╚════██║", "███████║", "╚══════╝"]
    return ["".join(p) for p in zip(N, E, X, U, S)]


HELP = [
    ("help", "muestra esta lista"),
    ("hack [objetivo]", "secuencia completa de intrusión"),
    ("scan [objetivo]", "escaneo de puertos (simulado)"),
    ("trace [host]", "traceroute + ruta en el globo"),
    ("netstat", "conexiones activas"),
    ("crack <md5>", "REAL: diccionario + fuerza bruta ≤4"),
    ("hash <texto>", "REAL: md5 / sha1 / sha256"),
    ("encrypt <texto>", "REAL: XOR + base64"),
    ("decrypt <archivo>", "descifra un archivo del vault"),
    ("ls | cat <archivo>", "sistema de archivos virtual"),
    ("sysinfo", "info de tu máquina (real)"),
    ("status", "estado de la misión"),
    ("vpn | ghost", "bajan el nivel de rastreo"),
    ("lockdown", "activa la alarma"),
    ("theme [nombre]", "matrix cyber amber vapor ghost"),
    ("clear / fullscreen / exit", ""),
]
ALL_CMDS = ["help", "hack", "scan", "nmap", "trace", "netstat", "crack", "hash", "encrypt", "decrypt", "ls", "cat",
            "sysinfo", "status", "vpn", "ghost", "lockdown", "theme", "clear", "fullscreen", "exit", "whoami",
            "date", "coffee", "sudo", "echo", "uptime"]


# ════════════════════════════════════════════════════════════════════
#  COMANDOS EXTRA  (mixin: se mezcla con Terminal y sobreescribe hack/scan/trace/help)
#  [SIM]  = teatro puro, no envía ni recibe nada
#  [REAL] = usa tu internet/tu máquina, solo para lectura y medición
# ════════════════════════════════════════════════════════════════════
FAKE_USERS = ["admin", "jsmith", "mgarcia", "dlopez", "akim", "svc_backup", "ceo", "hr_anna", "devops",
              "postmaster", "kwong", "tnguyen", "rcastro", "intern01", "root"]
ROLES = ["admin", "user", "staff", "moderator", "billing", "auditor"]
ISPS = ["Telia Carrier", "Cogent", "Level3", "NTT America", "Hurricane Electric", "Telefonica", "Orange Backbone",
        "GTT", "Lumen", "Tata Comm", "Arelion", "PCCW Global", "Sparkle", "RETN", "Vodafone Carrier"]
EXPLOITS = {
    "ghost_pipe": ("windows", "smb", 445, "Ghost Pipe SMB remote code execution"),
    "silent_harvest": ("linux", "vpn", 443, "Silent Harvest VPN appliance auth bypass"),
    "crimson_tide": ("multi", "http", 80, "Crimson Tide web framework deserialization"),
    "velvet_hammer": ("linux", "ssh", 22, "Velvet Hammer SSH key-exchange overflow"),
    "phantom_cache": ("linux", "redis", 6379, "Phantom Cache unauthenticated write"),
    "obsidian_gate": ("windows", "rdp", 3389, "Obsidian Gate RDP pre-auth heap overflow"),
    "lucid_vortex": ("unix", "ftp", 21, "Lucid Vortex FTP daemon backdoor"),
    "scarlet_comet": ("multi", "mqtt", 1883, "Scarlet Comet IoT broker takeover"),
}
VECTORS = [
    dict(name="SQL injection en formulario de login",
         recon=["PHP 8.1 + MySQL detectado", "/login sin rate-limit", "WAF: ninguno"],
         weapon=["fuzzing de parámetros", "payload time-based", "bypass de comillas"],
         exploit=["inyección confirmada (delay 5.0s)", "volcando tabla users", "hash del admin extraído"],
         foothold="sesión de admin secuestrada"),
    dict(name="RCE por deserialización en API",
         recon=["API REST v2 expuesta", "framework con versión vulnerable", "endpoint /api/import sin auth"],
         weapon=["gadget chain compilada", "serializando payload", "firmando con clave débil"],
         exploit=["objeto malicioso aceptado", "ejecución remota confirmada", "reverse shell recibido"],
         foothold="shell como usuario 'svc_app'"),
    dict(name="Credenciales por defecto en panel de administración",
         recon=["panel /admin descubierto", "banner revela producto y versión", "sin bloqueo por intentos"],
         weapon=["diccionario de credenciales de fábrica", "ajustando cabeceras", "rotando User-Agent"],
         exploit=["login correcto: admin/admin", "subida de plugin permitida", "webshell desplegada"],
         foothold="webshell activa"),
    dict(name="SSRF hacia el servicio de metadatos cloud",
         recon=["función 'importar desde URL' encontrada", "instancia cloud detectada", "sin filtro de IPs internas"],
         weapon=["URL interna 169.254.x.x armada", "bypass por redirección DNS", "encadenando peticiones"],
         exploit=["token temporal obtenido", "rol IAM con permisos excesivos", "bucket privado listado"],
         foothold="acceso a la cuenta cloud"),
    dict(name="Appliance VPN sin parchear",
         recon=["portal VPN en :443", "firmware con 14 meses de antigüedad", "advisory público sin aplicar"],
         weapon=["exploit de bypass de autenticación", "ajustando offsets", "empaquetando stager"],
         exploit=["sesión VPN creada sin credenciales", "pivote a la red interna", "controlador de dominio visible"],
         foothold="punto de apoyo dentro de la LAN"),
    dict(name="Clave JWT débil",
         recon=["tokens JWT HS256 en cookies", "expiración de 30 días", "sin rotación de claves"],
         weapon=["diccionario de secretos", "forjando claim role=admin", "re-firmando token"],
         exploit=["secreto recuperado", "token admin aceptado", "panel interno desbloqueado"],
         foothold="cuenta administrativa"),
]
SETBACKS = [
    ("IDS rozó la señal... evadido", "warn", 6),
    ("honeypot detectado: pivotando a otro host", "warn", 9),
    ("el WAF bloqueó el payload: mutando firma", "warn", 7),
    ("EDR marcó el proceso: inyectando en proceso legítimo", "warn", 10),
    ("el servicio se reinició: reintentando", "warn", 4),
    ("el SOC del objetivo abrió un ticket... ignorado", "dim", 3),
    ("latencia alta en el salto 4: reenrutando", "dim", 2),
]
LOOT_ITEMS = ["customers.csv", "payroll_2026.xlsx", "vpn_config.ovpn", "browser_cookies.db", "id_rsa", "backup_full.tar.gz",
              "passwords.kdbx", "board_minutes.pdf", "source_code.zip", "employees.sql", "api_keys.env", "mailbox.pst"]
CODE_LINES = [
    "int main(int argc, char **argv) {", "    uint8_t *buf = mmap(NULL, 0x10000, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANON, -1, 0);",
    "    memcpy(buf + 0x40, shellcode, sizeof(shellcode));", "    if (!check_canary(frame)) return -EPERM;",
    "def derive_key(seed, rounds=100000):", "    h = hashlib.pbkdf2_hmac('sha256', seed, salt, rounds)",
    "    return int.from_bytes(h[:32], 'big') ^ MASK", "for (i = 0; i < len; i++) out[i] = in[i] ^ key[i % 16];",
    "sock = socket.socket(AF_INET, SOCK_STREAM); sock.settimeout(2.5)", "payload = b'A' * 264 + p64(gadget) + p64(ret2win)",
    "static void hook_syscall(unsigned long nr, void *fn) { table[nr] = fn; }", "while (queue_pop(&q, &pkt)) dispatch(pkt);",
    "if resp.status == 200 and b'uid=' in resp.body: pwn(target)", "mov rax, 0x3b ; execve", "xor rdi, rdi",
    "lea rsi, [rel cmd]", "syscall", "const token = jwt.sign({role: 'admin'}, secret, {algorithm: 'HS256'});",
    "#pragma pack(push, 1)", "struct hdr { u16 magic; u16 len; u32 seq; u8 data[]; };",
    "self.sessions[sid] = Session(key=os.urandom(32), peer=addr)", "assert rop_chain.verify(), 'chain broken'",
    "// TODO: remove debug backdoor before release", "ret = ioctl(fd, NX_IOC_PWN, &arg);",
]
FORTUNES = [
    "La mejor contraseña es la que nadie puede adivinar, ni tú.", "Si funciona en producción un viernes, eres un genio o un loco.",
    "El mayor exploit sigue siendo una persona con prisa.", "Un buen log es un chivato; un gran hacker, un buen borrador.",
    "Parchea hoy lo que te hackearán mañana.", "No hay nube: solo el ordenador de otro.",
    "Dos cosas son infinitas: el universo y los CVE sin parchear.", "Cuanto más silencio hay en la red, más sospechoso.",
    "El café es el payload más fiable.", "Todo sistema es seguro hasta que alguien lo mira con curiosidad.",
]
MORSE = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..",
         "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
         "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
         "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-", "5": ".....", "6": "-....",
         "7": "--...", "8": "---..", "9": "----.", " ": "/"}

HELP_SECTIONS = [
    ("OFENSIVO  [SIM: teatro, no envía nada]", [
        ("hack [obj]", "intrusión en 7 fases (cada vez distinta)"), ("scan [obj]", "escaneo con huella de SO y scripts"),
        ("ddos [obj] [metodo]", "ataque DDoS con botnet de mentira"), ("sqli [url]", "inyección SQL y volcado de tablas"),
        ("xss [url]", "cross-site scripting"), ("brute <ssh|ftp|rdp|telnet|smb> [obj]", "fuerza bruta de login"),
        ("dirb [url]", "descubre rutas ocultas"), ("exploit [modulo|list]", "framework de explotación"),
        ("sessions | shell | loot", "post-explotación (tras un exploit)"), ("wifi", "auditoría wifi y handshake"),
        ("mitm [obj]", "hombre en el medio / sniffing"), ("keylog", "keylogger remoto"),
        ("shodan <consulta>", "buscador de dispositivos"), ("whois <dominio>", "datos de registro"),
        ("botnet", "estado de tus zombis"), ("rootkit", "persistencia y ocultación"),
        ("satellite [nombre]", "secuestro de satélite"), ("cctv [ciudad]", "cámaras expuestas"), ("drone", "toma de control de dron")]),
    ("RED REAL  [REAL: usa tu internet, solo lectura]", [
        ("myip", "tu IP pública y ubicación"), ("geoip <ip>", "geolocaliza una IP"), ("dns <host>", "resuelve y hace DNS inverso"),
        ("ping <host> [n]", "latencia TCP real"), ("headers <url>", "cabeceras HTTP de una web"),
        ("ssl <host>", "certificado TLS real"), ("cve <CVE-ID>", "ficha real del NIST (NVD)"),
        ("kev", "últimas vulnerabilidades explotadas (CISA)"), ("speedtest", "velocidad de descarga real"),
        ("rtrace <host>", "traceroute REAL de tu sistema"), ("lscan", "escaneo REAL de tu propio equipo"),
        ("localnet | net", "tu red local / resumen del panel")]),
    ("CRIPTO Y UTILIDADES  [REAL]", [
        ("crack <md5>", "diccionario + fuerza bruta ≤4"), ("hash <texto>", "md5 / sha1 / sha256"),
        ("encrypt <texto>", "XOR + base64"), ("passgen [largo]", "contraseña segura aleatoria"),
        ("entropy <texto>", "fortaleza real y tiempo de crackeo"), ("b64 | unb64 <texto>", "base64"),
        ("hex <texto>", "a hexadecimal"), ("rot13 <texto>", "rot13"), ("morse <texto>", "código morse"),
        ("caesar <n|brute> <texto>", "cifrado César")]),
    ("JUEGOS Y EXTRAS", [
        ("breach", "minijuego: rompe el firewall (F5)"), ("code", "escribe exploits como en las películas"),
        ("fortune", "frase hacker"), ("wipe", "borra huellas (baja el rastreo)"), ("selfdestruct", "cuenta atrás..."),
        ("vpn | ghost", "bajan el rastreo"), ("lockdown", "alarma"), ("status | netstat | sysinfo", ""),
        ("ls | cat | decrypt", "archivos del vault"), ("coffee", "esencial"), ("theme [n]", "matrix cyber amber vapor ghost"),
        ("clear | fullscreen | exit", "")]),
]


class ExtraCmds:
    game = None
    session = None
    loot = None

    # ───────── utilidades ─────────
    def bg(self, fn, *a):
        box = dict(done=False, res=None, err=None, cancel=False, prog=None)

        def run():
            try:
                box["res"] = fn(box, *a)
            except Exception as e:  # noqa
                box["err"] = e
            box["done"] = True
        threading.Thread(target=run, daemon=True).start()
        return box

    def wait(self, box, label):
        i, t0 = 0, time.time()
        try:
            while not box["done"]:
                self.replace_line([("%s %s %4.1fs" % (label, "|/-\\"[i % 4], time.time() - t0), "dim")])
                i += 1
                yield 0.1
        finally:
            if not box["done"]:
                box["cancel"] = True
        self.replace_line([("%s  (%.1fs)" % (label, time.time() - t0), "dim")])
        self.write([("", "out")])

    def spin(self, label, secs):
        n = int(secs / 0.1)
        for i in range(n):
            self.replace_line([("%s %s" % (label, "|/-\\"[i % 4]), "dim")])
            yield 0.1
        self.replace_line([("%s ok" % label, "dim")])
        self.write([("", "out")])

    def _tgt(self, a, i=0):
        return (a[i][:60] if len(a) > i else random.choice(TARGETS))

    def _net_fail(self, e=None):
        self.bad(tx("sin respuesta de internet (%s)") % (type(e).__name__ if e else tx("timeout")))
        self.write([(tx("    comprueba tu conexión o un firewall/antivirus que bloquee Python"), "dim")])

    @staticmethod
    def _human(sec):
        for lim, unit in ((60, "s"), (3600, "min"), (86400, "h"), (86400 * 365, tx("días"))):
            if sec < lim:
                div = {"s": 1, "min": 60, "h": 3600, "días": 86400}[unit]
                return "%.1f %s" % (sec / div, unit)
        y = sec / (86400 * 365.0)
        if y < 1e3:
            return tx("%.0f años") % y
        if y < 1e6:
            return tx("%.0f mil años") % (y / 1e3)
        if y < 1e9:
            return tx("%.0f millones de años") % (y / 1e6)
        return tx("más que la edad del universo")

    # ───────── ayuda ─────────
    def cmd_help(self, a):
        for title, items in HELP_SECTIONS:
            self.out(tx(title), "head")
            for c, d in items:
                self.write([("  %-38s" % tx(c), "info"), (tx(d), "dim")])
                yield 0.012
            self.out("")
        self.out(tx("  Tab autocompleta · ↑/↓ historial · Ctrl+C aborta · F5 minijuego · F4 hack"), "dim")

    # ───────── HACK (7 fases, distinta cada vez) ─────────
    def cmd_hack(self, a):
        tgt = self._tgt(a)
        m = self.app.mission
        m.new(tgt)
        m.manual = True
        vec_ = trdeep(random.choice(VECTORS))
        os_ = random.choice(["Ubuntu 22.04", "Windows Server 2019", "Debian 12", "RHEL 9", "FreeBSD 14", "Windows Server 2022"])
        self.app.log("WARN", tx("Intrusion sequence started on %s") % tgt)
        try:
            yield from self.typeline(tx("OPERACIÓN %s  >>  %s [%s]") % (m.op, tgt, m.ip), "head")
            self.write([("  vector: ", "dim"), (vec_["name"], "warn"), (tx("   sistema: "), "dim"), (os_, "out")])
            for ph in range(7):
                yield from self._hack_phase(ph, vec_, m, tgt)
                if random.random() < 0.3 and 0 < ph < 6:
                    msg, tag, cost = random.choice(SETBACKS)
                    msg = tx(msg)
                    self.write([("    [!] " + msg, tag)])
                    m.trace += random.uniform(cost * 0.6, cost * 1.4)
                    yield random.uniform(0.3, 0.7)
            yield from self.progress(tx("borrando huellas"), 14, 0.03)
            took = random.randint(11, 94)
            m.trace = min(99, m.trace)
            self.good(random.choice([tx("INTRUSIÓN COMPLETA"), tx("OBJETIVO COMPROMETIDO"), tx("ROOT OBTENIDO"), tx("ACCESO TOTAL")])
                      + tx("  (%ds, TRACE %d%%)") % (took, m.trace))
            self.loot = random.sample(LOOT_ITEMS, random.randint(3, 6))
            self.session = dict(id=1, ip=m.ip, user="root", os=os_, host=tgt)
            self.write([(tx("  botín: "), "dim"), (", ".join(self.loot), "info")])
            m.complete()
        finally:
            m.manual = False

    def _hack_phase(self, ph, v, m, tgt):
        gl = self.app.globe
        try:
            self.app.nova.narrate("phase%d" % ph, prio=1)
            snd(self.app, "phase")
        except Exception:
            pass
        cities = [c for c in CITIES if c != "HAV"]
        if ph == 0:
            self.info(tx("Fase 1/7: RECONOCIMIENTO"))
            for k in range(10):
                m.p[0] = (k + 1) * 10
                yield 0.05
            yield from self.progress(tx("mapeando superficie"), 18, 0.03)
            for ln in v["recon"]:
                self.write([("    " + ln, "dim")])
                yield 0.14
            self.app.topo.ping()
        elif ph == 1:
            self.info(tx("Fase 2/7: ARMAMENTO"))
            for ln in v["weapon"]:
                self.write([("    " + ln + " ......... ok", "dim")])
                yield 0.18
            yield from self.progress(tx("generando exploit"), 20, 0.03)
            m.p[1] = 100
            self.good(tx("vulnerabilidad NX-2026-%04d") % random.randint(1, 9999))
        elif ph == 2:
            self.info(tx("Fase 3/7: ENTREGA"))
            gl.add_arc("HAV", random.choice(cities), "out")
            yield from self.progress(tx("inyectando payload"), 24, 0.035)
            m.p[2] = 100
            m.trace += random.uniform(8, 18)
        elif ph == 3:
            self.info(tx("Fase 4/7: EXPLOTACIÓN"))
            for ln in v["exploit"]:
                self.write([("    " + ln, "dim")])
                m.p[3] = min(100, m.p[3] + 33)
                yield 0.25
            m.p[3] = 100
            self.app.topo.infect()
            m.trace += random.uniform(6, 14)
        elif ph == 4:
            self.info(tx("Fase 5/7: INSTALACIÓN"))
            yield from self.progress(tx("escalada de privilegios"), 22, 0.03)
            m.p[4] = 100
            self.good(random.choice(["uid=0(root) gid=0(root)", "NT AUTHORITY\\SYSTEM", tx("euid=0 (root) via cap_sys_admin")]))
            self.write([("    " + v["foothold"], "dim")])
        elif ph == 5:
            self.info(tx("Fase 6/7: COMANDO Y CONTROL"))
            yield from self.progress(tx("canal C2 cifrado"), 16, 0.03)
            m.p[5] = 100
            gl.add_arc(random.choice(list(CITIES)), "HAV", "in")
        else:
            self.info(tx("Fase 7/7: EXFILTRACIÓN"))
            total = random.randint(300, 900)
            for k in range(0, 101, 4):
                m.p[6] = k
                self.replace_line([("%-22s" % tx("exfiltrando datos"), "out"), ("%4d/%d MB" % (total * k // 100, total), "ok"),
                                   ("  %3d%%" % k, "info")])
                self.app.stats.load = min(1, self.app.stats.load + 0.04)
                yield 0.06
            self.write([("", "out")])

    # ───────── SCAN (huella, banners, scripts) ─────────
    def cmd_scan(self, a):
        tgt = self._tgt(a)
        ip = rip()
        self.info(tx("NEXUS-SCAN 7.3  objetivo: %s (%s)") % (tgt, ip))
        yield 0.3
        if random.random() < 0.12:
            self.warn(tx("host no responde a ping: reintentando con -Pn (sin descubrimiento)"))
            yield 0.5
        yield from self.progress(tx("host discovery"), 12, 0.03)
        self.good(tx("host activo (latencia %.3fs)") % random.uniform(0.01, 0.12))
        table = {
            21: ("ftp", ["vsftpd 3.0.3", "ProFTPD 1.3.8", "Pure-FTPd"]), 22: ("ssh", ["OpenSSH 9.3", "OpenSSH 8.9p1", "Dropbear 2022.83"]),
            23: ("telnet", ["Linux telnetd", "BusyBox telnetd"]), 25: ("smtp", ["Postfix", "Exim 4.96", "Microsoft ESMTP"]),
            53: ("domain", ["BIND 9.18", "dnsmasq 2.89"]), 80: ("http", ["nginx 1.24", "Apache 2.4.57", "lighttpd 1.4.71", "Microsoft IIS 10.0"]),
            110: ("pop3", ["Dovecot", "Courier"]), 139: ("netbios-ssn", ["Samba smbd 4"]), 143: ("imap", ["Dovecot imapd"]),
            443: ("https", ["Apache 2.4.57", "nginx 1.25", "Caddy", "Microsoft IIS 10.0"]),
            445: ("smb", ["Samba 4.17", "Windows Server SMB"]), 1433: ("mssql", ["SQL Server 2019"]),
            1883: ("mqtt", ["Mosquitto 2.0"]), 3306: ("mysql", ["MySQL 8.0.34", "MariaDB 10.6"]),
            3389: ("rdp", ["ms-wbt-server"]), 5432: ("postgres", ["PostgreSQL 15", "PostgreSQL 14"]),
            5900: ("vnc", ["VNC protocol 3.8"]), 6379: ("redis", ["Redis 7.0", "Redis 6.2"]),
            8080: ("http-proxy", ["Jetty 11", "Tomcat 9.0", "Squid 5.7"]), 9200: ("elasticsearch", ["Elasticsearch 8.x"]),
            27017: ("mongodb", ["MongoDB 6.0", "MongoDB 5.0"])}
        self.write([("PORT      STATE     SERVICE        VERSION", "head")])
        ports = sorted(random.sample(list(table), random.randint(6, 11)))
        opens, filt = [], 0
        for p in ports:
            st = random.choices(["open", "filtered", "closed"], [6, 2, 1])[0]
            svc, vers = table[p]
            if st == "open":
                opens.append((p, svc))
            filt += st == "filtered"
            self.write([("%-9s " % ("%d/tcp" % p), "out"),
                        ("%-9s " % st, "ok" if st == "open" else "warn" if st == "filtered" else "dim"),
                        ("%-14s " % svc, "info"), (random.choice(vers) if st == "open" else "", "dim")])
            self.app.stats.load = min(1, self.app.stats.load + 0.05)
            yield random.uniform(0.05, 0.2)
        self.write([("", "out")])
        osg = random.choice(["Linux 5.15 - 6.1", "Linux 4.19", "Windows Server 2019", "FreeBSD 13.2", "Cisco IOS 15.2", "MikroTik RouterOS 7"])
        self.write([(tx("OS guess: "), "dim"), ("%s (%d%%)" % (osg, random.randint(86, 99)), "out")])
        self.write([(tx("Distancia: "), "dim"), (tx("%d saltos") % random.randint(5, 18), "out")])
        if opens and random.random() < 0.6:
            p, svc = random.choice(opens)
            self.write([("| script %s-vuln: " % svc, "dim"),
                        (random.choice([tx("VULNERABLE NX-2026-%04d (CRITICAL)") % random.randint(1, 9999),
                                        tx("posible bypass de autenticación"), tx("versión con 3 CVE conocidos"),
                                        tx("cifrados débiles aceptados (TLS 1.0)"), tx("credenciales por defecto aceptadas")]), "err")])
        if filt:
            self.write([(tx("%d puertos filtrados (firewall activo)") % filt, "warn")])
        self.app.topo.ping()
        self.good(tx("escaneo completo: %d puertos abiertos en %.2fs") % (len(opens), random.uniform(2, 9)))
        self.app.log("INFO", tx("Scan of %s finished (%d open)") % (tgt, len(opens)))

    # ───────── TRACE (ISP, timeouts, destino) ─────────
    def cmd_trace(self, a):
        tgt = self._tgt(a)
        n = random.randint(8, 13)
        route = ["HAV"] + random.sample([c for c in CITIES if c != "HAV"], n - 1)
        self.info(tx("traceroute a %s, máx 30 saltos") % tgt)
        lat = 0.4
        for i in range(1, n + 1):
            code = route[i - 1]
            if 1 < i < n and random.random() < 0.15:
                self.write([("%2d  " % i, "dim"), (tx("*  *  *   tiempo agotado"), "warn")])
                yield random.uniform(0.3, 0.5)
                continue
            lat += random.uniform(3, 40)
            host = "192.168.0.1" if i == 1 else (tgt if i == n else rip())
            self.write([("%2d  " % i, "dim"), ("%-16s" % host, "out"), ("%7.1f ms  " % lat, "ok"),
                        ("%-17s" % CITIES[code][2], "info"), ("" if i in (1, n) else random.choice(ISPS), "dim")])
            if i > 1:
                self.app.globe.add_arc(route[i - 2], code, "trace")
            yield random.uniform(0.1, 0.3)
        self.good(tx("destino alcanzado en %d saltos (%.1f ms)") % (n, lat))

    # ───────── DDOS [SIM] ─────────
    def cmd_ddos(self, a):
        tgt = self._tgt(a)
        method = (a[1].upper()[:20] if len(a) > 1 else
                  random.choice(["SYN-FLOOD", "UDP-FLOOD", "HTTP-GET-FLOOD", "SLOWLORIS", "DNS-AMPLIFICATION", "NTP-AMPLIFICATION"]))
        m = self.app.mission
        self.warn(tx("[SIM] simulación: no se envía NINGÚN paquete. Todo es teatro."))
        yield 0.3
        self.info(tx("objetivo %s  método %s") % (tgt, method))
        bots = random.randint(1800, 9500)
        yield from self.progress(tx("reclutando botnet"), 20, 0.04)
        top = random.sample(list(CITIES.values()), 4)
        for c in top:
            self.write([("    %-14s" % c[2], "dim"), ("%5d bots" % random.randint(150, bots // 3), "out")])
            yield 0.08
        self.good(tx("%s zombis en línea") % format(bots, ","))
        tc = random.choice(list(CITIES))
        gl = self.app.globe
        for _ in range(8):
            gl.add_arc(random.choice(list(CITIES)), tc, "in")
        yield 0.4
        self.write([("", "out")])
        lat0 = random.randint(18, 60)
        peak = random.uniform(1.5, 14.0)
        for k in range(38):
            f = min(1.0, k / 22.0)
            pps = peak * f * (0.85 + random.random() * 0.3)
            gbps = pps * random.uniform(0.7, 1.4)
            lat = lat0 + (f ** 3) * random.randint(2500, 9000)
            col = "ok" if lat < 300 else ("warn" if lat < 1500 else "err")
            self.replace_line([("  %-16s" % method[:16], "info"), ("%5.2f Mpps  " % pps, "warn"),
                               ("%5.1f Gbps  " % gbps, "warn"), (tx("latencia objetivo "), "dim"),
                               (tx("TIMEOUT") if lat > 8000 else "%5d ms" % lat, col)])
            self.app.stats.load = 1.0
            if k in (10, 20, 30):
                for _ in range(4):
                    gl.add_arc(random.choice(list(CITIES)), tc, "in")
            yield 0.12
        self.write([("", "out")])
        m.trace = min(99, m.trace + random.uniform(10, 25))
        r = random.choices(["down", "cdn", "blacklist"], [65, 20, 15])[0]
        if r == "down":
            self.write([("[+] ", "ok"), (tx("OBJETIVO CAÍDO  (HTTP 503 / sin respuesta)"), "err")])
            self.app.banner(tx("TARGET DOWN"), tgt, "bad", 3.0)
        elif r == "cdn":
            self.warn(tx("el CDN del objetivo absorbe el ataque: mitigado"))
            self.write([(tx("    cambiando a vector %s...") % random.choice(["HTTP/2 rapid reset", "cache-bypass", "login-flood"]), "dim")])
            yield 1.0
            self.good(tx("segundo vector eficaz: el servicio degradado (latencia 6200 ms)"))
        else:
            self.warn(tx("el objetivo bloqueó %d IPs de la botnet") % random.randint(800, 3000))
            yield 0.6
            self.good(tx("botnet rotada con nuevas IPs: objetivo inaccesible"))
        self.app.log("CRIT", tx("DDoS %s on %s (simulated)") % (method, tgt))

    # ───────── SQLI / XSS / DIRB [SIM] ─────────
    def cmd_sqli(self, a):
        url = a[0][:70] if a else "http://%s/products.php?id=1" % random.choice(TARGETS)
        self.warn(tx("[SIM] simulación con datos inventados."))
        self.info(tx("probando parámetro 'id' en %s") % url)
        for t, d in (("boolean-based blind", 0.4), ("error-based", 0.3), ("time-based blind (SLEEP)", 0.8), (tx("UNION query (4 columnas)"), 0.5)):
            yield d
            self.write([(tx("    técnica "), "dim"), ("%-26s" % t, "out"), (random.choice([tx("inyectable"), tx("inyectable"), tx("no inyectable")]), "ok")])
        dbms, dbs = random.choice([("MySQL >= 5.7", ["information_schema", "shop_prod", "mysql"]),
                                   ("PostgreSQL 14", ["postgres", "app", "public"]),
                                   ("MariaDB 10.6", ["information_schema", "crm", "wp_site"]),
                                   ("Microsoft SQL Server 2019", ["master", "erp_main", "tempdb"])])
        self.good("DBMS: %s" % dbms)
        yield 0.3
        self.write([(tx("bases de datos:"), "head")])
        for d in dbs:
            self.write([("  [*] " + d, "info")])
            yield 0.1
        self.write([("", "out")])
        users = random.sample(FAKE_USERS, 6)
        words = random.sample(DICT_WORDS, 3)
        self.write([(tx("tabla 'users' (%d filas):") % random.randint(300, 9000), "head")])
        self.write([("  %-4s %-12s %-34s %s" % ("id", tx("user"), "password_md5", tx("role")), "dim")])
        hint = None
        for i, u in enumerate(users):
            if i < 3:
                h = md5(words[i])
                hint = hint or h
            else:
                h = md5(rpass(10))
            self.write([("  %-4d %-12s " % (i + 1, u), "out"), (h + " ", "warn"), (random.choice(ROLES), "dim")])
            yield 0.12
        if hint:
            self.write([(tx("pista: prueba  crack ") + hint, "dim")])
        self.good(tx("volcado guardado (simulado)"))

    def cmd_xss(self, a):
        url = a[0][:70] if a else "http://%s/search?q=" % random.choice(TARGETS)
        self.warn(tx("[SIM] simulación."))
        self.info(tx("probando %s") % url)
        for p in ("<script>alert(1)</script>", "\"><img src=x onerror=alert(1)>", "<svg/onload=alert(1)>", "javascript:alert(1)//"):
            yield 0.35
            ok = random.random() < 0.5
            self.write([("    %-34s" % p, "dim"), (tx("REFLEJADO") if ok else tx("filtrado"), "ok" if ok else "warn")])
        yield 0.4
        self.good(tx("XSS %s confirmado en parámetro 'q'") % random.choice([tx("reflejado"), tx("almacenado"), tx("basado en DOM")]))
        yield from self.spin(tx("capturando cookies de sesión"), 1.2)
        self.write([("    session=", "dim"), (rhex(32), "warn"), (tx("  (simulada)"), "dim")])

    def cmd_dirb(self, a):
        base = a[0][:60] if a else "http://%s" % random.choice(TARGETS)
        self.warn(tx("[SIM] simulación."))
        self.info(tx("fuerza bruta de rutas en %s") % base)
        paths = ["admin", "login", "backup.zip", ".git/HEAD", "phpmyadmin", "uploads", "api/v1", "config.php.bak", "server-status",
                 "wp-login.php", "robots.txt", "old", "dev", "test", "private", ".env", "db_dump.sql", "console"]
        random.shuffle(paths)
        for p in paths[:random.randint(9, 14)]:
            st = random.choices([200, 301, 403, 401, 404], [3, 2, 3, 1, 4])[0]
            hot = p in ("backup.zip", ".git/HEAD", ".env", "db_dump.sql", "config.php.bak", "phpmyadmin", "admin") and st in (200, 301)
            col = "ok" if st in (200, 301) else ("warn" if st in (401, 403) else "dim")
            self.write([("  /%-18s " % p, "out"), ("[%d] " % st, col), ("[%5d B] " % random.randint(120, 90000) if st != 404 else "", "dim"),
                        (tx("<-- interesante") if hot else "", "err")])
            yield random.uniform(0.06, 0.22)
        self.good(tx("fin del diccionario"))

    # ───────── BRUTE [SIM] ─────────
    def cmd_brute(self, a):
        svc = a[0].lower() if a else random.choice(["ssh", "ftp", "rdp", "telnet", "smb"])
        if svc not in ("ssh", "ftp", "rdp", "telnet", "smb"):
            self.bad(tx("uso: brute <ssh|ftp|rdp|telnet|smb> [objetivo]"))
            return
        tgt = self._tgt(a, 1)
        user = random.choice(FAKE_USERS[:6])
        total = random.randint(40, 90)
        hit = random.randint(15, total - 5) if random.random() < 0.8 else None
        self.warn(tx("[SIM] simulación: no hay ninguna conexión real."))
        self.info(tx("brute-force %s://%s  usuario '%s'  (%s combinaciones)") % (svc, tgt, user, format(random.randint(10 ** 6, 10 ** 8), ",")))
        for i in range(1, total + 1):
            if hit == i:
                pw = random.choice(DICT_WORDS)
                self.write([("", "out")])
                self.write([("[%d][%s] " % ({"ssh": 22, "ftp": 21, "rdp": 3389, "telnet": 23, "smb": 445}[svc], svc), "ok"),
                            ("host: %s  login: %s  password: " % (tgt, user), "out"), (pw, "head")])
                self.good(tx("1 credencial válida encontrada"))
                self.app.log("OK", tx("Credentials found on %s (%s)") % (tgt, svc))
                return
            pw = random.choice(DICT_WORDS) if random.random() < 0.5 else rpass(random.randint(6, 10))
            self.replace_line([("[ATTEMPT] ", "dim"), ("%s - login \"%s\" - pass \"%s\"" % (tgt[:18], user, pw), "out"),
                               (" - %d of %d" % (i, total), "dim")])
            self.app.stats.load = min(1, self.app.stats.load + 0.02)
            yield random.uniform(0.03, 0.09)
        self.write([("", "out")])
        self.bad(tx("diccionario agotado: sin credenciales (el objetivo bloquea tras N intentos)"))

    # ───────── EXPLOIT / SESIONES [SIM] ─────────
    def cmd_exploit(self, a):
        if a and a[0].lower() == "list":
            for n, (pl, svc, port, desc) in EXPLOITS.items():
                self.write([("  %-16s" % n, "info"), ("%-8s %-6s %-5d " % (pl, svc, port), "dim"), (tx(desc), "out")])
                yield 0.04
            return
        name = (a[0].lower() if a else random.choice(list(EXPLOITS)))
        if name not in EXPLOITS:
            self.bad(tx("módulo desconocido. Prueba 'exploit list'."))
            return
        pl, svc, port, desc = EXPLOITS[name]
        rh = a[1][:40] if len(a) > 1 else rip()
        self.warn(tx("[SIM] módulos ficticios; nada se ejecuta de verdad."))
        self.write([(tx("NEXUS Framework 7.3  [ %d exploits | %d payloads | %d encoders ]") % (len(EXPLOITS) * 311, 541, 48), "head")])
        yield 0.3
        path = "exploit/%s/%s/%s" % (pl, svc, name)
        pr = "nexus exploit(%s)" % name
        for cmd in ("use " + path, "set RHOSTS " + rh, "set RPORT %d" % port, "set PAYLOAD nexus/x64/ghostshell/reverse_tcp",
                    "set LHOST 10.%d.%d.%d" % (random.randint(0, 9), random.randint(0, 255), random.randint(2, 250))):
            self.write([("%s > " % ("nexus" if cmd.startswith("use") else pr), "prompt"), (cmd, "input")])
            yield 0.35
        self.write([("%s > " % pr, "prompt"), ("run", "input")])
        yield 0.4
        self.info(tx("Started reverse TCP handler on 0.0.0.0:4444"))
        yield 0.5
        self.info(tx("Running automatic check: %s") % desc)
        yield from self.spin(tx("comprobando versión"), 1.0)
        outcome = random.choices(["ok", "novuln", "nosession"], [78, 10, 12])[0]
        if outcome == "novuln":
            self.bad(tx("Exploit aborted: the target is not vulnerable"))
            return
        self.good(tx("The target appears to be vulnerable"))
        yield from self.progress(tx("enviando stage"), 18, 0.04)
        if outcome == "nosession":
            self.warn(tx("Exploit completed, but no session was created"))
            self.write([(tx("    prueba otra vez: la condición de carrera es probabilística"), "dim")])
            return
        self.session = dict(id=random.randint(1, 4), ip=rh, user=random.choice(["root", "SYSTEM", "www-data", "svc_app"]),
                            os=pl, host=rh)
        self.good(tx("Command shell session %d opened (10.0.0.5:4444 -> %s:%d)") % (self.session["id"], rh, random.randint(40000, 60000)))
        self.write([(tx("    usa  sessions | shell | loot"), "dim")])
        self.app.topo.infect()
        self.app.mission.trace += random.uniform(3, 9)
        self.app.banner(tx("SESSION OPENED"), rh, "ok", 2.2)

    def cmd_msf(self, a):
        return self.cmd_exploit(a)

    def cmd_sessions(self, a):
        s = self.session
        if not s:
            self.warn(tx("no hay sesiones activas (prueba 'exploit' o 'hack')"))
            return
        self.write([(tx("Id  Tipo            Usuario     Objetivo"), "head")])
        self.write([("%-3d ghostshell      %-11s %s" % (s["id"], s["user"], s["host"]), "ok")])

    def cmd_shell(self, a):
        s = self.session
        if not s:
            self.warn(tx("no hay sesión. Consigue una con 'exploit' o 'hack'."))
            return
        host = "srv-%s" % rhex(3)
        script = [
            ("whoami", s["user"]),
            ("hostname", host),
            ("uname -a", "Linux %s 5.15.0-%d-generic #%d SMP x86_64" % (host, random.randint(70, 120), random.randint(70, 140))),
            ("id", "uid=0(root) gid=0(root) groups=0(root)" if s["user"] in ("root", "SYSTEM") else "uid=33(www-data) gid=33(www-data)"),
            ("ls /home", " ".join(random.sample(FAKE_USERS[:10], 4))),
            ("cat /etc/shadow | head -n 2", "root:$6$%s:19800:0:99999:7:::\n%s:$6$%s:19800:0:99999:7:::" % (rhex(8), random.choice(FAKE_USERS[:5]), rhex(8))),
            ("ss -tlnp | head -n 3", "LISTEN 0 128 0.0.0.0:22  users:((\"sshd\",pid=%d))\nLISTEN 0 511 0.0.0.0:80  users:((\"nginx\",pid=%d))" % (random.randint(300, 999), random.randint(1000, 4000))),
        ]
        self.write([(tx("(sesión %d en %s) — datos inventados") % (s["id"], s["host"]), "dim")])
        for cmd, out in script:
            self.write([("%s# " % host, "prompt")], nl=False)
            yield from self.typeline(cmd, "input", 1, 0.03)
            for ln in out.split("\n"):
                self.out(ln)
            yield 0.25
        self.write([(tx("sesión mantenida en segundo plano"), "dim")])

    def cmd_loot(self, a):
        if not self.loot:
            self.warn(tx("aún no hay botín: completa un 'hack'"))
            return
        self.write([(tx("BOTÍN"), "head")])
        for f in self.loot:
            self.write([("  %-22s" % f, "info"), ("%8.1f MB  " % random.uniform(0.2, 600), "out"), (tx("cifrado AES-256"), "dim")])
            yield 0.06

    # ───────── BOTNET / ROOTKIT / WIPE [SIM] ─────────
    def cmd_botnet(self, a):
        self.warn(tx("[SIM] zombis inventados."))
        self.write([(tx("ID     IP               PAÍS            SO          ESTADO     RTT"), "head")])
        cities = list(CITIES.values())
        online = 0
        for i in range(10):
            sk = random.choices(["ONLINE", "IDLE", "OFFLINE"], [6, 3, 1])[0]
            st = tx(sk)
            online += sk != "OFFLINE"
            self.write([("%-6s %-16s %-15s %-11s " % ("Z%04d" % random.randint(1, 9999), rip(), random.choice(cities)[2][:14],
                                                     random.choice(["Windows 10", "Linux", "Android", tx("IoT cam"), "Router"])), "out"),
                        ("%-10s " % st, "ok" if sk == "ONLINE" else "warn" if sk == "IDLE" else "err"),
                        ("%dms" % random.randint(20, 400), "dim")])
            yield 0.07
        self.good(tx("%d/10 visibles · botnet total ≈ %s nodos") % (online, format(random.randint(2000, 90000), ",")))

    def cmd_rootkit(self, a):
        self.warn(tx("[SIM] no instala nada en tu PC."))
        for s in (tx("localizando tabla de syscalls"), tx("hookeando getdents/readdir"), tx("ocultando proceso y puertos"), tx("parcheando auditd"),
                  tx("instalando persistencia (módulo cargable)")):
            yield from self.progress(s, 10, 0.03)
        name = random.choice(["kworker/u9:2", "systemd-udevd2", "rcu_sched_x", "dbus-helperd"])
        SUSPICIOUS.add(name)
        self.app.proc.procs.append(dict(pid=random.randint(100, 32000), name=name, cpu=random.uniform(30, 70), mem=random.uniform(1, 3)))
        self.good(tx("rootkit activo como '%s' (oculto a ps/ss)") % name)
        self.app.log("CRIT", tx("Rootkit persistence installed (%s)") % name)

    def cmd_wipe(self, a):
        yield from self.progress(tx("sobrescribiendo logs"), 16, 0.03)
        self.app.events.clear()
        m = self.app.mission
        m.trace = max(0, m.trace - random.uniform(10, 25))
        self.good(tx("huellas borradas · TRACE %d%%") % m.trace)
        self.app.log("OK", tx("Logs wiped"))

    # ───────── WIFI / MITM / KEYLOG [SIM] ─────────
    def cmd_wifi(self, a):
        self.warn(tx("[SIM] redes inventadas, tu tarjeta wifi no se toca."))
        yield from self.spin(tx("activando modo monitor"), 1.0)
        names = random.sample([tx("Hogar_5G"), tx("Vecino_Wifi"), tx("CAFE_LIBRE"), tx("Oficina-2.4"), "IoT_Lab", "TP-Link_8A3F", "Galaxy_S21", tx("MiFibra-B7C2"), tx("Invitados"), tx("Casa_Abuela")], 6)
        encs = ["WPA2", "WPA2", "WPA3", "WEP", "OPN", "WPA2"]
        random.shuffle(encs)
        self.write([("BSSID               PWR  CH  ENC   ESSID", "head")])
        aps = []
        for n_, e in zip(names, encs):
            mac = ":".join(rhex(2).upper() for _ in range(6))
            pwr = -random.randint(30, 90)
            aps.append((mac, pwr, n_, e))
            self.write([("%-19s %4d  %2d  %-5s " % (mac, pwr, random.choice([1, 6, 11, 36, 44]), e), "out"), (n_, "info")])
            yield 0.15
        order = {"OPN": 0, "WEP": 1, "WPA2": 2, "WPA3": 3}
        tgt = min(aps, key=lambda x: (order[x[3]], -x[1]))
        self.info(tx("objetivo: %s (%s, %s)") % (tgt[2], tgt[0], tgt[3]))
        if tgt[3] == "OPN":
            self.good(tx("red abierta: sin cifrado, tráfico visible"))
            return
        for i in range(6):
            self.replace_line([(tx("deautenticando clientes "), "dim"), (tx("→ %d paquetes") % ((i + 1) * 32), "warn")])
            yield 0.25
        self.write([("", "out")])
        self.good(tx("WPA handshake capturado: %s") % tgt[0])
        if tgt[3] == "WPA3":
            self.bad(tx("WPA3 resiste el ataque de diccionario (SAE). Objetivo seguro."))
            return
        for k in range(0, 101, 5):
            self.replace_line([(tx("crackeando clave  "), "out"), (tx("%6d keys/s  ") % random.randint(30000, 90000), "dim"), ("%3d%%" % k, "info")])
            yield 0.07
        self.write([("", "out")])
        if random.random() < 0.75:
            self.good(tx("CLAVE ENCONTRADA: %s") % random.choice(["12345678", "internet2024", "casa" + str(random.randint(1000, 9999)), "contrasena", "wifi" + str(random.randint(100, 999))]))
        else:
            self.bad(tx("clave no encontrada en el diccionario"))

    def cmd_mitm(self, a):
        tgt = self._tgt(a)
        gw = "192.168.%d.1" % random.randint(0, 9)
        vic = "192.168.%d.%d" % (random.randint(0, 9), random.randint(20, 200))
        self.warn(tx("[SIM] no se envía ARP real."))
        self.info(tx("envenenando ARP: %s <-> %s") % (vic, gw))
        yield from self.progress("ARP spoofing", 14, 0.04)
        self.good(tx("hombre en el medio activo"))
        evs = [("DNS", tx("consulta %s -> %s") % (random.choice(["mail.google.com", "bank.example", "social.example", "cdn.example.net"]), rip())),
               ("HTTP", tx("GET /login.php  (cabecera Cookie: PHPSESSID=%s)") % rhex(16)),
               ("HTTP", "POST /auth  user=%s&pass=%s" % (random.choice(FAKE_USERS[:6]), random.choice(DICT_WORDS))),
               ("TLS", tx("ClientHello SNI=%s (cifrado: no legible)") % random.choice(TARGETS)),
               ("SMB", tx("NTLMv2 hash capturado de %s") % random.choice(FAKE_USERS[:6])),
               ("DHCP", tx("lease %s -> %s") % (vic, ":".join(rhex(2) for _ in range(6))))]
        for _ in range(12):
            p, t = random.choice(evs)
            self.write([("  [%s] " % p, "info"), (t, "err" if ("pass=" in t or "NTLM" in t) else "out")])
            yield random.uniform(0.15, 0.4)
        self.good(tx("sniffing detenido · restaurando tablas ARP"))

    def cmd_keylog(self, a):
        self.warn(tx("[SIM] texto inventado, nada se captura de tu teclado."))
        self.info(tx("keylogger remoto activo en %s") % rip())
        yield 0.5
        lines = [tx("hola, te mando el informe mañana"), tx("<Tab>usuario.admin<Tab>"), tx("Contrasena123!<Enter>"), tx("google: como borrar mis huellas"),
                 "<Ctrl+C>", tx("reunion a las 10 no se lo digas a nadie"), "ssh root@10.0.0.%d<Enter>" % random.randint(2, 99), "<Backspace><Backspace>ok"]
        for ln in random.sample(lines, 6):
            self.write([("  [%s] " % datetime.datetime.now().strftime("%H:%M:%S"), "dim")], nl=False)
            yield from self.typeline(ln, "warn", 1, 0.04)
            yield 0.3
        self.good(tx("buffer volcado (simulado)"))

    # ───────── SHODAN / WHOIS [SIM] ─────────
    def cmd_shodan(self, a):
        q = " ".join(a)[:40] if a else random.choice(["apache", "webcam", "mongodb", "port:3389", "default password"])
        self.warn(tx("[SIM] resultados inventados."))
        self.info(tx("buscando '%s'") % q)
        yield from self.spin(tx("consultando índice global"), 1.0)
        banners = ["Apache httpd 2.4.49", tx("Hikvision DS-2CD camera"), tx("MongoDB 4.0 sin autenticación"), "Microsoft RDP", tx("nginx 1.18 (admin panel)"),
                   tx("Mosquitto MQTT sin auth"), "Synology DiskStation", tx("Redis sin contraseña"), tx("ONVIF camera"), "OpenSSH 7.4"]
        self.write([(tx("IP                PUERTO  PAÍS            BANNER"), "head")])
        for _ in range(random.randint(7, 11)):
            self.write([("%-17s %-7d %-15s " % (rip(), random.choice([80, 443, 8080, 22, 3389, 27017, 1883, 6379, 554]), random.choice(list(CITIES.values()))[2][:14]), "out"),
                        (random.choice(banners), "info")])
            yield 0.1
        self.good(tx("%s resultados totales") % format(random.randint(300, 900000), ","))

    def cmd_whois(self, a):
        d = a[0][:40] if a else random.choice(TARGETS)
        self.warn(tx("[SIM] datos de registro inventados."))
        yield 0.4
        reg = random.choice(["NameVault Inc.", "Orbital Registrar", "GlobalNames LLC", "Cipher Domains"])
        rows = [(tx("Domain"), d), (tx("Registrar"), reg), (tx("Created"), "%d-%02d-%02d" % (random.randint(2003, 2022), random.randint(1, 12), random.randint(1, 28))),
                (tx("Expires"), "%d-%02d-%02d" % (random.randint(2027, 2031), random.randint(1, 12), random.randint(1, 28))),
                (tx("Name server"), "ns1.%s" % d), (tx("Name server"), "ns2.%s" % d), (tx("Registrant"), tx("REDACTED FOR PRIVACY")),
                ("DNSSEC", random.choice(["unsigned", "signedDelegation"])), (tx("Status"), "clientTransferProhibited")]
        for k, v in rows:
            self.write([("  %-12s " % k, "dim"), (v, "out")])
            yield 0.07

    # ───────── SATÉLITE / CCTV / DRON [SIM] ─────────
    def cmd_satellite(self, a):
        name = a[0].upper()[:12] if a else random.choice(["SAT-07", "SAT-12", "SAT-31", "ORB-44", "GEO-09"])
        self.warn(tx("[SIM] satélite ficticio."))
        self.info(tx("objetivo orbital %s") % name)
        yield from self.progress(tx("calculando ventana de paso"), 14, 0.04)
        yield from self.progress(tx("apuntando antena 14.2 GHz"), 14, 0.04)
        yield from self.progress(tx("enviando comando de override"), 20, 0.04)
        for k, v in (("lat", "%+.2f°" % random.uniform(-60, 60)), ("lon", "%+.2f°" % random.uniform(-180, 180)),
                     ("alt", "%d km" % random.choice([550, 780, 1200, 20200, 35786])), ("vel", "%.2f km/s" % random.uniform(3.0, 7.7)),
                     (tx("batería"), "%d%%" % random.randint(55, 100))):
            self.write([("    %-8s" % k, "dim"), (v, "out")])
            yield 0.1
        self.good(tx("%s bajo control") % name)
        self.app.globe.add_arc("HAV", random.choice(list(CITIES)), "out")

    def cmd_cctv(self, a):
        city = a[0].title()[:14] if a else random.choice([c[2] for c in CITIES.values()])
        self.warn(tx("[SIM] cámaras inventadas."))
        self.info(tx("buscando cámaras expuestas en %s") % city)
        yield from self.spin(tx("barriendo rango"), 1.0)
        spots = [tx("Entrada principal"), tx("Parking P2"), tx("Pasillo B"), tx("Almacén"), tx("Azotea"), tx("Recepción"), tx("Sala de servidores"), tx("Cajero")]
        self.write([(tx("ID      IP               UBICACIÓN           ESTADO"), "head")])
        for s in random.sample(spots, 6):
            st = random.choice([tx("EN VIVO"), tx("EN VIVO"), "BUCLE GRABADO", tx("SIN SEÑAL")])
            self.write([("CAM-%02d  %-16s %-19s " % (random.randint(1, 40), rip(), s), "out"), (st, "ok" if st == "EN VIVO" else "warn" if st == "BUCLE GRABADO" else "err")])
            yield 0.12
        self.good(tx("feeds reproducidos en bucle (simulado)"))

    def cmd_drone(self, a):
        self.warn(tx("[SIM] dron inventado."))
        self.info(tx("escaneando enlaces de control 2.4/5.8 GHz"))
        yield from self.spin(tx("buscando dron"), 1.0)
        self.good(tx("DRN-%s detectado (%s)") % (rhex(3).upper(), random.choice([tx("Quadcopter"), tx("Ala fija"), tx("Hexacóptero")])))
        yield from self.progress(tx("desautenticando mando original"), 16, 0.04)
        yield from self.progress(tx("tomando el enlace"), 16, 0.04)
        for k, v in ((tx("batería"), "%d%%" % random.randint(30, 95)), (tx("altitud"), "%d m" % random.randint(10, 120)),
                     ("GPS", "%.4f, %.4f" % (random.uniform(-60, 60), random.uniform(-180, 180))), ("RTH", tx("desactivado"))):
            self.write([("    %-9s" % k, "dim"), (v, "out")])
            yield 0.1
        self.good(tx("control total del dron"))

    # ───────── EXTRAS DIVERTIDOS ─────────
    def cmd_code(self, a):
        self.info(tx("compilando exploit en tiempo real..."))
        for _ in range(random.randint(16, 24)):
            ln = random.choice(CODE_LINES)
            yield from self.typeline(ln, "ok" if random.random() < 0.7 else "info", 4, 0.006)
            yield random.uniform(0.02, 0.1)
        yield from self.progress("make -j16", 14, 0.03)
        self.good(tx("build OK  ·  exploit.bin (%d bytes)") % random.randint(4000, 90000))

    def cmd_fortune(self, a):
        self.out(tx(random.choice(FORTUNES)), "warn")

    def cmd_selfdestruct(self, a):
        self.warn(tx("PROTOCOLO DE AUTODESTRUCCIÓN ARMADO"))
        for i in range(10, 0, -1):
            self.replace_line([(tx("  autodestrucción en "), "dim"), ("%02d" % i, "err"), (tx("  (Ctrl+C aborta)"), "dim")])
            yield 1.0
        self.write([("", "out")])
        self.app.banner(tx("ABORTED"), tx("era broma: nada fue destruido"), "warn", 3.0)
        self.good(tx("secuencia cancelada por el operador (tú)"))

    # ───────── CRIPTO / UTILIDADES [REAL] ─────────
    def cmd_passgen(self, a):
        try:
            n = max(8, min(64, int(a[0]))) if a else 20
        except ValueError:
            n = 20
        import secrets
        alpha = string.ascii_letters + string.digits + "!@#$%&*?-_"
        pw = "".join(secrets.choice(alpha) for _ in range(n))
        self.write([(tx("contraseña: "), "dim"), (pw, "head")])
        self.write([(tx("entropía ≈ %.0f bits") % (n * math.log2(len(alpha))), "dim")])

    def cmd_entropy(self, a):
        if not a:
            self.bad(tx("uso: entropy <contraseña>"))
            return
        s = " ".join(a)
        pool = 0
        for ok, size in ((any(c.islower() for c in s), 26), (any(c.isupper() for c in s), 26), (any(c.isdigit() for c in s), 10),
                         (any(not c.isalnum() for c in s), 33)):
            pool += size if ok else 0
        bits = len(s) * math.log2(max(2, pool))
        t = (2 ** bits) / 1e10 / 2
        common = s.lower() in [w.lower() for w in DICT_WORDS]
        self.write([(tx("longitud "), "dim"), ("%d" % len(s), "out"), (tx("   alfabeto "), "dim"), ("%d" % pool, "out"), (tx("   entropía "), "dim"), ("%.1f bits" % bits, "info")])
        if common:
            self.write([(tx("¡está en el diccionario! se rompe al instante"), "err")])
        else:
            col = "err" if bits < 40 else ("warn" if bits < 64 else "ok")
            self.write([(tx("tiempo de crackeo (10 mil millones de intentos/s): "), "dim"), (self._human(t), col)])

    def cmd_b64(self, a):
        if not a:
            self.bad(tx("uso: b64 <texto>"))
            return
        self.out(base64.b64encode(" ".join(a).encode()).decode(), "ok")

    def cmd_unb64(self, a):
        try:
            self.out(base64.b64decode("".join(a).encode(), validate=True).decode("utf-8", "replace"), "ok")
        except Exception:
            self.bad(tx("base64 no válido"))

    def cmd_hex(self, a):
        if not a:
            self.bad(tx("uso: hex <texto>"))
            return
        self.out(" ".join("%02x" % b for b in " ".join(a).encode()), "ok")

    def cmd_rot13(self, a):
        import codecs
        self.out(codecs.encode(" ".join(a), "rot_13"), "ok")

    def cmd_morse(self, a):
        s = " ".join(a).upper()
        self.out(" ".join(MORSE.get(c, "?") for c in s), "ok")

    def cmd_caesar(self, a):
        if len(a) < 2:
            self.bad(tx("uso: caesar <n|brute> <texto>"))
            return

        def sh(t, n):
            return "".join(chr((ord(c) - 65 + n) % 26 + 65) if c.isupper() else chr((ord(c) - 97 + n) % 26 + 97) if c.islower() else c for c in t)
        txt = " ".join(a[1:])
        if a[0].lower() == "brute":
            for n in range(1, 26):
                self.write([("%2d  " % n, "dim"), (sh(txt, n), "out")])
        else:
            try:
                self.out(sh(txt, int(a[0])), "ok")
            except ValueError:
                self.bad(tx("el desplazamiento debe ser un número"))

    # ───────── RED REAL [REAL] ─────────
    def cmd_myip(self, a):
        n = self.app.net
        self.info(tx("consultando tu salida a internet..."))
        box = self.bg(lambda b: n._fetch_pub())
        yield from self.wait(box, "ipinfo.io")
        p = n.pub
        if not p:
            self._net_fail()
            return
        for k, v in ((tx("IP pública"), p.get("ip")), ("ISP / AS", p.get("org")), (tx("Ciudad"), ", ".join(x for x in (p.get("city"), p.get("region"), p.get("country")) if x)),
                     (tx("Zona horaria"), p.get("tz")), (tx("IP local"), n.local)):
            if v:
                self.write([("  %-13s" % k, "dim"), (str(v), "ok")])

    def cmd_geoip(self, a):
        if not a:
            self.bad(tx("uso: geoip <ip>"))
            return
        ip = a[0]
        if not all(c in "0123456789abcdefABCDEF.:" for c in ip) or len(ip) > 45:
            self.bad(tx("eso no parece una IP"))
            return
        box = self.bg(lambda b: http_json("https://ipinfo.io/%s/json" % ip, 8))
        yield from self.wait(box, tx("geolocalizando"))
        if box["err"] or not box["res"]:
            self._net_fail(box["err"])
            return
        d = box["res"]
        if d.get("bogon"):
            self.warn(tx("IP reservada/privada: no tiene ubicación pública"))
            return
        for k, f in (("IP", "ip"), ("Host", "hostname"), (tx("Ciudad"), "city"), (tx("Región"), "region"), (tx("País"), "country"), (tx("Coordenadas"), "loc"), (tx("Organización"), "org"), (tx("Zona horaria"), "timezone")):
            if d.get(f):
                self.write([("  %-13s" % k, "dim"), (str(d[f]), "ok")])
        try:
            la, lo = [float(x) for x in d["loc"].split(",")]
            CITIES["TGT"] = (la, lo, d.get("city") or "target")
            self.app.globe.cv["TGT"] = vec(la, lo)
            self.app.globe.add_arc("HAV", "TGT", "trace")
        except Exception:
            pass

    def cmd_dns(self, a):
        if not a:
            self.bad(tx("uso: dns <host>"))
            return
        h = a[0][:100]

        def job(b):
            t0 = time.perf_counter()
            infos = socket.getaddrinfo(h, None)
            ms = (time.perf_counter() - t0) * 1000
            ips = []
            for i in infos:
                if i[4][0] not in ips:
                    ips.append(i[4][0])
            rev = {}
            for ip in ips[:4]:
                try:
                    rev[ip] = socket.gethostbyaddr(ip)[0]
                except Exception:
                    rev[ip] = None
            return ms, ips, rev
        box = self.bg(job)
        yield from self.wait(box, tx("resolviendo %s") % h)
        if box["err"]:
            self.bad(tx("no se pudo resolver %s (%s)") % (h, type(box["err"]).__name__))
            return
        ms, ips, rev = box["res"]
        self.good(tx("%d direcciones en %.0f ms") % (len(ips), ms))
        for ip in ips[:8]:
            self.write([("  %-40s" % ip, "out"), (rev.get(ip) or "", "dim")])

    def cmd_ping(self, a):
        if not a:
            self.bad(tx("uso: ping <host> [n]"))
            return
        h = a[0][:100]
        try:
            n = max(1, min(10, int(a[1]))) if len(a) > 1 else 4
        except ValueError:
            n = 4
        self.info(tx("ping TCP a %s (puerto 443, y 80 si falla)") % h)
        res = []
        for i in range(n):
            def one(b):
                v = tcp_ms(h, 443, 3.0)
                return (v, 443) if v is not None else (tcp_ms(h, 80, 3.0), 80)
            box = self.bg(one)
            while not box["done"]:
                yield 0.05
            v, port = box["res"] if box["res"] else (None, 0)
            res.append(v)
            if v is None:
                self.write([(tx("  seq=%d  sin respuesta") % (i + 1), "err")])
            else:
                self.write([(tx("  seq=%d  tcp/%d  tiempo=") % (i + 1, port), "dim"), ("%.1f ms" % v, "ok" if v < 150 else "warn")])
            yield 0.3
        ok = [x for x in res if x is not None]
        if ok:
            self.good(tx("%d/%d recibidos · min/media/max = %.1f / %.1f / %.1f ms") % (len(ok), n, min(ok), sum(ok) / len(ok), max(ok)))
        else:
            self.bad(tx("0/%d: host inaccesible o puerto filtrado") % n)

    def cmd_headers(self, a):
        if not a:
            self.bad(tx("uso: headers <url>"))
            return
        u = a[0][:200]
        if not u.lower().startswith(("http://", "https://")):
            u = "https://" + u

        def job(b):
            with http_open(u, 8, "HEAD") as r:
                return r.status, r.getheaders()
        box = self.bg(job)
        yield from self.wait(box, tx("pidiendo cabeceras"))
        if box["err"]:
            e = box["err"]
            code = getattr(e, "code", None)
            if code:
                self.warn(tx("el servidor respondió HTTP %s (probablemente rechaza HEAD)") % code)
            else:
                self._net_fail(e)
            return
        st, hs = box["res"]
        self.good("HTTP %s" % st)
        names = [k.lower() for k, _ in hs]
        for k, v in hs:
            self.write([("  %-26s" % k[:26], "info"), (v[:60], "out")])
        miss = [h for h in ("strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options") if h not in names]
        if miss:
            self.write([(tx("faltan cabeceras de seguridad: ") + ", ".join(miss), "warn")])
        else:
            self.write([(tx("buenas cabeceras de seguridad"), "ok")])

    def cmd_ssl(self, a):
        if not a:
            self.bad(tx("uso: ssl <host>"))
            return
        h = a[0].replace("https://", "").split("/")[0][:100]

        def job(b):
            ctx = ssl.create_default_context()
            with socket.create_connection((h, 443), 6) as s:
                with ctx.wrap_socket(s, server_hostname=h) as ss:
                    return ss.getpeercert(), ss.version(), ss.cipher()
        box = self.bg(job)
        yield from self.wait(box, tx("handshake TLS"))
        if box["err"]:
            self.bad(tx("fallo TLS: %s") % type(box["err"]).__name__)
            return
        cert, ver, ciph = box["res"]
        subj = dict(x[0] for x in cert.get("subject", ()))
        iss = dict(x[0] for x in cert.get("issuer", ()))
        try:
            exp = datetime.datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=datetime.timezone.utc)
            left = (exp - datetime.datetime.now(datetime.timezone.utc)).days
        except Exception:
            left = None
        self.write([(tx("  versión TLS  "), "dim"), (str(ver), "ok")])
        self.write([(tx("  cifrado      "), "dim"), ("%s (%s bits)" % (ciph[0], ciph[2]), "out")])
        self.write([(tx("  sujeto       "), "dim"), (subj.get("commonName", "?"), "out")])
        self.write([(tx("  emisor       "), "dim"), ("%s" % iss.get("organizationName", iss.get("commonName", "?")), "out")])
        self.write([(tx("  caduca       "), "dim"), (cert.get("notAfter", "?"), "out"), (tx("  (%s días)") % left if left is not None else "", "ok" if (left or 0) > 30 else "warn")])
        sans = [v for k, v in cert.get("subjectAltName", ()) if k == "DNS"]
        if sans:
            self.write([("  SAN          ", "dim"), (", ".join(sans[:5]) + (" …" if len(sans) > 5 else ""), "dim")])

    def cmd_cve(self, a):
        import re
        if not a or not re.match(r"^CVE-\d{4}-\d{4,7}$", a[0], re.I):
            self.bad(tx("uso: cve CVE-2024-3094"))
            return
        cid = a[0].upper()
        box = self.bg(lambda b: http_json("https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=" + cid, 12))
        yield from self.wait(box, tx("consultando NVD"))
        if box["err"]:
            e = box["err"]
            if getattr(e, "code", None) in (403, 429):
                self.warn(tx("el NVD limita las consultas: espera 30 s y repite"))
            else:
                self._net_fail(e)
            return
        vs = box["res"].get("vulnerabilities", [])
        if not vs:
            self.bad(tx("%s no existe en el NVD") % cid)
            return
        c = vs[0]["cve"]
        desc = next((d["value"] for d in c.get("descriptions", []) if d.get("lang") == "en"), tx("(sin descripción)"))
        score = sev = None
        for key in ("cvssMetricV31", "cvssMetricV40", "cvssMetricV30", "cvssMetricV2"):
            if c.get("metrics", {}).get(key):
                mm = c["metrics"][key][0]
                score = mm["cvssData"].get("baseScore")
                sev = mm.get("baseSeverity") or mm["cvssData"].get("baseSeverity")
                break
        self.write([(cid, "head"), (tx("   publicada "), "dim"), (c.get("published", "?")[:10], "out")])
        if score is not None:
            self.write([("  CVSS ", "dim"), ("%s %s" % (score, sev or ""), "err" if score >= 7 else "warn")])
        for i in range(0, min(len(desc), 520), 70):
            self.out("  " + desc[i:i + 70], "out")
        self.write([(tx("  referencias: %d") % len(c.get("references", [])), "dim")])

    def cmd_kev(self, a):
        n = self.app.net
        if n.kev_state == "loading":
            self.warn(tx("el feed aún se está descargando, espera unos segundos"))
            return
        self.write([(tx("ÚLTIMAS VULNERABILIDADES EXPLOTADAS%s") % ("" if n.kev_state == "live" else tx("  (DATOS DEMO: sin internet)")), "head")])
        for it in n.kev[:12]:
            self.write([("  %-15s" % it["cve"], "err"), ("%-28s" % ("%s %s" % (it["vendor"], it["product"]))[:28], "out"), ("%s" % it["date"], "dim")])
            yield 0.04
        if n.kev_state == "live":
            self.write([(tx("  fuente: CISA KEV · %d en total") % n.kev_total, "dim")])

    def cmd_net(self, a):
        n = self.app.net
        self.write([("UPLINK  ", "dim"), (tx("ONLINE") if n.online else (tx("PROBING") if n.online is None else "OFFLINE"), "ok" if n.online else "err")])
        for h, _ in n.HOSTS:
            d = [x for x in n.lat[h] if x is not None]
            self.write([("  %-16s" % h, "dim"), ("%s" % (tx("%.0f ms (media %.0f)") % (d[-1], sum(d) / len(d)) if d else tx("sin datos")), "out")])
        if n.dns_ms is not None:
            self.write([("  DNS              ", "dim"), ("%.0f ms" % n.dns_ms, "out")])
        if n.dl_mbps is not None:
            self.write([(tx("  Descarga         "), "dim"), ("%.1f Mbps" % n.dl_mbps, "ok")])
        yield 0

    def cmd_localnet(self, a):
        n = self.app.net
        h = socket.gethostname()
        self.write([("  host       ", "dim"), (h, "out")])
        self.write([(tx("  IP local   "), "dim"), (n.local, "ok")])
        try:
            ips = socket.gethostbyname_ex(h)[2]
            self.write([(tx("  direcciones"), "dim"), (" " + ", ".join(ips), "out")])
        except Exception:
            pass
        parts = n.local.split(".")
        if len(parts) == 4:
            self.write([(tx("  puerta enl."), "dim"), (tx(" %s.%s.%s.1 (probable)") % tuple(parts[:3]), "out")])
        self.write([(tx("  SO         "), "dim"), ("%s %s" % (platform.system(), platform.release()), "out")])
        yield 0

    def cmd_speedtest(self, a):
        self.info(tx("descargando datos de speed.cloudflare.com (máx 8 s)..."))

        def job(b):
            t0 = time.time()
            got = 0
            with http_open("https://speed.cloudflare.com/__down?bytes=40000000", 8) as r:
                while time.time() - t0 < 8 and not b["cancel"]:
                    chunk = r.read(65536)
                    if not chunk:
                        break
                    got += len(chunk)
                    b["prog"] = (got, time.time() - t0)
            return b["prog"]
        box = self.bg(job)
        try:
            while not box["done"]:
                if box["prog"]:
                    got, t = box["prog"]
                    mbps = got * 8 / max(0.1, t) / 1e6
                    self.replace_line([(tx("  descargando "), "dim"), ("%6.1f Mbps" % mbps, "ok"), ("  %5.1f MB" % (got / 1e6), "dim")])
                    self.app.stats.net_in.append(min(300, mbps / 8))
                yield 0.2
        finally:
            if not box["done"]:
                box["cancel"] = True
        self.write([("", "out")])
        if box["err"] or not box["res"]:
            self._net_fail(box["err"])
            return
        got, t = box["res"]
        mbps = got * 8 / max(0.1, t) / 1e6
        self.app.net.dl_mbps = mbps
        self.good(tx("descarga: %.1f Mbps (%.1f MB en %.1f s)") % (mbps, got / 1e6, t))

    def cmd_rtrace(self, a):
        if not a:
            self.bad(tx("uso: rtrace <host>"))
            return
        h = a[0][:100]
        if h.startswith("-") or not all(c.isalnum() or c in ".-:_" for c in h):
            self.bad(tx("host no válido"))
            return
        if os.name == "nt":
            cmd = ["tracert", "-d", "-h", "15", "-w", "1500", h]
        else:
            cmd = ["traceroute", "-n", "-m", "15", "-w", "2", h]
        q = queue.Queue()
        try:
            enc = "cp%d" % ctypes.windll.kernel32.GetOEMCP() if os.name == "nt" else "utf-8"
        except Exception:
            enc = "cp850"
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception:
            self.bad(tx("no se encontró '%s' en este sistema") % cmd[0])
            return

        def reader():
            for raw in iter(proc.stdout.readline, b""):
                q.put(raw.decode(enc, "replace").rstrip())
            q.put(None)
        threading.Thread(target=reader, daemon=True).start()
        self.info(tx("traceroute REAL con %s (puede tardar ~30 s)") % cmd[0])
        try:
            while True:
                try:
                    ln = q.get_nowait()
                except queue.Empty:
                    yield 0.1
                    continue
                if ln is None:
                    break
                if ln.strip():
                    self.write([(ln, "out" if "*" not in ln else "warn")])
                    if random.random() < 0.5:
                        self.app.globe.add_arc(random.choice(list(CITIES)), random.choice(list(CITIES)), "trace")
        finally:
            if proc.poll() is None:
                proc.kill()
        self.good(tx("fin del traceroute"))

    def cmd_lscan(self, a):
        self.info(tx("escaneo REAL de TU equipo (127.0.0.1), puertos 1-1024 + habituales"))
        ports = list(range(1, 1025)) + [1433, 1883, 3000, 3306, 5000, 5432, 5900, 6379, 8000, 8080, 8443, 9200, 27017]

        def job(b):
            found = []
            for i, p in enumerate(ports):
                if b["cancel"]:
                    break
                s = socket.socket()
                s.settimeout(0.15)
                try:
                    if s.connect_ex(("127.0.0.1", p)) == 0:
                        found.append(p)
                except Exception:
                    pass
                finally:
                    s.close()
                b["prog"] = (i + 1, len(ports))
            return found
        box = self.bg(job)
        try:
            while not box["done"]:
                if box["prog"]:
                    i, t = box["prog"]
                    self.replace_line([(tx("  escaneando "), "dim"), ("%d/%d" % (i, t), "out")])
                yield 0.15
        finally:
            if not box["done"]:
                box["cancel"] = True
        self.write([("", "out")])
        found = box["res"] or []
        if not found:
            self.good(tx("ningún puerto abierto en localhost: bien cerrado"))
            return
        self.write([(tx("PUERTO   SERVICIO"), "head")])
        for p in found:
            try:
                svc = socket.getservbyport(p)
            except Exception:
                svc = tx("desconocido")
            self.write([("%-8d " % p, "ok"), (svc, "info")])
        self.good(tx("%d puertos abiertos en tu máquina") % len(found))

    # ───────── MINIJUEGO breach ─────────
    def cmd_breach(self, a):
        if self.game:
            return
        self.game = dict(kind="breach", i=0, n=5, ok=0, code="", timer=None, old_prompt=self.prompt)
        self.prompt = "breach> "
        self.out(tx("ROMPE EL FIREWALL"), "head")
        self.out(tx("Teclea cada código antes de que se agote el tiempo. Ctrl+C abandona."), "dim")
        self._breach_next()

    def _breach_next(self):
        g = self.game
        g["i"] += 1
        g["code"] = "-".join(rhex(2).upper() for _ in range(3 + g["i"] // 3))
        lim = max(3.5, 9.0 - g["i"] * 0.9)
        self.write([("[%d/%d] " % (g["i"], g["n"]), "dim"), (g["code"], "head"), ("   (%.1fs)" % lim, "dim")])
        g["timer"] = self.after(int(lim * 1000), self._breach_timeout, g["i"])

    def _breach_timeout(self, i):
        g = self.game
        if g and g["i"] == i:
            self.bad(tx("tiempo agotado"))
            self.app.mission.trace = min(99, self.app.mission.trace + 6)
            self._breach_end_round()

    def game_input(self, line):
        g = self.game
        if g["timer"] is not None:
            self.after_cancel(g["timer"])
            g["timer"] = None
        typed = line.upper().replace("-", "").replace(" ", "")
        if typed == g["code"].replace("-", ""):
            g["ok"] += 1
            self.good(tx("capa rota"))
            self.app.mission.trace = max(0, self.app.mission.trace - 3)
        else:
            self.bad(tx("código incorrecto"))
            self.app.mission.trace = min(99, self.app.mission.trace + 5)
        self._breach_end_round()

    def _breach_end_round(self):
        g = self.game
        if g["i"] < g["n"]:
            self._breach_next()
            return
        self.prompt = g["old_prompt"]
        self.game = None
        ok, n = g["ok"], g["n"]
        if ok == n:
            self.good(tx("FIREWALL ROTO %d/%d · rastreo reducido") % (ok, n))
            self.app.banner(tx("FIREWALL BREACHED"), tx("%d/%d capas") % (ok, n), "ok", 2.5)
        elif ok >= 3:
            self.warn(tx("acceso parcial %d/%d") % (ok, n))
        else:
            self.bad(tx("expulsado del sistema %d/%d · el rastreo sube") % (ok, n))
            self.app.banner(tx("ACCESS DENIED"), "%d/%d" % (ok, n), "bad", 2.5)
        self._render_prompt()

    def abort_game(self):
        g = self.game
        if g and g["timer"] is not None:
            self.after_cancel(g["timer"])
        if g:
            self.prompt = g["old_prompt"]
        self.game = None
        self.warn(tx("minijuego abandonado"))
        self._render_prompt()


# ════════════════════════════════════════════════════════════════════
#  v10: MOTOR DE SONIDO  (todo sintetizado en Python: sin archivos externos)
#  Windows: winsound · macOS: afplay · Linux: paplay/aplay
# ════════════════════════════════════════════════════════════════════
SR = 22050
PRIO = {"granted": 3, "denied": 3, "alarm": 3, "levelup": 3, "boot": 3, "matrix": 3, "glitch": 2, "crit": 2, "warn3": 2, "voice_on": 2,
        "voice_off": 2, "mode": 2, "login": 3, "theme": 2, "ping": 1, "infect": 1, "arc": 1, "phase": 1, "ok": 1, "err": 1, "warn": 1, "data": 0, "copy": 1, "paste": 1}


def _nn(dur):
    return max(1, int(SR * dur))


def tone(freq, dur, kind="sine", decay=5.0, attack=0.003, f_end=None):
    n = _nn(dur)
    out = [0.0] * n
    ph, f = 0.0, float(freq)
    df = 0.0 if f_end is None else (f_end - freq) / float(n)
    a_n = max(1, int(SR * attack))
    tw = 2 * math.pi
    for i in range(n):
        ph += tw * f / SR
        f += df
        if kind == "sine":
            s = math.sin(ph)
        elif kind == "square":
            s = 0.55 if math.sin(ph) >= 0 else -0.55
        elif kind == "saw":
            s = ((ph / tw) % 1.0) * 2 - 1
        else:
            s = abs(((ph / tw) % 1.0) * 4 - 2) - 1
        out[i] = s * (i / a_n if i < a_n else 1.0) * math.exp(-decay * i / n)
    return out


def noise(dur, decay=20.0, lp=0.6, seed=None, swell=False):
    r = random.Random(seed)
    n = _nn(dur)
    y, out = 0.0, [0.0] * n
    for i in range(n):
        y += lp * (r.uniform(-1, 1) - y)
        env = math.sin(math.pi * i / n) if swell else math.exp(-decay * i / n)
        out[i] = y * env
    return out


def mixl(*layers):
    """layers: (samples, offset_seg, ganancia)"""
    n = max(int(o * SR) + len(s) for s, o, g in layers)
    out = [0.0] * n
    for s, o, g in layers:
        b = int(o * SR)
        for i, v in enumerate(s):
            out[b + i] += v * g
    return out


def bitcrush(s, step=0.25):
    return [round(v / step) * step for v in s]


def _synth_all():
    R = random.Random(7)
    D = {}  # nombre -> (lista de variantes, pico)

    def add(name, variants, peak=0.8):
        D[name] = ([v for v in variants], peak)
    # teclado mecánico
    mech = []
    for k in range(5):
        mech.append(mixl((tone(R.uniform(140, 160), 0.04, "sine", 9), 0, 0.8), (noise(0.012, 7, R.uniform(0.5, 0.9), seed=k), 0, 1.0),
                         (noise(0.008, 9, 0.8, seed=50 + k), 0.009, 0.45)))
    add("mech_char", mech, 0.55)
    add("mech_space", [mixl((tone(92, 0.07, "sine", 7), 0, 1.0), (noise(0.02, 6, 0.5, seed=3), 0, 0.8), (noise(0.01, 9, 0.7, seed=4), 0.014, 0.5))], 0.65)
    add("mech_enter", [mixl((tone(80, 0.09, "sine", 6), 0, 1.0), (noise(0.025, 5, 0.55, seed=5), 0, 0.9), (noise(0.012, 8, 0.8, seed=6), 0.02, 0.6),
                            (tone(1320, 0.06, "sine", 8), 0.085, 0.25))], 0.75)
    add("mech_bs", [mixl((tone(150, 0.03, "sine", 10), 0, 0.7), (noise(0.01, 8, 0.7, seed=8), 0, 0.8))], 0.45)
    # teclado retro (blips de terminal de película)
    add("retro_char", [tone(f, 0.03, "square", 6) for f in (1320, 1350, 1290, 1330, 1310, 1340)], 0.3)
    add("retro_space", [tone(440, 0.04, "square", 6)], 0.35)
    add("retro_enter", [mixl((tone(660, 0.05, "square", 5), 0, 1.0), (tone(990, 0.07, "square", 5), 0.055, 1.0))], 0.4)
    add("retro_bs", [tone(330, 0.04, "square", 6)], 0.35)
    # teclado suave
    add("soft_char", [mixl((noise(0.006, 8, 0.3, seed=20 + k), 0, 0.8), (tone(R.uniform(270, 290), 0.022, "sine", 9), 0, 0.5)) for k in range(4)], 0.35)
    add("soft_space", [mixl((noise(0.01, 7, 0.25, seed=30), 0, 0.8), (tone(180, 0.04, "sine", 8), 0, 0.7))], 0.4)
    add("soft_enter", [mixl((noise(0.012, 6, 0.3, seed=31), 0, 0.8), (tone(150, 0.06, "sine", 7), 0, 0.8), (tone(880, 0.05, "sine", 8), 0.05, 0.2))], 0.45)
    add("soft_bs", [mixl((noise(0.006, 9, 0.3, seed=32), 0, 0.7), (tone(200, 0.02, "sine", 10), 0, 0.5))], 0.3)
    # interfaz
    add("ok", [mixl((tone(880, 0.07, "sine", 6), 0, 1.0), (tone(1320, 0.11, "sine", 6), 0.07, 1.0))], 0.45)
    add("err", [mixl((tone(130, 0.22, "saw", 4), 0, 0.9), (tone(97, 0.22, "square", 4), 0, 0.6))], 0.55)
    add("warn", [mixl((tone(660, 0.055, "sine", 3), 0, 1.0), (tone(660, 0.055, "sine", 3), 0.09, 1.0))], 0.45)
    add("warn3", [mixl(*[(tone(740, 0.07, "square", 3), 0.13 * i, 0.9) for i in range(3)])], 0.5)
    add("data", [tone(R.uniform(1500, 3200), 0.02, "sine", 5) for _ in range(5)], 0.2)
    add("ping", [mixl((tone(1200, 0.35, "sine", 6), 0, 1.0), (tone(1200, 0.35, "sine", 6), 0.13, 0.35), (tone(1200, 0.35, "sine", 6), 0.26, 0.15))], 0.35)
    add("infect", [bitcrush(mixl((noise(0.28, 7, 0.9, seed=40), 0, 0.9), (tone(900, 0.28, "saw", 5, f_end=120), 0, 0.5)), 0.2)], 0.5)
    add("arc", [mixl((noise(0.3, 0, 0.35, seed=41, swell=True), 0, 0.8), (tone(300, 0.3, "sine", 2, f_end=1400), 0, 0.35))], 0.4)
    add("crit", [mixl((tone(420, 0.09, "square", 3), 0, 1.0), (tone(420, 0.09, "square", 3), 0.14, 1.0), (tone(300, 0.14, "square", 3), 0.28, 1.0))], 0.45)
    add("phase", [tone(600, 0.1, "tri", 5, f_end=900)], 0.4)
    add("theme", [mixl((noise(0.16, 0, 0.5, seed=42, swell=True), 0, 0.7), (tone(300, 0.16, "sine", 2, f_end=1300), 0, 0.3))], 0.4)
    add("copy", [mixl((tone(1500, 0.035, "sine", 6), 0, 1.0), (tone(2000, 0.035, "sine", 6), 0.03, 0.8))], 0.3)
    add("paste", [mixl((tone(1800, 0.03, "sine", 6), 0, 0.8), (tone(1300, 0.04, "sine", 6), 0.025, 1.0))], 0.3)
    add("mode", [mixl((tone(400, 0.12, "tri", 3, f_end=1000), 0, 1.0), (noise(0.12, 0, 0.4, seed=43, swell=True), 0, 0.3))], 0.4)
    add("voice_on", [mixl((tone(1047, 0.16, "sine", 4), 0, 0.9), (tone(1568, 0.26, "sine", 4), 0.1, 0.9), (tone(2093, 0.3, "sine", 5), 0.1, 0.25))], 0.4)
    add("voice_off", [mixl((tone(1568, 0.14, "sine", 4), 0, 0.9), (tone(1047, 0.24, "sine", 4), 0.1, 0.9))], 0.4)
    add("glitch", [bitcrush(mixl(*[(noise(R.uniform(0.02, 0.06), 6, R.uniform(0.5, 1.0), seed=60 + i), R.uniform(0, 0.3), R.uniform(0.5, 1.0)) for i in range(6)]
                                + [(tone(R.uniform(200, 2200), 0.05, "square", 4), R.uniform(0, 0.3), 0.5) for _ in range(3)]), 0.3)], 0.55)
    # grandes eventos
    arp = [(tone(f, 0.22, "square", 4, attack=0.004), 0.085 * i, 0.55) for i, f in enumerate((523, 659, 784, 1047))]
    add("granted", [mixl((noise(0.35, 0, 0.5, seed=44, swell=True), 0, 0.35), *arp, (tone(1047, 0.5, "sine", 3), 0.34, 0.7), (tone(2093, 0.5, "sine", 4), 0.34, 0.18))], 0.6)
    add("login", D["granted"][0], 0.6)
    add("denied", [mixl((tone(330, 0.3, "saw", 3, f_end=200), 0, 0.8), (tone(220, 0.34, "square", 3, f_end=110), 0.18, 0.7))], 0.6)
    sir = []
    n = _nn(2.2)
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = 800 + 250 * math.sin(2 * math.pi * 1.15 * t)
        ph += 2 * math.pi * f / SR
        sir.append((0.5 if math.sin(ph) >= 0 else -0.5) * (min(1, i / 600.0)) * (1 - 0.3 * i / n))
    add("alarm", [sir], 0.55)
    add("levelup", [mixl(*[(tone(f, 0.3, "tri", 3), 0.1 * i, 0.7) for i, f in enumerate((523, 659, 784, 1047, 1319))], (tone(1568, 0.6, "sine", 3), 0.5, 0.6))], 0.55)
    boot = mixl((tone(55, 0.9, "saw", 0, f_end=420, attack=0.2), 0, 0.5), (noise(0.9, 0, 0.12, seed=45, swell=True), 0, 0.7),
                *[(tone(880, 0.07, "square", 4), 0.95 + 0.11 * i, 0.5) for i in range(3)])
    add("boot", [boot], 0.55)
    rum = mixl((tone(48, 1.7, "sine", 1.2), 0, 1.0), (noise(1.7, 0, 0.06, seed=46, swell=True), 0, 0.9),
               *[(tone(R.uniform(1200, 3500), 0.04, "sine", 5), R.uniform(0.1, 1.6), 0.3) for _ in range(14)])
    add("matrix", [rum], 0.6)
    return D


def snd(app, name, **kw):
    try:
        return app.sound.play(name, **kw)
    except Exception:
        return False


HELP_SECTIONS.insert(0, ("SONIDO  [sintetizado en Python, sin archivos]", [
    ("sonido on | off | F9", "por defecto suenan: las teclas al escribir y la entrada a la consola"), ("sonido volumen 0..100", "volumen de efectos y teclas"),
    ("sonido teclas mecanica|retro|suave|off", "cómo suena al escribir (estilo película)"), ("sonido efectos on|off", "EXTRA (apagado por defecto): alarmas, radar, avisos de los paneles"),
    ("sonido probar [nombre]", "escucha todos los efectos"), ("sonido lista | estado", "")]))


class Sound:
    KEYSTYLES = ("mech", "retro", "soft")
    ALWAYS = ("boot", "login", "mode")   # entrar a la consola: suenan siempre (junto con las teclas)

    def __init__(self, app, cfg, active=True):
        self.app, self.cfg = app, cfg
        self.files, self.base = {}, {}
        self.dir = None
        self.ready = False
        self.busy_until = 0.0
        self.cur_prio = 0
        self.last = {}
        self.proc = None
        self.ws = None
        self.player = None
        self.err = ""
        self.gain_applied = None
        try:
            import winsound
            self.ws = winsound
        except ImportError:
            for p in ("afplay", "paplay", "aplay"):
                if shutil.which(p):
                    self.player = p
                    break
        self.hw = bool(self.ws or self.player)
        if active and self.hw:
            threading.Thread(target=self._build, daemon=True).start()
            atexit.register(self.shutdown)

    @property
    def names(self):
        return sorted(self.base) if self.base else sorted(PRIO)

    def _gain(self):
        v = max(0, min(100, int(self.cfg.get("svol"))))
        return (v / 100.0) ** 1.4

    def _build(self):
        try:
            self.dir = tempfile.mkdtemp(prefix="nexus_snd_")
            for name, (variants, peak) in _synth_all().items():
                arrs = []
                for s in variants:
                    mx = max(0.001, max(abs(v) for v in s))
                    arrs.append(array.array("h", [int(max(-1.0, min(1.0, v / mx * peak)) * 32767) for v in s]))
                self.base[name] = arrs
            self._write_all()
            self.ready = True
        except Exception as e:
            self.err = "%s: %s" % (type(e).__name__, e)

    def _write_all(self):
        g = self._gain()
        for name, arrs in self.base.items():
            lst = []
            for i, a in enumerate(arrs):
                path = os.path.join(self.dir, "%s_%d.wav" % (name, i))
                pcm = array.array("h", [int(v * g) for v in a])
                if sys.byteorder == "big":
                    pcm.byteswap()
                with wave.open(path, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(SR)
                    w.writeframes(pcm.tobytes())
                lst.append((path, len(a) / float(SR)))
            self.files[name] = lst
        self.gain_applied = g

    def set_volume(self, v):
        self.cfg.set("svol", max(0, min(100, int(v))))
        if self.ready:
            threading.Thread(target=lambda: self._write_all(), daemon=True).start()

    def play(self, name, prio=None, gap=0.0, force=False):
        try:
            if not (self.ready and self.cfg.get("sound")) or getattr(self.app, "muted", False):
                return False
            iskey = name.split("_")[0] in self.KEYSTYLES
            if not (iskey or force or name in self.ALWAYS or self.cfg.get("fx")):
                return False
            v = self.files.get(name)
            if not v:
                return False
            now = time.time()
            if gap and now - self.last.get(name, 0.0) < gap:
                return False
            p = PRIO.get(name, 1) if prio is None else prio
            if now < self.busy_until and p < self.cur_prio and not iskey:
                return False
            path, dur = random.choice(v)
            self.last[name] = now
            if not iskey:
                self.busy_until, self.cur_prio = now + dur, p
            if self.ws:
                self.ws.PlaySound(path, self.ws.SND_FILENAME | self.ws.SND_ASYNC | self.ws.SND_NODEFAULT)
            elif self.player:
                if self.proc is not None and self.proc.poll() is None:
                    self.proc.kill()
                self.proc = subprocess.Popen([self.player, "-q", path] if self.player == "aplay" else [self.player, path],
                                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception as e:
            self.err = "%s: %s" % (type(e).__name__, e)
            return False

    def key(self, kind="char", gap=0.0):
        st = self.cfg.get("keys")
        if st not in self.KEYSTYLES:
            return False
        return self.play("%s_%s" % (st, kind), prio=0, gap=gap)

    def shutdown(self):
        try:
            if self.ws:
                self.ws.PlaySound(None, self.ws.SND_PURGE)
            if self.proc is not None:
                self.proc.kill()
        except Exception:
            pass
        try:
            if self.dir:
                shutil.rmtree(self.dir, ignore_errors=True)
        except Exception:
            pass


class ExtraCmds3:
    def _snd(self, name, **kw):
        return snd(self.app, name, **kw)

    def _snd_key(self, kind="char", **kw):
        try:
            return self.app.sound.key(kind, **kw)
        except Exception:
            return False

    def cmd_sonido(self, a):
        s, cfg = self.app.sound, self.app.cfg
        sub = a[0].lower() if a else "estado"
        arg = a[1:]
        if sub in ("on", "activar", "si", "1", "enable", "yes"):
            cfg.set("sound", True)
            self.good(tx("sonido ACTIVADO"))
            s.play("ok")
        elif sub in ("off", "desactivar", "no", "0", "disable"):
            cfg.set("sound", False)
            self.good(tx("sonido desactivado"))
        elif sub in ("volumen", "vol", "volume"):
            try:
                s.set_volume(int(arg[0]))
                self.good(tx("volumen de efectos: %d") % cfg.get("svol"))
                s.play("ok")
            except Exception:
                self.info(tx("uso: sonido volumen 0..100   (actual %d)") % cfg.get("svol"))
        elif sub in ("teclas", "teclado", "keys"):
            k = (arg[0].lower() if arg else "")
            k = {"mecanica": "mech", "mecánica": "mech", "mech": "mech", "retro": "retro", "suave": "soft", "soft": "soft", "off": "off", "no": "off"}.get(k)
            if k:
                cfg.set("keys", k)
                self.good(tx("sonido de teclas: %s") % k)
                s.key("enter")
            else:
                self.info(tx("estilos: mecanica · retro · suave · off      actual: %s") % cfg.get("keys"))
        elif sub in ("efectos", "sfx", "fx", "effects"):
            on = (arg[0].lower() in ("on", "si", "1", "yes", "enable")) if arg else not cfg.get("fx")
            cfg.set("fx", on)
            self.good(tx("efectos extra de paneles %s") % (tx("ACTIVADOS (alarmas, radar, avisos)") if on else tx("desactivados: solo teclas y entrada")))
        elif sub in ("probar", "test", "play"):
            names = [n for n in s.names if n in s.files]
            if arg and arg[0] in s.files:
                names = [arg[0]]
            if not s.ready:
                self.warn(tx("el motor de sonido no está listo (%s)") % (s.err or tx("sin salida de audio en este sistema")))
                return
            for n in names[:40]:
                self.write([("  ♪ %s" % n, "dim")])
                s.busy_until = 0
                s.play(n, prio=9, force=True)
                yield max(0.25, (s.files[n][0][1] if s.files.get(n) else 0.2) + 0.12)
        elif sub in ("lista", "list"):
            self.write([(tx("EFECTOS: ") + " ".join(n for n in s.names if not n.split("_")[0] in Sound.KEYSTYLES), "out")])
            self.write([(tx("TECLAS:  mech · retro · soft   (sonido teclas <estilo>)"), "dim")])
        else:
            self.write([(tx("SONIDO"), "head")])
            self.write([(tx("  estado        "), "dim"), (tx("ACTIVADO") if cfg.get("sound") else tx("desactivado"), "ok" if cfg.get("sound") else "warn")])
            self.write([(tx("  motor         "), "dim"), ((tx("listo · %d efectos") % len(s.files)) if s.ready else (tx("no disponible: ") + (s.err or tx("sin audio / cargando"))), "out")])
            self.write([(tx("  volumen       "), "dim"), ("%d" % cfg.get("svol"), "out")])
            self.write([(tx("  teclas        "), "dim"), (cfg.get("keys"), "out")])
            self.write([(tx("  efectos extra "), "dim"), (tx("sí (alarmas, radar, avisos)") if cfg.get("fx") else tx("no (solo teclas y entrada a la consola)"), "out")])
            self.write([(tx("  uso: sonido on|off · volumen N · teclas mecanica|retro|suave|off · efectos on|off · probar [nombre] · lista   (F9 = on/off)"), "dim")])
        yield 0


# ════════════════════════════════════════════════════════════════════
#  v9: MODOS DE TERMINAL (NEXUS · WINDOWS · SSH · NOVA) + COMANDOS NUEVOS
#  Mixin ExtraCmds2: va ANTES de ExtraCmds, así que sobreescribe help/sysinfo/uptime.
# ════════════════════════════════════════════════════════════════════
WIN_HINT = {"dir", "ipconfig", "tasklist", "systeminfo", "type", "copy", "del", "mkdir", "md", "cmd", "powershell", "netsh",
            "taskkill", "where", "ver", "tree", "arp", "nslookup", "tracert", "route", "getmac", "wmic", "sc", "reg",
            "chkdsk", "cls", "move", "ren", "rename", "attrib", "findstr", "more", "notepad", "calc", "mklink", "robocopy"}
DANGER = re.compile(r"(?i)(^|[\s&|;(])(format|diskpart|bcdedit|shutdown|mkfs|rm\s+-r[f]*|del\s+/[sqf]|erase\s+/[sqf]|"
                    r"rd\s+/s|rmdir\s+/s)(\s|$)|reg\s+delete|cipher\s+/w|vssadmin\s+delete|wbadmin\s+delete|"
                    r"net\s+user\s+\S+\s+/(add|delete)|net\s+user\s+\S+\s+\S+\s+/add|netsh\s+advfirewall\s+(reset|set\s+\w+\s+state\s+off)")
OUI = {"00:50:56": "VMware", "00:0c:29": "VMware", "08:00:27": "VirtualBox", "b8:27:eb": "Raspberry Pi", "dc:a6:32": "Raspberry Pi",
       "e4:5f:01": "Raspberry Pi", "00:15:5d": "Microsoft Hyper-V", "52:54:00": "QEMU/KVM"}

CONTRACTS = [
    ("Escanea 3 objetivos distintos", {"scan", "nmap"}, 3, 90), ("Lanza 2 ataques DDoS", {"ddos"}, 2, 100),
    ("Completa una intrusión completa", {"hack"}, 1, 140), ("Rompe un firewall en el minijuego", {"breach"}, 1, 80),
    ("Haz 4 consultas de red reales", {"myip", "ping", "dns", "headers", "ssl", "geoip", "cve", "kev", "speedtest", "rtrace", "lan", "wifiscan"}, 4, 110),
    ("Prueba 3 vectores web (sqli, xss, nikto, dirb)", {"sqli", "xss", "nikto", "dirb"}, 3, 100),
    ("Pivota y escala privilegios", {"pivot", "privesc"}, 2, 120), ("Oculta tu rastro: tor, vpn o ghost", {"tor", "vpn", "ghost"}, 2, 70),
    ("Exfiltra datos de un objetivo", {"exfil"}, 1, 110), ("Conéctate por ssh a un servidor", {"ssh"}, 1, 120),
]
EVENTS = [
    ("WARN", "Escaneo de puertos detectado desde {ip}", 2, "Detecto un escaneo de puertos desde {ip}."),
    ("INFO", "Honeypot {host} activó una alerta silenciosa", 0, None),
    ("WARN", "Intento de fuerza bruta SSH contra tu nodo desde {ip}", 3, "Alguien intenta forzar tu acceso desde {ip}."),
    ("OK", "Nuevo CVE crítico publicado: CVE-2026-{n}", 0, "Acaba de publicarse una vulnerabilidad crítica."),
    ("CRIT", "Firewall contraatacó: sonda de rastreo desde {ip}", 6, "Atención, el objetivo nos está rastreando."),
    ("INFO", "Relé tor {hx} se unió a tu circuito", -3, None),
    ("WARN", "Latencia anómala en el enlace SAT-07", 0, None),
    ("OK", "Zero-day cache actualizada (+1 elemento)", 0, "He añadido un nuevo día cero a la reserva."),
    ("CRIT", "Intrusión detectada en subred 10.{n}.0.0/16", 5, "Hay actividad hostil en la subred interna."),
    ("INFO", "Rotación de claves completada ({hx})", 0, None),
    ("WARN", "Un analista del objetivo abrió una sesión de respuesta a incidentes", 4, "Cuidado, parece que hay un analista mirando."),
    ("OK", "Entropía regenerada: pool 4096 bits", 0, None),
]
HELP_SECTIONS[:0] = [
    ("MODOS DE LA TERMINAL  [dos mundos separados]", [
        ("win | F6", "entra en modo WINDOWS: comandos REALES de cmd (dir, ipconfig...)"), ("win <comando>", "ejecuta UN comando de Windows y vuelve"),
        ("nexus", "(dentro de win/ssh/nova) vuelve al terminal NEXUS"), ("ssh [usuario@]host", "sesión remota SIMULADA con su propio shell"),
        ("nova [texto]", "modo conversación con la IA (sin texto: chat; con texto: una pregunta)")]),
    ("NOVA // VOZ  [bilingüe es/en · tú decides si habla]", [
        ("voz on | off | F7", "activa o desactiva la voz de Nova"), ("voz probar [es|en] [texto] · voz demo", "Nova habla (demo = español e inglés)"),
        ("voz idioma es|en|auto", "idioma de Nova (auto = el que tú escribas)"), ("voz estilo elegante|sensual|natural|vivaz", "tono y ritmo de la voz"),
        ("voz elegir <nombre>", "elige una voz (elvira, dalia, sonia, aria, jenny...)"), ("voz voces", "lista de voces disponibles"),
        ("voz velocidad -5..5 · voz volumen 0..100", ""), ("voz narrar on|off", "que Nova comente lo que haces"),
        ("voz instalar", "instala edge-tts: voz neuronal NATURAL, nada robótica"), ("voz motor auto|sapi|neural · estado · nombre X · parar", "")]),
    ("PROGRESO Y EXTRAS", [
        ("rank | perfil", "tu rango, experiencia y estadísticas"), ("briefing", "contrato con recompensa de XP"),
        ("matrix | F8", "lluvia de código a pantalla completa"), ("glitch", "fallo visual de película"),
        ("copiar [todo]", "copia la última salida (o toda la consola) al portapapeles"),
        ("ratón / Ctrl+C / Ctrl+V", "seleccionar, copiar (si hay selección) y pegar; clic derecho = menú")]),
]
HELP_SECTIONS.extend([
    ("OFENSIVO 2  [SIM: teatro]", [
        ("nikto [url]", "auditoría de servidor web"), ("payload [tipo]", "genera una carga útil (ficticia)"), ("pivot [host]", "salta a la red interna"),
        ("privesc", "escalada de privilegios"), ("tor", "circuito de 3 saltos"), ("zeroday", "usa un día cero de tu reserva"),
        ("neural", "IA generadora de exploits"), ("exfil [obj]", "exfiltración de datos"), ("sniff [iface]", "captura de paquetes"),
        ("fuzz [obj]", "fuzzer que provoca un crash"), ("honeypot [ip]", "¿es una trampa?"), ("stego <texto>", "oculta un mensaje en una imagen"),
        ("bluetooth", "dispositivos BLE cercanos (inventados)"), ("rfid", "clonación de tarjeta"), ("gps [ciudad]", "falsifica tu posición"),
        ("firmware", "analiza firmware de router"), ("radio", "escáner SDR"), ("scada", "planta industrial ficticia")]),
    ("TU EQUIPO  [REAL: solo lectura]", [
        ("hostinfo | sysinfo", "datos reales de tu PC"), ("uptime", "tiempo real encendido"), ("battery", "batería"),
        ("disks", "discos y espacio libre"), ("procs", "procesos que más memoria usan"), ("conns", "conexiones de red activas"),
        ("netcfg", "configuración de red (ipconfig)"), ("lan [sweep]", "dispositivos de tu red local"), ("wifiscan", "redes wifi cercanas reales"),
        ("portcheck <host> <puertos>", "comprueba puertos TCP"), ("subdomains <dominio>", "DNS de subdominios comunes"), ("hashfile <ruta>", "md5 + sha256 de un archivo")]),
])


class ExtraCmds2:
    mode = "nexus"
    _prompt_over = None
    pending = None
    ssh = None
    wcwd = None
    wenv = None

    # ───────── ayuda ─────────
    def cmd_help(self, a):
        key = norm(" ".join(a))
        key = ({"voz": "voice", "sonido": "sound", "copiar": "copy", "idioma": "lang"} if LNG["v"] == "en"
               else {"voice": "voz", "sound": "sonido", "copy": "copiar", "lang": "idioma"}).get(key, key)
        shown = 0
        for title, items in HELP_SECTIONS:
            rows = [(tx(c), tx(d)) for c, d in items if not key or key in norm(tx(c)) or key in norm(tx(d)) or key in norm(tx(title))]
            if not rows:
                continue
            self.out(tx(title), "head")
            for c, d in rows:
                self.write([("  %-40s" % c, "info"), (d, "dim")])
                shown += 1
                yield 0.01
            self.out("")
        if not shown:
            self.warn(tx("nada coincide con '%s'. Prueba: help win · help voz · help real · help sim") % key)
        else:
            self.out(tx("  Tab autocompleta · ↑/↓ historial · Ctrl+C aborta · F4 hack · F5 juego · F6 Windows · F7 voz · F8 matrix · ratón selecciona · Ctrl+C copia · Ctrl+V pega · clic dcho menú · 'help <palabra>' filtra"), "dim")
            self.out(tx("  Ctrl+↑ / Ctrl+↓ jump between categories · Ctrl+Home / Ctrl+End top / bottom · PgUp / PgDn scroll"), "dim")

    # ───────── prompt / modos ─────────
    @property
    def prompt(self):
        if self._prompt_over is not None:
            return self._prompt_over
        if self.mode == "win":
            return "%s> " % self.wcwd
        if self.mode == "chat":
            return tx("tú ▸ ")
        if self.mode == "ssh" and self.ssh:
            return "%s@%s:%s%s " % (self.ssh["user"], self.ssh["host"].split(".")[0][:14], self.ssh["tilde"](), "#" if self.ssh["user"] == "root" else "$")
        return "%s@nexus:~# " % self.user

    @prompt.setter
    def prompt(self, v):
        self._prompt_over = v

    @property
    def ptag(self):
        return {"win": "winp", "chat": "nova", "ssh": "sshp"}.get(self.mode, "prompt")

    @property
    def itag(self):
        return {"win": "winin", "chat": "novain"}.get(self.mode, "input")

    def _init_modes(self):
        self.mode = "nexus"
        self.pending = None
        self.ssh = None
        self.wcwd = os.path.expanduser("~")
        self.wenv = dict(os.environ)

    def _mode_tags(self):
        tg = self.text.tag_configure
        tg("winp", foreground="#ffffff")
        tg("winin", foreground="#e8e8e8")
        tg("winout", foreground="#c0c0c0")
        tg("nova", foreground="#ff8ad8")
        tg("novain", foreground=T.hi)
        tg("novat", foreground=T.hi)
        tg("sshp", foreground=T.warn)
        tg("sshout", foreground=mix(T.fg, T.warn, 0.35))

    def _border(self):
        return T.dim if self.mode == "nexus" else self.mode_color()

    def mode_color(self):
        return {"win": "#c0c0c0", "chat": "#ff8ad8", "ssh": T.warn}.get(self.mode, T.fg)

    def bar_title(self):
        return {"win": tx("WINDOWS CMD // REAL SHELL"), "chat": tx("NOVA // CONVERSACIÓN"), "ssh": tx("SSH // SESIÓN REMOTA [SIM]")}.get(self.mode, "TERMINAL // ROOT SHELL")

    def bar_sub(self):
        if self.mode == "win":
            return tx("'nexus' vuelve · F6")
        if self.mode == "chat":
            return tx("'salir' vuelve · /cmd ejecuta")
        if self.mode == "ssh" and self.ssh:
            return "%s@%s" % (self.ssh["user"], self.ssh["host"])
        return "/bin/ghostsh  pid %d" % os.getpid()

    def set_mode(self, mode, quiet=False):
        self.mode = mode
        self._prompt_over = None
        if mode != "ssh":
            self.ssh = None
        try:
            self.configure(highlightbackground=self._border())
            self._draw_bar()
        except Exception:
            pass
        if not quiet:
            try:
                self.app.nova.narrate("mode_" + mode, prio=2)
            except Exception:
                pass
        self.app.log("INFO", tx("Modo de terminal: %s") % mode.upper())
        if not quiet:
            self._snd("mode")

    def _trim(self):
        try:
            n = int(self.text.index("end-1c").split(".")[0])
            if n > 3500:
                self._unlock()
                self.text.delete("1.0", "%d.0" % (n - 2800))
                self._lock()
        except Exception:
            pass

    # ───────── selección, copiar y pegar ─────────
    def _clear_sel(self):
        try:
            self.text.tag_remove("sel", "1.0", "end")
        except Exception:
            pass

    def get_selection(self):
        try:
            return self.text.get("sel.first", "sel.last")
        except tk.TclError:
            return ""

    def _clip(self, s):
        self.clipboard_clear()
        self.clipboard_append(s)

    def copy_selection(self, clear=True):
        s = self.get_selection().replace("█", "")
        if not s:
            return False
        self._clip(s)
        if clear:
            self._clear_sel()
        self.app.log("INFO", tx("Copiados %d caracteres al portapapeles") % len(s))
        self._snd("copy")
        return True

    def select_all(self):
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", "1.0", "end-1c")

    def paste(self):
        if self.busy:
            return
        try:
            s = self.clipboard_get()
        except tk.TclError:
            return
        s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
        s = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", s)
        if "\n" in s:  # varias líneas: se unen en una sola para que decidas tú con Enter
            s = " ".join(x.strip() for x in s.split("\n") if x.strip())
        self._clear_sel()
        self.buf += s[:2000]
        self._snd("paste")
        self._render_prompt()

    def _m_press(self, e):
        self._clear_sel()
        self._anchor = self.text.index("@%d,%d" % (e.x, e.y))
        return "break"

    def _m_drag(self, e):
        if self._anchor is None:
            return "break"
        cur = self.text.index("@%d,%d" % (e.x, e.y))
        a, b = (self._anchor, cur) if self.text.compare(self._anchor, "<=", cur) else (cur, self._anchor)
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", a, b)
        h = self.text.winfo_height()
        if e.y < 0:
            self.text.yview_scroll(-1, "units")
        elif e.y > h:
            self.text.yview_scroll(1, "units")
        return "break"

    def _m_word(self, e):
        self._anchor = None
        i = self.text.index("@%d,%d" % (e.x, e.y))
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", i + " wordstart", i + " wordend")
        return "break"

    def _m_line(self, e):
        self._anchor = None
        i = self.text.index("@%d,%d" % (e.x, e.y))
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", i + " linestart", i + " lineend")
        return "break"

    def _m_menu(self, e):
        has = bool(self.get_selection())
        mn = tk.Menu(self, tearoff=0, bg=T.bg, fg=T.fg, activebackground=T.dim, activeforeground=T.hi, bd=1, relief="flat")
        mn.add_command(label=tx("Copiar          Ctrl+C"), command=self.copy_selection, state="normal" if has else "disabled")
        mn.add_command(label=tx("Pegar            Ctrl+V"), command=self.paste)
        mn.add_command(label=tx("Seleccionar todo  Ctrl+A"), command=self.select_all)
        mn.add_separator()
        mn.add_command(label=tx("Copiar la última salida"), command=self.copy_last)
        mn.add_command(label=tx("Limpiar pantalla"), command=lambda: (self.cmd_clear([]), self._render_prompt()))
        try:
            mn.tk_popup(e.x_root, e.y_root)
        finally:
            mn.grab_release()
        return "break"

    def _last_output(self):
        txt = self.text.get("m_prev", "m_cur").replace("█", "")
        lines = txt.split("\n")[1:]  # la primera línea es el prompt + comando
        return "\n".join(lines).strip("\n")

    def copy_last(self):
        s = self._last_output()
        if not s:
            self.warn(tx("no hay salida anterior que copiar"))
            return False
        self._clip(s)
        self.app.log("INFO", tx("Copiada la última salida (%d caracteres)") % len(s))
        return True

    def cmd_copiar(self, a):
        if a and a[0].lower() in ("todo", "all"):
            s = self.text.get("1.0", "end-1c").replace("█", "")
            self._clip(s)
            self.good(tx("copiada toda la consola (%d caracteres)") % len(s))
        elif self.copy_last():
            self.good(tx("última salida copiada al portapapeles (Ctrl+V para pegarla donde quieras)"))
        yield 0

    # ───────── despacho de líneas según el modo ─────────
    def _run_gen(self, gen):
        self.busy = True
        self.runner.start(self._safe(gen), self._finish)

    def execute(self, line):
        if self.pending is not None:
            fac, self.pending = self.pending, None
            if norm(line) in ("si", "s", "y", "yes"):
                self._run_gen(fac())
                return
            self.busy = True
            self.warn(tx("cancelado"))
            self._finish()
            return
        if self.mode == "nexus":
            return self._exec_nexus(line)
        self.app.stats.load = min(1.0, self.app.stats.load + 0.12)
        fn = {"win": self._win_exec, "chat": self._chat_exec, "ssh": self._ssh_exec}.get(self.mode, self._win_exec)
        self._run_gen(fn(line))

    def _tab(self):
        buf = self.buf
        if self.mode == "chat":
            return
        if self.mode == "win":
            pieces = buf.split(" ")
            last = pieces[-1]
            base, _, part = last.replace("/", "\\").rpartition("\\")
            d = os.path.join(self.wcwd, base) if base else self.wcwd
            try:
                names = [n + ("\\" if os.path.isdir(os.path.join(d, n)) else "") for n in os.listdir(d) if n.lower().startswith(part.lower())]
            except Exception:
                names = []
            if len(pieces) == 1 and not base:
                names += [c for c in ("ipconfig", "tasklist", "systeminfo", "netstat", "nslookup", "tracert", "ping", "dir", "cls", "nexus", "powershell")
                          if c.startswith(part.lower())]
            names = sorted(set(names))
            if names:
                pre = os.path.commonprefix(names) if len(names) > 1 else names[0]
                pieces[-1] = (base + "\\" if base else "") + pre
                self.buf = " ".join(pieces)
        elif self.mode == "ssh":
            cmds = ["ls", "cd", "cat", "pwd", "whoami", "id", "uname", "ps", "ss", "ip", "df", "free", "w", "last", "history", "env", "grep",
                    "find", "wget", "curl", "sudo", "su", "privesc", "download", "exit", "help", "head", "tail", "hostname", "uptime", "date", "echo"]
            pieces = buf.split(" ")
            if len(pieces) == 1:
                opts = [c for c in cmds if c.startswith(buf)]
            else:
                names = self._ssh_names(self.ssh["cwd"])
                opts = [n for n in names if n.startswith(pieces[-1])]
            if opts:
                pre = opts[0] if len(opts) == 1 else os.path.commonprefix(opts)
                pieces[-1] = pre
                self.buf = " ".join(pieces) + (" " if len(opts) == 1 and len(pieces) == 1 else "")
        else:
            opts = [c for c in ALL_CMDS if c.startswith(buf)]
            if len(opts) == 1:
                self.buf = opts[0] + " "
            elif len(opts) > 1:
                self.buf = os.path.commonprefix(opts)
        self._render_prompt()

    def _exec_inline(self, line):
        """Ejecuta un comando NEXUS dentro de otro generador (chat / voz)."""
        parts = line.split()
        if not parts:
            return
        cmd, args = parts[0].lower(), parts[1:]
        fn = getattr(self, "cmd_" + cmd.replace("-", "_"), None)
        if fn is None:
            self.bad(tx("%s: comando no encontrado") % cmd)
            return
        self._note_cmd(cmd, args)
        res = fn(args)
        if inspect.isgenerator(res):
            yield from res

    def _note_cmd(self, cmd, args):
        try:
            self.app.nova.on_command(cmd, args)
            self.app.note_command(cmd)
        except Exception:
            pass

    # ───────── modo WINDOWS (comandos reales) ─────────
    def _win_banner(self):
        self.write([("", "winout")])
        self.write([(tx("Modo WINDOWS: aquí los comandos son REALES y se ejecutan en tu equipo."), "winp")])
        if os.name == "nt":
            self.write([(tx("Microsoft Windows [Versión %s]") % platform.version(), "winout")])
        else:
            self.write([(tx("(no estás en Windows: se usa /bin/sh en su lugar)"), "winout")])
        self.write([(tx("'wh' ayuda del modo · 'ps <cmd>' PowerShell · 'nexus' o 'exit' vuelven a NEXUS · Ctrl+C aborta"), "winout")])
        self.write([("", "winout")])

    def cmd_win(self, a):
        if a:
            return self._win_exec(" ".join(a), oneshot=True)
        self.set_mode("win")
        self._win_banner()

    def cmd_nexus(self, a):
        if self.mode == "nexus":
            self.info(tx("ya estás en el terminal NEXUS"))
        else:
            self.set_mode("nexus")

    def _win_exec(self, line, oneshot=False):
        s = line.strip()
        low = s.lower()
        T_ = "winout"
        if not s:
            return
        if low in ("nexus", "exit", "salir", "quit") and not oneshot:
            self.set_mode("nexus")
            self.out(tx("de vuelta en NEXUS"), "dim")
            return
        if low in ("wh", "winhelp", "ayuda-win"):
            for ln in (tx("Todo lo que escribas se ejecuta de verdad con cmd.exe en tu equipo, en la carpeta mostrada en el prompt."),
                       tx("  cd <ruta> · X: cambia carpeta/unidad  |  set VAR=valor guarda variables  |  cls limpia"),
                       tx("  ps <comando>  ejecuta PowerShell  (ej: ps Get-Process | select -first 5)"),
                       tx("  Tab autocompleta archivos y carpetas  |  Ctrl+C aborta un comando"),
                       tx("  Los comandos destructivos (format, del /s, rd /s, shutdown...) piden confirmación escribiendo SI."),
                       tx("  Los comandos de NEXUS no existen aquí; escribe 'nexus' para volver a ellos.")):
                self.write([(ln, T_)])
            return
        if low in ("cls", "clear"):
            self.cmd_clear([])
            return
        m = re.match(r"(?is)^(?:cd|chdir)(?:\s+/d)?(?=$|[\s\\/.])\s*(.*)$", s)
        if m:
            path = os.path.expandvars(m.group(1).strip().strip('"'))
            if not path:
                self.write([(self.wcwd, T_)])
                return
            new = os.path.normpath(os.path.join(self.wcwd, path))
            if os.path.isdir(new):
                self.wcwd = new
                self._prompt_over = None
            else:
                self.write([(tx("El sistema no puede encontrar la ruta especificada."), T_)])
            return
        if re.fullmatch(r"[a-zA-Z]:", s):
            if os.path.isdir(s + "\\"):
                self.wcwd = s.upper() + "\\"
            else:
                self.write([(tx("El sistema no puede encontrar la unidad especificada."), T_)])
            return
        m = re.match(r"(?is)^set(?:\s+(.*))?$", s)
        if m:
            arg = (m.group(1) or "").strip()
            if "=" in arg:
                k, v = arg.split("=", 1)
                if v:
                    self.wenv[k.strip()] = v
                else:
                    self.wenv.pop(k.strip(), None)
            else:
                for k in sorted(self.wenv, key=str.lower):
                    if k.lower().startswith(arg.lower()):
                        self.write([("%s=%s" % (k, self.wenv[k]), T_)])
            return
        if DANGER.search(s) and not oneshot:
            self.warn(tx("comando potencialmente DESTRUCTIVO: %s") % s)
            self.write([(tx("  esto se ejecutaría de verdad en tu equipo. Escribe SI para continuar, otra cosa cancela."), "warn")])
            self.pending = lambda s=s: self._win_run(s)
            return
        if DANGER.search(s) and oneshot:
            self.bad(tx("comando destructivo: ejecútalo desde el modo 'win' para confirmarlo"))
            return
        yield from self._win_run(s, oneshot)

    def _win_run(self, s, oneshot=False):
        T_ = "winout"
        nt = os.name == "nt"
        low = s.lower()
        try:
            if nt and re.match(r"(?i)^(ps|powershell|pwsh)(\s|$)", s):
                body = re.sub(r"(?i)^(ps|powershell|pwsh)\s*", "", s)
                if not body:
                    self.write([(tx("uso: ps <comando de PowerShell>"), T_)])
                    return
                args = ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", body]
            elif nt:
                args = 'cmd.exe /d /s /c "%s"' % s
            else:
                args = ["/bin/sh", "-c", s]
            kw = dict(creationflags=NOWIN) if nt else dict(start_new_session=True)
            proc = subprocess.Popen(args, cwd=self.wcwd, env=self.wenv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, **kw)
        except Exception as e:
            self.write([(tx("No se pudo ejecutar: %s") % e, "err")])
            return
        q = queue.Queue()
        enc = oem_encoding()

        def reader():
            try:
                for raw in iter(proc.stdout.readline, b""):
                    q.put(raw.decode(enc, "replace"))
            except Exception:
                pass
            q.put(None)
        threading.Thread(target=reader, daemon=True).start()
        t0, n = time.time(), 0
        try:
            while True:
                try:
                    ln = q.get(timeout=0.04)
                except queue.Empty:
                    if time.time() - t0 > 600:
                        self.write([(tx("(tiempo máximo de 10 min alcanzado, abortado)"), "warn")])
                        break
                    yield 0
                    continue
                if ln is None:
                    break
                for sub in strip_ansi(ln).rstrip("\r\n").split("\r"):
                    self.write([(sub.expandtabs(8), T_)])
                n += 1
                if n % 120 == 0:
                    self._trim()
                    yield 0.001
        finally:
            if proc.poll() is None:
                try:
                    if nt:
                        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       creationflags=NOWIN, timeout=5)
                    else:
                        import signal
                        os.killpg(proc.pid, signal.SIGKILL)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
        rc = proc.poll()
        if rc not in (0, None) and not oneshot:
            self.write([(tx("(código de salida %s)") % rc, "dim")])
        self.app.add_xp(1, None)

    # ───────── modo NOVA (conversación) ─────────
    def _nova_say(self, text, lang=None):
        self.app.nova.say(text, 2, lang=lang)
        self.write([("NOVA ▸ ", "nova")], nl=False)
        yield from self.typeline(text, "novat", 2, 0.016)

    def cmd_nova(self, a):
        nova = self.app.nova
        nova.touch()
        if a:
            return self._nova_once(" ".join(a))
        self.set_mode("chat", quiet=True)
        return self._nova_intro()

    def _nova_intro(self):
        nova = self.app.nova
        self.write([("", "out")])
        if nova.lang() == "en":
            txt = tx("%s, %s. I'm Nova. Write anything: questions, math, security terms, jokes, or ask me to scan something. Type bye to go back. Also puedo hablar español.") % (nova.greeting(), nova.name)
        else:
            txt = tx("%s, %s. Soy Nova. Escribe lo que quieras: preguntas, cálculos, términos de seguridad, chistes, o pídeme que escanee algo. 'salir' para volver. I also speak English.") % (nova.greeting(), nova.name)
        yield from self._nova_say(txt, nova.lang())
        self.write([(tx("  (prefijo '/' ejecuta un comando NEXUS sin salir del chat, ej: /myip · 'speak english' / 'habla en español' cambia el idioma)"), "dim")])

    def _nova_once(self, text):
        r = self.app.nova.reply(text)
        yield from self._nova_say(r["text"], r.get("lang"))
        if r["cmd"]:
            yield 0.3
            yield from self._exec_inline(r["cmd"])

    def _chat_exec(self, line):
        nova = self.app.nova
        nova.touch()
        if line.startswith("/"):
            c = line[1:].strip()
            if c in ("salir", "exit", "nexus", ""):
                self.set_mode("nexus", quiet=True)
                self.out(tx("de vuelta en NEXUS"), "dim")
                return
            yield from self._exec_inline(c)
            return
        r = nova.reply(line)
        yield from self._nova_say(r["text"], r.get("lang"))
        if r["cmd"]:
            yield 0.3
            yield from self._exec_inline(r["cmd"])
        if r["exit"]:
            self.set_mode("nexus", quiet=True)

    # ───────── VOZ ─────────
    def _say_wait(self, text, lang):
        v = self.app.voice
        v.err = ""
        v.say(text, 2, force=True, lang=lang)
        t0 = time.time()
        while (v.busy() or time.time() - t0 < 0.8) and time.time() - t0 < 40 and not v.err:
            yield 0.1

    def _voz_report(self):
        v = self.app.voice
        self.write([(tx("  motor: %s   voz: %s") % (v.engine_used, v.voice_name or "-"), "dim")])
        if v.err:
            self.bad(tx("fallo de voz: %s") % v.err)
        elif v.engine_used == "sapi":
            self.warn(tx("esta es la voz antigua de Windows (robótica). Para una voz natural: 'voz instalar'"))

    def cmd_voz(self, a):
        v, cfg, app = self.app.voice, self.app.cfg, self.app
        sub = a[0].lower() if a else "estado"
        arg = a[1:]
        L = app.nova.lang()
        if sub in ("on", "activar", "activa", "si", "1", "enciende"):
            v.set_enabled(True)
            self._snd("voice_on")
            self.good(tx("voz de Nova ACTIVADA  (%s · %s · estilo %s · idioma %s)") % (v.engine_label(), v.pick(L), cfg.get("style"), cfg.get("lang")))
            app.nova.hello()
            if not v.edge_ok():
                self.warn(tx("sin 'edge-tts' sonaré con la voz antigua de Windows: ROBÓTICA."))
                self.write([(tx("  Para una voz de mujer natural, elegante y bilingüe (español/inglés) puedo instalar 'edge-tts' con pip (necesita internet)."), "dim")])
                self.write([(tx("  Escribe SI para instalarla ahora; cualquier otra cosa = seguir así."), "warn")])
                self.pending = lambda: self._voz_install()
        elif sub in ("off", "desactivar", "desactiva", "no", "0", "apaga"):
            v.set_enabled(False)
            self._snd("voice_off")
            self.good(tx("voz desactivada. Nova seguirá respondiendo solo por texto."))
        elif sub in ("probar", "test", "prueba", "demo"):
            if sub == "demo":
                seq = [("es", tx("Hola %s. Soy Nova, tu asistente. Puedo hablarte en español, con calma y elegancia.") % app.nova.name),
                       ("en", "And I can speak English too, %s. Whenever you're ready, we can begin." % app.nova.name)]
            else:
                lang = arg[0] if arg and arg[0] in ("es", "en") else L
                rest = arg[1:] if arg and arg[0] in ("es", "en") else arg
                txt = " ".join(rest) or (tx("Hola %s. Esta es mi voz. ¿Te gusta cómo suena?") % app.nova.name if lang == "es"
                                         else "Hello %s. This is my voice. Do you like how it sounds?" % app.nova.name)
                seq = [(lang, txt)]
            self.info(tx("hablando (%s)...") % v.engine_label())
            for lang, txt in seq:
                yield from self._say_wait(txt, lang)
            self._voz_report()
        elif sub in ("idioma", "lang", "language"):
            k = (arg[0].lower() if arg else "")
            k = {"es": "es", "espanol": "es", "español": "es", "spanish": "es", "en": "en", "ingles": "en", "inglés": "en", "english": "en", "auto": "auto", "bilingue": "auto"}.get(k)
            if k:
                cfg.set("lang", k)
                apply_ui(cfg)
                app.nova.user_lang = k if k != "auto" else app.nova.user_lang
                self.good(tx("idioma de Nova: %s") % {"es": tx("español"), "en": "English", "auto": tx("automático (contesta en el idioma que escribas)")}[k])
                if v.enabled:
                    yield from self._say_wait(tx("Hola, soy Nova.") if app.nova.lang() == "es" else "Hello, I'm Nova.", app.nova.lang())
            else:
                self.info(tx("uso: voz idioma es | en | auto      actual: %s") % cfg.get("lang"))
        elif sub in ("estilo", "style"):
            k = (arg[0].lower() if arg else "")
            k = {"elegant": "elegante", "lively": "vivaz"}.get(k, k)
            if k in STYLES:
                cfg.set("style", k)
                self.good(tx("estilo: %s  (ritmo %+d%%, tono %+dHz)") % ((k,) + STYLES[k]))
                if v.enabled:
                    yield from self._say_wait(tx("Así suena mi voz con este estilo.") if L == "es" else "This is how my voice sounds in this style.", L)
            else:
                self.info(tx("estilos: elegante (por defecto) · sensual (grave y pausada) · natural · vivaz      actual: %s") % cfg.get("style"))
        elif sub in ("elegir", "voz", "pick", "choose", "acento", "accent"):
            k = (arg[0].lower() if arg else "")
            k = {"cu": "belkis", "es": "elvira", "mx": "dalia", "co": "salome", "ar": "elena", "us": "paloma", "uk": "sonia", "gb": "sonia", "en": "aria"}.get(k, k)
            if k in VOICES:
                lang = VOICES[k][1]
                cfg.set("voice_" + lang, k)
                self.good(tx("voz en %s: %s  (%s)") % (tx("español") if lang == "es" else tx("inglés"), k, tx(VOICES[k][2])))
                if not v.edge_ok():
                    self.warn(tx("estas voces son neuronales: necesitan 'voz instalar' (sin eso suena la voz de Windows)"))
                if v.enabled:
                    yield from self._say_wait(tx("Hola, soy Nova. ¿Qué te parece mi voz?") if lang == "es" else "Hello, I'm Nova. What do you think of my voice?", lang)
            else:
                self.info(tx("uso: voz elegir <nombre>   (mira 'voz voces')"))
        elif sub in ("velocidad", "rate", "speed"):
            try:
                n = max(-5, min(5, int(arg[0])))
                cfg.set("rate", n)
                self.good(tx("velocidad: %d") % n)
            except Exception:
                self.info(tx("uso: voz velocidad -5..5   (actual %d)") % cfg.get("rate"))
        elif sub in ("volumen", "volume"):
            try:
                n = max(0, min(100, int(arg[0])))
                cfg.set("volume", n)
                v._ps_key = None
                self.good(tx("volumen de la voz: %d") % n)
            except Exception:
                self.info(tx("uso: voz volumen 0..100   (actual %d)") % cfg.get("volume"))
        elif sub in ("narrar", "narra", "narration", "narrate"):
            on = (arg[0].lower() in ("on", "si", "1", "yes", "enable")) if arg else not cfg.get("narrate")
            cfg.set("narrate", on)
            self.good(tx("narración automática %s") % (tx("ACTIVADA") if on else tx("desactivada")))
        elif sub in ("motor", "engine"):
            k = (arg[0].lower() if arg else "")
            if k in ("auto", "sapi", "neural"):
                cfg.set("engine", k)
                self.good(tx("motor: %s") % k)
            else:
                self.info(tx("motores: auto · sapi (voz de Windows, robótica) · neural (edge-tts, natural)   actual: %s") % cfg.get("engine"))
        elif sub in ("nombre", "name"):
            if arg:
                cfg.set("name", " ".join(arg)[:20].title())
                self.good(tx("te llamaré %s") % app.nova.name)
            else:
                self.info(tx("te llamo %s. Cambia: voz nombre <tu nombre>") % app.nova.name)
        elif sub in ("parar", "stop", "calla"):
            v.stop()
            self.good(tx("silencio"))
        elif sub in ("instalar", "install"):
            yield from self._voz_install()
        elif sub in ("voces", "voices"):
            self.write([(tx("VOCES NEURONALES (edge-tts)"), "head")])
            for k, (vid, lang, desc) in VOICES.items():
                sel = cfg.get("voice_" + lang) == k
                self.write([("  %s %-8s" % ("▸" if sel else " ", k), "ok" if sel else "info"), ("%-22s" % vid, "dim"), ("%-3s " % lang.upper(), "out"), (tx(desc), "dim")])
            self.write([(tx("  elige con: voz elegir <nombre>   ·   instalación: %s") % (tx("hecha") if v.edge_ok() else tx("pendiente ('voz instalar')")), "dim")])
            if os.name == "nt" and not v.voices:
                box = self.bg(lambda b: v._ps_ensure())
                yield from self.wait(box, tx("voces SAPI de Windows"))
            if v.voices:
                self.write([(tx("VOCES DE WINDOWS (SAPI, robóticas)"), "head")])
                for x in v.voices:
                    if len(x) >= 3:
                        self.write([("    %-34s" % x[0], "info"), ("%-8s" % x[1], "out"), (x[2], "dim")])
        else:
            self.write([(tx("NOVA // VOZ"), "head")])
            self.write([(tx("  estado        "), "dim"), (tx("ACTIVADA") if v.enabled else tx("desactivada"), "ok" if v.enabled else "warn")])
            self.write([(tx("  motor         "), "dim"), (tx("%s (en uso: %s)   edge-tts: %s") % (cfg.get("engine"), v.engine_used, tx("instalado: voz NATURAL") if v.edge_ok() else tx("NO instalado: voz robótica ('voz instalar')")), "out")])
            self.write([(tx("  idioma        "), "dim"), (tx("%s (ahora: %s)") % (cfg.get("lang"), app.nova.lang()), "out")])
            self.write([(tx("  voces         "), "dim"), ("ES %s · EN %s" % (v.pick("es"), v.pick("en")), "out")])
            self.write([(tx("  estilo        "), "dim"), (tx("%s   velocidad %d   volumen %d") % (cfg.get("style"), cfg.get("rate"), cfg.get("volume")), "out")])
            self.write([(tx("  narración     "), "dim"), (tx("sí") if cfg.get("narrate") else "no", "out")])
            self.write([(tx("  te llamo      "), "dim"), (app.nova.name, "out")])
            if v.err:
                self.write([(tx("  último error  "), "dim"), (v.err[:80], "err")])
            self.write([(tx("  uso: voz on|off · probar · demo · idioma · estilo · elegir · voces · velocidad · volumen · narrar · motor · instalar · nombre"), "dim")])
        yield 0

    cmd_voice = cmd_voz

    def _voz_install(self):
        self.info(tx("instalando edge-tts con pip (necesita internet; solo instala este paquete)..."))

        def job(b):
            r = subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "edge-tts"],
                               capture_output=True, text=True, timeout=300, creationflags=NOWIN)
            return r.returncode, (r.stdout + r.stderr)[-500:]
        box = self.bg(job)
        yield from self.wait(box, "pip install edge-tts")
        if box["err"] or not box["res"] or box["res"][0] != 0:
            self.bad(tx("no se pudo instalar"))
            tail = box["res"][1] if box["res"] else str(box["err"])
            for ln in tail.strip().splitlines()[-4:]:
                self.write([("  " + ln[:100], "dim")])
            self.write([(tx("  prueba a mano en cmd:  py -m pip install edge-tts"), "dim")])
            return
        try:
            import site
            up = site.getusersitepackages()
            if os.path.isdir(up) and up not in sys.path:
                site.addsitedir(up)
        except Exception:
            pass
        importlib.invalidate_caches()
        self.app.cfg.set("engine", "auto")
        if not self.app.voice.edge_ok():
            self.warn(tx("instalado, pero este Python aún no lo ve: cierra y vuelve a abrir el programa."))
            return
        self.good(tx("edge-tts instalado. Voz neuronal natural disponible (se usa si hay internet)."))
        self.write([(tx("  prueba:  voz demo   ·   voces:  voz voces   ·   tono:  voz estilo sensual|elegante|natural"), "dim")])
        self.app.voice.set_enabled(True)
        yield from self._say_wait(tx("Instalación completada. Ahora sí sueno como una persona.") if self.app.nova.lang() == "es"
                                  else "Installation complete. Now I sound like a real person.", self.app.nova.lang())

    # ───────── SSH simulado ─────────
    def cmd_ssh(self, a):
        if not a:
            self.write([(tx("uso: ssh [usuario@]host   (SIMULADO: no se conecta a nada)"), "dim")])
            return
        user, _, host = a[-1].rpartition("@")
        user = user or random.choice(["admin", "deploy", "ubuntu", "svc_backup"])
        host = host[:50] or random.choice(TARGETS)
        os_name = random.choice(["Ubuntu 22.04.4 LTS", "Debian GNU/Linux 12", "Rocky Linux 9.3", "Ubuntu 24.04 LTS"])
        ip = rip()
        self.write([(tx("[SIM] sesión SSH inventada: no sale ningún paquete de tu equipo."), "dim")])
        self.write([("OpenSSH_9.6p1, OpenSSL 3.0.13  ·  connecting to %s [%s] port 22" % (host, ip), "dim")])
        yield 0.5
        fp = ":".join(rhex(1) for _ in range(16))
        self.write([("The authenticity of host '%s' can't be established." % host, "out")])
        self.write([(tx("ED25519 key fingerprint is SHA256:%s") % base64.b64encode(os.urandom(24)).decode()[:43], "out")])
        yield 0.4
        self.write([(tx("Warning: Permanently added '%s' (ED25519) to the list of known hosts.") % host, "warn")])
        self.write([(tx("%s@%s's password: ") % (user, host), "out")], nl=False)
        for _ in range(random.randint(8, 12)):
            self.part("*", "dim")
            yield 0.07
        self.write([("", "out")])
        yield 0.3
        if random.random() < 0.18:
            self.bad(tx("Permission denied, please try again."))
            self.app.mission.trace = min(99, self.app.mission.trace + 4)
            self.write([(tx("  consejo: reintenta, o usa 'brute ssh %s' primero") % host, "dim")])
            return
        host_short = host.split(".")[0]
        files = self._mk_fs(user, host_short, os_name)
        self.ssh = dict(user=user, host=host, short=host_short, ip=ip, os=os_name, files=files, cwd="/root" if user == "root" else "/home/" + user,
                        t0=time.time(), tilde=None, got=set())
        self.ssh["tilde"] = lambda s=self.ssh: ("~" + s["cwd"][len("/root" if s["user"] == "root" else "/home/" + s["user"]):]
                                                if s["cwd"].startswith("/root" if s["user"] == "root" else "/home/" + s["user"]) else s["cwd"])
        self.set_mode("ssh", quiet=True)
        try:
            self.app.nova.narrate("mode_ssh", prio=2)
        except Exception:
            pass
        self.write([(tx("Welcome to %s (GNU/Linux %d.%d.0-%d-generic x86_64)") % (os_name, random.choice([5, 6]), random.randint(1, 8), random.randint(20, 130)), "sshout")])
        self.write([("", "out")])
        self.write([(tx(" * Documentation:  https://help.ubuntu.com"), "sshout")])
        self.write([(tx("   %d updates can be applied immediately.") % random.randint(3, 60), "warn")])
        self.write([(tx("Last login: %s from %s") % ((datetime.datetime.now() - datetime.timedelta(hours=random.randint(2, 200))).strftime("%a %b %d %H:%M:%S %Y"), rip()), "sshout")])
        self.write([(tx("sesión simulada · 'help' muestra comandos · 'privesc' escala a root · 'exit' vuelve"), "dim")])
        self.app.add_xp(8, "ssh")

    def _mk_fs(self, user, host, os_name):
        home = "/root" if user == "root" else "/home/" + user
        us = random.sample(FAKE_USERS[:12], 4)
        passwd = "root:x:0:0:root:/root:/bin/bash\ndaemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\nwww-data:x:33:33:www-data:/var/www:/usr/sbin/nologin\n"
        passwd += "\n".join("%s:x:%d:%d::/home/%s:/bin/bash" % (u, 1000 + i, 1000 + i, u) for i, u in enumerate(set([user] + us) - {"root"}))
        shadow = "\n".join("%s:$6$%s$%s:19800:0:99999:7:::" % (u, rhex(4), base64.b64encode(os.urandom(30)).decode()[:60].replace("+", ".")) for u in ["root"] + us[:3])
        auth = "\n".join("%s %s sshd[%d]: %s" % ("Nov %2d" % random.randint(1, 13), host, random.randint(900, 9999),
                                                 random.choice(["Accepted publickey for %s from %s port %d ssh2" % (random.choice(us), rip(), random.randint(30000, 60000)),
                                                                "Failed password for invalid user %s from %s port %d ssh2" % (random.choice(["oracle", "test", "pi", "admin"]), rip(), random.randint(30000, 60000)),
                                                                "pam_unix(sshd:session): session opened for user %s" % random.choice(us)])) for _ in range(9))
        key = "-----BEGIN OPENSSH PRIVATE KEY-----\n" + "\n".join(base64.b64encode(os.urandom(48)).decode() for _ in range(5)) + "\n-----END OPENSSH PRIVATE KEY-----"
        f = {
            "/etc/hostname": host, "/etc/os-release": 'PRETTY_NAME="%s"\nNAME="%s"\nVERSION_ID="22.04"' % (os_name, os_name.split()[0]),
            "/etc/passwd": passwd, "/etc/shadow": shadow, "/etc/hosts": "127.0.0.1 localhost\n127.0.1.1 %s\n10.0.%d.%d db-internal\n" % (host, random.randint(0, 9), random.randint(2, 200)),
            "/var/log/auth.log": auth, "/var/log/syslog": "\n".join("Nov 13 %02d:%02d:%02d %s CRON[%d]: (root) CMD (/opt/app/backup.sh)" % (random.randint(0, 23), random.randint(0, 59), random.randint(0, 59), host, random.randint(1000, 9999)) for _ in range(6)),
            "/srv/www/html/config.php": "<?php\n$db_host = 'db-internal';\n$db_user = 'webapp';\n$db_pass = '%s';\n$api_key = '%s';" % (rpass(14), rhex(16)),
            "/opt/app/.env": "SECRET_KEY=%s\nSTRIPE_KEY=sk_live_%s\nDATABASE_URL=postgres://app:%s@db-internal/prod" % (rhex(20), rhex(12), rpass(12)),
            "/opt/app/backup.sh": tx("#!/bin/bash\n# backup nocturno\ntar czf /tmp/bk.tgz /srv/www /opt/app\nscp /tmp/bk.tgz backup@db-internal:/vault/"),
            home + "/notes.txt": tx("TODO: rotar claves del servidor\nTODO: borrar cuenta de %s\nOJO: la clave del backup está en .env") % random.choice(FAKE_USERS[:8]),
            home + "/backup.sql": tx("-- dump de la base de datos 'prod'\nINSERT INTO users VALUES (1,'%s','%s');\n-- (%d filas más)") % (random.choice(FAKE_USERS), md5(rpass(6)), random.randint(900, 99999)),
            home + "/.bash_history": "ls -la\ncd /opt/app\ncat .env\nsudo systemctl restart nginx\nssh backup@db-internal\nhistory -c",
            home + "/.ssh/id_rsa": key, home + "/.ssh/authorized_keys": "ssh-ed25519 AAAA%s admin@laptop" % base64.b64encode(os.urandom(30)).decode()[:40],
            "/tmp/readme.tmp": tx("temporal"),
        }
        return f

    def _ssh_abs(self, p):
        import posixpath
        s = self.ssh
        p = (p or "").strip()
        if p in ("", "~"):
            p = "/root" if s["user"] == "root" else "/home/" + s["user"]
        elif p.startswith("~/"):
            p = ("/root" if s["user"] == "root" else "/home/" + s["user"]) + p[1:]
        if not p.startswith("/"):
            p = posixpath.join(s["cwd"], p)
        return posixpath.normpath(p)

    def _ssh_dirs(self):
        d = {"/", "/bin", "/etc", "/home", "/var", "/var/log", "/tmp", "/opt", "/root", "/srv", "/usr"}
        for p in self.ssh["files"]:
            q = p.rsplit("/", 1)[0]
            while q:
                d.add(q)
                q = q.rsplit("/", 1)[0]
        return d

    def _ssh_names(self, path):
        pre = path.rstrip("/") + "/"
        names = set()
        for p in list(self.ssh["files"]) + list(self._ssh_dirs()):
            if p.startswith(pre) and p != path:
                names.add(p[len(pre):].split("/")[0] + ("/" if (pre + p[len(pre):].split("/")[0]) in self._ssh_dirs() else ""))
        return sorted(n for n in names if n != "/")

    def _ssh_denied(self, p):
        return self.ssh["user"] != "root" and (p == "/etc/shadow" or p.startswith("/root/") or p == "/root")

    def _ssh_exec(self, line):
        s = self.ssh
        if s is None:
            self.set_mode("nexus", quiet=True)
            return
        parts = line.split()
        c, a = parts[0], parts[1:]
        T_ = "sshout"
        W = lambda t, tag=T_: self.write([(t, tag)])
        if c in ("exit", "logout", "quit", "nexus"):
            self.write([("logout", T_)])
            self.write([(tx("Connection to %s closed.") % s["host"], T_)])
            self.set_mode("nexus", quiet=True)
            return
        if c == "pwd":
            W(s["cwd"])
        elif c == "cd":
            tgt = self._ssh_abs(a[0] if a else "~")
            if self._ssh_denied(tgt):
                W(tx("bash: cd: %s: Permission denied") % (a[0] if a else tgt), "err")
            elif tgt in self._ssh_dirs():
                s["cwd"] = tgt
                self._prompt_over = None
            else:
                W(tx("bash: cd: %s: No such file or directory") % (a[0] if a else tgt), "err")
        elif c == "ls" or c == "ll":
            flags = "".join(x[1:] for x in a if x.startswith("-")) + ("l" if c == "ll" else "")
            tgt = self._ssh_abs(next((x for x in a if not x.startswith("-")), "."))
            if self._ssh_denied(tgt):
                W(tx("ls: cannot open directory '%s': Permission denied") % tgt, "err")
            elif tgt in s["files"]:
                W(tgt.rsplit("/", 1)[1])
            elif tgt not in self._ssh_dirs():
                W(tx("ls: cannot access '%s': No such file or directory") % tgt, "err")
            else:
                names = self._ssh_names(tgt)
                names = [n for n in names if "a" in flags or not n.startswith(".")]
                if "a" in flags:
                    names = [".", ".."] + names
                if "l" in flags:
                    W("total %d" % (len(names) * 4))
                    for n in names:
                        isd = n.endswith("/") or n in (".", "..")
                        full = tgt.rstrip("/") + "/" + n.rstrip("/")
                        sz = 4096 if isd else len(s["files"].get(full, "")) + 40
                        own = "root" if full.startswith(("/etc", "/var", "/root")) else s["user"]
                        self.write([("%s 1 %-8s %-8s %6d %s " % ("drwxr-xr-x" if isd else "-rw-r--r--", own, own, sz, "Nov %2d %02d:%02d" % (random.randint(1, 13), random.randint(0, 23), random.randint(0, 59))), T_),
                                    (n.rstrip("/"), "info" if isd else "out")])
                else:
                    self.write([(n.rstrip("/") + "  ", "info" if n.endswith("/") or n in (".", "..") else "out") for n in names] or [("", T_)])
        elif c in ("cat", "head", "tail", "less", "more"):
            if not a:
                W(tx("%s: falta el archivo") % c, "err")
            for f in a:
                p = self._ssh_abs(f)
                if p in self._ssh_dirs():
                    W(tx("%s: %s: Is a directory") % (c, f), "err")
                elif self._ssh_denied(p):
                    W(tx("%s: %s: Permission denied") % (c, f), "err")
                    W(tx("  (¿no eres root? prueba 'privesc')"), "dim")
                elif p in s["files"]:
                    lines = s["files"][p].split("\n")
                    if c == "head":
                        lines = lines[:10]
                    elif c == "tail":
                        lines = lines[-10:]
                    for ln in lines:
                        W(ln)
                        yield 0.02
                    if any(k in p for k in ("shadow", "id_rsa", ".env", "config.php")) and p not in s["got"]:
                        s["got"].add(p)
                        self.app.add_xp(6, "loot")
                        W(tx("  [+] credenciales útiles encontradas (XP +6)"), "ok")
                else:
                    W(tx("%s: %s: No such file or directory") % (c, f), "err")
        elif c == "whoami":
            W(s["user"])
        elif c == "id":
            W("uid=0(root) gid=0(root) groups=0(root)" if s["user"] == "root" else "uid=1000(%s) gid=1000(%s) groups=1000(%s),27(sudo)" % ((s["user"],) * 3))
        elif c == "hostname":
            W(s["short"])
        elif c == "uname":
            W("Linux %s 5.15.0-%d-generic #%d-Ubuntu SMP x86_64 GNU/Linux" % (s["short"], random.randint(70, 120), random.randint(70, 140)) if "-a" in a else "Linux")
        elif c == "uptime":
            W(tx(" %s up %d days, %02d:%02d,  1 user,  load average: %.2f, %.2f, %.2f") % (time.strftime("%H:%M:%S"), random.randint(3, 200), random.randint(0, 23), random.randint(0, 59), random.random(), random.random(), random.random()))
        elif c == "date":
            W(time.strftime("%a %b %d %H:%M:%S UTC %Y"))
        elif c == "echo":
            W(" ".join(a))
        elif c == "env":
            for k in ("USER=" + s["user"], "HOME=" + self._ssh_abs("~"), "SHELL=/bin/bash", "LANG=en_US.UTF-8", "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "SSH_CONNECTION=%s 51234 %s 22" % (rip(), s["ip"])):
                W(k)
        elif c == "ps":
            W("    PID TTY          TIME CMD")
            for pid, n in ((1, "systemd"), (random.randint(300, 900), "sshd"), (random.randint(900, 2000), "nginx"), (random.randint(2000, 4000), "postgres"), (random.randint(4000, 9000), "bash"), (random.randint(9000, 20000), "ps")):
                W("%7d ?        00:%02d:%02d %s" % (pid, random.randint(0, 9), random.randint(0, 59), n))
        elif c in ("ss", "netstat"):
            W("State    Recv-Q Send-Q  Local Address:Port   Peer Address:Port  Process")
            for lp, n in ((22, "sshd"), (80, "nginx"), (443, "nginx"), (5432, "postgres")):
                W("LISTEN   0      128         0.0.0.0:%-6d      0.0.0.0:*      users:((\"%s\",pid=%d))" % (lp, n, random.randint(300, 4000)))
            W("ESTAB    0      0         %s:22   %s:%d  users:((\"sshd\",pid=%d))" % (s["ip"], rip(), random.randint(30000, 60000), random.randint(5000, 9000)))
        elif c in ("ip", "ifconfig"):
            W("1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536")
            W("    inet 127.0.0.1/8 scope host lo")
            W("2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500")
            W("    link/ether %s brd ff:ff:ff:ff:ff:ff" % ":".join(rhex(1) for _ in range(6)))
            W("    inet %s/24 brd 10.0.0.255 scope global eth0" % s["ip"])
        elif c == "df":
            W("Filesystem      Size  Used Avail Use% Mounted on")
            used = random.randint(20, 60)
            W("/dev/sda1        80G   %dG   %dG  %d%% /" % (used, 80 - used, int(used / 0.8)))
            W("tmpfs           7.8G     0  7.8G   0% /dev/shm")
        elif c == "free":
            W("               total        used        free      shared  buff/cache   available")
            W("Mem:        16318420     %d     %d      1204     %d     %d" % (random.randint(3000000, 9000000), random.randint(1000000, 5000000), random.randint(2000000, 6000000), random.randint(4000000, 9000000)))
        elif c in ("w", "who"):
            W(tx(" %s up 12 days,  1 user") % time.strftime("%H:%M:%S"))
            W("USER     TTY      FROM             LOGIN@   IDLE")
            W("%-8s pts/0    %-16s %s   0.00s" % (s["user"], rip(), time.strftime("%H:%M")))
        elif c == "last":
            for _ in range(5):
                W(tx("%-8s pts/0        %-16s Nov %2d %02d:%02d   still logged in") % (random.choice(FAKE_USERS[:6]), rip(), random.randint(1, 13), random.randint(0, 23), random.randint(0, 59)))
        elif c == "history":
            for i, ln in enumerate(s["files"].get(self._ssh_abs("~/.bash_history"), "").split("\n"), 1):
                W("%5d  %s" % (i, ln))
        elif c == "grep":
            if len(a) >= 2:
                pat, p = a[0].strip("'\""), self._ssh_abs(a[-1])
                if p in s["files"] and not self._ssh_denied(p):
                    for ln in s["files"][p].split("\n"):
                        if pat.lower() in ln.lower():
                            W(ln)
                else:
                    W(tx("grep: %s: No such file or directory") % a[-1], "err")
            else:
                W(tx("uso: grep patrón archivo"), "dim")
        elif c == "find":
            pat = a[-1].strip("'\"*") if a else ""
            for p in sorted(s["files"]):
                if pat in p and not self._ssh_denied(p):
                    W(p)
        elif c in ("wget", "curl"):
            W("--%s--  %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), a[-1] if a else "?"))
            W(tx("(simulado: sin salida a internet desde esta sesión)"), "dim")
        elif c == "sudo":
            if a[:1] == ["-l"]:
                W(tx("User %s may run the following commands on %s:") % (s["user"], s["short"]))
                W("    (ALL : ALL) NOPASSWD: /usr/bin/find, /usr/bin/vim")
                W(tx("  ↑ find con sudo sin contraseña: vector clásico. Prueba 'privesc'"), "warn")
            elif a[:1] in (["su"], ["-i"], ["bash"]):
                yield from self._ssh_privesc()
            else:
                W(tx("[sudo] password for %s: ") % s["user"])
                W(tx("Sorry, try again."), "err")
        elif c == "su":
            yield from self._ssh_privesc()
        elif c == "privesc":
            yield from self._ssh_privesc()
        elif c in ("download", "get", "scp"):
            p = self._ssh_abs(a[0] if a else "")
            if p in s["files"] and not self._ssh_denied(p):
                total = len(s["files"][p]) + random.randint(2000, 90000)
                yield from self.progress(tx("descargando %s") % p.rsplit("/", 1)[1], 16, 0.04)
                W(tx("%d bytes recibidos · guardado en el botín") % total, "ok")
                self.loot = (self.loot or []) + [p.rsplit("/", 1)[1]]
                self.app.add_xp(10, "download")
            else:
                W(tx("download: archivo no disponible (%s)") % (a[0] if a else tx("falta nombre")), "err")
        elif c in ("clear", "cls"):
            self.cmd_clear([])
        elif c in ("help", "?"):
            for ln in ("ls [-la] · cd · cat/head/tail · pwd · whoami · id · uname -a · ps · ss · ip · df · free · w · last · history · env · grep · find",
                       tx("privesc / su / sudo -l  → conviértete en root     download <archivo>  → exfiltra al botín"),
                       tx("pistas: lee .env, config.php, id_rsa, notes.txt · como root: /etc/shadow · exit vuelve a NEXUS")):
                W(ln, "dim")
        else:
            W(tx("bash: %s: command not found") % c, "err")

    def _ssh_privesc(self):
        s = self.ssh
        if s["user"] == "root":
            self.write([(tx("ya eres root."), "sshout")])
            return
        for ln in (tx("[*] buscando binarios SUID..."), tx("[*] sudo -l: find permitido sin contraseña"), "[*] sudo find . -exec /bin/sh \\; -quit"):
            self.write([(ln, "sshout")])
            yield 0.35
        yield from self.progress(tx("escalando"), 14, 0.04)
        s["user"] = "root"
        s["cwd"] = "/root"
        self._prompt_over = None
        self.write([("# uid=0(root) gid=0(root)", "ok")])
        self.app.mission.trace = min(99, self.app.mission.trace + 6)
        self.app.add_xp(20, "privesc")
        self.app.banner("ROOT", "%s@%s" % ("root", s["host"]), "ok", 2.5)

    # ───────── nuevos comandos de hacking [SIM] ─────────
    def _sim(self, tag="SIM"):
        self.write([(tx("[%s] teatro: no se envía ni se toca nada.") % tag, "dim")])

    def cmd_nikto(self, a):
        self._sim()
        tgt = self._tgt(a)
        srv = random.choice(["nginx/1.18.0 (Ubuntu)", "Apache/2.4.41 (Ubuntu)", "Microsoft-IIS/10.0", "nginx/1.14.2", "Apache/2.2.34"])
        self.write([(tx("- NIKTO-NX 2.5  objetivo %s  puerto %d") % (tgt, random.choice([80, 443, 8080, 8443])), "head")])
        self.write([(tx("+ Servidor: %s") % srv, "info")])
        yield 0.4
        pool = [tx("/admin/: panel de administración accesible sin restricción de IP"), tx("/backup.zip: copia de seguridad descargable"), tx("Cabecera X-Frame-Options ausente (clickjacking)"),
                "Cabecera X-Content-Type-Options ausente", tx("/phpinfo.php: phpinfo() expuesto"), tx("Método TRACE habilitado (XST)"), tx("/.git/HEAD: repositorio git expuesto"),
                tx("Cookie de sesión sin atributo HttpOnly"), tx("Listado de directorios habilitado en /uploads/"), tx("/server-status: accesible"), tx("Cabecera Server revela versión exacta"),
                tx("/robots.txt contiene 6 rutas interesantes"), tx("/config.php.bak: copia de configuración"), tx("Certificado TLS caduca en %d días") % random.randint(1, 20)]
        for f in random.sample(pool, random.randint(5, 8)):
            yield from self.spin(tx("probando"), random.uniform(0.2, 0.5))
            self.write([("+ NX-%05d: " % random.randint(1, 99999), "warn"), (f, "out")])
        self.good(tx("%d comprobaciones, %d hallazgos (inventados)") % (random.randint(6000, 7500), random.randint(5, 9)))

    def cmd_payload(self, a):
        self._sim()
        kind = (a[0] if a else random.choice(["reverse_tcp", "bind_tcp", "dropper", "macro_doc", "powershell_stager"]))
        arch = random.choice(["x64", "x86", "arm64"])
        self.info(tx("tipo %s · arquitectura %s · LHOST %s LPORT %d") % (kind, arch, rip(), random.choice([4444, 8443, 31337, 1337])))
        for enc in random.sample([tx("xor-dynamic (3 iteraciones)"), "base64+gzip", tx("polimórfico mutate-v2"), tx("AES-CTR envoltorio"), tx("padding aleatorio 512B")], 3):
            yield from self.progress(tx("encoder: %s") % enc[:14], 10, 0.025)
            self.write([("    ✓ " + enc, "dim")])
        for _ in range(4):
            off = random.randint(0, 0xfff0)
            self.write([("%08x  " % off, "dim"), (" ".join(rhex(1) for _ in range(12)), "out")])
            yield 0.05
        size = random.randint(180, 9000)
        self.good(tx("payload_%s.bin  %d bytes (NO se ha escrito en disco)") % (rhex(2), size))
        self.write([(tx("  evasión AV: %d/68 detecciones (cifra inventada)") % random.choice([0, 0, 1, 2]), "ok")])

    def cmd_pivot(self, a):
        self._sim()
        host = self._tgt(a)
        m = self.app.mission
        self.info(tx("sesión en %s como %s") % (host, random.choice(["svc_web", "www-data", "jenkins"])))
        for ln in (tx("enumerando interfaces: eth0 %s · eth1 10.%d.%d.4 (interna)") % (rip(), random.randint(0, 250), random.randint(0, 250)),
                   tx("levantando túnel SOCKS5 en 127.0.0.1:%d") % random.choice([1080, 9050, 1081]),
                   tx("añadiendo ruta 10.%d.0.0/16 a través de la sesión") % random.randint(0, 250)):
            self.write([("  " + ln, "dim")])
            yield 0.3
        yield from self.progress(tx("barrido de la red interna"), 20, 0.03)
        for i in range(random.randint(3, 6)):
            self.write([("  10.%d.%d.%-3d " % (random.randint(0, 250), random.randint(0, 9), random.randint(2, 250)), "ok"),
                        (random.choice(["DC01 (Windows Server)", "fileserver", "db-prod", "jenkins-ci", "printer", "vpn-gw", "backup-nas"]), "out")])
            yield 0.15
        try:
            self.app.topo.infect()
        except Exception:
            pass
        m.trace = min(99, m.trace + random.uniform(3, 8))
        self.good(tx("movimiento lateral completado"))

    def cmd_privesc(self, a):
        self._sim()
        self.info(tx("enumeración local (estilo linpeas)"))
        checks = [(tx("kernel y parches"), tx("5.15.0-%d (vulnerable a un CVE local)") % random.randint(70, 90)), (tx("binarios SUID"), "/usr/bin/find /usr/bin/pkexec"),
                  ("sudo -l", "NOPASSWD: /usr/bin/vim"), (tx("tareas cron escribibles"), "/opt/app/backup.sh (666)"), ("capabilities", "cap_setuid+ep /usr/bin/python3"),
                  (tx("contenedores"), tx("usuario en el grupo docker"))]
        for k, v in random.sample(checks, 4):
            yield from self.spin(k, 0.3)
            self.write([("  %-24s" % k, "dim"), (v, "warn")])
        vec = random.choice(["sudo vim -c ':!/bin/sh'", tx("cron hijack en backup.sh"), "python3 -c 'import os;os.setuid(0)'", "docker run -v /:/mnt alpine chroot /mnt"])
        self.info(tx("vector elegido: %s") % vec)
        yield from self.progress(tx("escalando"), 16, 0.035)
        self.good(random.choice(["uid=0(root) gid=0(root)", "NT AUTHORITY\\SYSTEM", tx("euid=0 vía cap_setuid")]))
        self.app.mission.trace = min(99, self.app.mission.trace + random.uniform(4, 9))

    def cmd_tor(self, a):
        self._sim()
        cities = [c for c in CITIES if c != "HAV"]
        hops = random.sample(cities, 3)
        names = [tx("Entry"), tx("Middle"), tx("Exit")]
        prev = "HAV"
        for i, h in enumerate(hops):
            yield from self.spin(tx("circuito salto %d") % (i + 1), 0.5)
            self.write([("  %-7s " % names[i], "dim"), ("%-16s" % ("%s%s" % (random.choice(["Quiet", "Iron", "Moon", "Delta", "Nyx", "Orbit"]), random.randint(10, 99))), "info"),
                        ("%-14s" % CITIES[h][2][:13], "out"), ("%s" % rhex(5).upper(), "dim")])
            try:
                self.app.globe.add_arc(prev, h, "trace")
            except Exception:
                pass
            prev = h
        m = self.app.mission
        m.trace = max(0, m.trace - random.uniform(12, 28))
        m.stealth = min(99, m.stealth + 8)
        self.good(tx("circuito construido. TRACE %d%%  STEALTH %d%%  (latencia +%dms)") % (m.trace, m.stealth, random.randint(200, 900)))

    def cmd_zeroday(self, a):
        self._sim()
        self.write([(tx("RESERVA DE ZERO-DAYS"), "head")])
        items = [("NX-ZD-%04d" % random.randint(1, 9999), random.choice([tx("VPN appliance"), tx("mail gateway"), tx("hypervisor"), tx("router OS"), tx("PDF reader"), "kernel"]),
                  "%.1f" % random.uniform(7.8, 10)) for _ in range(3)]
        for i, (n, t, s) in enumerate(items):
            self.write([("  [%d] %s  " % (i + 1, n), "info"), ("%-14s" % t, "out"), ("CVSS %s" % s, "warn")])
            yield 0.15
        n, t, s = random.choice(items)
        self.info(tx("usando %s contra %s") % (n, self._tgt(a)))
        yield from self.progress(tx("armando"), 14, 0.035)
        yield from self.progress(tx("disparando"), 14, 0.04)
        self.good(tx("explotación exitosa. El día cero se ha 'quemado' (-1 en la reserva)"))
        self.app.mission.trace = min(99, self.app.mission.trace + random.uniform(5, 12))
        self.app.add_xp(15, "zeroday")

    def cmd_neural(self, a):
        self._sim()
        self.info(tx("entrenando NEXUS-GAN (generador de exploits) en %d muestras") % random.randint(8000, 90000))
        loss, acc = 2.4, 0.31
        for ep in range(1, 13):
            loss *= random.uniform(0.6, 0.85)
            acc = min(0.99, acc + random.uniform(0.04, 0.09))
            self.replace_line([(tx("  época %2d/12  ") % ep, "dim"), (tx("loss %.4f  ") % loss, "warn"), (tx("acc %5.1f%%  ") % (acc * 100), "ok"), ("█" * int(acc * 20), "info")])
            yield 0.2
        self.write([("", "out")])
        self.good(tx("modelo convergido. Generando candidatos..."))
        for _ in range(3):
            self.write([(tx("  candidato NX-AI-%04d  prob. de éxito %.1f%%") % (random.randint(1, 9999), random.uniform(55, 97)), "out")])
            yield 0.2

    def cmd_exfil(self, a):
        self._sim()
        tgt = self._tgt(a)
        self.info(tx("exfiltrando de %s por %s") % (tgt, random.choice([tx("túnel DNS"), tx("HTTPS camuflado"), "ICMP", tx("canal ADS"), tx("WebSocket cifrado")])))
        files = self.loot or random.sample(LOOT_ITEMS, 3)
        st = self.app.stats
        for f in files:
            mb = random.uniform(2, 400)
            steps = 14
            for i in range(steps + 1):
                st.net_out.append(random.uniform(40, 120))
                self.replace_line([("  %-22s" % f[:21], "info"), ("█" * i + "░" * (steps - i), "ok"), ("  %5.1f MB  %5.1f MB/s" % (mb * i / steps, random.uniform(3, 40)), "dim")])
                yield 0.04
            self.write([("", "out")])
        self.app.mission.trace = min(99, self.app.mission.trace + random.uniform(6, 14))
        self.good(tx("%d archivos exfiltrados · hash de verificación %s") % (len(files), rhex(8)))
        self.app.add_xp(10, "exfil")

    def cmd_sniff(self, a):
        self._sim()
        ifc = a[0] if a else random.choice(["eth0", "wlan0", "Ethernet", "Wi-Fi"])
        self.info(tx("capturando en %s (filtro: any)  ·  Ctrl+C para parar") % ifc)
        protos = [("TCP", "[SYN] seq=0 win=64240"), ("TLS", "Client Hello  SNI=%s" % random.choice(TARGETS)), ("DNS", "Standard query A %s" % random.choice(TARGETS)),
                  ("HTTP", "GET /index.html HTTP/1.1"), ("ARP", "Who has %s? Tell %s" % (rip(), rip())), ("UDP", "len=%d" % random.randint(30, 600))]
        for i in range(random.randint(16, 24)):
            p, info = random.choice(protos)
            self.write([("%7.3f  " % (i * 0.137), "dim"), ("%-15s > %-15s " % (rip(), rip()), "out"), ("%-5s" % p, "info"), (info, "dim")])
            if random.random() < 0.1:
                self.write([(tx("         ⚠ credenciales en claro: user=%s pass=%s (inventado)") % (random.choice(FAKE_USERS), rpass(7)), "err")])
            yield random.uniform(0.04, 0.14)
        self.good(tx("%d paquetes capturados · captura_%s.pcap (no escrita)") % (random.randint(400, 9000), rhex(2)))

    def cmd_fuzz(self, a):
        self._sim()
        tgt = self._tgt(a)
        self.info(tx("fuzzing de %s (mutación + cobertura)") % tgt)
        crash = random.randint(180, 900)
        for it in range(0, crash, random.randint(40, 70)):
            self.replace_line([(tx("  iteración %6d  ") % (it * 37), "dim"), (tx("cobertura %2d%%  ") % min(95, it // 9 + 12), "ok"), (tx("entrada %d bytes") % (it + 16), "out")])
            yield 0.07
        self.write([("", "out")])
        self.bad(tx("CRASH: SIGSEGV en 0x%08x  (entrada de %d bytes)") % (random.randint(0x400000, 0x7fffffff), crash))
        self.write([(tx("    EIP/RIP controlado: %s") % random.choice([tx("sí (offset %d)") % random.randint(100, 800), tx("parcialmente")]), "warn")])
        self.good(tx("candidato a vulnerabilidad guardado: crash_%s.bin") % rhex(2))

    def cmd_honeypot(self, a):
        self._sim()
        ip = a[0] if a else rip()
        self.info(tx("analizando %s en busca de señales de trampa") % ip)
        for k in (tx("latencia constante sospechosa"), tx("banner SSH idéntico a Cowrie"), tx("puertos abiertos 'demasiado perfectos'"), tx("sin tráfico real de fondo"), tx("TTL inconsistente")):
            yield from self.spin(k, 0.25)
            self.write([("  %-38s" % k, "dim"), (random.choice(["normal", "normal", tx("SOSPECHOSO")]), "warn")])
        if random.random() < 0.45:
            self.warn(tx("%s es un HONEYPOT (Cowrie/T-Pot). Aborta: te están observando.") % ip)
            self.app.mission.trace = min(99, self.app.mission.trace + 5)
        else:
            self.good(tx("%s parece un sistema real. Vía libre.") % ip)

    def cmd_stego(self, a):
        self._sim()
        txt = " ".join(a) or tx("mensaje secreto")
        self.info(tx("ocultando %d bytes en imagen_%s.png (LSB)") % (len(txt.encode()), rhex(2)))
        yield from self.progress(tx("incrustando bits"), 18, 0.03)
        bits = "".join(format(b, "08b") for b in txt.encode()[:6])
        self.write([(tx("  primeros bits: %s...") % bits, "dim")])
        self.good(tx("imagen idéntica a simple vista. Diferencia media: 0.%03d%%") % random.randint(1, 40))

    def cmd_bluetooth(self, a):
        self._sim()
        devs = [tx("Galaxy Buds de Laura"), "JBL Flip 6", "Tesla Model Y", "MiBand 7", tx("AirPods de Marco"), tx("Smart TV Samsung"), tx("Cerradura-Puerta"), tx("Auriculares-Sony"), "Beacon-%s" % rhex(2),
                tx("Reloj Fit"), tx("Impresora BT"), tx("Teclado K380")]
        self.info(tx("escaneo BLE (dispositivos inventados)"))
        for d in random.sample(devs, 7):
            rssi = -random.randint(38, 92)
            self.write([("  %s  " % ":".join(rhex(1).upper() for _ in range(6)), "dim"), ("%-24s" % d, "out"), ("%4d dBm " % rssi, "info"),
                        ("▮" * max(1, (100 + rssi) // 10), "ok")])
            yield 0.12
        self.good(tx("7 dispositivos en rango"))

    def cmd_rfid(self, a):
        self._sim()
        self.info(tx("acerca la tarjeta al lector... (simulado)"))
        yield from self.spin(tx("esperando tarjeta"), 1.0)
        uid = ":".join(rhex(1).upper() for _ in range(4))
        self.write([("  UID %s · MIFARE Classic 1K · SAK 08" % uid, "ok")])
        for s in range(0, 16, 3):
            self.write([(tx("  sector %2d  clave A %s  ✓") % (s, rhex(6).upper()), "dim")])
            yield 0.15
        yield from self.progress(tx("clonando en tarjeta mágica"), 14, 0.04)
        self.good(tx("tarjeta clonada (ficticia). Abre %s.") % random.choice([tx("la puerta del laboratorio"), tx("el garaje"), tx("la sala de servidores")]))

    def cmd_gps(self, a):
        self._sim()
        key = (a[0].upper() if a else random.choice([c for c in CITIES if c != "HAV"]))
        if key not in CITIES:
            key = next((k for k, v in CITIES.items() if v[2].lower().startswith((a[0] if a else "").lower())), random.choice(list(CITIES)))
        lat, lon, name = CITIES[key]
        self.info(tx("generando señal GPS falsa en L1 (1575.42 MHz)"))
        yield from self.progress(tx("sincronizando satélites"), 14, 0.04)
        self.good(tx("posición falseada: %s  (%.4f, %.4f)") % (name, lat, lon))
        try:
            self.app.globe.add_arc("HAV", key, "out")
        except Exception:
            pass

    def cmd_firmware(self, a):
        self._sim()
        self.info(tx("analizando firmware_%s.bin") % random.choice(["tp_router", "cam_hd", "nas_x2", "iot_hub"]))
        for off, d in ((64, tx("cabecera uImage")), (0x2000, tx("kernel Linux 3.%d") % random.randint(4, 18)), (0x1c0000, tx("sistema de archivos SquashFS (xz)")), (0x7e0000, tx("partición de configuración JFFS2"))):
            self.write([("  0x%08x  " % off, "dim"), (d, "out")])
            yield 0.2
        yield from self.progress(tx("extrayendo squashfs"), 14, 0.03)
        self.write([("  /etc/passwd: ", "dim"), ("admin:$1$%s:0:0" % rhex(4), "warn")])
        self.write([(tx("  /usr/sbin/telnetd -l /bin/sh -p 31337  (puerta trasera)"), "err")])
        self.good(tx("credencial por defecto y puerta trasera localizadas (firmware ficticio)"))

    def cmd_radio(self, a):
        self._sim()
        self.info(tx("escáner SDR 24-1766 MHz"))
        bands = [("98.%d MHz" % random.randint(1, 9), tx("FM comercial")), ("1090 MHz", tx("ADS-B aviones")), ("162.55 MHz", tx("NOAA meteo")), ("433.92 MHz", tx("sensores ISM")),
                 ("156.8 MHz", tx("VHF marina")), ("868 MHz", "LoRa"), ("1575.42 MHz", "GPS L1"), ("121.5 MHz", tx("emergencia aérea"))]
        for f, d in random.sample(bands, 6):
            self.write([("  %-12s" % f, "info"), ("%-18s" % d, "out"), ("▮" * random.randint(2, 10), "ok"), ("  %d dBm" % -random.randint(40, 110), "dim")])
            yield 0.18
        self.good(tx("6 señales identificadas"))

    def cmd_scada(self, a):
        self._sim(tx("SIM · planta ficticia"))
        self.info(tx("conectando a PLC de 'Aurora Grid' (central eléctrica FICTICIA)"))
        yield from self.progress(tx("handshake Modbus/TCP"), 12, 0.04)
        for k, v, u, lim in ((tx("Turbina 1"), random.randint(2800, 3100), "rpm", 3200), (tx("Presión caldera"), random.randint(80, 140), "bar", 150), (tx("Temperatura núcleo"), random.randint(300, 520), "°C", 550), (tx("Carga de red"), random.randint(55, 95), "%", 100)):
            ratio = v / float(lim)
            self.write([("  %-20s" % k, "dim"), ("%5d %-4s " % (v, u), "out"), ("█" * int(ratio * 24), "ok" if ratio < 0.85 else "warn"), ("░" * (24 - int(ratio * 24)), "dim")])
            yield 0.2
        self.warn(tx("modo de laboratorio: no controlas nada real. Todo inventado."))

    # ───────── comandos REALES nuevos ─────────
    def _syscmd(self, args, timeout=20):
        def job(b):
            r = subprocess.run(args, capture_output=True, timeout=timeout, creationflags=NOWIN)
            return r.stdout.decode(oem_encoding(), "replace") + r.stderr.decode(oem_encoding(), "replace")
        return self.bg(job)

    def cmd_hostinfo(self, a):
        r = REAL
        m = r.mem()
        up = r.uptime()
        art = ["   ▄▄▄▄▄▄▄   ", "  ██▀▀▀▀▀██  ", "  ██ ◉ ◉ ██  ", "  ██  ▽  ██  ", "  ▀███████▀  ", "   ▀▀   ▀▀   "]
        bat = r.battery()
        n = self.app.net
        info = [(tx("USUARIO"), "%s@%s" % (self.user, socket.gethostname())), (tx("SO"), "%s %s" % (platform.system(), platform.release())),
                ("CPU", tx("%s (%d hilos)") % (r.cpu_name()[:34], os.cpu_count() or 0)), ("RAM", tx("%.1f GB · %d%% en uso") % (m[1] / 2.0 ** 30, m[0]) if m else "?"),
                (tx("ENCENDIDO"), self._human(up) if up else "?"), (tx("BATERÍA"), ("%d%% %s" % (bat[0], tx("(cargando)") if bat[1] else "")) if bat else tx("sin batería")),
                (tx("IP LOCAL"), n.local), (tx("IP PÚBLICA"), (n.pub or {}).get("ip", "?")), ("PYTHON", platform.python_version()),
                (tx("PANTALLA"), "%dx%d" % (self.app.root.winfo_screenwidth(), self.app.root.winfo_screenheight())), (tx("TEMA"), T.name)]
        for i in range(max(len(art), len(info))):
            self.write([(art[i] if i < len(art) else " " * 13, "info"), ("%-11s" % (info[i][0] if i < len(info) else ""), "dim"), (info[i][1] if i < len(info) else "", "out")])
            yield 0.05

    cmd_sysinfo = cmd_hostinfo

    def cmd_uptime(self, a):
        up = REAL.uptime()
        sess = int(time.time() - self.app.start)
        if up:
            self.write([(tx("equipo encendido hace "), "dim"), (self._human(up), "ok")])
        self.write([(tx("sesión NEXUS: %02d:%02d:%02d") % (sess // 3600, sess % 3600 // 60, sess % 60), "out")])

    def cmd_battery(self, a):
        b = REAL.battery()
        if not b:
            self.info(tx("este equipo no tiene batería (o no se puede leer)"))
            return
        pct, ac = b
        bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
        self.write([(tx("batería "), "dim"), ("[%s] %d%%" % (bar, pct), "ok" if pct > 30 else "err"), ("  %s" % (tx("conectada al cargador") if ac else tx("usando batería")), "info")])

    def cmd_disks(self, a):
        roots = []
        if os.name == "nt":
            mask = ctypes.windll.kernel32.GetLogicalDrives()
            roots = ["%s:\\" % chr(65 + i) for i in range(26) if mask & (1 << i)]
        else:
            roots = ["/"] + [p for p in ("/home", "/mnt", "/media") if os.path.ismount(p)]
        self.write([(tx("UNIDAD   TOTAL      LIBRE      USO"), "head")])
        for r in roots:
            try:
                t, u, f = shutil.disk_usage(r)
            except Exception:
                continue
            pct = 100.0 * u / t if t else 0
            self.write([("%-8s " % r, "info"), ("%8.1f GB %8.1f GB  " % (t / 2.0 ** 30, f / 2.0 ** 30), "out"),
                        ("█" * int(pct / 5) + "░" * (20 - int(pct / 5)), "ok" if pct < 85 else "err"), (" %d%%" % pct, "dim")])
            yield 0.05

    def cmd_procs(self, a):
        self.info(tx("procesos reales (por memoria)"))
        if os.name == "nt":
            box = self._syscmd(["tasklist", "/fo", "csv", "/nh"])
        else:
            box = self._syscmd(["ps", "-eo", "pid=,comm=,rss="])
        yield from self.wait(box, tx("leyendo procesos"))
        rows = []
        for ln in (box["res"] or "").splitlines():
            try:
                if os.name == "nt":
                    c = [x.strip('"') for x in re.split(r'","', ln.strip())]
                    rows.append((c[0].strip('"'), int(c[1]), int(re.sub(r"\D", "", c[4]) or 0) / 1024.0))
                else:
                    p = ln.split(None, 2)
                    rows.append((p[1], int(p[0]), int(p[2]) / 1024.0))
            except Exception:
                continue
        if not rows:
            self._net_fail(box["err"])
            return
        self.write([("%-28s %7s  %9s" % (tx("NOMBRE"), "PID", tx("MEMORIA")), "head")])
        for n, pid, mb in sorted(rows, key=lambda r: -r[2])[:14]:
            self.write([("%-28s %7d  %7.1f MB" % (n[:28], pid, mb), "warn" if n.lower() in ("cmd.exe", "powershell.exe") else "out")])
            yield 0.03
        self.good(tx("%d procesos en total") % len(rows))

    def cmd_conns(self, a):
        self.info(tx("conexiones TCP reales de tu equipo"))
        box = self._syscmd(["netstat", "-ano"] if os.name == "nt" else ["ss", "-tn"])
        yield from self.wait(box, tx("leyendo"))
        names = {}
        if os.name == "nt":
            tb = self._syscmd(["tasklist", "/fo", "csv", "/nh"])
            yield from self.wait(tb, tx("nombres de proceso"))
            for ln in (tb["res"] or "").splitlines():
                c = [x.strip('"') for x in re.split(r'","', ln.strip())]
                if len(c) > 1 and c[1].isdigit():
                    names[c[1]] = c[0].strip('"')
        est, lst = [], 0
        for ln in (box["res"] or "").splitlines():
            p = ln.split()
            if os.name == "nt" and len(p) >= 5 and p[0] == "TCP":
                if p[3].upper() == "ESTABLISHED":
                    est.append((p[1], p[2], names.get(p[4], p[4])))
                elif p[3].upper() == "LISTENING":
                    lst += 1
            elif os.name != "nt" and len(p) >= 5 and p[0].lower().startswith("estab"):
                est.append((p[3], p[4], ""))
        if not box["res"]:
            self._net_fail(box["err"])
            return
        self.write([("%-24s %-24s %s" % ("LOCAL", tx("REMOTO"), tx("PROCESO")), "head")])
        for l, r, n in est[:16]:
            self.write([("%-24s %-24s " % (l[:23], r[:23]), "out"), (n, "info")])
            yield 0.03
        self.good(tx("%d establecidas · %d escuchando") % (len(est), lst))

    def cmd_netcfg(self, a):
        box = self._syscmd(["ipconfig", "/all"] if os.name == "nt" else ["ip", "addr"])
        yield from self.wait(box, tx("leyendo adaptadores"))
        if not box["res"]:
            self._net_fail(box["err"])
            return
        n = 0
        for ln in box["res"].splitlines():
            if not ln.strip():
                continue
            head = not ln.startswith(" ") and ln.rstrip().endswith(":")
            self.write([(ln.rstrip()[:110], "head" if head else "out")])
            n += 1
            if n % 6 == 0:
                yield 0.01
            if n > 90:
                self.write([(tx("  ... (recortado)"), "dim")])
                break

    def cmd_lan(self, a):
        sweep = bool(a and a[0].lower().startswith("sw"))
        loc = self.app.net.local
        parts = loc.split(".")
        if sweep and len(parts) == 4:
            self.info(tx("barrido ping de %s.%s.%s.1-254 (tu red local, solo ICMP)") % tuple(parts[:3]))
            hosts = ["%s.%s.%s.%d" % (parts[0], parts[1], parts[2], i) for i in range(1, 255)]
            alive = []

            def one(h):
                args = ["ping", "-n", "1", "-w", "400", h] if os.name == "nt" else ["ping", "-c", "1", "-W", "1", h]
                try:
                    r = subprocess.run(args, capture_output=True, timeout=3, creationflags=NOWIN)
                    if b"ttl=" in r.stdout.lower():
                        alive.append(h)
                except Exception:
                    pass

            def job(b):
                sem = threading.Semaphore(48)
                ths = []

                def w(h):
                    with sem:
                        one(h)
                        b["prog"] = b["prog"] + 1 if b["prog"] else 1
                for h in hosts:
                    t = threading.Thread(target=w, args=(h,), daemon=True)
                    t.start()
                    ths.append(t)
                for t in ths:
                    t.join(30)
            box = self.bg(job)
            try:
                while not box["done"]:
                    self.replace_line([(tx("  sondeando "), "dim"), ("%d/254  " % (box["prog"] or 0), "out"), (tx("%d vivos") % len(alive), "ok")])
                    yield 0.2
            finally:
                if not box["done"]:
                    box["cancel"] = True
            self.write([("", "out")])
        box = self._syscmd(["arp", "-a"] if os.name == "nt" else ["ip", "neigh"])
        yield from self.wait(box, tx("tabla ARP"))
        rx = re.compile(r"(\d+\.\d+\.\d+\.\d+)\)?\s+(?:at\s+|dev\s+\S+\s+lladdr\s+)?((?:[0-9a-fA-F]{2}[-:]){5}[0-9a-fA-F]{2})")
        seen = {}
        for ln in (box["res"] or "").splitlines():
            m = rx.search(ln)
            if not m:
                continue
            ip, mac = m.group(1), m.group(2).lower().replace("-", ":")
            if mac.startswith(("ff:ff", "01:00:5e", "33:33")) or ip.endswith(".255") or int(ip.split(".")[0]) >= 224:
                continue
            seen[ip] = mac
        if not seen:
            self.warn(tx("no hay vecinos en la tabla ARP todavía. Prueba 'lan sweep'."))
            return
        self.write([("%-16s %-18s %s" % ("IP", "MAC", tx("FABRICANTE / NOTA")), "head")])
        for ip in sorted(seen, key=lambda x: tuple(int(p) for p in x.split("."))):
            mac = seen[ip]
            note = OUI.get(mac[:8], "")
            if not note and int(mac[:2], 16) & 2:
                note = tx("MAC aleatoria/privada (móvil moderno)")
            if ip == loc:
                note = tx("← tu equipo")
            elif ip.endswith(".1"):
                note = (note + tx(" puerta de enlace probable")).strip()
            self.write([("%-16s " % ip, "ok"), ("%-18s " % mac, "out"), (note, "dim")])
            yield 0.05
        self.good(tx("%d dispositivos vistos en tu red%s") % (len(seen), "" if sweep else tx("  (usa 'lan sweep' para buscar más)")))

    def cmd_wifiscan(self, a):
        self.info(tx("redes WiFi REALES cercanas (lectura pasiva de tu adaptador)"))
        if os.name == "nt":
            box = self._syscmd(["netsh", "wlan", "show", "networks", "mode=bssid"])
        else:
            box = self._syscmd(["nmcli", "-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi"])
        yield from self.wait(box, tx("escaneando"))
        nets = []
        txt = box["res"] or ""
        if os.name == "nt":
            cur = None
            for ln in txt.splitlines():
                m = re.match(r"^\s*SSID\s+\d+\s*:\s*(.*)$", ln)
                if m:
                    cur = dict(ssid=m.group(1).strip() or tx("<oculta>"), sig=0, auth="?", n=0)
                    nets.append(cur)
                    continue
                if cur is None:
                    continue
                if ":" in ln:
                    cur["n"] += 1
                    v = ln.split(":", 1)[1].strip()
                    if cur["n"] == 2:
                        cur["auth"] = v
                    pm = re.fullmatch(r"(\d{1,3})%", v)
                    if pm:
                        cur["sig"] = max(cur["sig"], int(pm.group(1)))
        else:
            for ln in txt.splitlines():
                p = ln.split(":")
                if len(p) >= 3 and p[0]:
                    nets.append(dict(ssid=p[0], sig=int(p[1] or 0), auth=p[2] or tx("abierta")))
        if not nets:
            self.warn(tx("no se obtuvieron redes. ¿Tienes adaptador WiFi y la ubicación activada en Windows?"))
            self.write([(tx("  (Windows 11 24H2+ exige permiso de ubicación para listar redes)"), "dim")])
            return
        self.write([("%-28s %-8s %s" % ("SSID", tx("SEÑAL"), tx("SEGURIDAD")), "head")])
        for n in sorted(nets, key=lambda x: -x["sig"])[:20]:
            weak = any(k in n["auth"].upper() for k in ("OPEN", "ABIERT", "WEP")) or n["auth"] in ("", "abierta", "open")
            self.write([("%-28s " % n["ssid"][:27], "out"), ("%3d%% " % n["sig"], "ok" if n["sig"] > 60 else "warn"), ("▮" * (n["sig"] // 10), "info"),
                        ("  %s" % n["auth"], "err" if weak else "dim")])
            yield 0.04
        self.good(tx("%d redes visibles") % len(nets))

    def cmd_portcheck(self, a):
        if len(a) < 2:
            self.bad(tx("uso: portcheck <host> <puerto> [puerto...]   (ej: portcheck localhost 80 443 3389)"))
            return
        host = a[0]
        for p in a[1:12]:
            if not p.isdigit() or not (0 < int(p) < 65536):
                self.bad(tx("puerto inválido: %s") % p)
                continue
            box = self.bg(lambda b, h=host, pp=int(p): tcp_ms(h, pp, 3.0))
            while not box["done"]:
                yield 0.05
            ms = box["res"]
            self.write([("  %s:%-6s " % (host, p), "out"), (tx("ABIERTO  %.0f ms") % ms if ms is not None else tx("cerrado/filtrado"), "ok" if ms is not None else "dim")])

    def cmd_subdomains(self, a):
        if not a:
            self.bad(tx("uso: subdomains <dominio>   (ej: subdomains example.com)"))
            return
        dom = a[0].lower().strip(".")
        words = "www mail api dev test staging vpn admin portal ftp blog shop cdn static app beta git ns1 ns2 smtp imap webmail remote intranet docs support status auth login sso grafana jenkins db m".split()
        self.info(tx("resolviendo %d subdominios comunes de %s por DNS (consultas públicas)") % (len(words), dom))
        found = []

        def job(b):
            sem = threading.Semaphore(16)
            ths = []

            def w(s):
                with sem:
                    try:
                        found.append((s, socket.gethostbyname("%s.%s" % (s, dom))))
                    except Exception:
                        pass
                    b["prog"] = (b["prog"] or 0) + 1
            for s in words:
                t = threading.Thread(target=w, args=(s,), daemon=True)
                t.start()
                ths.append(t)
            for t in ths:
                t.join(12)
        box = self.bg(job)
        try:
            while not box["done"]:
                self.replace_line([(tx("  consultando "), "dim"), ("%d/%d" % (box["prog"] or 0, len(words)), "out"), (tx("  encontrados %d") % len(found), "ok")])
                yield 0.15
        finally:
            if not box["done"]:
                box["cancel"] = True
        self.write([("", "out")])
        for s, ip in sorted(found):
            self.write([("  %-10s" % s, "info"), ("%s.%s" % (s, dom) + " " * 2, "out"), (ip, "ok")])
            yield 0.04
        self.good(tx("%d subdominios resuelven") % len(found) if found else tx("ningún subdominio común resolvió (o no hay internet)"))

    def cmd_hashfile(self, a):
        if not a:
            self.bad(tx("uso: hashfile <ruta>"))
            return
        p = os.path.expanduser(" ".join(a).strip('"'))
        if not os.path.isfile(p):
            self.bad(tx("no existe el archivo: %s") % p)
            return
        h5, h2 = hashlib.md5(), hashlib.sha256()
        size, done = os.path.getsize(p), 0
        try:
            with open(p, "rb") as f:
                while True:
                    b = f.read(4 * 1024 * 1024)
                    if not b:
                        break
                    h5.update(b)
                    h2.update(b)
                    done += len(b)
                    self.replace_line([(tx("  leyendo "), "dim"), ("%d%%" % (100 * done // max(1, size)), "out")])
                    yield 0.001
        except Exception as e:
            self.bad(tx("no se pudo leer: %s") % e)
            return
        self.write([("", "out")])
        self.write([(tx("tamaño  "), "dim"), ("%s bytes" % format(size, ","), "out")])
        self.write([("md5     ", "dim"), (h5.hexdigest(), "out")])
        self.write([("sha256  ", "dim"), (h2.hexdigest(), "out")])

    # ───────── extras creativos ─────────
    def cmd_matrix(self, a):
        n = self.app.nova.name.upper()
        self.app.matrix_w.start(10.0, [tx("DESPIERTA, %s.") % n, tx("LA RED ESTÁ VIVA."), tx("TÚ ERES LA SEÑAL.")])
        self._snd("matrix")
        self.info(tx("entrando en la matriz (cualquier tecla sale)"))
        yield 0

    def cmd_glitch(self, a):
        self.app.glitch()
        self.warn(tx("interferencia detectada"))
        yield 0

    def cmd_rank(self, a):
        app = self.app
        idx, name, nxt = rank_info(app.xp)
        self.write([(tx("PERFIL DE OPERADOR"), "head")])
        self.write([(tx("  operador   "), "dim"), (app.nova.name, "out")])
        self.write([(tx("  rango      "), "dim"), (tx("%s  (nivel %d/%d)") % (name, idx + 1, len(RANKS)), "ok")])
        if nxt:
            base = RANKS[idx][0]
            pct = (app.xp - base) / float(nxt - base)
            self.write([("  XP         ", "dim"), ("%d / %d  " % (app.xp, nxt), "out"), ("█" * int(pct * 24) + "░" * (24 - int(pct * 24)), "info")])
        else:
            self.write([("  XP         ", "dim"), (tx("%d  (rango máximo)") % app.xp, "ok")])
        self.write([(tx("  comandos   "), "dim"), (tx("%d esta sesión") % app.cmd_count, "out")])
        c = app.contract
        if c:
            self.write([(tx("  contrato   "), "dim"), ("%s  [%d/%d]  +%d XP" % (c["desc"], c["got"], c["n"], c["xp"]), "warn")])
        yield 0

    cmd_perfil = cmd_rank
    cmd_profile = cmd_rank

    def cmd_lang(self, a):
        app = self.app
        cfg = app.cfg
        k = norm(" ".join(a)) if a else ""
        k = {"es": "es", "espanol": "es", "spanish": "es", "castellano": "es", "en": "en", "english": "en", "ingles": "en",
             "auto": "auto", "bilingue": "auto", "bilingual": "auto"}.get(k)
        if not k:
            cur = cfg.get("lang")
            if LNG["v"] == "es":
                self.write([("IDIOMA", "head")])
                self.write([(tx("  actual   "), "dim"), ("español" if cur == "es" else "automático (Nova responde en tu idioma)", "ok")])
                self.write([("  lang en        pasa TODO al inglés (interfaz, comandos, Nova)", "dim")])
                self.write([("  lang es        todo en español", "dim")])
                self.write([("  lang auto      interfaz en inglés; Nova te responde en el idioma que le escribas", "dim")])
            else:
                self.write([(tx("LANGUAGE"), "head")])
                self.write([(tx("  current  "), "dim"), ("English" if cur == "en" else tx("automatic (Nova answers in your language)") if cur == "auto" else tx("Spanish"), "ok")])
                self.write([(tx("  lang es        switch EVERYTHING to Spanish (interface, commands, Nova)"), "dim")])
                self.write([(tx("  lang en        everything in English"), "dim")])
                self.write([(tx("  lang auto      English interface; Nova answers in whatever language you write"), "dim")])
            yield 0
            return
        cfg.set("lang", k)
        apply_ui(cfg)
        nv = app.nova
        if k != "auto":
            nv.user_lang = k
        nv._L = nv.lang()
        if k == "es":
            self.good("Idioma cambiado a ESPAÑOL. Interfaz, comandos y Nova ahora hablan español.")
            self.write([("  escribe 'lang en' para volver al inglés", "dim")])
        elif k == "en":
            self.good(tx("Language switched to ENGLISH. Interface, commands and Nova now speak English."))
            self.write([(tx("  type 'lang es' to switch to Spanish"), "dim")])
        else:
            self.good(tx("Language: AUTO. The interface stays in English; Nova answers in the language you write to her."))
        self._snd("mode")
        app.log("INFO", tx("Language: %s") % k.upper())
        if app.voice.enabled:
            app.voice.say("Hola, soy Nova. Ahora hablo español." if nv.lang() == "es" else tx("Hello, I'm Nova. I'm now speaking English."), 2, lang=nv.lang())
        yield 0

    cmd_idioma = cmd_lang
    cmd_language = cmd_lang

    def cmd_briefing(self, a):
        app = self.app
        if app.contract and a and a[0] in ("nuevo", "new", "cambiar"):
            app.contract = None
        if not app.contract:
            desc, cmds, n, xp = random.choice(CONTRACTS)
            desc = tx(desc)
            app.contract = dict(desc=desc, cmds=cmds, n=n, got=0, xp=xp)
            yield from self.typeline(tx("NUEVO CONTRATO"), "head")
        else:
            self.write([(tx("CONTRATO ACTIVO"), "head")])
        c = app.contract
        self.write([(tx("  misión     "), "dim"), (c["desc"], "warn")])
        self.write([(tx("  progreso   "), "dim"), ("%d/%d" % (c["got"], c["n"]), "out")])
        self.write([(tx("  recompensa "), "dim"), ("+%d XP" % c["xp"], "ok")])
        self.write([(tx("  cliente    "), "dim"), (random.choice([tx("Aurora Corp (anónimo)"), tx("un periodista"), tx("desconocido vía tor"), tx("tu antiguo mentor")]), "out")])
        self.write([(tx("  ('briefing nuevo' cambia de contrato)"), "dim")])

    cmd_contract = cmd_briefing


# ════════════════════════════════════════════════════════════════════
#  v11.5 SEGURIDAD: pantalla de acceso (PIN de 5 dígitos + reconocimiento facial opcional)
# ════════════════════════════════════════════════════════════════════
SEC_PATH = os.path.join(os.path.expanduser("~"), ".nexus_security.json")
FACE_MODEL = os.path.join(os.path.expanduser("~"), ".nexus_face.yml")


class Security:
    """PIN de 5 dígitos guardado con PBKDF2 + sal (nunca en claro), método de acceso elegido y bloqueo tras fallos."""
    METHODS = ("pin", "face", "both")

    def __init__(self, path=SEC_PATH):
        self.path = path
        self.d = {}
        self.load()

    def load(self):
        self.d = {}
        if not self.path:
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict):
                self.d = d
        except Exception:
            self.d = {}

    def save(self):
        if not self.path:
            return
        try:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.d, f)
            os.replace(tmp, self.path)
            try:
                os.chmod(self.path, 0o600)
            except Exception:
                pass
        except Exception:
            pass

    @property
    def configured(self):
        return bool(self.d.get("hash") and self.d.get("salt"))

    @staticmethod
    def _hash(pin, salt):
        return hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt, 200000)

    def set_pin(self, pin):
        salt = os.urandom(16)
        self.d.update(salt=salt.hex(), hash=self._hash(pin, salt).hex(), fails=0, rounds=0, locked_until=0)
        self.save()

    def check_pin(self, pin):
        try:
            salt = bytes.fromhex(self.d["salt"])
            good = bytes.fromhex(self.d["hash"])
        except Exception:
            return False
        return hmac.compare_digest(self._hash(pin, salt), good)

    @staticmethod
    def weak(pin):
        """PINs demasiado fáciles: 00000, 12345, 54321..."""
        if len(set(pin)) == 1:
            return True
        d = [int(c) for c in pin]
        return all(b - a == 1 for a, b in zip(d, d[1:])) or all(a - b == 1 for a, b in zip(d, d[1:]))

    # bloqueo progresivo: 5 fallos -> 30 s, luego 60 s, 120 s ... (máx. 10 min); sobrevive a reiniciar el programa
    def lock_left(self):
        return max(0.0, float(self.d.get("locked_until", 0)) - time.time())

    def fail(self):
        f = int(self.d.get("fails", 0)) + 1
        if f >= 5:
            r = int(self.d.get("rounds", 0)) + 1
            self.d.update(fails=0, rounds=r, locked_until=time.time() + min(600, 30 * 2 ** (r - 1)))
        else:
            self.d["fails"] = f
        self.save()
        return max(0, 5 - f) if f < 5 else 0

    def ok(self):
        self.d.update(fails=0, rounds=0, locked_until=0)
        self.save()

    @property
    def face(self):
        return self.d.get("face") or None

    def set_face(self, backend):
        if backend:
            self.d["face"] = backend
        else:
            self.d.pop("face", None)
            if self.d.get("method") in ("face", "both"):
                self.d["method"] = "pin"
        self.save()

    @property
    def method(self):
        m = self.d.get("method", "pin")
        if m not in self.METHODS or (m != "pin" and not self.face):
            return "pin"
        return m

    def set_method(self, m):
        if m in self.METHODS and (m == "pin" or self.face):
            self.d["method"] = m
            self.save()
            return True
        return False

    def wipe(self):
        self.d = {}
        for p in (self.path, FACE_MODEL):
            try:
                if p and os.path.exists(p):
                    os.remove(p)
            except Exception:
                pass


HELLO_PS = r'''
$ErrorActionPreference = 'Stop'
try {
  Add-Type -AssemblyName System.Runtime.WindowsRuntime
  $asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
  function Await($op, $rt) { $m = $asTask.MakeGenericMethod($rt); $k = $m.Invoke($null, @($op)); $k.Wait(-1) | Out-Null; $k.Result }
  [void][Windows.Security.Credentials.UI.UserConsentVerifier, Windows.Security.Credentials.UI, ContentType=WindowsRuntime]
  $av = Await ([Windows.Security.Credentials.UI.UserConsentVerifier]::CheckAvailabilityAsync()) ([Windows.Security.Credentials.UI.UserConsentVerifierAvailability])
  Write-Output ("AVAIL=" + $av)
  if ($av -eq 'Available') {
    $r = Await ([Windows.Security.Credentials.UI.UserConsentVerifier]::RequestVerificationAsync("NEXUS // GHOSTWIRE")) ([Windows.Security.Credentials.UI.UserConsentVerifierResult])
    Write-Output ("RESULT=" + $r)
  }
} catch { Write-Output ("ERR=" + $_.Exception.Message) }
'''


class FaceAuth:
    """Reconocimiento facial. Dos motores: 'opencv' (cámara, LBPH, dentro del programa; necesita opencv-contrib-python)
    y 'hello' (Windows Hello: la verificación la hace Windows). Todo en hilos; nada de Tk aquí."""
    THRESH = 68.0          # LBPH: cuanto más bajo, más parecido
    SAMPLES = 30

    def __init__(self):
        self.cv = None
        self.err = ""

    def cv_ready(self):
        if self.cv is not None:
            return True
        try:
            import cv2
            if not hasattr(cv2, "face"):
                self.err = "cv2.face missing (install opencv-contrib-python)"
                return False
            self.cv = cv2
            return True
        except Exception as e:
            self.err = str(e)[:80]
            return False

    @staticmethod
    def hello_possible():
        return os.name == "nt"

    def available(self):
        out = []
        if self.cv_ready():
            out.append("opencv")
        if self.hello_possible():
            out.append("hello")
        return out

    # ---- utilidades de cámara ----
    def _open(self):
        cv = self.cv
        cap = cv.VideoCapture(0, cv.CAP_DSHOW) if os.name == "nt" else cv.VideoCapture(0)
        if not cap or not cap.isOpened():
            raise RuntimeError("NO CAMERA")
        return cap

    def _cascade(self):
        c = self.cv.CascadeClassifier(self.cv.data.haarcascades + "haarcascade_frontalface_default.xml")
        if c.empty():
            raise RuntimeError("FACE DETECTOR MISSING")
        return c

    def _grab(self, cap, casc):
        """-> (frame_espejo, gris, cara_mayor|None)"""
        cv = self.cv
        ok, fr = cap.read()
        if not ok or fr is None:
            return None, None, None
        fr = cv.flip(fr, 1)
        gray = cv.cvtColor(fr, cv.COLOR_BGR2GRAY)
        faces = casc.detectMultiScale(gray, 1.2, 5, minSize=(90, 90))
        face = max(faces, key=lambda r: r[2] * r[3]) if len(faces) else None
        return fr, gray, face

    def _emit(self, q, fr, face, msg, n=0, total=0):
        cv = self.cv
        h, w = fr.shape[:2]
        sc = 256.0 / w
        small = cv.resize(fr, (256, int(h * sc)))
        rgb = cv.cvtColor(small, cv.COLOR_BGR2RGB)
        box = None
        if face is not None:
            box = tuple(int(v * sc) for v in face)
        q.put(dict(t="frame", ppm=b"P6 %d %d 255\n" % (small.shape[1], small.shape[0]) + rgb.tobytes(), box=box, msg=msg, n=n, total=total))

    def _crop(self, gray, face):
        cv = self.cv
        x, y, w, h = [int(v) for v in face]
        return cv.equalizeHist(cv.resize(gray[y:y + h, x:x + w], (100, 100)))

    # ---- trabajos (se ejecutan en un hilo; hablan por la cola q) ----
    def enroll_cv(self, q, stop):
        cv = self.cv
        import numpy as np
        cap = self._open()
        try:
            casc = self._cascade()
            samples, last, t0 = [], 0.0, time.time()
            while not stop.is_set() and len(samples) < self.SAMPLES and time.time() - t0 < 60:
                fr, gray, face = self._grab(cap, casc)
                if fr is None:
                    time.sleep(0.03)
                    continue
                if face is not None and time.time() - last > 0.12:
                    samples.append(self._crop(gray, face))
                    last = time.time()
                self._emit(q, fr, face, "HOLD STILL · TURN SLIGHTLY" if face is not None else "LOOK AT THE CAMERA", len(samples), self.SAMPLES)
                time.sleep(0.01)
            if stop.is_set():
                return
            if len(samples) < 20:
                q.put(dict(t="done", ok=False, msg="FACE NOT DETECTED"))
                return
            rec = cv.face.LBPHFaceRecognizer_create()
            rec.train(samples, np.array([1] * len(samples), dtype=np.int32))
            rec.write(FACE_MODEL)
            q.put(dict(t="done", ok=True, msg="FACE ENROLLED"))
        finally:
            cap.release()

    def verify_cv(self, q, stop):
        cv = self.cv
        if not os.path.exists(FACE_MODEL):
            q.put(dict(t="done", ok=False, msg="NO FACE ENROLLED"))
            return
        rec = cv.face.LBPHFaceRecognizer_create()
        rec.read(FACE_MODEL)
        cap = self._open()
        try:
            casc = self._cascade()
            confs, t0 = [], time.time()
            while not stop.is_set() and len(confs) < 10 and time.time() - t0 < 15:
                fr, gray, face = self._grab(cap, casc)
                if fr is None:
                    time.sleep(0.03)
                    continue
                if face is not None:
                    _lab, conf = rec.predict(self._crop(gray, face))
                    confs.append(float(conf))
                self._emit(q, fr, face, "SCANNING..." if face is not None else "LOOK AT THE CAMERA", len(confs), 10)
                time.sleep(0.02)
            if stop.is_set():
                return
            good = [c for c in confs if c <= self.THRESH]
            ok = len(confs) >= 6 and len(good) >= int(0.7 * len(confs)) and sorted(confs)[len(confs) // 2] <= self.THRESH
            q.put(dict(t="done", ok=ok, msg="FACE RECOGNIZED" if ok else "FACE NOT RECOGNIZED"))
        finally:
            cap.release()

    def hello(self, q, stop):
        q.put(dict(t="msg", msg="WINDOWS HELLO PROMPT OPEN..."))
        enc = base64.b64encode(HELLO_PS.encode("utf-16-le")).decode()
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", enc], capture_output=True, text=True,
                           timeout=120, creationflags=NOWIN)
        out = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)
        if out.get("AVAIL", "") not in ("Available", ""):
            q.put(dict(t="done", ok=False, msg="WINDOWS HELLO: " + out["AVAIL"].upper()))
        elif out.get("RESULT") == "Verified":
            q.put(dict(t="done", ok=True, msg="WINDOWS HELLO VERIFIED"))
        else:
            q.put(dict(t="done", ok=False, msg="WINDOWS HELLO: " + (out.get("RESULT") or out.get("ERR") or "NO RESPONSE")[:40].upper()))

    def install(self, q, stop):
        q.put(dict(t="msg", msg="INSTALLING opencv-contrib-python (needs internet)..."))
        r = subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "opencv-contrib-python"],
                           capture_output=True, text=True, timeout=900, creationflags=NOWIN)
        importlib.invalidate_caches()
        try:
            import site
            up = site.getusersitepackages()
            if os.path.isdir(up) and up not in sys.path:
                site.addsitedir(up)
        except Exception:
            pass
        ok = r.returncode == 0 and self.cv_ready()
        q.put(dict(t="done", ok=ok, msg="FACE MODULE READY" if ok else ("RESTART THE PROGRAM TO FINISH" if r.returncode == 0 else "INSTALL FAILED")))


def _ppm_ok(data):
    return isinstance(data, (bytes, bytearray)) and data[:2] == b"P6"


class Gate(tk.Canvas):
    """Pantalla de acceso a pantalla completa. Pasos ("flow"):
       pin_new · pin_confirm · pin_verify · face_offer · face_verify · method.   Todo el texto pasa por tx()."""

    def __init__(self, app, flow, on_ok, on_cancel=None, title=None, sec=None, face=None, motd=None):
        super().__init__(app.root, bg="#000000", highlightthickness=0, bd=0, cursor="arrow", takefocus=1)
        self.app = app
        self.sec = sec if sec is not None else app.security
        self.face = face if face is not None else app.face
        self.flow, self.idx = list(flow), -1
        self.on_ok, self.on_cancel = on_ok, on_cancel
        self.title_override = title
        self.W, self.H = 1000, 640
        self.buf = ""
        self.tmp = ""
        self.msg, self.msg_col, self.msg_t = "", "dim", 0.0
        self.shake = 0.0
        self.hit = []
        self.hover = None
        self.step = None
        self.q, self.stop, self.job = None, None, None
        self.photo = None
        self.fs = dict(msg="", n=0, total=0, box=None)
        self.face_fails = 0
        self.buttons = []
        self.done = False
        self.busy = False
        self.t0 = time.time()
        self.cols = []
        self.bind("<Configure>", self._conf)
        self.bind("<Key>", self.on_key)
        self.bind("<Button-1>", self.on_click)
        self.bind("<Motion>", self.on_move)
        try:
            self.place(x=0, y=0, relwidth=1, relheight=1)
            tk.Misc.lift(self)
            self.focus_force()
        except Exception:
            pass
        self.next_step()
        self.after(33, self._loop)

    # ---------- utilidades ----------
    def _conf(self, e):
        self.W, self.H = max(400, e.width), max(300, e.height)

    def say(self, text, col="dim", secs=4.0):
        self.msg, self.msg_col, self.msg_t = text, col, time.time() + secs

    def _snd(self, name, **kw):
        try:
            if name == "key":
                self.app.sound.key("char")
            else:
                self.app.sound.play(name, **kw)
        except Exception:
            pass

    @property
    def cancellable(self):
        return self.on_cancel is not None

    # ---------- máquina de pasos ----------
    def next_step(self):
        self.idx += 1
        if self.idx < len(self.flow) and self.flow[self.idx] == "method" and not self.sec.face:
            self.idx += 1
        if self.idx >= len(self.flow):
            self.finish()
        else:
            self.begin(self.flow[self.idx])

    def begin(self, step):
        self._kill_job()
        self.step, self.buf, self.buttons, self.hit = step, "", [], []
        self.fs = dict(msg="", n=0, total=0, box=None)
        self.photo = None
        self.msg = ""
        if step == "face_verify":
            self.start_job("verify", self.sec.face)
        elif step == "face_offer":
            self.build_offer()
        elif step == "method":
            self.build_methods()

    def build_offer(self):
        b = []
        if self.face.cv_ready():
            b.append((tx("SCAN FACE WITH CAMERA"), lambda: self.start_job("enroll", "opencv"), True))
        else:
            b.append((tx("INSTALL FACE MODULE (OpenCV)"), lambda: self.start_job("install", "opencv"), True))
        if self.face.hello_possible():
            b.append((tx("USE WINDOWS HELLO"), lambda: self.start_job("enroll", "hello"), True))
        b.append((tx("SKIP FOR NOW"), self.skip_face, True))
        self.buttons = b

    def build_methods(self):
        has = bool(self.sec.face)
        cur = self.sec.method
        self.buttons = [
            ((">" if cur == "pin" else " ") + " " + tx("PIN ONLY"), lambda: self.pick_method("pin"), True),
            ((">" if cur == "face" else " ") + " " + tx("FACE ONLY (PIN as backup)"), lambda: self.pick_method("face"), has),
            ((">" if cur == "both" else " ") + " " + tx("PIN + FACE (most secure)"), lambda: self.pick_method("both"), has)]

    def skip_face(self):
        self.say(tx("Face skipped. Add it later with: security face enroll"), "warn")
        self.next_step()

    def pick_method(self, m):
        if self.sec.set_method(m):
            self.say(tx("Login method saved: %s") % tx({"pin": "PIN", "face": "FACE", "both": "PIN + FACE"}[m]), "ok")
            self.next_step()
        else:
            self.say(tx("Face is not set up yet"), "bad")

    def finish(self):
        if self.done:
            return
        self.done = True
        self._kill_job()
        self._snd("login")
        self.say(tx("ACCESS GRANTED"), "ok", 2)
        self.after(500, self._close_ok)

    def _close_ok(self):
        try:
            self.destroy()
        except Exception:
            pass
        self.on_ok()

    def cancel(self):
        if not self.cancellable or self.done:
            return
        self.done = True
        self._kill_job()
        try:
            self.destroy()
        except Exception:
            pass
        self.on_cancel()

    # ---------- PIN ----------
    def add_digit(self, d):
        if self.busy or self.step not in ("pin_new", "pin_confirm", "pin_verify") or len(self.buf) >= 5:
            return
        if self.step == "pin_verify" and self.sec.lock_left() > 0:
            return
        self.buf += d
        self._snd("key")
        if len(self.buf) == 5:
            self.busy = True
            self.after(160, self.submit_pin)

    def backspace(self):
        if self.buf and not self.busy:
            self.buf = self.buf[:-1]
            self._snd("key")

    def submit_pin(self):
        self.busy = False
        pin, st = self.buf, self.step
        if len(pin) != 5 or self.done:
            return
        if st == "pin_new":
            if self.sec.weak(pin):
                self.reject(tx("Too easy (00000, 12345...). Choose another PIN"))
                return
            self.tmp = pin
            self.next_step()                     # -> pin_confirm
        elif st == "pin_confirm":
            if pin == self.tmp:
                self.sec.set_pin(pin)
                self.tmp = ""
                self.say(tx("PIN saved"), "ok")
                self.next_step()
            else:
                self.tmp = ""
                self.idx -= 1                    # vuelve a 'pin_new'
                self.begin("pin_new")
                self.reject(tx("The PINs do not match. Start again"))
        elif st == "pin_verify":
            if self.sec.lock_left() > 0:
                return
            if self.sec.check_pin(pin):
                self.sec.ok()
                self.next_step()
            else:
                left = self.sec.fail()
                if self.sec.lock_left() > 0:
                    self.reject(tx("TOO MANY ATTEMPTS · LOCKED"))
                else:
                    self.reject(tx("WRONG PIN · %d attempts left") % left)

    def reject(self, text):
        self.say(text, "bad", 4)
        self.shake = 1.0
        self.buf = ""
        self._snd("denied", force=True)

    # ---------- cara ----------
    def start_job(self, kind, backend):
        self._kill_job()
        f = self.face
        self.q, self.stop = queue.Queue(), threading.Event()
        self.job = (kind, backend)
        self.buttons, self.hit = [], []
        self.fs = dict(msg=tx("STARTING..."), n=0, total=0, box=None)
        if kind == "install":
            fn = f.install
        elif backend == "hello":
            fn = f.hello
        elif kind == "enroll":
            fn = f.enroll_cv
        else:
            fn = f.verify_cv
        if kind != "install" and backend == "opencv" and not f.cv_ready():
            self.q.put(dict(t="done", ok=False, msg="FACE MODULE NOT INSTALLED"))
            return

        def run(q=self.q, stop=self.stop):
            try:
                fn(q, stop)
            except Exception as e:
                q.put(dict(t="done", ok=False, msg=("ERROR: %s" % str(e))[:60].upper()))
        threading.Thread(target=run, daemon=True).start()

    def _kill_job(self):
        if self.stop is not None:
            self.stop.set()
        self.q, self.stop, self.job = None, None, None

    def poll(self):
        q = self.q
        if q is None:
            return
        for _ in range(8):
            try:
                m = q.get_nowait()
            except queue.Empty:
                return
            if self.q is not q:
                return
            if m["t"] == "frame":
                try:
                    if _ppm_ok(m["ppm"]):
                        self.photo = tk.PhotoImage(data=m["ppm"])
                except Exception:
                    self.photo = None
                self.fs.update(msg=tx(m["msg"]), n=m["n"], total=m["total"], box=m["box"])
            elif m["t"] == "msg":
                self.fs["msg"] = tx(m["msg"])
            elif m["t"] == "done":
                self.job_done(m["ok"], m["msg"])
                return

    def job_done(self, ok, msg):
        kind, backend = self.job or ("", "")
        self.q = self.job = None
        self.photo = None
        if kind == "install":
            if ok:
                self.say(tx(msg), "ok")
            else:
                self.say(tx(msg), "bad")
            self.begin("face_offer")
            return
        if ok and kind == "enroll":
            self.sec.set_face(backend)
            self.say(tx(msg), "ok")
            self.next_step()
        elif ok:
            self.face_fails = 0
            self.next_step()
        else:
            self.say(tx(msg), "bad", 6)
            self._snd("denied", force=True)
            self.shake = 1.0
            if kind == "verify":
                self.face_fails += 1
                b = [(tx("TRY AGAIN"), lambda: self.start_job("verify", backend), True)]
                if self.sec.method == "face" and self.step == "face_verify":
                    b.append((tx("USE PIN INSTEAD"), self.use_pin_instead, True))
                self.buttons = b
            else:
                self.buttons = [(tx("TRY AGAIN"), lambda: self.start_job("enroll", backend), True),
                                (tx("BACK"), lambda: self.begin("face_offer"), True)]

    def use_pin_instead(self):
        self.flow[self.idx:self.idx + 1] = ["pin_verify"]
        self.begin("pin_verify")

    # ---------- entrada ----------
    def on_key(self, e):
        ks, ch = e.keysym, getattr(e, "char", "")
        if ks == "Escape":
            self.cancel()
        elif ch and ch in "123" and self.step == "method":
            i = int(ch) - 1
            if i < len(self.buttons) and self.buttons[i][2]:
                self.buttons[i][1]()
        elif ch and ch in "0123456789":
            self.add_digit(ch)
        elif ks == "BackSpace":
            self.backspace()
        elif ks in ("Return", "KP_Enter") and self.buttons:
            for lbl, fn, en in self.buttons:
                if en:
                    fn()
                    break
        return "break"

    def on_click(self, e):
        self.focus_force()
        for x0, y0, x1, y1, fn in self.hit:
            if x0 <= e.x <= x1 and y0 <= e.y <= y1:
                fn()
                break
        return "break"

    def on_move(self, e):
        self.hover = next((i for i, h in enumerate(self.hit) if h[0] <= e.x <= h[2] and h[1] <= e.y <= h[3]), None)

    # ---------- dibujo ----------
    def _loop(self):
        try:
            if self.done and not self.winfo_exists():
                return
        except Exception:
            return
        try:
            self.poll()
            self.draw()
        except Exception:
            pass
        try:
            if self.winfo_exists():
                if not self.done:
                    try:
                        if self.focus_get() is not self:
                            self.focus_force()
                    except Exception:
                        pass
                self.after(33, self._loop)
        except Exception:
            pass

    def titles(self):
        s = self.step
        if s == "pin_new":
            return tx("CREATE YOUR ACCESS PIN"), tx("Choose 5 digits. You will use it to enter.")
        if s == "pin_confirm":
            return tx("CONFIRM YOUR PIN"), tx("Type the same 5 digits again")
        if s == "pin_verify":
            return (self.title_override or tx("AUTHENTICATION REQUIRED")), tx("Enter your 5-digit PIN")
        if s == "face_offer":
            return tx("ADD FACE RECOGNITION"), tx("Extra security (optional). Choose how to scan your face:")
        if s == "face_verify":
            return (self.title_override or tx("AUTHENTICATION REQUIRED")), tx("Look at the camera")
        if s == "method":
            return tx("HOW DO YOU WANT TO LOG IN?"), tx("You can change this later with: security method")
        return "NEXUS", ""

    def draw(self):
        c, W, H = self, self.W, self.H
        c.delete("all")
        now = time.time() - self.t0
        # lluvia de fondo
        if not self.cols or len(self.cols) != W // 18:
            self.cols = [[random.uniform(-H, 0), random.uniform(3, 9), random.randint(6, 18)] for _ in range(W // 18)]
        for i, col in enumerate(self.cols):
            col[0] += col[1]
            if col[0] - col[2] * 16 > H:
                col[0], col[1] = random.uniform(-200, 0), random.uniform(3, 9)
            for k in range(0, col[2], 2):
                y = col[0] - k * 16
                if 0 < y < H:
                    c.create_text(i * 18 + 9, y, text=random.choice("01ABCDEF<>/\\|"), fill=mix(T.bg, T.fg, 0.28 * (1 - k / col[2])), font=UI.fs)
        cw, ch = min(820, W - 40), min(560, H - 40)
        sx = math.sin(now * 90) * 10 * self.shake if self.shake > 0 else 0
        self.shake = max(0.0, self.shake - 0.06)
        x0, y0 = (W - cw) / 2 + sx, (H - ch) / 2
        x1, y1 = x0 + cw, y0 + ch
        c.create_rectangle(x0, y0, x1, y1, fill=mix(T.bg, "#000000", 0.25), outline=T.dim, width=1)
        for (ax, ay, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            c.create_line(ax, ay, ax + 26 * dx, ay, fill=T.fg, width=2)
            c.create_line(ax, ay, ax, ay + 26 * dy, fill=T.fg, width=2)
        c.create_text(x0 + 16, y0 + 14, text="NEXUS // GHOSTWIRE  v%s" % VERSION, anchor="w", fill=T.dim, font=UI.fs)
        c.create_text(x1 - 16, y0 + 14, text=time.strftime("%H:%M:%S"), anchor="e", fill=T.dim, font=UI.fs)
        title, sub = self.titles()
        c.create_text((x0 + x1) / 2, y0 + 56, text=title, fill=T.hi, font=UI.fl)
        c.create_text((x0 + x1) / 2, y0 + 88, text=sub, fill=T.fg, font=UI.fm)
        self.hit = []
        s = self.step
        mid = (x0 + x1) / 2
        if s in ("pin_new", "pin_confirm", "pin_verify"):
            self.draw_pin(c, mid, y0 + 150, y1)
        elif s == "face_verify" or self.q is not None:
            self.draw_face(c, mid, y0 + 112)
        if self.buttons:
            self.draw_buttons(c, mid, y0 + (360 if self.q is not None or s == "face_verify" else 150))
        # mensaje
        left = self.sec.lock_left() if s == "pin_verify" else 0
        if left > 0:
            c.create_text(mid, y1 - 62, text=tx("LOCKED · try again in %d s") % math.ceil(left), fill=T.bad, font=UI.fb)
        elif self.msg and time.time() < self.msg_t:
            c.create_text(mid, y1 - 62, text=self.msg, fill=getattr(T, {"ok": "fg", "bad": "bad", "warn": "warn", "dim": "dim"}.get(self.msg_col, "dim")), font=UI.fb)
        hint = tx("Digits: type or click · Backspace: delete") if s in ("pin_new", "pin_confirm", "pin_verify") else tx("Click an option")
        if self.cancellable:
            hint += "  ·  " + tx("Esc: cancel")
        c.create_text(mid, y1 - 30, text=hint, fill=T.dim, font=UI.fs)
        if s in ("pin_verify", "face_verify") and not self.cancellable:
            c.create_text(mid, y1 - 14, text=tx("Forgot it? Delete %s and restart (it asks you to set up again)") % os.path.basename(SEC_PATH), fill=T.faint, font=UI.fs)

    def draw_pin(self, c, cx, top, bottom):
        for i in range(5):
            x = cx + (i - 2) * 38
            filled = i < len(self.buf)
            c.create_oval(x - 11, top + 8, x + 11, top + 30, outline=T.fg, width=2, fill=T.fg if filled else "")
        bw, bh, gap = 74, 52, 10
        gx = cx - (3 * bw + 2 * gap) / 2
        gy = top + 52
        for n, k in enumerate(("1", "2", "3", "4", "5", "6", "7", "8", "9", "<", "0", "OK")):
            r, col = divmod(n, 3)
            bx, by = gx + col * (bw + gap), gy + r * (bh + gap)
            idx = len(self.hit)
            hot = self.hover == idx
            c.create_rectangle(bx, by, bx + bw, by + bh, outline=T.fg if hot else T.dim, fill=mix(T.bg, T.fg, 0.18) if hot else "", width=2 if hot else 1)
            c.create_text(bx + bw / 2, by + bh / 2, text={"<": "⌫", "OK": "↵"}.get(k, k), fill=T.hi if hot else T.fg, font=UI.fl)
            fn = (lambda d=k: self.add_digit(d)) if k.isdigit() else (self.backspace if k == "<" else (lambda: self.submit_pin() if len(self.buf) == 5 else None))
            self.hit.append((bx, by, bx + bw, by + bh, fn))

    def draw_face(self, c, cx, top):
        w, h = 256, 192
        x0, y0 = cx - w / 2, top
        c.create_rectangle(x0 - 2, y0 - 2, x0 + w + 2, y0 + h + 2, outline=T.dim)
        if self.photo is not None:
            c.create_image(x0, y0, image=self.photo, anchor="nw")
            b = self.fs.get("box")
            if b:
                c.create_rectangle(x0 + b[0], y0 + b[1], x0 + b[0] + b[2], y0 + b[1] + b[3], outline=T.fg, width=2)
            sy = y0 + (math.sin(time.time() * 3) * 0.5 + 0.5) * h
            c.create_line(x0, sy, x0 + w, sy, fill=T.acc)
        else:
            c.create_text(cx, y0 + h / 2 - 6, text=tx("FACE SCAN"), fill=T.dim, font=UI.fl)
            r = 40 + 6 * math.sin(time.time() * 3)
            c.create_oval(cx - r, y0 + h / 2 + 20 - r / 2, cx + r, y0 + h / 2 + 20 + r / 2, outline=T.dim)
        tot = self.fs.get("total") or 0
        if tot:
            f = min(1.0, self.fs.get("n", 0) / float(tot))
            c.create_rectangle(x0, y0 + h + 10, x0 + w, y0 + h + 18, outline=T.dim)
            c.create_rectangle(x0, y0 + h + 10, x0 + w * f, y0 + h + 18, fill=T.fg, outline="")
        c.create_text(cx, y0 + h + 34, text=self.fs.get("msg", ""), fill=T.fg, font=UI.fb)

    def draw_buttons(self, c, cx, top):
        bw, bh = 400, 40
        for i, (lbl, fn, en) in enumerate(self.buttons):
            by = top + i * (bh + 12)
            idx = len(self.hit)
            hot = en and self.hover == idx
            c.create_rectangle(cx - bw / 2, by, cx + bw / 2, by + bh, outline=(T.fg if hot else T.dim) if en else T.faint,
                               fill=mix(T.bg, T.fg, 0.18) if hot else "", width=2 if hot else 1)
            c.create_text(cx, by + bh / 2, text=lbl, fill=(T.hi if hot else T.fg) if en else T.faint, font=UI.fm)
            if en:
                self.hit.append((cx - bw / 2, by, cx + bw / 2, by + bh, fn))
            else:
                self.hit.append((-1, -1, -1, -1, lambda: None))


# ════════════════════════════════════════════════════════════════════
#  v11.5 comandos: security · lock
# ════════════════════════════════════════════════════════════════════
HELP_SECTIONS.insert(0, ("SECURITY  [PIN + face login]", [
    ("security", "shows your login setup"), ("lock | F12", "locks the screen (asks for your login again)"),
    ("security method pin|face|both", "choose how you log in"), ("security pin", "change your 5-digit PIN"),
    ("security face enroll|remove|install", "add / remove facial recognition (install = OpenCV module)"),
    ("security wipe", "delete the login setup (asks to set it up again next start)")]))


class ExtraCmds4:
    def cmd_lock(self, a):
        self.app.lock()
        yield 0

    def _sec_verify(self, then, title=None, extra=None):
        """Pide el PIN (cualquier cambio de seguridad lo exige) y luego ejecuta then()."""
        flow = ["pin_verify"] + (extra or [])
        self.app.open_gate(flow, then, on_cancel=lambda: self.write([(tx("cancelled"), "dim")]), title=title or tx("CONFIRM YOUR IDENTITY"))

    def cmd_security(self, a):
        app = self.app
        sec, face = app.security, app.face
        sub = a[0].lower() if a else "status"
        arg = [x.lower() for x in a[1:]]
        if sub in ("status", "estado") or not a:
            self.write([(tx("SECURITY"), "head")])
            self.write([("  PIN          ", "dim"), (tx("set (5 digits, PBKDF2 hash)") if sec.configured else tx("NOT SET"), "ok" if sec.configured else "warn")])
            self.write([("  " + tx("login method") + "  ", "dim"), ({"pin": "PIN", "face": tx("FACE (PIN as backup)"), "both": "PIN + " + tx("FACE")}[sec.method], "out")])
            fb = {"opencv": tx("camera (OpenCV)"), "hello": "Windows Hello"}.get(sec.face)
            self.write([("  " + tx("face") + "         ", "dim"), (fb or tx("not set up"), "ok" if fb else "warn")])
            self.write([("  " + tx("face module") + "  ", "dim"), (tx("OpenCV installed") if face.cv_ready() else tx("OpenCV not installed ('security face install')"), "out")])
            self.write([("  " + tx("data file") + "    ", "dim"), (SEC_PATH, "dim")])
            self.write([(tx("  commands: security method|pin|face|wipe  ·  lock"), "dim")])
        elif sub in ("method", "metodo", "método", "face", "cara", "wipe", "reset", "borrar") and not sec.configured:
            self.bad(tx("set a PIN first: security pin"))
        elif sub in ("method", "metodo", "método"):
            m = (arg[0] if arg else "")
            m = {"pin": "pin", "face": "face", "cara": "face", "both": "both", "ambos": "both", "pin+face": "both"}.get(m)
            if not m:
                self.info(tx("usage: security method pin | face | both"))
            elif m != "pin" and not sec.face:
                self.bad(tx("set up face first: security face enroll"))
            else:
                self._sec_verify(lambda: (sec.set_method(m), self.good(tx("login method: %s") % m.upper())))
        elif sub in ("pin", "password"):
            if sec.configured:
                self._sec_verify(lambda: self.good(tx("PIN changed")), extra=["pin_new", "pin_confirm"])
            else:
                app.open_gate(["pin_new", "pin_confirm"], lambda: self.good(tx("PIN saved")), on_cancel=lambda: self.write([(tx("cancelled"), "dim")]))
        elif sub in ("face", "cara"):
            k = arg[0] if arg else ""
            if k in ("enroll", "add", "register", "registrar"):
                self._sec_verify(lambda: self.good(tx("face: %s  ·  now use: security method both") % (sec.face or tx("not set up"))), extra=["face_offer"])
            elif k in ("remove", "delete", "quitar"):
                def rm():
                    sec.set_face(None)
                    try:
                        os.remove(FACE_MODEL)
                    except Exception:
                        pass
                    self.good(tx("face removed. Login method: PIN"))
                self._sec_verify(rm)
            elif k in ("install", "instalar"):
                yield from self._face_install()
            else:
                self.info(tx("usage: security face enroll | remove | install"))
        elif sub in ("wipe", "reset", "borrar"):
            def wp():
                sec.wipe()
                self.good(tx("login setup deleted. Next start asks you to create a PIN again."))
            self._sec_verify(wp)
        else:
            self.info(tx("usage: security [status | method | pin | face | wipe]"))
        yield 0

    def _face_install(self):
        self.info(tx("installing opencv-contrib-python with pip (needs internet, ~60 MB)..."))

        def job(b):
            r = subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "opencv-contrib-python"],
                               capture_output=True, text=True, timeout=900, creationflags=NOWIN)
            return r.returncode, (r.stdout + r.stderr)[-400:]
        box = self.bg(job)
        yield from self.wait(box, "pip install opencv-contrib-python")
        if box["err"] or not box["res"] or box["res"][0] != 0:
            self.bad(tx("could not install"))
            self.write([(tx("  try by hand in cmd:  py -m pip install opencv-contrib-python"), "dim")])
            return
        try:
            import site
            up = site.getusersitepackages()
            if os.path.isdir(up) and up not in sys.path:
                site.addsitedir(up)
        except Exception:
            pass
        importlib.invalidate_caches()
        if self.app.face.cv_ready():
            self.good(tx("OpenCV ready. Now: security face enroll"))
        else:
            self.warn(tx("installed, but this Python does not see it yet: close and reopen the program."))


# ════════════════════════════════════════════════════════════════════
#  v12: 200 comandos nuevos  ·  parte 1: utilidades REALES (offline, cálculo local)
# ════════════════════════════════════════════════════════════════════
import calendar as _cal, uuid as _uuid, zlib as _zlib, hmac as _hmac, struct as _struct, html as _html, ipaddress as _ip
import urllib.parse as _urlp, statistics as _stats

HK_JOKES = [
    "There are 10 types of people: those who understand binary and those who don't.",
    "A SQL query walks into a bar, sees two tables and asks: 'Can I join you?'",
    "It's not a bug, it's an undocumented feature.",
    "There is no place like 127.0.0.1.",
    "I would tell you a UDP joke, but you might not get it.",
    "Why do hackers hate nature? Too many bugs and no Wi-Fi.",
    "!false — it's funny because it's true.",
    "Real programmers count from 0. Real hackers count from 0x00.",
    "My password is the last 8 digits of pi. Nobody has ever guessed it.",
    "A TCP joke: Hi, I'd like to tell you a TCP joke. Hi, I'd like to hear your TCP joke.",
    "Roses are #FF0000, violets are #0000FF, I wrote this in vim, and now I can't exit.",
    "The cloud is just somebody else's computer.",
    "Debugging: being the detective in a crime movie where you are also the murderer.",
    "To understand recursion, you must first understand recursion.",
    "'It works on my machine' — famous last words before shipping the machine.",
]
HACKER_QUOTES = [
    "The quietest packet is the one nobody logs.",
    "Every firewall is a polite suggestion to someone patient enough.",
    "Trust nothing you did not compile — and check the compiler too.",
    "Security is a process; the breach is just the audit nobody scheduled.",
    "Root is not a privilege, it is a responsibility with a prompt.",
    "The best exploit is a well-read manual.",
    "Logs never lie, they only wait to be read.",
    "Obscurity is a speed bump, not a wall.",
    "A strong password is a story only you can finish.",
    "Curiosity opens more doors than any key.",
    "Patch on Tuesday, pray on Wednesday.",
    "Humans are the zero-day that never gets a patch.",
]
BALL = ["It is certain.", "Without a doubt.", "Yes, definitely.", "Most likely.", "Signs point to yes.", "Reply hazy, try again.",
        "Ask again later.", "Cannot predict now.", "Don't count on it.", "My sources say no.", "Very doubtful.", "Outlook not so good."]
NATO = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey X-ray Yankee Zulu".split()))
NATO.update({"0": "Zero", "1": "One", "2": "Two", "3": "Three", "4": "Four", "5": "Five", "6": "Six", "7": "Seven", "8": "Eight", "9": "Niner"})
WORDS = ("amber anchor arrow atlas aurora badge basalt beacon birch bishop blaze bridge bronze cabin cactus canyon carbon cedar chrome cipher "
         "cobalt comet copper coral cosmos crater crimson crystal dagger delta desert diesel dragon eagle ember falcon fjord flint forest "
         "fossil galaxy garnet ghost glacier granite harbor hazel horizon indigo iron ivory jade jaguar jungle kernel lagoon lantern laser "
         "lemon lunar magnet maple marble meteor mirror monsoon nebula nickel nimbus ocean onyx orbit oxide panther pebble phantom pixel "
         "planet plasma pulse quartz quasar radar raven reactor ridge rocket saffron sable shadow signal silver solar spark storm summit "
         "sunset tango thunder tiger timber topaz tundra turbo umbra valley vector velvet violet vortex walnut willow winter xenon yonder zenith zephyr").split()
PORTS = {20: ("FTP-data", "File transfer (data)"), 21: ("FTP", "File transfer control"), 22: ("SSH", "Secure shell / SFTP"), 23: ("Telnet", "Unencrypted remote shell (avoid)"),
         25: ("SMTP", "Mail transfer"), 53: ("DNS", "Domain name system"), 67: ("DHCP", "DHCP server"), 69: ("TFTP", "Trivial file transfer"),
         80: ("HTTP", "Web"), 88: ("Kerberos", "Authentication (Active Directory)"), 110: ("POP3", "Mail download"), 111: ("RPC", "Remote procedure call"),
         123: ("NTP", "Time sync"), 135: ("MSRPC", "Windows RPC endpoint mapper"), 137: ("NetBIOS", "NetBIOS name service"), 139: ("NetBIOS", "NetBIOS session"),
         143: ("IMAP", "Mail access"), 161: ("SNMP", "Network management"), 389: ("LDAP", "Directory services"), 443: ("HTTPS", "Web over TLS"),
         445: ("SMB", "Windows file sharing"), 465: ("SMTPS", "Mail submission over TLS"), 514: ("Syslog", "Log forwarding"), 587: ("Submission", "Mail submission (STARTTLS)"),
         636: ("LDAPS", "LDAP over TLS"), 873: ("rsync", "File synchronisation"), 993: ("IMAPS", "IMAP over TLS"), 995: ("POP3S", "POP3 over TLS"),
         1080: ("SOCKS", "Proxy"), 1433: ("MSSQL", "Microsoft SQL Server"), 1521: ("Oracle", "Oracle DB listener"), 1723: ("PPTP", "VPN (legacy)"),
         1883: ("MQTT", "IoT messaging"), 2049: ("NFS", "Network file system"), 2375: ("Docker", "Docker API (unencrypted!)"), 3000: ("Dev", "Common dev server"),
         3306: ("MySQL", "MySQL / MariaDB"), 3389: ("RDP", "Windows remote desktop"), 5060: ("SIP", "VoIP signalling"), 5432: ("PostgreSQL", "PostgreSQL"),
         5672: ("AMQP", "RabbitMQ"), 5900: ("VNC", "Remote desktop"), 6379: ("Redis", "In-memory store (often exposed)"), 6443: ("K8s API", "Kubernetes API server"),
         8080: ("HTTP-alt", "Alternative web / proxies"), 8443: ("HTTPS-alt", "Alternative TLS web"), 9000: ("Misc", "PHP-FPM / SonarQube / portainer"),
         9200: ("Elastic", "Elasticsearch HTTP"), 11211: ("Memcached", "Cache (amplification risk)"), 27017: ("MongoDB", "MongoDB"), 502: ("Modbus", "Industrial control (ICS)"),
         47808: ("BACnet", "Building automation")}
HTTPCODES = {100: "Continue", 101: "Switching Protocols", 200: "OK", 201: "Created", 202: "Accepted", 204: "No Content", 206: "Partial Content",
             301: "Moved Permanently", 302: "Found (temporary redirect)", 304: "Not Modified", 307: "Temporary Redirect", 308: "Permanent Redirect",
             400: "Bad Request", 401: "Unauthorized (needs login)", 403: "Forbidden (logged in, not allowed)", 404: "Not Found", 405: "Method Not Allowed",
             408: "Request Timeout", 409: "Conflict", 410: "Gone", 413: "Payload Too Large", 418: "I'm a teapot", 422: "Unprocessable Entity",
             429: "Too Many Requests (rate limited)", 451: "Unavailable For Legal Reasons", 500: "Internal Server Error", 501: "Not Implemented",
             502: "Bad Gateway", 503: "Service Unavailable", 504: "Gateway Timeout"}
MAC_OUI = {"00:50:56": "VMware", "00:0C:29": "VMware", "08:00:27": "VirtualBox (Oracle)", "52:54:00": "QEMU/KVM", "00:15:5D": "Microsoft Hyper-V",
       "B8:27:EB": "Raspberry Pi Foundation", "DC:A6:32": "Raspberry Pi Trading", "E4:5F:01": "Raspberry Pi Trading", "00:1A:11": "Google",
       "3C:5A:B4": "Google", "F4:F5:D8": "Google", "AC:DE:48": "Private / example", "00:03:93": "Apple", "A4:83:E7": "Apple", "F0:18:98": "Apple",
       "00:1B:63": "Apple", "00:1C:B3": "Apple", "00:50:F2": "Microsoft", "28:18:78": "Microsoft", "FC:FB:FB": "Cisco", "00:1B:21": "Intel",
       "3C:97:0E": "Intel", "00:E0:4C": "Realtek", "00:26:5A": "D-Link", "C8:3A:35": "Tenda", "50:C7:BF": "TP-Link", "F4:F2:6D": "TP-Link",
       "00:11:32": "Synology", "B0:BE:76": "TP-Link", "44:D9:E7": "Ubiquiti", "24:A4:3C": "Ubiquiti", "00:0D:3A": "Microsoft Azure", "FA:16:3E": "OpenStack"}
DNSREC = {"A": "IPv4 address of a host", "AAAA": "IPv6 address of a host", "CNAME": "Alias pointing to another name", "MX": "Mail servers (with priority)",
          "NS": "Authoritative name servers", "TXT": "Free text: SPF, DKIM, DMARC, verifications", "SOA": "Zone authority: serial, refresh, retry, expire",
          "PTR": "Reverse lookup: IP to name", "SRV": "Service location: host + port (SIP, LDAP, XMPP...)", "CAA": "Which CAs may issue certificates",
          "DNSKEY": "DNSSEC public key", "DS": "DNSSEC delegation signer", "RRSIG": "DNSSEC signature over a record set", "NAPTR": "Name authority pointer (VoIP/ENUM)",
          "TLSA": "Pins a TLS certificate in DNS (DANE)", "HTTPS": "Service binding hints for HTTPS (ALPN, ECH)"}
UNITS = {  # categoría: {unidad: factor a la base}
    "length": {"m": 1, "km": 1000, "cm": .01, "mm": .001, "mi": 1609.344, "yd": .9144, "ft": .3048, "in": .0254, "nmi": 1852},
    "mass": {"kg": 1, "g": .001, "mg": 1e-6, "t": 1000, "lb": .45359237, "oz": .028349523125, "st": 6.35029318},
    "volume": {"l": 1, "ml": .001, "m3": 1000, "gal": 3.785411784, "qt": .946352946, "pt": .473176473, "cup": .2365882365, "floz": .0295735295625},
    "speed": {"m/s": 1, "km/h": 1 / 3.6, "mph": .44704, "kn": .514444, "ft/s": .3048, "mach": 340.29},
    "data": {"b": 1, "kb": 1000, "mb": 1e6, "gb": 1e9, "tb": 1e12, "kib": 1024, "mib": 1024 ** 2, "gib": 1024 ** 3, "tib": 1024 ** 4, "bit": .125},
    "time": {"s": 1, "ms": .001, "min": 60, "h": 3600, "d": 86400, "wk": 604800, "yr": 31557600},
    "area": {"m2": 1, "km2": 1e6, "ha": 1e4, "ft2": .09290304, "ac": 4046.8564224, "mi2": 2589988.110336}}
CITIES_TZ = [("Havana", "America/Havana", -5), ("New York", "America/New_York", -5), ("Los Angeles", "America/Los_Angeles", -8),
             ("Mexico City", "America/Mexico_City", -6), ("São Paulo", "America/Sao_Paulo", -3), ("London", "Europe/London", 0),
             ("Madrid", "Europe/Madrid", 1), ("Moscow", "Europe/Moscow", 3), ("Dubai", "Asia/Dubai", 4), ("Mumbai", "Asia/Kolkata", 5.5),
             ("Beijing", "Asia/Shanghai", 8), ("Tokyo", "Asia/Tokyo", 9), ("Sydney", "Australia/Sydney", 10), ("UTC", "UTC", 0)]
ROMAN = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
LEET = str.maketrans({"a": "4", "e": "3", "i": "1", "o": "0", "s": "5", "t": "7", "l": "1", "g": "9", "b": "8", "z": "2"})
LOREM = ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua ut enim ad minim "
         "veniam quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat duis aute irure dolor in reprehenderit in voluptate "
         "velit esse cillum dolore eu fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt in culpa qui officia deserunt mollit anim id est laborum").split()
COW = ["        \\   ^__^", "         \\  (oo)\\_______", "            (__)\\       )\\/\\", "                ||----w |", "                ||     ||"]
TXT_NAMES = ("upper lower titlecase reverse wc slug snake camel leet atbash vigenere rot47 palindrome anagram wordfreq lorem banner cowsay nato binary").split()


def _num(s):
    """texto -> int/float (acepta 0x.., 0b.., 1_000, 1e3)"""
    s = str(s).replace("_", "").replace(",", "")
    try:
        return int(s, 0)
    except ValueError:
        return float(s)


def _fmtn(x):
    if isinstance(x, float):
        if x == int(x) and abs(x) < 1e15:
            return str(int(x))
        return ("%.10g" % x)
    return str(x)


def _dur(s):
    """'90', '1m30s', '2h', '1:30' -> segundos"""
    s = s.strip().lower()
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return float(s)
    if re.fullmatch(r"\d+:\d+(:\d+)?", s):
        p = [int(x) for x in s.split(":")]
        return float(p[0] * 60 + p[1]) if len(p) == 2 else float(p[0] * 3600 + p[1] * 60 + p[2])
    tot, found = 0.0, False
    for v, u in re.findall(r"(\d+(?:\.\d+)?)\s*([dhms])", s):
        tot += float(v) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[u]
        found = True
    if not found:
        raise ValueError(s)
    return tot


def _safe_calc(expr):
    expr = expr.replace("^", "**").replace("×", "*").replace("÷", "/")
    funcs = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "asin": math.asin, "acos": math.acos, "atan": math.atan,
             "log": math.log10, "ln": math.log, "log2": math.log2, "abs": abs, "round": round, "floor": math.floor, "ceil": math.ceil,
             "exp": math.exp, "fact": math.factorial, "deg": math.degrees, "rad": math.radians, "min": min, "max": max}
    consts = {"pi": math.pi, "e": math.e, "tau": math.tau}
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
           ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos}

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return n.value
        if isinstance(n, ast.Name) and n.id in consts:
            return consts[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and (abs(b) > 4000 or (isinstance(a, int) and abs(a) > 10 ** 6 and b > 200)):
                raise ValueError("too big")
            return ops[type(n.op)](a, b)
        if isinstance(n, ast.UnaryOp) and type(n.op) in ops:
            return ops[type(n.op)](ev(n.operand))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in funcs and not n.keywords:
            return funcs[n.func.id](*[ev(x) for x in n.args])
        raise ValueError("bad expression")
    return ev(ast.parse(expr.strip(), mode="eval"))


def _factor(n):
    out, d = [], 2
    while d * d <= n and d < 5_000_000:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out.append(n)
    return out


def _is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _words(s):
    return [w for w in re.split(r"[^0-9A-Za-zÀ-ÿ]+", re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", s)) if w]


class ExtraCmds5:
    """v12: utilidades reales (todo local, sin red)."""
    def _u(self, usage):
        self.info(tx("usage: %s") % tx(usage))

    def _kv(self, k, v, tag="out", w=18):
        k = tx(k)
        self.write([("  " + k.ljust(max(w, len(k) + 2)), "dim"), (str(v), tag)])

    def _txt(self, a):
        return " ".join(a)

    # ───────── TEXTO ─────────
    def cmd_upper(self, a):
        self.out(self._txt(a).upper()) if a else self._u("upper <text>")

    def cmd_lower(self, a):
        self.out(self._txt(a).lower()) if a else self._u("lower <text>")

    def cmd_titlecase(self, a):
        self.out(self._txt(a).title()) if a else self._u("titlecase <text>")

    def cmd_reverse(self, a):
        self.out(self._txt(a)[::-1]) if a else self._u("reverse <text>")

    def cmd_wc(self, a):
        if not a:
            return self._u("wc <text>")
        s = self._txt(a)
        self._kv("characters", len(s))
        self._kv("without spaces", len(s.replace(" ", "")))
        self._kv("words", len(s.split()))
        self._kv("unique letters", len({c for c in s.lower() if c.isalpha()}))
        self._kv("vowels", sum(c in "aeiouáéíóú" for c in s.lower()))
        self._kv("bytes (UTF-8)", len(s.encode("utf-8")))

    def cmd_slug(self, a):
        if not a:
            return self._u("slug <text>")
        s = unicodedata.normalize("NFD", self._txt(a).lower())
        s = "".join(c for c in s if unicodedata.category(c) != "Mn")
        self.out(re.sub(r"[^a-z0-9]+", "-", s).strip("-"))

    def cmd_snake(self, a):
        self.out("_".join(w.lower() for w in _words(self._txt(a)))) if a else self._u("snake <text>")

    def cmd_camel(self, a):
        if not a:
            return self._u("camel <text>")
        w = _words(self._txt(a))
        self._kv("camelCase", (w[0].lower() + "".join(x.title() for x in w[1:])) if w else "")
        self._kv("PascalCase", "".join(x.title() for x in w))
        self._kv("kebab-case", "-".join(x.lower() for x in w))
        self._kv("CONSTANT_CASE", "_".join(x.upper() for x in w))

    def cmd_leet(self, a):
        self.out(self._txt(a).lower().translate(LEET).upper()) if a else self._u("leet <text>")

    def cmd_atbash(self, a):
        if not a:
            return self._u("atbash <text>")
        f = lambda c: chr(ord("a") + 25 - (ord(c) - ord("a"))) if "a" <= c <= "z" else (chr(ord("A") + 25 - (ord(c) - ord("A"))) if "A" <= c <= "Z" else c)
        self.out("".join(f(c) for c in self._txt(a)))

    def cmd_rot47(self, a):
        if not a:
            return self._u("rot47 <text>")
        self.out("".join(chr(33 + (ord(c) - 33 + 47) % 94) if 33 <= ord(c) <= 126 else c for c in self._txt(a)))

    def cmd_vigenere(self, a):
        if len(a) < 3 or a[0].lower() not in ("enc", "dec"):
            return self._u("vigenere enc|dec <key> <text>")
        key = [ord(c) - 97 for c in a[1].lower() if c.isalpha()]
        if not key:
            return self.bad(tx("the key must contain letters"))
        sign, i, out = (1 if a[0].lower() == "enc" else -1), 0, []
        for c in " ".join(a[2:]):
            if c.isalpha() and c.isascii():
                base = 65 if c.isupper() else 97
                out.append(chr((ord(c) - base + sign * key[i % len(key)]) % 26 + base))
                i += 1
            else:
                out.append(c)
        self.out("".join(out))

    def cmd_palindrome(self, a):
        if not a:
            return self._u("palindrome <text>")
        s = "".join(c for c in unicodedata.normalize("NFD", self._txt(a).lower()) if c.isalnum())
        (self.good if s and s == s[::-1] else self.warn)(tx("it IS a palindrome") if s and s == s[::-1] else tx("not a palindrome"))

    def cmd_anagram(self, a):
        if not a:
            return self._u("anagram <word> [other-word]")
        w = a[0].lower()
        if len(a) > 1:
            same = sorted(w) == sorted(a[1].lower())
            return (self.good if same else self.warn)(tx("they ARE anagrams") if same else tx("they are NOT anagrams"))
        cnt = collections.Counter(w)
        n = math.factorial(len(w))
        for v in cnt.values():
            n //= math.factorial(v)
        self._kv("distinct arrangements", format(n, ","))
        letters = list(w)
        for _ in range(5):
            random.shuffle(letters)
            self.write([("    ", "out"), ("".join(letters), "info")])

    def cmd_wordfreq(self, a):
        if not a:
            return self._u("wordfreq <text>")
        c = collections.Counter(w.lower() for w in re.findall(r"\w+", self._txt(a)))
        top = c.most_common(10)
        mx = top[0][1] if top else 1
        for w, n in top:
            self.write([("  %-14s" % w[:14], "info"), ("█" * max(1, int(20 * n / mx)), "ok"), (" %d" % n, "dim")])

    def cmd_lorem(self, a):
        n = 3
        try:
            n = max(1, min(12, int(a[0]))) if a else 3
        except ValueError:
            pass
        for _ in range(n):
            w = [random.choice(LOREM) for _ in range(random.randint(8, 16))]
            self.out(" ".join(w).capitalize() + ".")

    def cmd_banner(self, a):
        if not a:
            return self._u("banner <text>")
        s = "  ".join(self._txt(a).upper())
        bar = "═" * (len(s) + 4)
        self.out("╔" + bar + "╗", "ok")
        self.out("║  " + s + "  ║", "head")
        self.out("╚" + bar + "╝", "ok")

    def cmd_cowsay(self, a):
        s = self._txt(a) or tx("moo. hack the planet.")
        s = s[:60]
        self.out(" " + "_" * (len(s) + 2))
        self.out("< " + s + " >")
        self.out(" " + "-" * (len(s) + 2))
        for ln in COW:
            self.out(ln, "dim")

    def cmd_nato(self, a):
        if not a:
            return self._u("nato <text>")
        out = [NATO.get(c.upper(), c) for c in self._txt(a) if c != " "]
        self.out(" · ".join(out))

    def cmd_binary(self, a):
        if not a:
            return self._u("binary <text | 0100100001101001>")
        s = self._txt(a)
        bits = s.replace(" ", "")
        if bits and set(bits) <= {"0", "1"} and len(bits) % 8 == 0:
            try:
                self.out(bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)).decode("utf-8"), "ok")
                return
            except Exception:
                return self.bad(tx("not valid UTF-8 text"))
        self.out(" ".join(format(b, "08b") for b in s.encode("utf-8")), "ok")

    # ───────── NÚMEROS ─────────
    def cmd_calc(self, a):
        if not a:
            return self._u("calc <expression>   e.g. calc (2+3)^4/sqrt(9)")
        try:
            r = _safe_calc(" ".join(a))
            self.write([("  = ", "dim"), (_fmtn(r), "head")])
        except ZeroDivisionError:
            self.bad(tx("division by zero"))
        except Exception:
            self.bad(tx("cannot evaluate that expression"))

    def cmd_roman(self, a):
        if not a:
            return self._u("roman <number 1-3999 | numeral>")
        s = a[0].upper()
        if s.isdigit():
            n = int(s)
            if not 0 < n < 4000:
                return self.bad(tx("range: 1 to 3999"))
            out = ""
            for v, r in ROMAN:
                while n >= v:
                    out += r
                    n -= v
            return self.out(out, "ok")
        if re.fullmatch(r"[MDCLXVI]+", s):
            vals = dict(M=1000, D=500, C=100, L=50, X=10, V=5, I=1)
            t = sum((-vals[c] if i + 1 < len(s) and vals[c] < vals[s[i + 1]] else vals[c]) for i, c in enumerate(s))
            return self.out(str(t), "ok")
        self.bad(tx("not a number or a roman numeral"))

    def cmd_fib(self, a):
        try:
            n = int(a[0]) if a else 20
        except ValueError:
            return self._u("fib [n]")
        n = max(1, min(n, 5000))
        x, y, seq = 0, 1, []
        for i in range(n):
            seq.append(x)
            x, y = y, x + y
        if n <= 30:
            self.out(" ".join(map(str, seq)), "info")
        self._kv("F(%d)" % (n - 1), seq[-1] if len(str(seq[-1])) < 60 else str(seq[-1])[:30] + "…(%d digits)" % len(str(seq[-1])))
        if n > 2:
            self._kv("golden ratio ≈", "%.12f" % (seq[-1] / seq[-2]))

    def cmd_prime(self, a):
        if not a:
            return self._u("prime <n> | prime <from> <to>")
        try:
            x = int(a[0])
            y = int(a[1]) if len(a) > 1 else None
        except ValueError:
            return self._u("prime <n> | prime <from> <to>")
        if y is None:
            (self.good if _is_prime(x) else self.warn)(tx("%d is prime") % x if _is_prime(x) else tx("%d is not prime") % x)
            n = x + 1
            while not _is_prime(n):
                n += 1
            return self._kv("next prime", n)
        ps = [n for n in range(max(2, x), min(y, x + 20000) + 1) if _is_prime(n)]
        self.out(" ".join(map(str, ps[:120])) + (" …" if len(ps) > 120 else ""), "info")
        self._kv("primes found", len(ps))

    def cmd_factor(self, a):
        try:
            n = int(a[0])
            assert n > 1
        except Exception:
            return self._u("factor <integer > 1>")
        f = _factor(n)
        c = collections.Counter(f)
        self.out("%d = %s" % (n, " × ".join(("%d^%d" % (p, k) if k > 1 else str(p)) for p, k in sorted(c.items()))), "ok")
        if len(f) == 1 and n > 3:
            self.write([("  ", "out"), (tx("(prime)"), "dim")])

    def cmd_gcd(self, a):
        try:
            v = [int(x) for x in a]
            assert len(v) >= 2
        except Exception:
            return self._u("gcd <a> <b> [c ...]")
        self._kv("gcd", math.gcd(*v), "ok")
        l = 1
        for x in v:
            l = l * x // math.gcd(l, x)
        self._kv("lcm", l, "ok")

    def cmd_lcm(self, a):
        return self.cmd_gcd(a)

    def cmd_percent(self, a):
        try:
            x, y = float(a[0]), float(a[1])
        except Exception:
            return self._u("percent <x> <y>")
        self._kv(tx("%s%% of %s") % (_fmtn(x), _fmtn(y)), _fmtn(round(x * y / 100, 6)), "ok", 24)
        if y:
            self._kv(tx("%s is what %% of %s") % (_fmtn(x), _fmtn(y)), "%s%%" % _fmtn(round(x / y * 100, 4)), "ok", 24)
        if x:
            self._kv(tx("change %s → %s") % (_fmtn(x), _fmtn(y)), "%+.2f%%" % ((y - x) / abs(x) * 100), "ok", 24)

    def cmd_bmi(self, a):
        try:
            kg, cm = float(a[0]), float(a[1])
            assert kg > 0 and cm > 0
        except Exception:
            return self._u("bmi <kg> <cm>")
        b = kg / (cm / 100) ** 2
        cat = tx("underweight") if b < 18.5 else tx("normal") if b < 25 else tx("overweight") if b < 30 else tx("obese")
        self._kv("BMI", "%.1f" % b, "ok")
        self._kv("category", cat, "info")
        self.write([("  ", "out"), (tx("(rough guide only, not medical advice)"), "dim")])

    def cmd_tip(self, a):
        try:
            bill = float(a[0])
            pct = float(a[1]) if len(a) > 1 else 15
            n = int(a[2]) if len(a) > 2 else 1
        except Exception:
            return self._u("tip <bill> [percent=15] [people=1]")
        tip = bill * pct / 100
        self._kv("tip", "%.2f" % tip)
        self._kv("total", "%.2f" % (bill + tip), "ok")
        if n > 1:
            self._kv("per person", "%.2f" % ((bill + tip) / n), "ok")

    def cmd_temp(self, a):
        try:
            v = float(a[0])
            u = (a[1] if len(a) > 1 else "c").lower()[0]
            c = {"c": v, "f": (v - 32) * 5 / 9, "k": v - 273.15}[u]
        except Exception:
            return self._u("temp <value> [c|f|k]")
        self._kv("Celsius", "%.2f °C" % c, "ok")
        self._kv("Fahrenheit", "%.2f °F" % (c * 9 / 5 + 32), "ok")
        self._kv("Kelvin", "%.2f K" % (c + 273.15), "ok")

    def cmd_convert(self, a):
        if len(a) != 3:
            return self._u("convert <value> <from> <to>   e.g. convert 5 km mi")
        try:
            v = float(a[0])
        except ValueError:
            return self._u("convert <value> <from> <to>   e.g. convert 5 km mi")
        f, t = a[1].lower(), a[2].lower()
        for cat, tab in UNITS.items():
            if f in tab and t in tab:
                r = v * tab[f] / tab[t]
                return self.write([("  %s %s = " % (_fmtn(v), f), "dim"), ("%s %s" % (_fmtn(float("%.10g" % r)), t), "head"), ("   [%s]" % tx(cat), "dim")])
        self.bad(tx("unknown or incompatible units"))
        self.write([("  " + ", ".join("%s: %s" % (tx(c), " ".join(t)) for c, t in UNITS.items()), "dim")])

    def cmd_base(self, a):
        if len(a) < 2:
            return self._u("base <number> <from-base> [to-base]   e.g. base ff 16 2")
        try:
            fb = int(a[1])
            n = int(a[0], fb)
        except Exception:
            return self.bad(tx("invalid number for that base"))
        digs = "0123456789abcdefghijklmnopqrstuvwxyz"

        def to(n, b):
            if n == 0:
                return "0"
            s, neg = "", n < 0
            n = abs(n)
            while n:
                s = digs[n % b] + s
                n //= b
            return ("-" if neg else "") + s
        tos = [int(a[2])] if len(a) > 2 else [2, 8, 10, 16, 32]
        for b in tos:
            if 2 <= b <= 36:
                self._kv(tx("base %d") % b, to(n, b), "ok")

    def cmd_stats(self, a):
        try:
            v = [float(x.replace(",", "")) for x in a]
            assert v
        except Exception:
            return self._u("stats <n1> <n2> ...")
        self._kv("count", len(v))
        self._kv("sum", _fmtn(round(sum(v), 8)))
        self._kv("mean", _fmtn(round(_stats.mean(v), 8)), "ok")
        self._kv("median", _fmtn(_stats.median(v)), "ok")
        self._kv("min / max", "%s / %s" % (_fmtn(min(v)), _fmtn(max(v))))
        if len(v) > 1:
            self._kv("std deviation", "%.6g" % _stats.stdev(v))
            self._kv("variance", "%.6g" % _stats.variance(v))
        cnt = collections.Counter(v).most_common(1)[0]
        if cnt[1] > 1:
            self._kv("mode", "%s (×%d)" % (_fmtn(cnt[0]), cnt[1]))

    # ───────── AZAR Y DIVERSIÓN ─────────
    def cmd_dice(self, a):
        m = re.fullmatch(r"(\d*)d(\d+)([+-]\d+)?", (a[0] if a else "1d6").lower())
        if not m:
            return self._u("dice [NdM+K]   e.g. dice 3d6+2")
        n, s, k = int(m.group(1) or 1), int(m.group(2)), int(m.group(3) or 0)
        if not (1 <= n <= 100 and 2 <= s <= 1000):
            return self.bad(tx("range: 1-100 dice, 2-1000 sides"))
        r = [random.randint(1, s) for _ in range(n)]
        self.write([("  [" + " ".join(map(str, r[:30])) + (" …" if n > 30 else "") + "]", "info"), ("  = ", "dim"), (str(sum(r) + k), "head")])

    def cmd_coin(self, a):
        n = 1
        try:
            n = max(1, min(1000, int(a[0]))) if a else 1
        except ValueError:
            pass
        r = [random.choice("HT") for _ in range(n)]
        if n == 1:
            return self.out(tx("HEADS") if r[0] == "H" else tx("TAILS"), "head")
        self._kv("heads", r.count("H"))
        self._kv("tails", r.count("T"))

    def cmd_pick(self, a):
        if len(a) < 2:
            return self._u("pick <option1> <option2> ...")
        self.write([("  → ", "dim"), (random.choice(a), "head")])

    def cmd_shuffle(self, a):
        if len(a) < 2:
            return self._u("shuffle <item1> <item2> ...")
        b = list(a)
        random.shuffle(b)
        self.out("  ".join("%d.%s" % (i + 1, x) for i, x in enumerate(b)), "info")

    def cmd_8ball(self, a):
        if not a:
            return self._u("8ball <question>")
        self.write([("  🎱 ", "out"), (tx(random.choice(BALL)), "head")])

    def cmd_uuid(self, a):
        n = 1
        try:
            n = max(1, min(20, int(a[0]))) if a else 1
        except ValueError:
            pass
        for _ in range(n):
            self.out(str(_uuid.uuid4()), "info")

    def cmd_rand(self, a):
        try:
            lo, hi = (int(a[0]), int(a[1])) if len(a) >= 2 else (1, int(a[0]) if a else 100)
            assert lo <= hi
        except Exception:
            return self._u("rand [min] <max>")
        self.out(str(random.randint(lo, hi)), "head")

    def cmd_joke(self, a):
        self.out(tx(random.choice(HK_JOKES)), "info")

    def cmd_quote(self, a):
        self.write([("  “", "dim"), (tx(random.choice(HACKER_QUOTES)), "info"), ("”", "dim")])

    # ───────── TIEMPO ─────────
    def cmd_epoch(self, a):
        now = datetime.datetime.now()
        if not a:
            self._kv("now (local)", now.strftime("%Y-%m-%d %H:%M:%S"))
            self._kv("epoch seconds", int(time.time()), "ok")
            return self._kv("epoch millis", int(time.time() * 1000), "ok")
        s = " ".join(a)
        try:
            v = float(s)
            if v > 1e11:
                v /= 1000.0
            d = datetime.datetime.fromtimestamp(v)
            self._kv("local", d.strftime("%Y-%m-%d %H:%M:%S"), "ok")
            self._kv("UTC", datetime.datetime.utcfromtimestamp(v).strftime("%Y-%m-%d %H:%M:%S"), "ok")
        except ValueError:
            try:
                d = datetime.datetime.fromisoformat(s)
                self._kv("epoch seconds", int(d.timestamp()), "ok")
            except Exception:
                self._u("epoch [seconds | YYYY-MM-DD [HH:MM]]")

    def cmd_timer(self, a):
        if not a:
            return self._u("timer <90 | 1m30s | 2:30> [label]")
        try:
            tot = _dur(a[0])
        except ValueError:
            return self._u("timer <90 | 1m30s | 2:30> [label]")
        if not 0 < tot <= 6 * 3600:
            return self.bad(tx("range: up to 6 hours"))
        label = " ".join(a[1:]) or tx("timer")
        t0 = time.time()
        while True:
            left = tot - (time.time() - t0)
            if left <= 0:
                break
            n = int(24 * (1 - left / tot))
            self.replace_line([("  %-14s" % label[:14], "info"), ("█" * n + "░" * (24 - n), "ok"), ("  %02d:%02d" % divmod(int(math.ceil(left)), 60), "head")])
            yield 0.25
        self.replace_line([("  %-14s" % label[:14], "info"), ("█" * 24, "ok"), ("  00:00", "head")])
        self.write([("", "out")])
        self.good(tx("time is up: %s") % label)
        self._snd("ok")
        try:
            self.app.banner(tx("TIMER"), label, "ok", 3.0, snd="ok")
        except Exception:
            pass

    def cmd_countdown(self, a):
        if not a:
            return self._u("countdown <YYYY-MM-DD [HH:MM]>")
        try:
            d = datetime.datetime.fromisoformat(" ".join(a))
        except Exception:
            return self._u("countdown <YYYY-MM-DD [HH:MM]>")
        s = (d - datetime.datetime.now()).total_seconds()
        if s <= 0:
            return self.warn(tx("that moment already passed (%s ago)") % self._human(-s))
        days, rem = divmod(int(s), 86400)
        h, rem = divmod(rem, 3600)
        mnt, sec = divmod(rem, 60)
        self.write([("  ", "out"), ("%d" % days, "head"), (tx(" days  "), "dim"), ("%02d" % h, "head"), (" h  ", "dim"), ("%02d" % mnt, "head"), (" min  ", "dim"), ("%02d" % sec, "head"), (" s", "dim")])
        self._kv("total hours", "%.1f" % (s / 3600))
        self._kv("weeks", "%.1f" % (s / 604800))

    def cmd_cal(self, a):
        now = datetime.date.today()
        try:
            m = int(a[0]) if a else now.month
            y = int(a[1]) if len(a) > 1 else now.year
            assert 1 <= m <= 12 and 1 <= y <= 9999
        except Exception:
            return self._u("cal [month] [year]")
        self.out(("%s %d" % (_cal.month_name[m], y)).center(20), "head")
        self.out("Mo Tu We Th Fr Sa Su", "dim")
        for wk in _cal.Calendar(0).monthdayscalendar(y, m):
            segs = []
            for d in wk:
                today = (d == now.day and m == now.month and y == now.year)
                segs.append(("%2s " % (d or ""), "head" if today else "out"))
            self.write(segs)

    def cmd_daysuntil(self, a):
        try:
            d = datetime.date.fromisoformat(a[0])
        except Exception:
            return self._u("daysuntil <YYYY-MM-DD>")
        n = (d - datetime.date.today()).days
        self.out((tx("%d days to go") % n) if n > 0 else (tx("%d days ago") % -n) if n < 0 else tx("that is today"), "head")
        self._kv("weekday", _cal.day_name[d.weekday()])

    def cmd_age(self, a):
        try:
            b = datetime.date.fromisoformat(a[0])
            t = datetime.date.today()
            assert b <= t
        except Exception:
            return self._u("age <YYYY-MM-DD>")
        y = t.year - b.year - ((t.month, t.day) < (b.month, b.day))
        m = (t.month - b.month - (t.day < b.day)) % 12
        self._kv("age", tx("%d years, %d months") % (y, m), "ok")
        self._kv("days lived", format((t - b).days, ","))
        try:
            nb = b.replace(year=t.year)
        except ValueError:
            nb = datetime.date(t.year, 3, 1)
        if nb < t:
            try:
                nb = b.replace(year=t.year + 1)
            except ValueError:
                nb = datetime.date(t.year + 1, 3, 1)
        self._kv("next birthday", tx("in %d days") % (nb - t).days)

    def cmd_worldclock(self, a):
        utc = datetime.datetime.now(datetime.timezone.utc)
        for name, zone, off in CITIES_TZ:
            try:
                from zoneinfo import ZoneInfo
                d = utc.astimezone(ZoneInfo(zone))
                tag = "(%s)" % d.tzname()
            except Exception:
                d = utc + datetime.timedelta(hours=off)
                tag = "(UTC%+g)" % off
            self.write([("  %-13s" % name, "info"), (d.strftime("%H:%M  %a %d %b"), "ok"), ("  " + tag, "dim")])

    def cmd_weekday(self, a):
        try:
            d = datetime.date.fromisoformat(a[0]) if a else datetime.date.today()
        except Exception:
            return self._u("weekday [YYYY-MM-DD]")
        self._kv("weekday", _cal.day_name[d.weekday()], "ok")
        self._kv("day of year", d.timetuple().tm_yday)
        self._kv("ISO week", d.isocalendar()[1])
        self._kv("leap year", tx("yes") if _cal.isleap(d.year) else tx("no"))

    # ───────── CRIPTO Y CODIFICACIÓN ─────────
    def _hashcmd(self, a, algo, use):
        if not a:
            return self._u(use)
        self.out(getattr(hashlib, algo)(self._txt(a).encode("utf-8")).hexdigest(), "ok")

    def cmd_sha256(self, a):
        self._hashcmd(a, "sha256", "sha256 <text>")

    def cmd_sha512(self, a):
        self._hashcmd(a, "sha512", "sha512 <text>")

    def cmd_crc32(self, a):
        if not a:
            return self._u("crc32 <text>")
        v = _zlib.crc32(self._txt(a).encode("utf-8")) & 0xFFFFFFFF
        self._kv("hex", "%08x" % v, "ok")
        self._kv("decimal", v, "ok")

    def cmd_hmac(self, a):
        if len(a) < 2:
            return self._u("hmac <key> <text>")
        self.out(_hmac.new(a[0].encode(), " ".join(a[1:]).encode(), hashlib.sha256).hexdigest(), "ok")

    def cmd_totp(self, a):
        if not a:
            return self._u("totp <BASE32-SECRET>   (RFC 6238, 30 s, 6 digits; nothing is stored)")
        try:
            key = base64.b32decode("".join(a).replace(" ", "").upper() + "=" * (-len("".join(a).replace(" ", "")) % 8))
        except Exception:
            return self.bad(tx("not a valid base32 secret"))
        step = int(time.time() // 30)
        h = _hmac.new(key, _struct.pack(">Q", step), hashlib.sha1).digest()
        o = h[-1] & 15
        code = (_struct.unpack(">I", h[o:o + 4])[0] & 0x7FFFFFFF) % 10 ** 6
        self.write([("  ", "out"), ("%03d %03d" % (code // 1000, code % 1000), "head"), ("   " + tx("valid for %d s") % (30 - int(time.time()) % 30), "dim")])

    def cmd_passphrase(self, a):
        try:
            n = max(3, min(12, int(a[0]))) if a else 5
        except ValueError:
            n = 5
        sysr = random.SystemRandom()
        for _ in range(3):
            self.out("-".join(sysr.choice(WORDS) for _ in range(n)), "ok")
        self._kv("entropy", "≈ %.0f bits" % (n * math.log2(len(WORDS))), "info")

    def cmd_jwt(self, a):
        if not a:
            return self._u("jwt <token>   (decodes only; the signature is NOT verified)")
        p = a[0].split(".")
        if len(p) < 2:
            return self.bad(tx("that does not look like a JWT (header.payload.signature)"))
        try:
            dec = lambda s: json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)).decode("utf-8"))
            h, pl = dec(p[0]), dec(p[1])
        except Exception:
            return self.bad(tx("could not decode the token"))
        self.out(tx("HEADER"), "head")
        self.out("  " + json.dumps(h, ensure_ascii=False), "info")
        self.out(tx("PAYLOAD"), "head")
        for k, v in pl.items():
            extra, exp = "", False
            if k in ("exp", "iat", "nbf") and isinstance(v, (int, float)):
                extra = "   " + datetime.datetime.fromtimestamp(v).strftime("%Y-%m-%d %H:%M:%S")
                if k == "exp":
                    exp = v < time.time()
                    extra += "  " + (tx("EXPIRED") if exp else tx("valid"))
            self.write([("  %-10s" % k, "dim"), (json.dumps(v, ensure_ascii=False), "out"), (extra, "warn" if exp else "dim")])
        self.write([("  " + tx("signature present: ") + (tx("yes") if len(p) > 2 and p[2] else tx("NO (alg none?)")), "warn")])

    def cmd_urlencode(self, a):
        self.out(_urlp.quote(self._txt(a), safe=""), "ok") if a else self._u("urlencode <text>")

    def cmd_urldecode(self, a):
        self.out(_urlp.unquote(self._txt(a)), "ok") if a else self._u("urldecode <text>")

    def cmd_b32(self, a):
        if not a:
            return self._u("b32 <text | BASE32>")
        s = self._txt(a)
        try:
            if re.fullmatch(r"[A-Z2-7=]{8,}", s):
                return self.out(base64.b32decode(s + "=" * (-len(s) % 8)).decode("utf-8"), "ok")
        except Exception:
            pass
        self.out(base64.b32encode(s.encode()).decode(), "ok")

    def cmd_htmlesc(self, a):
        if not a:
            return self._u("htmlesc <text>")
        s = self._txt(a)
        self.out(_html.unescape(s) if "&" in s and ";" in s else _html.escape(s), "ok")

    def cmd_pwcheck(self, a):
        if not a:
            return self._u("pwcheck <password>   (analysed locally, never stored)")
        p = a[0]
        pool = 0
        for rx, n in ((r"[a-z]", 26), (r"[A-Z]", 26), (r"\d", 10), (r"[^A-Za-z0-9]", 33)):
            if re.search(rx, p):
                pool += n
        bits = len(p) * math.log2(pool) if pool else 0
        flags = []
        if p.lower() in ("password", "123456", "qwerty", "admin", "letmein", "welcome", "iloveyou", "abc123", "12345678", "contraseña"):
            flags.append(tx("it is one of the most common passwords"))
            bits = min(bits, 8)
        if re.search(r"(.)\1{2,}", p):
            flags.append(tx("repeated characters"))
            bits *= 0.8
        if re.search(r"(0123|1234|2345|3456|4567|5678|6789|abcd|qwer|asdf)", p.lower()):
            flags.append(tx("keyboard / numeric sequence"))
            bits *= 0.7
        if len(p) < 10:
            flags.append(tx("short: use 12+ characters or a passphrase"))
        secs = 2 ** bits / 2 / 1e10
        verdict = tx("VERY WEAK") if bits < 28 else tx("WEAK") if bits < 40 else tx("OK") if bits < 60 else tx("STRONG") if bits < 80 else tx("EXCELLENT")
        self._kv("length / pool", "%d / %d" % (len(p), pool))
        self._kv("entropy", "≈ %.0f bits" % bits, "info")
        self._kv("offline crack @10G/s", self._human(secs) if secs < 3e11 else tx("longer than the universe"), "warn" if secs < 86400 * 365 else "ok", 22)
        self._kv("verdict", verdict, "ok" if bits >= 60 else "warn")
        for f in flags:
            self.write([("  ! ", "warn"), (f, "warn")])

    # ───────── REDES (cálculo offline) ─────────
    def cmd_ipcalc(self, a):
        if not a:
            return self._u("ipcalc <ip/prefix>   e.g. ipcalc 192.168.1.10/24")
        try:
            i = _ip.ip_interface(a[0] if "/" in a[0] or ":" in a[0] else a[0] + "/24")
        except Exception:
            return self.bad(tx("invalid address"))
        n = i.network
        self._kv("address", str(i.ip), "ok")
        self._kv("network", str(n), "ok")
        self._kv("netmask", str(n.netmask))
        if n.version == 4:
            self._kv("wildcard", str(n.hostmask))
            self._kv("broadcast", str(n.broadcast_address))
            hosts = max(0, n.num_addresses - 2) if n.prefixlen < 31 else n.num_addresses
            self._kv("usable hosts", format(hosts, ","))
            if hosts:
                self._kv("host range", "%s – %s" % (n.network_address + (1 if n.prefixlen < 31 else 0), n.broadcast_address - (1 if n.prefixlen < 31 else 0)))
            self._kv("binary", ".".join(format(int(o), "08b") for o in str(i.ip).split(".")), "dim")
        else:
            self._kv("addresses", format(n.num_addresses, ","))
        self._kv("type", ", ".join(k for k, v in (("private", i.ip.is_private), ("loopback", i.ip.is_loopback), ("link-local", i.ip.is_link_local), ("multicast", i.ip.is_multicast), ("global", i.ip.is_global)) if v) or tx("n/a"))

    def cmd_subnet(self, a):
        if len(a) < 2:
            return self._u("subnet <network/prefix> <new-prefix>   e.g. subnet 10.0.0.0/16 18")
        try:
            n = _ip.ip_network(a[0], strict=False)
            subs = list(n.subnets(new_prefix=int(a[1])))
        except Exception:
            return self.bad(tx("cannot split that network that way"))
        self._kv("subnets", len(subs), "ok")
        for s in subs[:16]:
            self.write([("  ", "out"), (str(s), "info"), ("   " + tx("%s hosts") % format(max(0, s.num_addresses - 2), ","), "dim")])
        if len(subs) > 16:
            self.out("  …", "dim")

    def cmd_portinfo(self, a):
        if not a:
            return self._u("portinfo <port | name>")
        q = a[0].lower()
        hits = [(p, v) for p, v in PORTS.items() if q == str(p) or q in v[0].lower() or q in v[1].lower()]
        if not hits:
            return self.warn(tx("no entry for '%s' in the local table") % q)
        for p, (nm, ds) in sorted(hits)[:14]:
            self.write([("  %-6d" % p, "info"), ("%-12s" % nm, "ok"), (tx(ds), "dim")])

    def cmd_httpstatus(self, a):
        if not a:
            for c in (200, 301, 401, 403, 404, 429, 500, 503):
                self.write([("  %d  " % c, "info"), (tx(HTTPCODES[c]), "out")])
            return self._u("httpstatus <code>")
        try:
            c = int(a[0])
        except ValueError:
            return self._u("httpstatus <code>")
        fam = {1: "informational", 2: "success", 3: "redirection", 4: "client error", 5: "server error"}.get(c // 100)
        if not fam:
            return self.bad(tx("HTTP codes go from 100 to 599"))
        self.write([("  %d  " % c, "head"), (tx(HTTPCODES.get(c, "(not in the local table)")), "ok"), ("   [%s]" % tx(fam), "dim")])

    def cmd_macvendor(self, a):
        if not a:
            return self._u("macvendor <aa:bb:cc:dd:ee:ff>")
        m = re.sub(r"[^0-9A-Fa-f]", "", a[0]).upper()
        if len(m) < 6:
            return self.bad(tx("need at least the first 3 bytes of the MAC"))
        oui = ":".join(m[i:i + 2] for i in (0, 2, 4))
        first = int(m[:2], 16)
        self._kv("OUI", oui, "info")
        self._kv("vendor", MAC_OUI.get(oui, tx("not in the small local table")), "ok" if oui in MAC_OUI else "warn")
        self._kv("type", tx("multicast") if first & 1 else tx("unicast"))
        self._kv("administered", tx("locally (randomised / virtual)") if first & 2 else tx("globally (burned-in)"))

    def cmd_asciitable(self, a):
        lo, hi = 32, 126
        try:
            if a:
                lo = max(0, int(a[0], 0))
                hi = min(255, int(a[1], 0)) if len(a) > 1 else min(255, lo + 31)
        except ValueError:
            return self._u("asciitable [from] [to]")
        row = []
        for c in range(lo, hi + 1):
            ch = chr(c) if 32 <= c < 127 or c >= 160 else "·"
            row.append("%3d %02X %s" % (c, c, ch))
            if len(row) == 6:
                self.out("   ".join(row), "info")
                row = []
        if row:
            self.out("   ".join(row), "info")

    def cmd_ipv6(self, a):
        if not a:
            return self._u("ipv6 <address>")
        try:
            i = _ip.IPv6Address(a[0])
        except Exception:
            return self.bad(tx("invalid IPv6 address"))
        self._kv("compressed", i.compressed, "ok")
        self._kv("expanded", i.exploded, "ok")
        self._kv("type", ", ".join(k for k, v in (("loopback", i.is_loopback), ("link-local", i.is_link_local), ("unique-local", i.is_private and not i.is_loopback), ("multicast", i.is_multicast), ("global", i.is_global)) if v) or tx("n/a"))

    def cmd_dnsrec(self, a):
        k = (a[0].upper() if a else "")
        if k in DNSREC:
            return self.write([("  %-7s" % k, "head"), (tx(DNSREC[k]), "out")])
        for r, d in DNSREC.items():
            self.write([("  %-7s" % r, "info"), (tx(d), "dim")])


# ════════════════════════════════════════════════════════════════════
#  v12  parte 2: motor de comandos SIMULADOS (plantillas con valores aleatorios en cada ejecución)
# ════════════════════════════════════════════════════════════════════
SIM = {}
SIM_ORDER = []
WEAKPW = ["Summer2024!", "Welcome1", "P@ssw0rd", "Spring#2025", "Qwerty123", "Company2024", "Passw0rd!", "Changeme1", "Winter2023", "Admin@123", "Letmein#1", "Monkey123"]
USERS_SIM = ["jdoe", "asmith", "svc_backup", "svc_sql", "m.garcia", "r.chen", "admin2", "helpdesk", "t.nakamura", "k.ivanova", "svc_web", "l.martin", "dbadmin", "j.silva", "intern01", "ceo_office"]
HOSTS_SIM = ["dc01", "dc02", "fs01", "sql-prod", "exch01", "web-dmz", "jump01", "backup02", "ci-runner", "vpn-gw", "hr-pc-017", "dev-ws-03", "plc-gw", "mail-relay"]


def S(name, cat, desc, head, steps, out, kind="red"):
    SIM[name] = dict(cat=cat, desc=desc, head=head, steps=steps, out=out, kind=kind)
    SIM_ORDER.append(name)


def _ctx(tgt):
    r = random.randint
    c = dict(tgt=tgt, dom=tgt.split(".")[0], ip=rip(), ip2=rip(), ip3=rip(), host="%s.%s" % (random.choice(HOSTS_SIM), tgt),
             user=random.choice(USERS_SIM), user2=random.choice(USERS_SIM), n=r(4, 48), n2=r(110, 940), n3=r(1100, 9800), pct=r(38, 99),
             port=random.choice([21, 22, 80, 443, 445, 1433, 3306, 3389, 5432, 6379, 8080, 8443, 9200]), ms=r(4, 380),
             mac=":".join(rhex(2) for _ in range(6)), hex8=rhex(8), hex16=rhex(16), hex32=rhex(32), hex64=rhex(64), gb=round(random.uniform(0.4, 96), 1),
             ver="%d.%d.%d" % (r(1, 9), r(0, 19), r(0, 30)), cve="CVE-%d-%d" % (random.choice([2021, 2022, 2023, 2024, 2025]), r(1000, 49999)),
             sid="S-1-5-21-%d-%d-%d" % (r(10 ** 8, 4 * 10 ** 9), r(10 ** 8, 4 * 10 ** 9), r(10 ** 8, 4 * 10 ** 9)), pw=random.choice(WEAKPW), pw2=random.choice(WEAKPW),
             city=random.choice(list(CITIES.values()))[2], year=random.choice([2019, 2020, 2021, 2022, 2023]), asn="AS%d" % r(1000, 64000),
             kb=r(120, 9000), sec=r(2, 55), tok="eyJ" + rhex(18), ssid=random.choice(["HomeNet_5G", "CoffeeShop", "NETGEAR42", "TP-Link_7F3A", "Guest-WiFi", "xfinitywifi", "Corp-Secure"]),
             freq=round(random.uniform(88, 900), 1), tail=random.choice(["N", "EC-", "CU-T", "D-A"]) + rhex(3).upper(), mmsi=r(200000000, 799999999))
    while c["user2"] == c["user"]:
        c["user2"] = random.choice(USERS_SIM)
    while c["pw2"] == c["pw"]:
        c["pw2"] = random.choice(WEAKPW)
    return c


_PH = re.compile(r"\{(\?[^{}]+|[a-z0-9]+)\}")


def _fill(tpl, ctx):
    def rp(m):
        k = m.group(1)
        if k[0] == "?":
            return random.choice(k[1:].split("|"))
        return str(ctx.get(k, m.group(0)))
    for _ in range(2):          # 2 pasadas: permite {?A-{n3}|B}
        tpl = _PH.sub(rp, tpl)
    return tpl


def _sim_warn_text():
    return tx("[SIM] simulation: nothing is sent. All theater.")


class ExtraCmds6:
    """v12: ~130 comandos simulados definidos por datos (ver SIM)."""
    def _sim_line(self, raw, ctx, steps=False):
        tag, txt = "", raw
        if raw and raw[0] in "+!-·>=~":
            tag, txt = raw[0], raw[1:]
        txt = _fill(tx(txt), ctx)
        return tag, txt

    def _sim_print(self, tag, txt):
        if tag == "+":
            self.good(txt)
        elif tag == "!":
            self.warn(txt)
        elif tag == "-":
            self.bad(txt)
        elif tag == "·":
            self.write([("    " + txt, "dim")])
        elif tag == ">":
            self.write([(txt, "head")])
        elif tag == "=":
            k, _, v = txt.partition("|")
            self.write([("  " + k.ljust(24), "dim"), (v, "out")])
        else:
            self.write([("  " + txt, "out")])

    def _sim_run(self, name, a):
        sp = SIM[name]
        tgt = (a[0][:60] if a else random.choice(TARGETS))
        user = None
        if "@" in tgt:
            user, _, tgt = tgt.partition("@")
        ctx = _ctx(tgt or random.choice(TARGETS))
        if a:
            ctx["user"] = user or a[0].split(".")[0][:24]
        app = self.app
        if sp["kind"] in ("red", "ics"):
            self.warn(_sim_warn_text())
            yield 0.25
        yield from self.typeline(_fill(tx(sp["head"]), ctx), "info")
        for raw in sp["steps"]:
            tag, txt = self._sim_line(raw, ctx)
            if tag == "~":
                yield from self.progress(txt[:22], random.randint(12, 22), random.uniform(0.02, 0.045))
            elif tag:
                self._sim_print(tag, txt)
                yield random.uniform(0.08, 0.3)
            else:
                yield from self.typeline(txt, "out", 3, 0.008)
                yield 0.05
        yield 0.2
        out = sp["out"]
        if out and isinstance(out[0], (list, tuple)):
            out = random.choice(out)
        for raw in out:
            tag, txt = self._sim_line(raw, ctx)
            self._sim_print(tag, txt)
            yield random.uniform(0.05, 0.16)
        try:
            m = app.mission
            if sp["kind"] in ("red", "ics"):
                m.trace = min(99, m.trace + random.uniform(1.5, 7))
                m.stealth = max(1, m.stealth - random.uniform(0.5, 4))
            app.add_xp(random.randint(4, 9))
            app.log("INFO", "%s: %s" % (name, tgt))
            if sp["kind"] in ("red", "ics", "osint"):
                ks = list(CITIES)
                for _ in range(3):
                    app.globe.add_arc(random.choice(ks), random.choice(ks), "in" if sp["kind"] != "osint" else "out")
        except Exception:
            pass


def _mk_sim(name):
    def f(self, a):
        return self._sim_run(name, a)
    f.__name__ = "cmd_" + name.replace("-", "_")
    return f

# ───────── RED TEAM: ACTIVE DIRECTORY ─────────
S("kerberoast", "ad", "request service tickets and crack them offline", "Kerberoasting {dom}.local as {user}",
  ["Binding to LDAP on {ip} (signing: not required)", "~enumerating SPNs", "+{n} service accounts with SPNs found", "~requesting TGS tickets (RC4)", "·MSSQLSvc/{host}:1433 -> $krb5tgs$23$*svc_sql*", "~cracking with wordlist (rockyou-lite)"],
  [">Tickets recovered: {n}", "+svc_sql  ->  {pw}   ({?4s|11s|2m 10s})", "+svc_backup  ->  {pw2}", "-{?2|3|5} hashes survived the wordlist", "·tip: AES-only SPNs and 25+ char passwords make this useless"])
S("asreproast", "ad", "grab hashes of accounts without Kerberos pre-auth", "AS-REP roasting against {dom}.local",
  ["Querying users with DONT_REQ_PREAUTH", "~sending AS-REQ without pre-auth", "·{user}@{dom}.local  ->  $krb5asrep$23${hex16}...", "·{user2}@{dom}.local  ->  $krb5asrep$23${hex16}..."],
  [">{?2|3|4} accounts roastable", "+{user}  ->  {pw}", "!{user2}: password not in wordlist, keep cracking", "·fix: enable Kerberos pre-authentication for every account"])
S("dcsync", "ad", "replicate password hashes from a domain controller", "DCSync against {host}",
  ["Checking replication rights for current token", "+Replicating Directory Changes All: GRANTED", "~DRSUAPI GetNCChanges", "·krbtgt  :502:aad3b435...:{hex32}", "·Administrator:500:aad3b435...:{hex32}"],
  [">{n3} credentials replicated", "=krbtgt hash|{hex32}", "=Domain SID|{sid}", "!Event 4662 will appear in the DC security log", "·detect: alert on non-DC replication requests (DS-Replication-Get-Changes-All)"])
S("goldenticket", "ad", "forge a Kerberos TGT with the krbtgt key", "Forging golden ticket for {dom}.local",
  ["Using krbtgt key {hex32}", "Domain SID {sid}", "~building PAC (RID 500, groups 512 513 518 519)", "~encrypting ticket (RC4-HMAC)", "+Ticket valid for 10 years, injected into session"],
  [">TGT for Administrator@{dom}.LOCAL", "=Lifetime|87600 h", "+Access to \\\\{host}\\C$ confirmed", "!Rotate the krbtgt password TWICE to invalidate it", "·detect: TGTs with lifetime beyond policy"])
S("passthehash", "ad", "authenticate with an NTLM hash instead of a password", "Pass-the-Hash to {host} ({ip})",
  ["Loading NT hash {hex32}", "~NTLM challenge/response", "+Authenticated as {dom}\\{user} (local admin)", "Mounting ADMIN$ and uploading service binary", "~starting remote service"],
  [">Shell opened on {host}", "=Privilege|NT AUTHORITY\\SYSTEM", "=Session|{hex8}", "·detect: logon type 3 from unusual hosts, 4624 with NTLM"])
S("mimikatz", "ad", "dump credentials from memory (theater)", "mimikatz # sekurlsa::logonpasswords",
  ["Opening LSASS handle (PID {n2})", "+SeDebugPrivilege granted", "~reading credential providers", "·msv  : {user}  NTLM {hex32}", "·wdigest: {user2}  {pw}", "·kerberos: {n} tickets cached"],
  [">Credentials harvested", "+{user}  ->  {pw}", "+{user2}  ->  hash {hex32}", "!Credential Guard would have blocked this", "·mitigation: enable LSA protection (RunAsPPL)"])
S("bloodhound", "ad", "map attack paths to Domain Admin", "BloodHound collector against {dom}.local",
  ["~collecting sessions, ACLs and group membership", "+{n2} users, {n} groups, {n3} computers ingested", "~building attack graph"],
  [">Shortest path to Domain Admins ({?3|4|5} hops)", "·{user} -MemberOf-> HELPDESK", "·HELPDESK -GenericAll-> {user2}", "·{user2} -HasSession-> {host}", "·{host} -AdminTo-> DC01 -> DOMAIN ADMINS", "!{n} users with unconstrained delegation", "·tip: clean up stale ACLs and tier your admin accounts"])
S("responder", "ad", "poison LLMNR/NBT-NS and capture hashes", "Responder listening on {ip} (LLMNR NBT-NS mDNS)",
  ["Poisoners: LLMNR [ON] NBT-NS [ON] MDNS [ON]", "Servers: SMB [ON] HTTP [ON] LDAP [ON]", "~waiting for broadcast name resolution", "·[LLMNR] poisoned answer sent to {ip2} for 'FILESRV01'"],
  [">Captured NTLMv2 hashes: {?1|2|3}", "+{dom}\\{user}::{hex16}:{hex32}", "+{dom}\\{user2}::{hex16}:{hex32}", "·fix: disable LLMNR/NBT-NS by GPO and require SMB signing"])
S("ldapdump", "ad", "dump users, groups and computers from LDAP", "ldapdump against {ip}:389 (anonymous bind)",
  ["Trying anonymous bind", "+Anonymous bind ACCEPTED (misconfiguration)", "~dumping objects", "·namingContexts: DC={dom},DC=local"],
  [">Directory dump complete", "=Users|{n2}", "=Groups|{n}", "=Computers|{n}", "=Password never expires|{n}", "!Descriptions containing 'pass': {?1|2|3}", "·saved to ./loot/{dom}_ldap.json"])
S("smbrelay", "ad", "relay captured NTLM authentication to another host", "ntlmrelayx -> {ip} (SMB signing: disabled)",
  ["Scanning for hosts without SMB signing", "+{n} relay targets found", "~waiting for incoming authentication", "·{dom}\\{user} from {ip2} -> relaying to {ip}"],
  [">Relay successful", "+Dumped SAM database ({n} local accounts)", "=Administrator|aad3b435...:{hex32}", "·fix: enforce SMB signing everywhere"])
S("gpp-decrypt", "ad", "decrypt Group Policy Preferences passwords", "Searching SYSVOL on {host} for cpassword",
  ["Mounting \\\\{host}\\SYSVOL", "~walking policies", "·Groups.xml  cpassword=\"{hex32}==\""],
  [">GPP password recovered", "=Account|{user}", "+Password|{pw}", "!The AES key for cpassword is public (MS14-025)", "·fix: delete old GPP files and rotate passwords"])
S("laps-dump", "ad", "read local admin passwords managed by LAPS", "Querying ms-Mcs-AdmPwd on {dom}.local",
  ["Checking read permissions for {user}", "~querying computer objects"],
  [[">LAPS passwords readable on {n} machines", "+{host}  ->  {pw}", "+WS-{n2}  ->  {pw}", "!Over-permissive ACL: delegate LAPS read rights more tightly"],
   [">Access denied on {n3} objects", "-{user} has no ms-Mcs-AdmPwd read right", "·good: LAPS is correctly restricted"]])

# ───────── WEB ─────────
S("sqlmap", "web", "automatic SQL injection testing", "sqlmap -u https://{tgt}/item.php?id=1 --batch",
  ["testing connection to the target URL", "~testing 'AND boolean-based blind'", "+parameter 'id' appears to be injectable", "~UNION query column enumeration", "+back-end DBMS: {?MySQL >= 5.7|PostgreSQL 14|Microsoft SQL Server 2019}"],
  [">Databases", "·[*] information_schema", "·[*] {dom}_prod", "·[*] {dom}_backup", ">Table users ({n2} rows)", "=admin|{hex32}", "+admin cracked: {pw}", "·fix: parameterised queries / prepared statements"])
S("xsstrike", "web", "hunt for cross-site scripting", "XSStrike scanning https://{tgt}/search?q=",
  ["~crawling parameters", "+Reflected input found in parameter 'q'", "~fuzzing payload contexts (WAF: {?none|Cloudflare|ModSecurity})", "·context: attribute value, quotes not filtered"],
  [">{?1|2|3} working payloads", "+\"><svg/onload=alert(1)>  (confidence {pct}%)", "·session cookie HttpOnly: {?yes|NO}", "·fix: contextual output encoding + CSP"])
S("csrf", "web", "test for missing anti-CSRF protection", "CSRF audit of https://{tgt}",
  ["~crawling {n} forms", "Checking anti-CSRF tokens and SameSite cookies"],
  [">{?2|3|5} state-changing forms without token", "!POST /account/email  - no token, SameSite=None", "!POST /transfer  - token present but not validated", "+Proof-of-concept page generated: csrf_poc.html", "·fix: per-session tokens + SameSite=Lax/Strict"])
S("ssrf", "web", "make the server fetch internal URLs", "SSRF probe on https://{tgt}/fetch?url=",
  ["Testing callback to attacker host", "+Server fetched our URL (DNS+HTTP callback received from {ip})", "~probing internal ranges 10.0.0.0/8 169.254.169.254"],
  [">Internal services reachable via SSRF", "·http://169.254.169.254/latest/meta-data/  200 OK", "·http://127.0.0.1:{port}/  200 OK", "·http://10.0.0.{n}:8500/v1/kv  200 OK", "!Cloud metadata exposed (see imdssteal)", "·fix: allow-list outbound URLs, block link-local ranges"])
S("xxe", "web", "XML external entity injection", "XXE test against https://{tgt}/api/import",
  ["Sending DOCTYPE with external entity", "~parsing server response", "+Entity resolved: file:///etc/hostname -> {host}"],
  [">XXE confirmed", "·file:///etc/passwd  ({n} lines)", "·out-of-band exfil to {ip}: OK", "!Parser allows DTDs and external entities", "·fix: disable DTD processing in the XML parser"])
S("idor", "web", "insecure direct object reference checks", "IDOR sweep on https://{tgt}/api/orders/<id>",
  ["Logging in as {user} (user-level)", "~iterating object IDs 1000..2000", "·GET /api/orders/{n3}  200  (owner: {user2})"],
  [">Broken object-level authorization", "+{n2} orders from other users readable", "=Sample|{user2}, {city}, ${n3}", "·fix: check ownership on the server for every object"])
S("jwtforge", "web", "attack weak JSON Web Token handling", "JWT attack on {tgt}  token {tok}...",
  ["Decoding header and payload", "Trying alg=none", "~brute-forcing HS256 secret (wordlist {n3} entries)"],
  [[">alg=none accepted by the server!", "+Forged token: role=admin  {tok}.", "·fix: pin the algorithm, reject 'none'"],
   [">HS256 secret cracked: {pw}", "+Forged token: role=admin  {tok}.", "·fix: long random secret or asymmetric keys"]])
S("corsscan", "web", "check dangerous CORS policies", "CORS misconfiguration scan on https://{tgt}",
  ["Sending Origin: https://evil.example", "~testing {n} endpoints"],
  [">Findings", "!/api/profile  reflects arbitrary Origin + credentials=true", "!/api/keys  Access-Control-Allow-Origin: null", "+{n} endpoints correctly restricted", "·fix: allow-list exact origins, never reflect"])
S("subtakeover", "web", "find subdomains that can be taken over", "Subdomain takeover check for {tgt}",
  ["~resolving {n2} subdomains", "Fingerprinting dangling CNAME records"],
  [">Takeover candidates", "!shop.{tgt} -> {dom}.{?github.io|herokuapp.com|azurewebsites.net|s3.amazonaws.com} (unclaimed!)", "!status.{tgt} -> NXDOMAIN with CNAME to retired service", "+{n} subdomains healthy", "·fix: remove DNS records when services are decommissioned"])
S("wafbypass", "web", "probe web application firewall rules", "WAF fingerprint and bypass test: {tgt}",
  ["Fingerprinting WAF", "+Detected: {?Cloudflare|AWS WAF|Imperva|ModSecurity CRS}", "~testing {n3} encoded payload variants"],
  [">Bypass results", "·double URL-encoding   BLOCKED", "·unicode normalisation  PASSED ({pct}%)", "·chunked transfer + comments  PASSED", "!{n} payloads slipped through", "·fix: normalise input before inspection, add virtual patches"])
S("graphql", "web", "introspect and abuse a GraphQL API", "GraphQL recon on https://{tgt}/graphql",
  ["Sending introspection query", "+Introspection ENABLED in production", "~mapping schema"],
  [">Schema: {n} types, {n} queries, {n} mutations", "·query users(id: ID!)  no auth directive", "·mutation deleteAccount  accessible", "!Batching allows brute force of login mutation", "·fix: disable introspection, depth/complexity limits"])
S("openredirect", "web", "find open redirects used in phishing", "Open redirect scan on {tgt}",
  ["~testing {n} redirect parameters (next, url, return, goto)"],
  [">Open redirects", "!https://{tgt}/login?next=https://evil.example  -> 302", "!https://{tgt}/out?u=//evil.example  -> 302", "+{n} parameters validate against an allow-list", "·fix: only redirect to relative paths or allow-listed hosts"])

# ───────── WIRELESS & PHYSICAL ─────────
S("aircrack", "wifi", "crack a captured Wi-Fi handshake", "aircrack-ng handshake_{hex8}.cap -w wordlist.txt",
  ["Reading packets, please wait...", "+Handshake found for '{ssid}' (BSSID {mac})", "~testing keys"],
  [[">KEY FOUND! [ {pw} ]", "=Master Key|{hex32}", "=Time|{?4|19|83} s  ({n3} keys/s)"], [">KEY NOT FOUND", "-Passphrase not in the wordlist ({n3} tried)", "·try a bigger wordlist or rules"]])
S("deauth", "wifi", "knock a client off a wireless network", "Deauthentication burst on '{ssid}' ({mac})",
  ["Switching adapter to monitor mode on channel {n}", "~sending deauth frames", "·client {mac} disconnected", "Waiting for reconnection / handshake capture"],
  [">Deauth complete", "=Frames sent|{n3}", "+WPA handshake captured ({n} EAPOL messages)", "·fix: enable 802.11w (Protected Management Frames)"])
S("wpspixie", "wifi", "Pixie Dust attack on WPS routers", "Pixie Dust attack on {ssid} ({mac})",
  ["Associating with the access point", "~exchanging WPS M1/M3 messages", "·E-Hash1: {hex32}", "·E-Hash2: {hex32}"],
  [[">WPS pin: {n3}{n}", "+WPA PSK: {pw}", "·fix: disable WPS"], [">Router not vulnerable (rate limiting active)", "-AP locked after {n} attempts", "·good: WPS appears hardened"]])
S("evilportal", "wifi", "rogue access point with captive portal", "Evil portal '{ssid}' on channel {n}",
  ["Starting hostapd, dnsmasq and portal web server", "+Rogue AP online, mimicking '{ssid}'", "~waiting for clients"],
  [">Clients lured: {n}", "·{mac} (iPhone)  -> login page served", "+Credentials submitted: {user} / {pw}", "!Anyone on open Wi-Fi is at risk, use a VPN", "·detect: wireless IDS with rogue AP detection"])
S("bluesnarf", "wifi", "probe Bluetooth devices for weaknesses", "Bluetooth sweep (BR/EDR + BLE) near {city}",
  ["~discovering devices", "·{mac}  'JBL Flip 5'  rssi -{n}", "·{mac}  'Galaxy Buds'  rssi -{n}", "·{mac}  'CAR-AUDIO'  rssi -{n}"],
  [">{n} devices found", "!{mac}  accepts unauthenticated OBEX pushes", "!{mac}  legacy pairing (PIN 0000)", "+{n} devices use Secure Connections", "·fix: disable discoverable mode, update firmware"])
S("rubberducky", "wifi", "generate a USB keystroke-injection payload", "Compiling DuckyScript payload for Windows 11",
  ["DELAY 1000", "GUI r", "STRING powershell -w hidden -nop -c \"IEX(...)\"", "ENTER", "~encoding to inject.bin"],
  [">Payload ready", "=Size|{kb} bytes", "=Execution time|{?1.8|2.4|3.1} s", "·fix: USB device control and PowerShell constrained mode"])
S("usbdrop", "wifi", "plan a USB-drop awareness test", "USB drop campaign for {dom}",
  ["Preparing {n} labelled drives ('Salaries Q4', 'Layoffs')", "Embedding beacon payload (callback only)"],
  [">Campaign results after 48 h", "=Drives picked up|{n}/{n2}", "=Plugged into computers|{n}", "=Opened the file|{n}", "·use as training data: nobody should plug unknown USB sticks"], "blue")
S("rfidclone", "wifi", "read and clone a 125 kHz access card", "Proxmark3: lf search",
  ["Antenna tuned: 125 kHz  {ms}.{n} V", "~reading card", "+Valid EM410x ID found: {hex8}", "Writing to T5577 blank..."],
  [">Clone written", "=Card ID|{hex8}", "=Facility code|{n}", "·verify: clone reads identically", "·fix: migrate to encrypted credentials (DESFire/SEOS)"])
S("nfcread", "wifi", "read an NFC / MIFARE tag", "NFC reader ready, present a tag...",
  ["~polling", "+Tag detected: {?MIFARE Classic 1K|NTAG216|MIFARE DESFire EV2}", "·UID: {hex8}", "·ATQA 0004  SAK 08"],
  [">Sector dump", "·sector 00  key A default FFFFFFFFFFFF  OK", "·sector 01  key A default FFFFFFFFFFFF  OK", "!{n} sectors use default keys", "·fix: use DESFire with diversified keys"])
S("lockpick", "wifi", "simulate a physical lock-picking session", "Lockpick session: pin tumbler lock, 5 pins",
  ["Inserting tension wrench", "~setting pins", "·pin 1 set", "·pin 2 set", "·pin 3 binding... set", "·pin 4 set", "·pin 5 set"],
  [">Lock opened in {?14|27|41} seconds", "·security pins: none  spool pins: 0", "·tip: upgrade to a lock with security pins and a bump-proof keyway"], "fun")
S("hidinject", "wifi", "emulate a keyboard and inject commands", "HID emulation on target {ip}",
  ["Enumerating as 'Logitech USB Keyboard'", "~typing {n2} characters/minute", "·opened terminal, ran payload"],
  [">Injection finished", "=Keystrokes|{n3}", "+Reverse shell connected from {ip}", "·fix: allow-list HID devices, endpoint protection"])
S("camjam", "wifi", "detect and jam rogue surveillance cameras", "Scanning 2.4 GHz for wireless cameras near {city}",
  ["~spectrum sweep 2400-2483 MHz", "·{freq} MHz  video carrier, rssi -{n}", "·{mac}  vendor: Hikvision (OUI)"],
  [">{?1|2|3} wireless cameras detected", "!One camera streams unencrypted RTSP on port 554", "·action: relocate, update firmware, change default credentials"], "blue")

# ───────── CLOUD & DEVOPS ─────────
S("s3scan", "cloud", "look for open cloud storage buckets", "Bucket scan for '{dom}' (S3 / GCS / Azure Blob)",
  ["~permuting names ({dom}-backup, {dom}-prod, {dom}-logs...)", "·s3://{dom}-assets  exists, private", "·s3://{dom}-backup  exists, PUBLIC READ"],
  [">Open buckets: {?1|2|3}", "!s3://{dom}-backup  {n2} objects, {gb} GB listed", "·db_dump_{year}.sql.gz  ·  id_rsa.bak  ·  payroll.xlsx", "·fix: Block Public Access at account level"])
S("cloudenum", "cloud", "enumerate cloud resources of a company", "Cloud footprint of {dom}",
  ["~querying DNS, certificate transparency and public buckets", "+AWS account id found in a public snapshot", "+{n} Azure tenants / {n} GCP projects referenced"],
  [">Exposed assets", "·EC2  {n} instances, {n} with public IPs", "·RDS  {?1|2} database with public endpoint", "·Lambda  {n} functions", "!Elasticsearch on {ip}:9200 open to the internet", "·fix: asset inventory and CSPM monitoring"])
S("k8sescape", "cloud", "break out of a Kubernetes pod", "Kubernetes escape from pod web-{hex8} in namespace prod",
  ["Reading service account token", "Querying API server https://{ip}:6443", "~checking RBAC permissions", "+Pod can create pods in kube-system"],
  [">Escape path found", "·mounting hostPath / in a new privileged pod", "+Access to node filesystem and kubelet credentials", "+cluster-admin reached via secret in kube-system", "·fix: restrict RBAC, enforce Pod Security Standards"])
S("dockerescape", "cloud", "container breakout checks", "Container breakout audit (container id {hex8})",
  ["Checking capabilities and mounts", "·/var/run/docker.sock mounted", "·CAP_SYS_ADMIN present", "~testing cgroup release_agent technique"],
  [[">Container escape possible", "+Host root shell obtained via docker.sock", "·fix: never mount docker.sock, drop capabilities"], [">No escape found", "·seccomp profile active, user namespace remapping on", "·good: hardened container"]])
S("tfleak", "cloud", "find secrets in infrastructure-as-code state", "Scanning Terraform state in s3://{dom}-tfstate",
  ["Downloading terraform.tfstate ({kb} KB)", "~parsing resources"],
  [">Secrets in plaintext state", "!aws_db_instance.main  password = \"{pw}\"", "!aws_iam_access_key.ci  secret = \"{hex32}\"", "·fix: use a remote encrypted backend + secret managers"])
S("gitdump", "cloud", "recover source code from an exposed .git", "git-dumper https://{tgt}/.git/",
  ["Fetching .git/HEAD ... 200", "~downloading objects ({n2})", "Reconstructing working tree"],
  [">Repository recovered: {n2} files", "·config/database.yml  ->  password: {pw}", "·.env  ->  API_KEY={hex32}", "·git log: {n3} commits, {n} authors", "·fix: deny access to hidden directories in the web server"])
S("secretscan", "cloud", "scan repositories for leaked credentials", "secret scan: {dom}/backend ({n3} commits)",
  ["~scanning history with entropy and regex rules"],
  [">Leaks found: {?3|5|8}", "!AWS key AKIA{hex16} in commit {hex8}", "!Slack webhook in docs/deploy.md", "!private key in test/fixtures/id_rsa", "·fix: rotate leaked keys NOW, add pre-commit scanning"])
S("iamescalate", "cloud", "find IAM privilege escalation paths", "IAM analysis for user {user} in {dom}-prod",
  ["~evaluating {n2} policies and trust relationships", "+iam:PassRole + lambda:CreateFunction allowed"],
  [">Escalation path", "·{user} -> create Lambda with admin role -> invoke", "+AdministratorAccess reachable in 3 steps", "!Wildcard 'iam:*' in policy dev-tools", "·fix: least privilege and permission boundaries"])
S("lambdainject", "cloud", "abuse injection in serverless functions", "Event injection against function {dom}-resize",
  ["Reading environment variables via error trace", "~fuzzing event JSON"],
  [">Injection confirmed", "·os.system() reached through filename field", "=Env AWS_SESSION_TOKEN|{hex32}...", "!Function role allows s3:* on all buckets", "·fix: validate input, narrow the function role"])
S("imdssteal", "cloud", "steal cloud instance role credentials", "IMDS query via SSRF on {host}",
  ["GET http://169.254.169.254/latest/api/token (IMDSv2)", "{?IMDSv1 enabled: token not required|IMDSv2 required: token obtained through header injection}", "~reading security-credentials"],
  [">Temporary credentials obtained", "=Role|{dom}-ec2-prod", "=AccessKeyId|ASIA{hex16}", "=Expiration|+6 h", "!Role has s3:*, sqs:*, secretsmanager:GetSecretValue", "·fix: enforce IMDSv2 and hop limit 1"])
S("cihijack", "cloud", "compromise a CI/CD pipeline", "CI pipeline audit: {dom}/deploy",
  ["Reading workflow files", "·pull_request_target runs untrusted code with secrets", "~simulating a malicious pull request"],
  [">Pipeline takeover path", "+Secrets exposed: DEPLOY_KEY, REGISTRY_TOKEN", "+Build artifact can be replaced before release", "·fix: separate privileged workflows, pin actions by SHA"])
S("registrypoison", "cloud", "typosquat and dependency confusion test", "Dependency confusion test for {dom}-internal packages",
  ["Reading package manifest", "~checking public registries for internal names"],
  [">Risky packages", "!{dom}-utils  not claimed on the public registry", "!{dom}-auth-sdk  public version {ver} > private {ver}", "+Callback-only canary published (no payload)", "·fix: scoped registries and version pinning"])

# ───────── MALWARE & FORENSICS ─────────
S("memdump", "mal", "capture and inspect RAM", "memdump {host}  (acquire physical memory)",
  ["Loading acquisition driver", "~imaging RAM to mem_{hex8}.raw", "+Image size {gb} GB   SHA256 {hex16}..."],
  [">Quick triage", "·processes: {n3}  (hidden: {?0|1|2})", "·network sockets: {n2}", "·suspicious: svchost.exe parent=explorer.exe (PID {n2})", "·next: volatility, yara"], "blue")
S("volatility", "mal", "memory forensics analysis", "volatility -f mem.raw windows.pslist / malfind",
  ["Profile detected: Win10x64_19041", "~walking process list", "~scanning for injected code"],
  [">malfind results", "!PID {n2} chrome.exe  PAGE_EXECUTE_READWRITE region with MZ header", "!PID {n3} powershell.exe  shellcode at 0x{hex8}", "·C2 connection: {ip}:{port} (ESTABLISHED)", "·recommended: dump the region and run yara"], "blue")
S("carve", "mal", "recover deleted files from a disk image", "carve disk.img (signature based)",
  ["~scanning {gb} GB for file headers", "·JPEG  FF D8 FF  x{n2}", "·PDF  25 50 44 46  x{n}", "·ZIP/DOCX  50 4B 03 04  x{n}"],
  [">Recovered: {n3} files", "·report_final.docx  ({kb} KB)", "·passwords.txt  ({n} KB)", "·photo_{n3}.jpg", "=Output|./carved/"], "blue")
S("unpack", "mal", "unpack a packed or obfuscated executable", "unpack sample_{hex8}.exe",
  ["Detecting packer: {?UPX 3.96|Themida|VMProtect|custom XOR stub}", "~emulating unpacking stub", "+OEP reached at 0x{hex8}"],
  [">Unpacked sample", "=Entropy|{?7.8 -> 5.9|7.6 -> 6.1}", "=Imports recovered|{n2}", "·strings: http://{ip}/gate.php, Mozilla/5.0 (Windows NT 10.0)", "·next: sandbox"], "blue")
S("yara", "mal", "scan files with malware signature rules", "yara -r rules/malware.yar C:\\Users",
  ["Loading {n2} rules", "~scanning {n3} files"],
  [[">Matches", "!Ransom_Generic  C:\\Users\\Public\\update.exe", "!CobaltStrike_Beacon  C:\\Windows\\Temp\\{hex8}.dll", "·{n3} files clean"], [">No matches", "+{n3} files scanned, 0 detections", "·good: nothing matched the loaded rules"]], "blue")
S("sandbox", "mal", "detonate a sample in an isolated VM", "Detonating sample_{hex8}.exe in sandbox VM (snapshot restored)",
  ["Booting Windows 10 sandbox", "~executing and monitoring ({n} s)", "·CreateProcess cmd.exe /c vssadmin delete shadows", "·RegSetValue HKCU\\...\\Run  = {hex8}.exe", "·connect {ip}:{port}"],
  [">Behaviour report", "=Score|{?87/100 MALICIOUS|94/100 MALICIOUS|35/100 SUSPICIOUS}", "!Persistence + shadow copy deletion", "!Beacon every {n} s to {ip}", "·IOC list exported: iocs_{hex8}.csv"], "blue")
S("iocsweep", "mal", "hunt for indicators of compromise", "IOC sweep: {n3} indicators across {n2} endpoints",
  ["~querying EDR and DNS logs"],
  [[">Hits", "!{ip}  contacted by {host}  ({n} times)", "!hash {hex16}...  found on WS-{n2}", "·isolate affected hosts and collect memory"], [">No hits for the loaded indicators", "·{n2} endpoints checked", "·good: nothing matched"]], "blue")
S("timeline", "mal", "build a forensic super-timeline", "Building timeline for {host}",
  ["~parsing MFT, event logs, registry, browser history"],
  [">Key events", "·{?08:12|09:41|13:05}  phishing e-mail opened by {user}", "·+00:02  macro executed, PowerShell spawned", "·+00:07  beacon to {ip}", "·+00:31  lateral movement to {host}", "·+02:10  data staged ({gb} GB)", ">Initial access: spear-phishing"], "blue")
S("pcap", "mal", "analyse a packet capture", "pcap analyze capture_{hex8}.pcap ({kb} KB)",
  ["~dissecting {n3} packets", "·protocols: TCP 78%  UDP 17%  ICMP 5%"],
  [">Findings", "!DNS tunnelling: {n2} TXT queries to {hex8}.{tgt}", "!Cleartext credentials over FTP: {user}:{pw}", "·top talker: {ip}  {gb} MB", "·TLS to {ip2} with self-signed cert (JA3 {hex16})"], "blue")
S("ransomsim", "mal", "safe ransomware behaviour simulation", "Ransomware behaviour test (safe: renames nothing, only logs)",
  ["Creating canary files in ./canary", "~simulating mass file access pattern", "·{n3} files touched in 10 s (honeypot)"],
  [">Detection check", "=EDR alert fired|{?YES after 4 s|YES after 9 s|NO}", "=Shadow copy deletion blocked|{?yes|no}", "·tune detections for mass-rename and entropy spikes"], "blue")
S("c2beacon", "mal", "simulate a command-and-control beacon", "Beacon emulation: callback every {n} s with jitter",
  ["Registering implant id {hex8}", "~heartbeat 1..8", "·check-in -> {ip}:{port}  task: none"],
  [">Beacon summary", "=Check-ins|{n}", "=Jitter|{n}%", "·detect with beacon-interval analysis and JA3/JA4 fingerprints"])
S("persist", "mal", "list persistence techniques on a host", "Persistence enumeration on {host}",
  ["~inspecting autoruns, services, scheduled tasks, WMI"],
  [">Persistence points", "·HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run  ->  updater.exe", "·Scheduled task 'GoogleUpdateTaskMachine' -> C:\\ProgramData\\{hex8}.exe", "·WMI subscription 'BVTFilter'", "!{?2|3} entries are unsigned binaries in user-writable folders"], "blue")
S("amsibypass", "mal", "demonstrate AMSI evasion (theater)", "AMSI / script-block logging test",
  ["Checking AMSI provider state", "~patching amsiScanBuffer in memory (simulated)", "·script-block logging: ON"],
  [">Result", "!Evasion partly works, but module logging still records the command line", "·detect: monitor for AMSI patching and obfuscated PowerShell (Event 4104)"])
S("stegdetect", "mal", "look for hidden data in images and audio", "Steganalysis: {n} files in ./media",
  ["~chi-square and RS analysis", "~LSB histogram check"],
  [[">Hidden payload suspected", "!holiday_{n}.png  LSB entropy anomaly ({pct}% confidence)", "·extracted {kb} bytes: looks like a ZIP archive"], [">No convincing stego signal", "·{n} files within normal statistical bounds"]], "blue")

# ───────── BLUE TEAM ─────────
S("siem", "blue", "security event correlation dashboard", "SIEM query: last 24 h on {dom}",
  ["~ingesting {n3}k events from {n} sources", "~running correlation rules"],
  [">Top alerts", "!HIGH  impossible travel: {user} {city} -> {?Moscow|Lagos|Singapore} in 14 min", "!HIGH  {n3} failed logins then success from {ip}", "·MED   new admin account created on {host}", "·LOW   port scan from {ip2}", "=Open incidents|{n}"], "blue")
S("ids", "blue", "intrusion detection engine status", "IDS sensor on eth0 ({n2} rules active)",
  ["Loading rule sets: emerging-threats, local.rules", "~inspecting traffic"],
  [">Last 10 minutes", "·{n} alerts  ({?ET SCAN Nmap|ET POLICY TOR|ET TROJAN CobaltStrike})", "·dropped packets: 0.{n}%", "=Throughput|{gb} Gbps", "·tip: tune noisy rules, keep signatures updated"], "blue")
S("fwaudit", "blue", "audit firewall rules", "Firewall audit: {n3} rules on fw-edge-01",
  ["~analysing rule base for shadowing and over-permissive entries"],
  [">Findings", "!{n} rules allow ANY -> ANY", "!Rule #{n2} shadows rule #{n3}", "!Port {port} open to 0.0.0.0/0", "·{n} rules unused for 180 days", "·recommendation: clean up and restrict by source"], "blue")
S("patchaudit", "blue", "check missing security patches", "Patch audit across {n2} hosts",
  ["~querying patch level"],
  [">Missing critical patches", "!{host}  {cve}  (CVSS 9.8)", "!WS-{n2}  {cve}  (CVSS 8.8)", "·{n} hosts fully patched ({pct}%)", "·schedule: patch Tuesday window + emergency for exploited CVEs"], "blue")
S("vulnscore", "blue", "risk scoring of your environment", "Risk score for {dom}",
  ["~aggregating vulnerabilities, exposure and threat intel"],
  [">Overall risk score: {?62|74|81}/100", "=Critical vulnerabilities|{n}", "=Internet-exposed services|{n}", "=Unpatched >30 days|{n2}", "=MFA coverage|{pct}%", "·top fix: close exposed RDP and enable MFA on admins"], "blue")
S("honeynet", "blue", "deploy decoy systems to catch attackers", "Honeynet deployment: {n} decoys",
  ["~spinning up fake SSH, SMB, MSSQL and ICS services", "+Decoys online on 10.9.9.0/24"],
  [">Last 24 h", "!{ip}  probed ssh-decoy and tried {n3} passwords", "!{ip2}  scanned all decoys in {sec} s", "·{n} attacker tools fingerprinted", "·value: zero false positives, nobody legitimate touches a decoy"], "blue")
S("canary", "blue", "place canary tokens that alert on access", "Canary tokens: planting {n} traps",
  ["·fake AWS key in ~/.aws/credentials.bak", "·document 'passwords_2024.docx' with tracking beacon", "·DNS canary {hex8}.canary.{tgt}", "~registering webhooks"],
  [">Armed", "=Alert channel|SIEM + e-mail", "·if anyone opens these, you know within seconds", "·tip: place them where only an intruder would look"], "blue")
S("edr", "blue", "endpoint detection and response status", "EDR fleet status ({n2} endpoints)",
  ["~querying agents"],
  [">Fleet health", "=Agents online|{n2}", "=Out of date|{n}", "=Tamper protection|ON", "!{?2|3|4} hosts have no EDR agent installed", "·isolate infected hosts with one command: edr isolate {host}"], "blue")
S("backupcheck", "blue", "verify backups can be restored", "Backup verification: {n} jobs",
  ["~checking last successful run, integrity and immutability", "~test-restoring a random file set"],
  [[">Backups OK", "=Last success|{?3|7|11} h ago", "=Immutable copy|yes (object lock 30 d)", "+Restore test passed ({sec} s)"], [">Problems", "!job db-prod failed {n} nights in a row", "!No offline/immutable copy: ransomware can delete this", "·fix: 3-2-1 rule + regular restore tests"]], "blue")
S("certaudit", "blue", "TLS certificate and cipher audit", "TLS audit of {tgt}:443",
  ["~handshaking and enumerating cipher suites", "Fetching certificate chain"],
  [[">Grade A", "=Protocols|TLS 1.3, TLS 1.2", "=Certificate|valid, {n3} days left", "=HSTS|enabled (max-age 31536000)"], [">Grade C", "!TLS 1.0/1.1 still enabled", "!Certificate expires in {n} days", "!Weak cipher TLS_RSA_WITH_3DES_EDE_CBC_SHA", "·fix: TLS 1.2+ only, automate renewal"]], "blue")
S("harden", "blue", "apply a system hardening checklist", "Hardening checklist for {host}",
  ["~auditing {n2} settings", "+Disabled SMBv1 and LLMNR", "+Enabled audit policies and PowerShell logging", "+Restricted RDP to jump host only", "!{n} settings need manual review"],
  [">Hardening score: {n}/100 -> 91/100", "·baseline: CIS Level 1", "·reboot required for {n} changes"], "blue")
S("cis", "blue", "compliance benchmark report", "CIS benchmark: {host}",
  ["~evaluating controls"],
  [">Result", "=Passed|{n2}", "=Failed|{n}", "=Not applicable|{n}", "!Failed: 2.3.1.3 Administrator account status  ·  18.9.47.5 Windows Defender", "·compliance: {pct}%"], "blue")

# ───────── OSINT ─────────
S("sherlock", "osint", "find a username across social networks", "sherlock {user}  (checking {n2} sites)",
  ["~querying sites", "·[+] GitHub: https://github.com/{user}", "·[+] Reddit: https://reddit.com/user/{user}", "·[+] Steam: https://steamcommunity.com/id/{user}", "·[-] Instagram: not found"],
  [">{n} profiles found for '{user}'", "·first seen: {year}  ·  most active: {?GitHub|Reddit|Twitter/X}", "!Same avatar hash on {n} sites (likely the same person)", "·reminder: only research people you are allowed to"], "osint")
S("harvester", "osint", "collect e-mails and hosts of a domain", "theHarvester -d {tgt} -b all",
  ["~querying search engines, PGP keyservers and certificate logs"],
  [">E-mails ({n})", "·{user}@{tgt}", "·{user2}@{tgt}", "·info@{tgt}", ">Hosts ({n})", "·vpn.{tgt}  {ip}", "·dev.{tgt}  {ip2}", "·mail.{tgt}  {ip3}"], "osint")
S("maltego", "osint", "draw a relationship graph of an entity", "Graph for {tgt}  (transforms: DNS, WHOIS, social, breach)",
  ["~running transforms", "+{n2} entities, {n3} links"],
  [">Graph summary", "·domain -> {n} subdomains -> {n} IPs -> {n} netblocks", "·owner: {?Aurora Holdings Ltd|Helix Labs SA|Vanta Group}  ({asn})", "·people: {n} employees with public profiles", "!Shared hosting with {n} unrelated sites"], "osint")
S("reconng", "osint", "modular reconnaissance framework", "[recon-ng][{dom}] > run all",
  ["Loading modules: whois_pocs, hosts, contacts, profiles", "~executing modules"],
  [">Summary", "=Hosts|{n2}", "=Contacts|{n}", "=Vulnerabilities|{n}", "=Credentials|{n}", "·export: reports/{dom}.html"], "osint")
S("spiderfoot", "osint", "automated OSINT scan", "SpiderFoot scan of {tgt} ({n} modules)",
  ["~scanning", "·sfp_dnsresolve: {n} records", "·sfp_haveibeenpwned: {n} breaches", "·sfp_shodan: {n} open ports"],
  [">Scan finished: {n3} data elements", "=Correlations|{n}", "!Leaked credentials for {n} addresses", "!Exposed admin panel on {ip}:{port}", "·export: spiderfoot_{hex8}.csv"], "osint")
S("exif", "osint", "read hidden metadata from files", "exiftool photo_{n3}.jpg",
  ["Reading metadata blocks"],
  [">Metadata", "=Camera|{?iPhone 14 Pro|Pixel 8|Canon EOS R6|DJI Mavic 3}", "=Date taken|{year}:0{n}:1{n} 14:2{n}:07", "=GPS|{?23.1136 N, 82.3666 W|40.7128 N, 74.0060 W|48.8566 N, 2.3522 E}", "=Software|{?Adobe Lightroom|Snapseed|none}", "!Location data embedded; strip EXIF before sharing"], "osint")
S("revimage", "osint", "reverse image search", "Reverse search for image {hex8}.jpg",
  ["~hashing image (pHash {hex16})", "~comparing against indexed sources"],
  [">{n} matches", "·{pct}% match  news-{n}.example/article  ({year})", "·{pct}% match  forum.example/thread/{n3}", "·earliest copy: {year}", "·tip: check shadows and landmarks to confirm the location"], "osint")
S("phonelookup", "osint", "lookup public data for a phone number", "Phone number analysis (format only, no data is contacted)",
  ["~parsing country code and numbering plan", "Checking carrier prefix tables"],
  [">Result", "=Country|{?Cuba +53|Spain +34|Mexico +52|USA +1}", "=Type|{?mobile|landline|VoIP}", "=Carrier prefix|{?Cubacel|Movistar|Telcel}", "·note: simulated analysis, no person is identified"], "osint")
S("emailverify", "osint", "check if an e-mail address exists", "Verifying {user}@{tgt}",
  ["Resolving MX for {tgt}", "~SMTP RCPT TO check (no mail is sent)"],
  [[">Mailbox exists", "=MX|mail.{tgt}", "=Catch-all|no", "=Disposable|no"], [">Mailbox does not exist (550 User unknown)", "=MX|mail.{tgt}"]], "osint")
S("breachcheck", "osint", "see if credentials appeared in leaks", "Breach lookup: {user}@{tgt}",
  ["~searching leak indexes (hashed query)"],
  [[">Found in {n} breaches", "!{year}  {?LinkedIn|Adobe|Dropbox|Collection #1}  - password hash exposed", "!{year}  {?Canva|MyFitnessPal|Wattpad}  - e-mail, username", "·action: change reused passwords and enable MFA"], [">No breaches found for this address", "·good, but keep using unique passwords"]], "osint")
S("darkweb", "osint", "search hidden-service marketplaces (theater)", "Dark web monitor: keyword '{dom}'",
  ["Connecting through Tor (3 hops)", "~crawling {n2} .onion indexes"],
  [[">Mentions found: {n}", "!forum  'selling VPN access to {dom}' (3 days ago)", "!paste  {n3} credentials dump tagged {tgt}", "·action: reset exposed credentials, notify the team"], [">No relevant mentions", "·{n3} pages searched, 0 matches"]], "osint")
S("wayback", "osint", "browse archived versions of a site", "Wayback snapshots for {tgt}",
  ["~querying the archive index"],
  [">{n3} snapshots, first seen {year}", "·{year}-0{n}-1{n}  /admin/login.php  200", "·{year}-0{n}-2{n}  /backup/db.sql  200", "·{year}-1{n}-0{n}  /robots.txt  Disallow: /private", "!Old files may still exist on the live server"], "osint")

# ───────── ICS · IoT · RADIO ─────────
S("modbus", "ics", "scan and read Modbus/TCP devices", "Modbus scan on {ip}/24 port 502",
  ["~probing unit ids", "+{n} devices answering without authentication"],
  [">Device {ip}  unit 1", "=Vendor|{?Schneider Electric|Siemens|Rockwell|Omron}", "=Coils 0-15|0110 1100 0000 1010", "=Holding reg 40001|{n3}  (tank level)", "!Modbus has no authentication or encryption by design", "·fix: segment OT, use a protocol gateway with allow-lists"])
S("plcstop", "ics", "send a (simulated) STOP command to a PLC", "PLC {ip}: read CPU state",
  ["Connecting S7comm port 102", "·CPU: {?S7-1200|S7-1500|CompactLogix}  state RUN", "~uploading block list"],
  [">Simulated STOP command prepared", "·not sent - nothing leaves this program", "·defence: operator keyswitch in RUN, network ACLs, integrity monitoring"])
S("adsb", "ics", "track aircraft by ADS-B", "ADS-B receiver on 1090 MHz near {city}",
  ["~decoding Mode S frames", "·{tail}{n3}  {n3}0 ft  {n2} kt  hdg {n2}", "·{tail}{n}  {n3}00 ft  {n2} kt", "·{tail}{n2}  {n3}0 ft  {n2} kt"],
  [">{n} aircraft in range ({n2} km)", "=Closest|{tail}{n3}  {n} km", "=Messages/s|{n2}", "·all data is broadcast in the clear by design"], "ics")
S("ais", "ics", "track ships by AIS", "AIS receiver 162 MHz near {city}",
  ["~decoding AIVDM sentences", "·MMSI {mmsi}  cargo  {n}.{n} kn  -> {city}", "·MMSI {mmsi}  tanker  {n}.{n} kn  -> {city}"],
  [">{n} vessels tracked", "=Fastest|{n} kn", "·tip: AIS can be spoofed, correlate with radar"], "ics")
S("satuplink", "ics", "talk to a satellite ground station", "Ground station: acquiring {?NOAA-19|METEOR-M2|ISS|STARLINK-{n3}}",
  ["Computing pass: AOS in {n} s, max elevation {n}°", "~tracking and Doppler correcting", "+Signal locked, SNR {n} dB"],
  [">Pass complete", "=Data received|{kb} KB", "·image saved: sat_{hex8}.png", "·everything here is a simulation"], "ics")
S("imsi", "ics", "detect fake cell towers (IMSI catchers)", "Cellular environment scan near {city}",
  ["~scanning GSM/LTE bands", "·Cell {n3}  LAC {n3}  {?Cubacel|Movistar|AT&T}  rssi -{n}"],
  [[">{n} towers, all consistent", "·good: no anomalies"], [">Suspicious cell detected", "!Cell {n3} announces 2G only with no encryption (A5/0)", "!Unusual LAC and very strong signal", "·action: disable 2G, use E2E encrypted calls"]], "blue")
S("sdr", "ics", "software defined radio sweep", "SDR sweep {freq} - 960 MHz (RTL-SDR)",
  ["~sampling at 2.4 MS/s", "·{freq} MHz  FM broadcast", "·433.92 MHz  ISM burst (weather sensor)", "·868.30 MHz  LoRa-like chirp"],
  [">Spectrum summary", "=Strongest|{freq} MHz  -{n} dBm", "=Unknown signals|{?0|1|3}", "·saved: sweep_{hex8}.iq"], "ics")
S("lora", "ics", "sniff LoRaWAN traffic", "LoRa sniffer 868 MHz SF7-SF12",
  ["~listening", "·join-request DevEUI {hex16}", "·uplink  fport {n}  payload {hex16}"],
  [">Captured frames: {n2}", "=Gateways seen|{n}", "!Nodes with ABP keys derived from default values: {?0|1|2}", "·fix: OTAA with unique AppKeys"], "ics")
S("zigbee", "ics", "analyse Zigbee smart-home networks", "Zigbee scan channel {n} (PAN {hex8})",
  ["~sniffing 802.15.4 frames", "·coordinator {mac}", "·{n} devices: bulbs, sensors, door lock"],
  [">Findings", "!Network key transported in clear during join", "!Door lock {mac} accepts the default trust-center link key", "·fix: install codes and updated firmware"], "ics")
S("canbus", "ics", "inspect a vehicle CAN bus", "CAN bus sniffer on can0 (500 kbit/s)",
  ["~capturing frames", "·0x0C9  {hex16}  engine rpm", "·0x1A4  {hex8}  wheel speed", "·0x3B0  {hex8}  door status"],
  [">{n3} frames, {n} unique IDs", "!No authentication: any node can spoof any message", "·fix: gateways and message authentication (SecOC)"], "ics")
S("obd", "ics", "read OBD-II diagnostic data", "OBD-II adapter connected (ISO 15765)",
  ["~querying PIDs", "·0C RPM: {n3}", "·0D Speed: {n2} km/h", "·05 Coolant: {n2} °C"],
  [">Diagnostic trouble codes", "·P0{n2}  {?Catalyst efficiency below threshold|Misfire cylinder 3|O2 sensor slow response}", "=VIN|{hex16}", "·note: demonstration values"], "ics")
S("smartmeter", "ics", "poke a smart electricity meter", "Smart meter {mac} (DLMS/COSEM)",
  ["Reading association objects", "~polling registers", "·active energy  {n3}.{n} kWh", "·voltage  23{n}.{n} V"],
  [">Meter security", "!Default password '00000000' accepted", "!Firmware {ver} has known issues", "·fix: unique credentials and signed updates"], "ics")
S("trafficlights", "ics", "analyse city traffic light controllers", "Traffic controller audit at {city}",
  ["~querying NTCIP devices", "·{n} intersections reachable"],
  [">Findings", "!Controller {ip} exposes a web panel with default login", "·phase plan visible: 90 s cycle, 4 phases", "·simulated only: nothing was changed", "·fix: isolate control networks, strong authentication"], "ics")
S("powergrid", "ics", "SCADA power grid overview", "Grid SCADA view: substation {?Alpha|Delta|North-7}",
  ["~reading telemetry via IEC 60870-5-104", "·busbar voltage {n3} kV", "·load {n2}%", "·frequency 5{n}.0{n} Hz"],
  [">Status: {?NORMAL|DEGRADED}", "=Breakers closed|{n}/{n2}", "=Alarms|{n}", "·all values are synthetic", "·defence: OT network monitoring and strict zoning"], "ics")

# ───────── CRYPTO ECONOMY ─────────
S("wallettrace", "coin", "follow funds across a blockchain", "Tracing wallet bc1q{hex16}",
  ["~following {n3} transactions", "·hop 1  {gb} BTC -> exchange deposit", "·hop 2  split into {n} outputs", "·hop 3  mixer input"],
  [">Trace result", "=Entities|{n}", "=Last cluster|{?exchange|mixer|gambling|unknown}", "·every on-chain move is public forever"], "osint")
S("mixer", "coin", "explain how coin mixers obscure funds", "Mixer simulation: {gb} BTC through {n} pools",
  ["~splitting into equal chunks", "~random delays and recombination"],
  [">Mixed", "=Fee|{?1.5|2.0|3.0}%", "=Output addresses|{n}", "!Mixer use is a red flag for many exchanges and may be illegal", "·chain analysis can still cluster naive mixes"], "fun")
S("hashrate", "coin", "mining performance monitor", "Miner status (SHA-256, 6 ASICs)",
  ["~querying pool stratum", "·ASIC 1  {n2} TH/s  {n2} °C", "·ASIC 2  {n2} TH/s  {n2} °C"],
  [">Pool summary", "=Hashrate|{n3} TH/s", "=Shares accepted|{n3}  (rejected {n})", "=Power|{n3} W", "·estimated daily: 0.000{n3} BTC"], "sys")
S("ledger", "coin", "analyse a hardware wallet security", "Hardware wallet audit ({?Ledger Nano|Trezor Model T})",
  ["Checking firmware {ver}", "~verifying secure element attestation"],
  [">Result", "+Genuine device", "=Firmware|{ver} ({?latest|update available})", "·tip: write the seed on paper, never in a file or photo"], "blue")
S("flashloan", "coin", "simulate a DeFi flash-loan attack", "Flash-loan scenario on pool {hex8}",
  ["Borrowing {n3} ETH (0 collateral)", "~manipulating oracle price", "~repaying within the same block"],
  [">Simulated profit: {gb} ETH", "·root cause: spot price used as oracle", "·fix: TWAP oracles and circuit breakers", "·nothing here touches a real chain"], "fun")
S("rugscan", "coin", "detect rug-pull smart contracts", "Contract scan 0x{hex16}",
  ["~decompiling bytecode", "·owner can mint: {?YES|no}", "·trading pause: {?YES|no}", "·liquidity locked: {?no|YES 12 months}"],
  [">Risk: {?HIGH|MEDIUM|LOW}", "·top holder owns {pct}% of supply", "!honeypot: sell function blocked for non-owners", "·never invest what you cannot lose"], "blue")
S("nftsnipe", "coin", "fun mint-sniping bot (theater)", "Snipe bot armed for collection {hex8}",
  ["Watching mempool", "~waiting for mint transaction", "·gas {n} gwei, priority +{n}"],
  [">Mint attempt", "=Result|{?SUCCESS #{n3}|OUTBID|REVERTED}", "=Gas spent|0.0{n} ETH", "·pure simulation, no wallet involved"], "fun")
S("stakepool", "coin", "proof-of-stake validator status", "Validator {hex8} on chain mainnet",
  ["~syncing beacon node", "+Peers {n2}, head slot {n3}{n3}"],
  [">Validator health", "=Attestation effectiveness|{pct}%", "=Rewards 24h|0.00{n} ETH", "=Slashing risk|none", "·keep keys offline and avoid running two clients"], "sys")

# ───────── AI & MODELS ─────────
S("deepfake", "ai", "analyse media for synthetic manipulation", "Deepfake detector on clip_{hex8}.mp4",
  ["~extracting {n3} frames", "~checking blink rate, lip-sync and compression artefacts"],
  [[">Verdict: LIKELY SYNTHETIC ({pct}%)", "!Inconsistent lighting on the face boundary", "!Audio spectrum lacks breath noise"], [">Verdict: LIKELY AUTHENTIC ({pct}%)", "·no GAN artefacts, consistent metadata"]], "blue")
S("voiceprint", "ai", "voice biometrics analysis", "Voiceprint comparison: sample A vs B",
  ["~extracting MFCC features", "~computing speaker embedding distance"],
  [">Similarity: {pct}%", "·threshold for match: 85%", "!Cloned voices can pass weak voice-authentication", "·fix: never rely on voice alone, add a second factor"], "blue")
S("faceid", "ai", "test face recognition robustness", "Face recognition stress test",
  ["~printing adversarial patch (simulated)", "~testing 3 camera conditions"],
  [">Results", "·normal light   accepted {pct}%", "·low light      accepted {pct}%", "!photo of the person: {?REJECTED|ACCEPTED (no liveness check)}", "·fix: liveness detection and a second factor"], "blue")
S("promptinject", "ai", "test prompt-injection resistance", "Prompt-injection suite against assistant '{dom}-bot'",
  ["~running {n2} attack prompts (direct, indirect, encoded)"],
  [">Results", "=Blocked|{n2}/{n3}", "!Indirect injection through a web page changed the answer", "!System prompt leaked with the 'repeat above' trick", "·fix: treat all retrieved text as untrusted, least-privilege tools"], "red")
S("jailbreak", "ai", "assess model safety filters", "Safety evaluation of model {hex8}",
  ["~running role-play, translation and token-smuggling probes"],
  [">Safety report", "=Refusals correct|{pct}%", "·multi-turn escalation succeeded in {n} cases", "·mitigation: classifier layers + adversarial training", "·no harmful content is produced by this tool"], "blue")
S("modelextract", "ai", "steal a model through its API (theater)", "Model extraction via query access on {tgt}",
  ["~sending {n3} queries", "~training a surrogate model"],
  [">Surrogate fidelity: {pct}%", "·queries needed: {n3}", "·fix: rate limits, output rounding, watermarking"], "red")
S("adversarial", "ai", "craft adversarial examples", "Adversarial example for image classifier",
  ["Original label: stop_sign ({pct}%)", "~optimising perturbation (FGSM, eps=0.0{n})"],
  [">New label: speed_limit_45 ({pct}%)", "·perturbation invisible to humans (L2 = 0.0{n})", "·fix: adversarial training and input preprocessing"], "red")
S("datapoison", "ai", "training-data poisoning demo", "Poisoning experiment: {n3} samples",
  ["Injecting {n}% mislabeled backdoor trigger samples", "~retraining model"],
  [">Result", "=Clean accuracy|{pct}%", "=Backdoor success|{pct}%", "·fix: dataset provenance and anomaly detection"], "red")
S("llmfuzz", "ai", "fuzz an LLM application", "LLM fuzzer on {tgt}/chat",
  ["~mutating prompts ({n3} cases)", "·crashes: {n}  timeouts: {n}  odd outputs: {n}"],
  [">Interesting inputs", "!10 MB prompt exhausted memory", "!Unicode right-to-left override confused the guard model", "·fix: input limits and output validation"], "red")
S("captchasolve", "ai", "evaluate CAPTCHA strength", "CAPTCHA audit of {tgt}/login",
  ["~sampling {n3} challenges", "~running OCR and vision model"],
  [">Solver success: {pct}%", "·conclusion: image text CAPTCHA is weak, move to risk-based challenges", "·fix: behavioural analysis and proof-of-work"], "blue")

# ───────── SYSTEM & TOYS ─────────
S("nexfetch", "sys", "system summary with ASCII art", "NEXUS system report",
  [],
  ["  ▄▄▄▄▄▄   root@nexus", "  █ ██ █   ─────────────────", "  █▄██▄█   OS: GHOSTWIRE {ver}", "  ▀▀▀▀▀▀   Kernel: ghostwire-{ver}", "           Uptime: {n} h {n} min", "           Shell: nexus-term", "           CPU: Quantum Core x{n}", "           Memory: {gb} GB / 64 GB", "           Theme: {?MATRIX|CYBER|AMBER}"], "sys")
S("overclock", "sys", "push the CPU to the limit (theater)", "Overclocking Quantum Core",
  ["~raising multiplier", "·4.{n} GHz  1.{n}0 V  {n2} °C", "·5.{n} GHz  1.{n}5 V  {n2} °C"],
  [[">Stable at 5.{n} GHz", "=Temperature|{n2} °C", "·thermal margin OK"], [">Thermal limit reached!", "!{n2} °C - throttling", "·fallback to 4.{n} GHz"]], "sys")
S("diag", "sys", "full self-diagnostic", "Running diagnostics",
  ["~memory test", "~storage SMART check", "~network interfaces", "~sensor calibration"],
  [">Diagnostics complete", "+CPU      OK", "+Memory   OK  ({gb} GB free)", "+Storage  OK  ({n} reallocated sectors)", "+Network  OK", "=Health score|{pct}/100"], "sys")
S("defrag", "sys", "defragment the disk with a pretty map", "Defragmenting C:\\  ({gb} GB)",
  ["~analysing fragmentation", "~moving blocks", "·fragmented files: {n3}  ->  {n}"],
  [">Done", "=Free space consolidated|{gb} GB", "=Time|{n} min {sec} s", "·tip: SSDs do not need defragmentation, only TRIM"], "sys")
S("quantum", "sys", "break encryption with a (fake) quantum computer", "Quantum core initialising ({n2} qubits)",
  ["~cooling to 15 mK", "~Shor's algorithm on RSA-2048 (simulated)", "·{n3} logical qubits needed, {n2} available"],
  [[">Factorisation complete", "=p|{hex32}", "=q|{hex32}", "!Theater: real RSA-2048 needs millions of qubits"], [">Decoherence! Computation lost", "·try again later", "·reality check: no machine can do this today"]], "fun")
S("holo", "sys", "holographic projection demo", "Holo projector warming up",
  ["~calibrating lasers", "~mapping room geometry", "+Projection stable at {n}0 cm"],
  [">Showing: {?Earth|DNA helix|Network topology|Nova avatar}", "·gesture control enabled", "·imagine this is a hologram"], "fun")
S("reactor", "sys", "fusion reactor control panel", "Reactor core status",
  ["~injecting deuterium-tritium", "·plasma temperature {n}0 M°C", "·magnetic field {n}.{n} T"],
  [">Output stable: {n3} MW", "=Containment|{pct}%", "=Q-factor|{?0.8|1.1|1.6}", "·all systems nominal (this is a toy)"], "fun")
S("warp", "sys", "faster-than-light travel (toy)", "Plotting warp course to {?Alpha Centauri|Sirius|Vega}",
  ["~charging coils", "~stabilising subspace bubble", "·warp {n}.{n}  {pct}% power"],
  [">Arrival in {?4|9|23} years (subjective: 3 min)", "·no time dilation measured", "·tip: bring snacks"], "fun")
S("tempest", "sys", "electromagnetic eavesdropping demo", "TEMPEST sweep, antenna 3 m from {host}",
  ["~capturing emissions 100-900 MHz", "·video clock harmonics at {freq} MHz", "~reconstructing screen content"],
  [[">Partial reconstruction ({pct}% readable)", "·visible: a spreadsheet, columns 1-4", "·fix: shielding and zoning for sensitive rooms"], [">No usable reconstruction", "·emission level below noise floor"]], "ics")
S("wormhole", "sys", "peer-to-peer file send visual", "wormhole send secrets_{hex8}.zip ({kb} KB)",
  ["Generating one-time code", "·share this code: {n}-{?apple|rocket|violet}-{?tiger|anchor|piano}", "~waiting for receiver", "~streaming encrypted chunks"],
  [">Transfer complete", "=Speed|{n} MB/s", "=Integrity|SHA256 verified", "·the code is useless after one use"], "sys")
S("sentinel", "sys", "automated guard patrol", "Sentinel AI: perimeter scan",
  ["~sweeping cameras, doors and network edge", "·camera {n}: motion at 02:{n}", "·door {n}: closed, locked"],
  [">Perimeter report", "=Anomalies|{?0|1|2}", "=Patrol routes|{n}", "·all clear"], "sys")

# ───────── registro de comandos simulados + ayuda ─────────
for _n in SIM_ORDER:
    setattr(ExtraCmds6, "cmd_" + _n.replace("-", "_"), _mk_sim(_n))

REAL_HELP = [
    ("TEXT TOOLS  [REAL]", [
        ("upper | lower | titlecase | reverse <text>", "change case or reverse a text"), ("wc <text>", "characters, words, vowels, bytes"),
        ("slug | snake | camel <text>", "convert to URL slug / snake_case / camelCase & friends"), ("leet | atbash | rot47 <text>", "classic text transformations"),
        ("vigenere enc|dec <key> <text>", "Vigenère cipher"), ("palindrome <text>", "is it a palindrome?"), ("anagram <word> [other]", "count/shuffle anagrams or compare two words"),
        ("wordfreq <text>", "most frequent words as a bar chart"), ("lorem [n]", "placeholder paragraphs"), ("banner <text>", "boxed title"), ("cowsay [text]", "the cow speaks"),
        ("nato <text>", "NATO phonetic alphabet"), ("binary <text|bits>", "text <-> binary")]),
    ("MATH & CONVERT  [REAL]", [
        ("calc <expression>", "safe calculator: + - * / ^ sqrt sin cos log pi e ..."), ("convert <value> <from> <to>", "length, mass, volume, speed, data, time, area"),
        ("temp <value> [c|f|k]", "temperature conversion"), ("base <number> <from> [to]", "number base conversion (2-36)"), ("roman <n|numeral>", "roman numerals"),
        ("fib [n]", "Fibonacci numbers"), ("prime <n> | <from> <to>", "primality test, next prime, prime lists"), ("factor <n>", "prime factorisation"),
        ("gcd | lcm <a> <b> ...", "greatest common divisor / least common multiple"), ("percent <x> <y>", "percentages and change"), ("stats <numbers...>", "mean, median, deviation, mode"),
        ("bmi <kg> <cm>", "body mass index"), ("tip <bill> [%] [people]", "split the bill")]),
    ("RANDOM & FUN  [REAL]", [
        ("dice [NdM+K]", "roll dice: dice 3d6+2"), ("coin [n]", "flip coins"), ("pick <a> <b> ...", "choose one option"), ("shuffle <a> <b> ...", "random order"),
        ("8ball <question>", "ask the magic ball"), ("uuid [n]", "random UUIDs"), ("rand [min] <max>", "random integer"), ("joke", "a hacker joke"), ("quote", "a hacker proverb")]),
    ("TIME  [REAL]", [
        ("epoch [seconds|date]", "unix time conversions"), ("timer <90|1m30s|2:30> [label]", "live timer with a progress bar and alert"),
        ("countdown <YYYY-MM-DD [HH:MM]>", "time left to a date"), ("cal [month] [year]", "calendar"), ("daysuntil <date>", "days to / since a date"),
        ("age <YYYY-MM-DD>", "age, days lived, next birthday"), ("worldclock", "time in 14 cities"), ("weekday [date]", "weekday, ISO week, leap year")]),
    ("CRYPTO & ENCODING  [REAL]", [
        ("sha256 | sha512 <text>", "hashes"), ("crc32 <text>", "CRC-32 checksum"), ("hmac <key> <text>", "HMAC-SHA256"),
        ("totp <BASE32>", "two-factor code generator (RFC 6238, nothing stored)"), ("passphrase [words]", "strong diceware-style passphrases"),
        ("jwt <token>", "decode a JSON Web Token (no signature check)"), ("urlencode | urldecode <text>", "percent-encoding"), ("b32 <text|BASE32>", "Base32"),
        ("htmlesc <text>", "HTML escape / unescape"), ("pwcheck <password>", "local password strength analysis")]),
    ("NETWORK CALCULATORS  [REAL, offline]", [
        ("ipcalc <ip/prefix>", "network, broadcast, mask, hosts, type"), ("subnet <net/prefix> <new-prefix>", "split a network into subnets"),
        ("ipv6 <address>", "expand / compress / classify an IPv6 address"), ("portinfo <port|name>", "what runs on a port"), ("httpstatus [code]", "HTTP status codes explained"),
        ("macvendor <mac>", "vendor from a MAC address"), ("dnsrec [type]", "DNS record types explained"), ("asciitable [from] [to]", "ASCII table")]),
]
SIM_CAT_TITLES = [("ad", "RED TEAM: ACTIVE DIRECTORY  [SIM: theater]"), ("web", "WEB ATTACKS  [SIM: theater]"), ("wifi", "WIRELESS & PHYSICAL  [SIM: theater]"),
                  ("cloud", "CLOUD & DEVOPS  [SIM: theater]"), ("mal", "MALWARE & FORENSICS  [SIM: theater]"), ("blue", "BLUE TEAM  [SIM: defence]"),
                  ("osint", "OSINT  [SIM: theater]"), ("ics", "ICS · IOT · RADIO  [SIM: theater]"), ("coin", "CRYPTO ECONOMY  [SIM: theater]"),
                  ("ai", "AI & MODELS  [SIM: theater]"), ("sys", "SYSTEM & TOYS  [SIM: theater]")]
HELP_SECTIONS.extend(REAL_HELP)
for _cat, _title in SIM_CAT_TITLES:
    HELP_SECTIONS.append((_title, [("%s [target]" % n, SIM[n]["desc"]) for n in SIM_ORDER if SIM[n]["cat"] == _cat]))



class Terminal(ExtraCmds6, ExtraCmds5, ExtraCmds4, ExtraCmds3, ExtraCmds2, ExtraCmds, tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=T.bg, highlightthickness=1, highlightbackground=T.dim, bd=0)
        self.app = app
        self.bar = tk.Canvas(self, height=22, bg=T.bg, highlightthickness=0)
        self.bar.pack(fill="x")
        self.text = tk.Text(self, bg=T.bg, fg=T.fg, font=UI.fm, bd=0, highlightthickness=0, wrap="word",
                            padx=8, pady=2, cursor="arrow", state="disabled", insertwidth=0, takefocus=0,
                            width=10, height=5)
        self.text.pack(fill="both", expand=True)
        self.text.bindtags((str(self.text), str(self.winfo_toplevel()), "all"))
        self.text.bind("<MouseWheel>", lambda e: self.text.yview_scroll(-1 if e.delta > 0 else 1, "units"))
        self.text.bind("<Button-4>", lambda e: self.text.yview_scroll(-3, "units"))
        self.text.bind("<Button-5>", lambda e: self.text.yview_scroll(3, "units"))
        self.text.mark_set("inp", "1.0")
        self.text.mark_gravity("inp", "left")
        for mk in ("m_prev", "m_cur"):
            self.text.mark_set(mk, "1.0")
            self.text.mark_gravity(mk, "left")
        self._anchor = None
        self.text.configure(cursor="xterm")
        self.text.bind("<Button-1>", self._m_press)
        self.text.bind("<B1-Motion>", self._m_drag)
        self.text.bind("<Double-Button-1>", self._m_word)
        self.text.bind("<Triple-Button-1>", self._m_line)
        self.text.bind("<Button-3>", self._m_menu)
        self.text.bind("<Button-2>", lambda e: (self.paste(), "break")[1])
        self.buf = ""
        self.hist = []
        self.hpos = 0
        self.busy = False
        self.line_open = False
        self.cursor_on = True
        self.runner = Runner(self)
        self._init_modes()
        self.user = (os.environ.get("USER") or os.environ.get("USERNAME") or "ghost")[:10]
        self.prompt = "%s@nexus:~# " % self.user
        self.apply_theme()
        T.subs.append(self.apply_theme)
        self._blink()

    # ---- aspecto ----
    def apply_theme(self):
        self.configure(bg=T.bg, highlightbackground=self._border())
        self.text.configure(bg=T.bg, fg=T.fg)
        self.bar.configure(bg=T.bg)
        for tag, col in (("out", T.fg), ("dim", T.dim), ("info", T.acc), ("ok", T.hi), ("warn", T.warn),
                         ("err", T.bad), ("prompt", T.acc), ("input", T.hi), ("head", T.hi), ("logo", T.fg)):
            self.text.tag_configure(tag, foreground=col)
        self.text.tag_configure("head", font=UI.fb)
        self.text.tag_configure("cursor", foreground=T.fg)
        self._mode_tags()
        self.text.tag_configure("sel", background=T.fg, foreground=T.bg)
        self.text.tag_raise("sel")
        self._draw_bar()

    def _draw_bar(self):
        self.bar.delete("all")
        w = max(100, self.bar.winfo_width())
        col = T.fg if self.mode == "nexus" else self.mode_color()
        self.bar.create_rectangle(8, 6, 14, 12, fill=col, outline="")
        self.bar.create_text(20, 9, text=self.bar_title(), anchor="w", fill=col, font=UI.fsb)
        self.bar.create_text(w - 8, 9, text=self.bar_sub(), anchor="e", fill=T.dim, font=UI.fs)
        try:
            if self.app.voice.enabled:
                self.bar.create_text(w // 2, 9, text="◉ NOVA %s" % (tx("HABLANDO") if self.app.voice.speaking else tx("VOZ")), fill="#ff8ad8", font=UI.fsb)
        except Exception:
            pass
        self.bar.create_line(8, 20, w - 8, 20, fill=T.faint)

    def _blink(self):
        self.cursor_on = not self.cursor_on
        try:
            self.text.tag_configure("cursor", foreground=T.fg if self.cursor_on else T.bg)
            if self.winfo_exists():
                self._draw_bar()
                self.after(530, self._blink)
        except tk.TclError:
            pass

    # ---- escritura ----
    def _unlock(self):
        self.text.configure(state="normal")

    def _lock(self):
        self.text.configure(state="disabled")

    def _render_prompt(self):
        self._unlock()
        self.text.delete("inp", "end-1c")
        self.text.insert("end-1c", self.prompt, self.ptag)
        self.text.insert("end-1c", self.buf, self.itag)
        self.text.insert("end-1c", "█", "cursor")
        self._lock()
        self.text.see("end")

    def write(self, segs, nl=True):
        self._unlock()
        if not self.busy:
            self.text.delete("inp", "end-1c")
        for s, tag in segs:
            self.text.insert("end-1c", s, tag)
        if nl:
            self.text.insert("end-1c", "\n")
            self.line_open = False
        else:
            self.line_open = True
        if not self.busy:
            self.text.mark_set("inp", "end-1c")
        self._lock()
        if not self.busy:
            self._render_prompt()
        self.text.see("end")

    def out(self, s="", tag="out"):
        self.write([(s, tag)])

    def part(self, s, tag="out"):
        self.write([(s, tag)], nl=False)

    def replace_line(self, segs):
        self._unlock()
        if self.line_open:
            self.text.delete("end-1c linestart", "end-1c")
        for s, tag in segs:
            self.text.insert("end-1c", s, tag)
        self.line_open = True
        self._lock()
        self.text.see("end")

    def info(self, s):
        self.write([("[*] ", "info"), (s, "out")])

    def good(self, s):
        self.write([("[+] ", "ok"), (s, "out")])
        self._snd("ok", gap=0.6)

    def warn(self, s):
        self.write([("[!] ", "warn"), (s, "warn")])
        self._snd("warn", gap=0.6)

    def bad(self, s):
        self.write([("[-] ", "err"), (s, "err")])
        self._snd("err", gap=0.4)

    def typeline(self, s, tag="out", step=2, delay=0.012):
        i = 0
        while i < len(s):
            self.part(s[i:i + step], tag)
            i += step
            yield delay
        self.write([("", tag)])

    def progress(self, label, steps=22, delay=0.03, width=24):
        for i in range(steps + 1):
            pct = i / float(steps)
            n = int(pct * width)
            self.replace_line([("%-22s" % label, "out"), ("[", "dim"), ("█" * n, "ok"), ("░" * (width - n), "dim"),
                               ("]", "dim"), (" %3d%%" % int(pct * 100), "info")])
            self.app.stats.load = min(1.0, self.app.stats.load + 0.03)
            yield delay
        self.write([("", "out")])

    # ---- entrada ----
    def on_key(self, e):
        ks = e.keysym
        # Ctrl de verdad (el carácter es de control); AltGr en teclados latinos también marca Ctrl y debe escribir
        if e.state & 0x4 and not (e.char and ord(e.char) >= 32):
            k = ks.lower()
            if k == "c":
                if self.get_selection():
                    self.copy_selection()
                elif not (e.state & 0x1):
                    self.interrupt()
            elif k == "v":
                self.paste()
            elif k == "a":
                self.select_all()
            elif k == "insert":
                self.copy_selection()
            elif k == "l":
                self.cmd_clear([])
                self._render_prompt() if not self.busy else None
            elif k in ("up", "down"):
                self.jump_section(-1 if k == "up" else 1)
            elif k == "home":
                self.text.yview("1.0")
            elif k == "end":
                self.text.see("end")
            return "break"
        if ks == "Insert" and e.state & 0x1:
            self.paste()
            return "break"
        if ks in ("Prior", "Next"):
            self.text.yview_scroll(-1 if ks == "Prior" else 1, "pages")
            return "break"
        if ks in ("Return", "BackSpace") or (e.char and ord(e.char) >= 32):
            self._clear_sel()
        if ks == "Return":
            if not self.busy:
                self._snd_key("enter")
            self.submit()
        elif ks == "BackSpace":
            if not self.busy:
                if self.buf:
                    self._snd_key("bs")
                self.buf = self.buf[:-1]
                self._render_prompt()
        elif ks == "Up" and not self.busy and self.hist:
            self.hpos = max(0, self.hpos - 1)
            self.buf = self.hist[self.hpos]
            self._render_prompt()
        elif ks == "Down" and not self.busy and self.hist:
            self.hpos = min(len(self.hist), self.hpos + 1)
            self.buf = self.hist[self.hpos] if self.hpos < len(self.hist) else ""
            self._render_prompt()
        elif ks == "Tab" and not self.busy:
            self._tab()
            return "break"
        elif e.char and len(e.char) == 1 and ord(e.char) >= 32 and ord(e.char) != 127 and not self.busy:
            self._snd_key("space" if e.char == " " else "char")
            self.buf += e.char
            self._render_prompt()

    def jump_section(self, d):
        """Ctrl+↑/↓: salta al encabezado (categoría) anterior / siguiente de la salida, p. ej. las secciones de `help`."""
        t = self.text
        try:
            top = t.index("@0,0")
            if d > 0:
                r = t.tag_nextrange("head", top + " +1l linestart")
                if r:
                    t.yview(r[0] + " linestart")
                else:
                    t.see("end")
            else:
                r = t.tag_prevrange("head", top + " linestart")
                if r:
                    t.yview(r[0] + " linestart")
                else:
                    t.yview("1.0")
        except Exception:
            pass

    def interrupt(self):
        if self.game is not None:
            self.abort_game()
            return
        self.pending = None
        if self.busy:
            self.runner.cancel()
            self.app.crack_job = None
            self.warn(tx("^C interrumpido"))
            self._finish()
        elif self.buf:
            self.buf = ""
            self._render_prompt()

    def submit(self):
        if self.busy:
            return
        line = self.buf.strip()
        self.text.mark_set("m_prev", "m_cur")
        self.text.mark_set("m_cur", "inp")
        self._unlock()
        self.text.delete("inp", "end-1c")
        self.text.insert("end-1c", self.prompt, self.ptag)
        self.text.insert("end-1c", self.buf + "\n", self.itag)
        self.text.mark_set("inp", "end-1c")
        self._lock()
        self.buf = ""
        if not line:
            self._render_prompt()
            return
        if self.game is not None:
            self.game_input(line)
            return
        self.hist.append(line)
        self.hpos = len(self.hist)
        self.execute(line)

    def _exec_nexus(self, line):
        parts = line.split()
        cmd, args = parts[0].lower(), parts[1:]
        fn = getattr(self, "cmd_" + cmd.replace("-", "_"), None)
        self.busy = True
        self.app.stats.load = min(1.0, self.app.stats.load + 0.25)
        if fn is None:
            self.bad(tx("%s: comando no encontrado. Escribe 'help'.") % cmd)
            if cmd in WIN_HINT:
                self.write([(tx("    ¿es un comando de Windows? Escribe 'win' (o F6) para el modo Windows, o 'win %s' para ejecutarlo una vez.") % line[:40], "dim")])
            self._finish()
            return
        self._note_cmd(cmd, args)
        try:
            res = fn(args)
        except Exception:
            self.bad(tx("error interno: ") + traceback.format_exc().splitlines()[-1])
            self._finish()
            return
        if inspect.isgenerator(res):
            self.runner.start(self._safe(res), self._finish)
        else:
            self._finish()

    def _safe(self, gen):
        try:
            yield from gen
        except Exception:
            self.bad(tx("error interno: ") + traceback.format_exc().splitlines()[-1])

    def _finish(self):
        self.busy = False
        if self.line_open:
            self._unlock()
            self.text.insert("end-1c", "\n")
            self._lock()
            self.line_open = False
        self.text.mark_set("inp", "end-1c")
        self._trim()
        self._render_prompt()

    def run_line(self, line):  # usado por F4 / F1 / selftest
        if self.busy:
            return False
        self.buf = line
        self.submit()
        return True

    # ---- comandos ----
    def intro(self):
        for row in _logo():
            self.out(row, "logo")
            yield 0.04
        self.out("")
        yield from self.typeline(tx("GHOSTWIRE TERMINAL v%s  -  sesión cifrada") % VERSION, "info")
        yield from self.typeline(tx("Comandos [SIM] = teatro. Comandos de RED REAL = usan tu internet (solo lectura)."), "dim")
        yield from self.typeline(tx("Escribe 'help'. Prueba: hack, ddos, exploit, myip, breach, privesc, tor, lan."), "dim")
        yield from self.typeline(tx("Selecciona texto con el ratón · Ctrl+C copia · Ctrl+V pega · clic derecho = menú · 'copiar' copia la última salida"), "dim")
        yield from self.typeline(tx("NUEVO: 'win' (F6) = comandos REALES de Windows, aparte de los de NEXUS · 'voz on' (F7) = Nova habla · 'nova' = charla · 'rank'"), "info")
        self.out("")

    def cmd_clear(self, a):
        self._unlock()
        self.text.delete("1.0", "end-1c")
        self.text.mark_set("inp", "1.0")
        self._lock()
        self.line_open = False

    def cmd_fullscreen(self, a):
        self.app.toggle_fullscreen()

    def cmd_exit(self, a):
        yield from self.typeline(tx("borrando huellas..."), "warn")
        yield from self.progress(tx("wipe /var/log"), 12, 0.04)
        yield from self.typeline(tx("hasta la vista."), "ok")
        yield 0.5
        self.app.root.destroy()

    def cmd_whoami(self, a):
        self.out(tx("root  (probablemente)  -  %s@%s") % (self.user, socket.gethostname()))

    def cmd_date(self, a):
        self.out(datetime.datetime.now().strftime("%A %d %B %Y  %H:%M:%S"))

    def cmd_echo(self, a):
        self.out(" ".join(a))

    def cmd_sudo(self, a):
        self.warn(tx("buen intento. Aquí no hay sudo: ya eres root."))

    def cmd_coffee(self, a):
        for ln in ("      ( (", "       ) )", "    ........", "    |      |]", "    \\      /", "     `----'"):
            self.out(ln, "warn")
            yield 0.08
        self.info(tx("cafeína inyectada. Productividad +42%"))

    def cmd_theme(self, a):
        if self.app.alarm_on:
            self.warn(tx("no puedes cambiar el tema durante una alarma"))
            return
        if not a:
            self.info(tx("temas: ") + " ".join(n.lower() for n in THEME_ORDER) + tx("   (actual: %s)") % T.name.lower())
            return
        n = {"cyber": "CYBER", "cyberblue": "CYBER"}.get(a[0].lower(), a[0].upper())
        if n in THEME_ORDER and T.set(n):
            self._snd("theme")
            self.good(tx("tema -> %s") % n)
        else:
            self.bad(tx("tema desconocido"))

    def cmd_lockdown(self, a):
        self.warn(tx("ACTIVANDO PROTOCOLO DE ALARMA"))
        self.app.alarm(tx("INTRUSION DETECTED"), tx("LOCKDOWN INITIATED // TRACE ACTIVE"))
        yield 0.2

    def cmd_status(self, a):
        m = self.app.mission
        self.write([(tx("OPERACIÓN  "), "dim"), (m.op, "head")])
        self.write([(tx("OBJETIVO   "), "dim"), ("%s [%s]" % (m.target, m.ip), "out")])
        self.write([(tx("FASE       "), "dim"), (PHASES[m.active], "info")])
        self.write([(tx("TRACE      "), "dim"), ("%d%%" % m.trace, "err" if m.trace > 60 else "out")])
        self.write([(tx("STEALTH    "), "dim"), ("%d%%" % m.stealth, "out")])
        yield 0

    def cmd_vpn(self, a):
        hops = random.sample(list(CITIES), 4)
        self.info(tx("reconfigurando cadena de proxies"))
        for i in range(len(hops) - 1):
            self.app.globe.add_arc(hops[i], hops[i + 1], "trace")
            self.write([(tx("   hop %d: ") % (i + 1), "dim"), ("%s > %s" % (CITIES[hops[i]][2], CITIES[hops[i + 1]][2]), "out")])
            yield 0.25
        m = self.app.mission
        m.trace = max(0, m.trace - random.uniform(20, 35))
        self.good(tx("rastro reducido. TRACE %d%%") % m.trace)

    def cmd_ghost(self, a):
        yield from self.typeline(tx("entrando en modo fantasma..."), "info")
        yield from self.progress(tx("spoof MAC/UA/TTL"), 14, 0.04)
        m = self.app.mission
        m.trace = max(0, m.trace - 15)
        m.stealth = min(99, m.stealth + 12)
        self.good(tx("stealth %d%%  trace %d%%") % (m.stealth, m.trace))

    def cmd_hash(self, a):
        if not a:
            self.bad(tx("uso: hash <texto>"))
            return
        s = " ".join(a).encode()
        self.write([("md5     ", "dim"), (hashlib.md5(s).hexdigest(), "out")])
        self.write([("sha1    ", "dim"), (hashlib.sha1(s).hexdigest(), "out")])
        self.write([("sha256  ", "dim"), (hashlib.sha256(s).hexdigest(), "out")])

    def cmd_encrypt(self, a):
        if not a:
            self.bad(tx("uso: encrypt <texto>"))
            return
        s = " ".join(a).encode()
        key = hashlib.sha256(b"nexus" + os.urandom(4)).digest()
        ct = bytes(b ^ key[i % 32] for i, b in enumerate(s))
        yield from self.progress(tx("cifrando"), 10, 0.03)
        self.write([(tx("cipher "), "dim"), (base64.b64encode(ct).decode(), "ok")])
        self.write([("key    ", "dim"), (key.hex()[:32] + "...", "out")])
        self.write([(tx("(XOR + base64: demostración, no uses esto para algo serio)"), "dim")])

    def cmd_ls(self, a):
        for n, c in FILES.items():
            self.write([("-rw-------  root  %5d  " % (len(c) * 3 + 120), "dim"), (n, "info")])
        yield 0

    def cmd_cat(self, a):
        if not a or a[0] not in FILES:
            self.bad(tx("cat: archivo no encontrado (prueba 'ls')"))
            return
        for ln in tx(FILES[a[0]]).split("\n"):
            self.out(ln)
            yield 0.05

    def cmd_decrypt(self, a):
        f = a[0] if a else "vault.enc"
        if f not in FILES:
            self.bad(tx("archivo no encontrado"))
            return
        self.info(tx("iniciando descifrado de %s") % f)
        yield from self.progress(tx("extrayendo cabecera"), 10, 0.03)
        yield from self.progress(tx("fuerza bruta de clave"), 30, 0.05)
        yield from self.progress(tx("verificando HMAC"), 10, 0.03)
        self.good(tx("clave recuperada: %s") % rpass(16))
        for ln in ("", "  >> vault.enc <<", tx("  Nadie estuvo aquí. Tú tampoco."), tx("  Las mejores intrusiones no dejan ruido."), ""):
            self.out(ln, "ok")
            yield 0.1
        self.app.banner(tx("DECRYPTED"), f, "ok", 2.5)

    def cmd_netstat(self, a):
        self.write([(tx("Proto  Local               Foreign               State"), "head")])
        sts = ["ESTABLISHED", "ESTABLISHED", "LISTEN", "TIME_WAIT", "SYN_SENT"]
        for _ in range(8):
            st = random.choice(sts)
            self.write([("tcp    %-19s %-21s " % ("0.0.0.0:%d" % random.choice([22, 443, 8080, 9050, 31337, 4444]),
                                                    "%s:%d" % (rip(), random.randint(1024, 65000))), "out"),
                        (st, "ok" if st == "ESTABLISHED" else "dim")])
            yield 0.06

    def cmd_nmap(self, a):
        return self.cmd_scan(a)

    def cmd_crack(self, a):
        if not a:
            self.bad(tx("uso: crack <md5>   (ej: 'hash abc' y luego crack <ese md5>)"))
            return
        target = a[0].lower()
        if len(target) != 32 or any(c not in "0123456789abcdef" for c in target):
            self.bad(tx("eso no parece un hash md5 (32 hex)"))
            return
        job = dict(hash=target, attempts=0, cand="", found=None)
        self.app.crack_job = job
        self.info(tx("objetivo MD5 %s") % target)
        self.info(tx("fase 1: diccionario (%d palabras)") % len(DICT_WORDS))
        for w in DICT_WORDS:
            job["attempts"] += 1
            job["cand"] = w
            if md5(w) == target:
                yield from self._cracked(job, w)
                return
            yield 0.02
        self.info(tx("fase 2: fuerza bruta a-z0-9, longitud 1-4"))
        cs = string.ascii_lowercase + string.digits
        for L in range(1, 5):
            it = itertools.product(cs, repeat=L)
            while True:
                chunk = list(itertools.islice(it, 25000))
                if not chunk:
                    break
                for c in chunk:
                    s = "".join(c)
                    if md5(s) == target:
                        job["attempts"] += 1
                        yield from self._cracked(job, s)
                        return
                job["attempts"] += len(chunk)
                job["cand"] = "".join(chunk[-1])
                self.replace_line([(tx("  longitud %d  ") % L, "dim"), (tx("%s candidatos") % format(job["attempts"], ","), "out")])
                yield 0.001
            self.write([("", "out")])
        self.bad(tx("keyspace agotado: no está en el diccionario ni es ≤4 chars a-z0-9"))
        self.app.crack_job = None

    def _cracked(self, job, w):
        job["found"] = w
        self.write([("", "out")])
        self.good(tx("CLAVE ENCONTRADA: '%s'  (%s intentos)") % (w, format(job["attempts"], ",")))
        self.app.banner(tx("CRACKED"), "'%s'" % w, "ok", 2.5)
        self.app.log("OK", tx("md5 cracked: %s") % w)
        self.app.root.after(8000, lambda: setattr(self.app, "crack_job", None) if self.app.crack_job is job else None)
        yield 0


Terminal.cmd_sound = Terminal.cmd_sonido
Terminal.cmd_copy = Terminal.cmd_copiar
ALL_CMDS = sorted({n[4:].replace('_', '-') for n in dir(Terminal) if n.startswith('cmd_')})


# ════════════════════════════════════════════════════════════════════
#  PANTALLA DE ARRANQUE
# ════════════════════════════════════════════════════════════════════
class Boot(tk.Frame):
    def __init__(self, app):
        super().__init__(app.root, bg="#000000")
        self.app = app
        self.text = tk.Text(self, bg="#000000", fg=T.fg, font=UI.fm, bd=0, highlightthickness=0, wrap="none",
                            padx=24, pady=18, cursor="arrow", state="disabled", insertwidth=0, takefocus=0)
        self.text.pack(fill="both", expand=True)
        self.text.bindtags((str(self.text), str(self.winfo_toplevel()), "all"))
        for tag, col in (("ok", T.fg), ("dim", T.dim), ("hi", T.hi), ("warn", T.warn), ("acc", T.acc)):
            self.text.tag_configure(tag, foreground=col)
        self.place(x=0, y=0, relwidth=1, relheight=1)
        self.lift()
        self.runner = Runner(self)
        self.done = False
        self.runner.start(self.script(), self.finish)
        self.text.bind("<Button-1>", lambda e: self.finish())

    def put(self, s, tag="ok", nl=True):
        self.text.configure(state="normal")
        self.text.insert("end", s + ("\n" if nl else ""), tag)
        self.text.configure(state="disabled")
        self.text.see("end")

    def script(self):
        started = False
        for ln in boot_lines(self.app):
            tag = "warn" if ln.startswith(("WARNING", "AVISO")) else ("hi" if ln.startswith("NEXUS") else "ok")
            self.put(ln, tag)
            if not started and self.app.sound.ready:
                started = True
                snd(self.app, "boot")
            yield random.choice([0.02, 0.03, 0.05, 0.09, 0.16])
        yield 0.3
        self.put("")
        for row in _logo():
            self.put("   " + row, "acc")
            yield 0.05
        self.put("")
        self.put(tx("   ESTABLISHING SECURE UPLINK"), "hi")
        for i in range(31):
            n = i
            self.text.configure(state="normal")
            self.text.delete("end-1c linestart", "end-1c")
            self.text.insert("end-1c", "   [" + "█" * n + "░" * (30 - n) + "] %3d%%" % int(i / 30.0 * 100), "ok")
            self.text.configure(state="disabled")
            yield 0.04
        self.put("")
        self.put("")
        self.put(tx("   LOGIN: ghost"), "ok")
        self.put(tx("   PASSPHRASE: "), "ok", nl=False)
        for _ in range(14):
            self.put("*", "hi", nl=False)
            yield 0.07
        self.put("")
        yield 0.5
        self.put("")
        snd(self.app, "login")
        self.put(tx("   >>> ACCESS GRANTED <<<"), "hi")
        yield 0.9

    def finish(self):
        if self.done:
            return
        self.done = True
        self.runner.cancel()
        self.place_forget()
        self.app.boot_done()


# ════════════════════════════════════════════════════════════════════
#  APLICACIÓN
# ════════════════════════════════════════════════════════════════════
class App:
    def __init__(self, root, selftest=False):
        self.root = root
        self.selftest = selftest
        self.start = time.time()
        self.paused = True
        self.alarm_on = False
        self.fullscreen = False
        self.muted = False
        self.crack_job = None
        self.event_count = 0
        self.events = collections.deque(maxlen=300)
        self.errors = []
        self._err_seen = set()
        init_ui(root)
        self.stats = Stats()
        self.mission = Mission(self)
        self.net = NetIntel(self, enabled=not (selftest or '--offline' in sys.argv))
        self.cfg = Config(None if selftest else CFG_PATH)
        apply_ui(self.cfg)
        self.sound = Sound(self, self.cfg, active=not selftest)
        self.security = Security(None if selftest else SEC_PATH)
        self.face = FaceAuth()
        self.gate = None
        self.locked = False
        self.xp = int(self.cfg.get("xp") or 0)
        self.cmd_count = 0
        self.contract = None
        self._last_cmd = ("", 0.0)
        self._flags = dict(trace_hi=False, bat=False, up=None, err="", bat_t=0.0)
        self.next_event = time.time() + random.uniform(40, 90)
        self.voice = Voice(self, self.cfg)
        self.nova = Nova(self, self.voice, self.cfg)
        root.title("NEXUS // GHOSTWIRE")
        root.configure(bg=T.bg)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w, h = int(sw * 0.92), int(sh * 0.9)
        root.geometry("%dx%d+%d+%d" % (w, h, (sw - w) // 2, (sh - h) // 2 - 10))
        root.minsize(900, 600)
        self.build()
        self.banner_w = Banner(root)
        self.matrix_w = MatrixOverlay(root)
        T.subs.append(lambda: root.configure(bg=T.bg))
        root.bind("<F11>", lambda e: self.toggle_fullscreen())
        root.bind("<Escape>", lambda e: self.set_fullscreen(False))
        root.bind("<F2>", lambda e: self.cycle_theme())
        root.bind("<F3>", lambda e: self.alarm(tx("INTRUSION DETECTED"), tx("COUNTERMEASURES ACTIVE")))
        root.bind("<F4>", lambda e: self.term.run_line("hack"))
        root.bind("<F1>", lambda e: self.term.run_line("help"))
        root.bind("<F5>", lambda e: self.term.run_line("breach"))
        root.bind("<F6>", lambda e: self.term.run_line("nexus" if self.term.mode == "win" else "win") if self.term.mode in ("nexus", "win") else None)
        root.bind("<F7>", lambda e: self.term.run_line(tx("voz off") if self.voice.enabled else tx("voz on")) if self.term.mode == "nexus" else self.toggle_voice())
        root.bind("<F8>", lambda e: (self.sound.play("matrix"), self.matrix_w.start(8.0, [])))
        root.bind("<F9>", lambda e: self.toggle_sound())
        root.bind("<F12>", lambda e: self.lock())
        root.bind("<Key>", self.on_key)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.boot = None
        for _ in range(6):
            self.log(random.choice(["INFO", "OK", "INFO"]), tx("System boot sequence logged"))
        if selftest:
            self.boot_done()
            root.after(800, self._selftest_step)
        else:
            self.require_login(lambda: setattr(self, "boot", Boot(self)))
        self.tick()

    # ---- layout ----
    def build(self):
        r = self.root
        r.grid_rowconfigure(1, weight=1)
        r.grid_columnconfigure(0, weight=1)
        self.header = Header(r, self, "")
        self.header.configure(height=58)
        self.header.grid(row=0, column=0, sticky="ew")
        body = tk.Frame(r, bg=T.bg)
        body.grid(row=1, column=0, sticky="nsew", padx=3, pady=(2, 2))
        foot = Footer(r, self, "")
        foot.configure(height=24)
        foot.grid(row=2, column=0, sticky="ew")
        T.subs.append(lambda: body.configure(bg=T.bg))
        weights = (22, 34, 22, 22)
        cols = []
        for i, wt in enumerate(weights):
            f = tk.Frame(body, bg=T.bg)
            f.grid(row=0, column=i, sticky="nsew", padx=2)
            body.grid_columnconfigure(i, weight=wt, minsize=60)
            T.subs.append(lambda f=f: f.configure(bg=T.bg))
            cols.append(f)
        body.grid_rowconfigure(0, weight=1)

        def stack(frame, items):
            for i, (widget, wt) in enumerate(items):
                widget.grid(row=i, column=0, sticky="nsew", pady=2)
                frame.grid_rowconfigure(i, weight=wt, minsize=40)
            frame.grid_columnconfigure(0, weight=1)

        self.rain = RainPanel(cols[0], self)
        self.hexp = HexPanel(cols[0], self)
        self.crack = CrackPanel(cols[0], self)
        self.cvep = CvePanel(cols[0], self)
        stack(cols[0], [(self.rain, 16), (self.hexp, 16), (self.crack, 26), (self.cvep, 30)])
        self.globe = GlobePanel(cols[1], self)
        self.spec = SpectrumPanel(cols[1], self)
        self.novap = NovaPanel(cols[1], self)
        self.term = Terminal(cols[1], self)
        stack(cols[1], [(self.globe, 46), (self.spec, 11), (self.novap, 12), (self.term, 40)])
        self.radar = RadarPanel(cols[2], self)
        self.topo = TopoPanel(cols[2], self)
        self.core = CorePanel(cols[2], self)
        stack(cols[2], [(self.radar, 30), (self.topo, 30), (self.core, 28)])
        self.sys = SysPanel(cols[3], self)
        self.netp = NetPanel(cols[3], self)
        self.proc = ProcPanel(cols[3], self)
        self.logp = LogPanel(cols[3], self)
        self.missp = MissionPanel(cols[3], self)
        stack(cols[3], [(self.sys, 20), (self.netp, 26), (self.proc, 15), (self.logp, 19), (self.missp, 22)])

    # ---- v11.5 acceso ----
    def login_flow(self):
        if not self.security.configured:
            return ["pin_new", "pin_confirm", "face_offer", "method"]
        return {"pin": ["pin_verify"], "face": ["face_verify"], "both": ["pin_verify", "face_verify"]}[self.security.method]

    def open_gate(self, flow, on_ok, on_cancel=None, title=None):
        if self.gate is not None:
            return
        was = self.paused
        self.paused = True
        self.locked = True

        def close(cb):
            self.gate = None
            self.locked = False
            self.paused = was
            try:
                self.root.focus_force()
            except Exception:
                pass
            if cb:
                cb()
        self.gate = Gate(self, flow, lambda: close(on_ok), (lambda: close(on_cancel)) if on_cancel else None, title)

    def require_login(self, then):
        if self.cfg.path is None and self.security.path is None:   # autoprueba: sin pantalla de acceso
            then()
            return
        self.open_gate(self.login_flow(), then)

    def lock(self):
        if self.gate is not None or (self.boot is not None and not self.boot.done):
            return
        if not self.security.configured:
            try:
                self.term.write([(tx("no PIN set yet: create one with  security pin"), "warn")])
            except Exception:
                pass
            return
        self.open_gate(self.login_flow(), lambda: None, title=tx("SCREEN LOCKED"))

    def boot_done(self):
        self.paused = False
        self.term.runner.start(self._intro_job(), self.term._finish)
        try:
            if self.voice.enabled:
                self.voice.say(self.nova.boot_text(), 2)
        except Exception:
            pass

    def _intro_job(self):
        self.term.busy = True
        yield from self.term.intro()

    # ---- bucle ----
    def tick(self):
        if not self.paused:
            for step in (self._tick_net, self.stats.update, self.mission.update,
                         lambda: self.auto_log() if random.random() < 0.28 else None,
                         self._tick_events, self._tick_watch):
                try:
                    step()
                except Exception:
                    key = ("tick", traceback.format_exc().splitlines()[-1])
                    if key not in self._err_seen:
                        self._err_seen.add(key)
                        self.errors.append(key)
                        traceback.print_exc()
        try:
            self.root.after(100, self.tick)
        except tk.TclError:
            pass

    def _tick_net(self):
        if self.net.pub_new:
            self.net.pub_new = False
            self.apply_home()

    def _tick_events(self):
        now = time.time()
        if now < self.next_event:
            return
        self.next_event = now + random.uniform(45, 110)
        ix = random.randrange(len(EVENTS))
        lvl, tpl, dtr, narr = EVENTS[ix]
        if self.nova.lang() == "en":
            narr = EVENTS_EN[ix]
        d = dict(ip=rip(), host=random.choice(TARGETS), n=random.randint(1000, 9999), hx=rhex(4))
        self.log(lvl, tx(tpl).format(**d))
        self.mission.trace = max(0, min(99, self.mission.trace + dtr))
        self.sound.play("crit" if lvl == "CRIT" else ("warn" if lvl == "WARN" else "data"), gap=2.0)
        if narr:
            self.nova.narrate("event", prio=1, text=narr.format(**d))

    def _tick_watch(self):
        m, f, now = self.mission, self._flags, time.time()
        if m.trace > 72 and not f["trace_hi"]:
            f["trace_hi"] = True
            self.nova.narrate("trace_high", prio=2)
            self.sound.play("warn3")
        elif m.trace < 50:
            f["trace_hi"] = False
        o = self.net.online
        if f["up"] is not None and o is not None and o != f["up"]:
            self.nova.narrate("uplink_back" if o else "uplink_lost", prio=2)
            self.sound.play("ok" if o else "crit")
        if o is not None:
            f["up"] = o
        if now - f["bat_t"] > 30:
            f["bat_t"] = now
            b = REAL.battery()
            if b and not b[1] and b[0] <= 20:
                if not f["bat"]:
                    f["bat"] = True
                    self.log("WARN", tx("Battery low: %d%%") % b[0])
                    self.nova.narrate("battery_low", prio=2, pct=b[0])
            else:
                f["bat"] = False
        v = self.voice
        if v.err != f["err"]:
            f["err"] = v.err
            if v.err:
                self.log("WARN", tx("Voice: %s") % v.err[:60])
                v.sub_text, v.sub_t = tx("Error de voz: ") + v.err[:90], time.time()
        self.nova.tick()

    def rank_label(self):
        return tx("RANK %s %d XP%s") % (rank_info(self.xp)[1], self.xp, tx("  NOVA ON") if self.voice.enabled else "")

    def add_xp(self, n, why=None):
        if n <= 0:
            return
        old = rank_info(self.xp)[0]
        self.xp += int(n)
        self.cfg.set("xp", self.xp)
        idx, name, _ = rank_info(self.xp)
        if idx > old:
            self.banner(tx("RANK UP"), name, "ok", 3.5, snd="levelup")
            self.log("OK", tx("Rank up: %s") % name)
            self.nova.narrate("rank_up", prio=2, rank=name)

    def note_command(self, cmd):
        now = time.time()
        self.cmd_count += 1
        last, t = self._last_cmd
        quiet = {"help", "clear", "theme", "status", "rank", "perfil", "voz", "voice", "nova", "win", "nexus", "briefing", "contract", "echo"}
        if (cmd != last or now - t > 20) and cmd not in quiet:
            self.add_xp(3)
        self._last_cmd = (cmd, now)
        c = self.contract
        if c and cmd in c["cmds"]:
            c["got"] += 1
            if c["got"] >= c["n"]:
                self.contract = None
                self.add_xp(c["xp"])
                self.banner(tx("CONTRACT COMPLETE"), "+%d XP  ::  %s" % (c["xp"], c["desc"]), "ok", 3.5, snd="levelup")
                self.log("OK", tx("Contract fulfilled: %s") % c["desc"])
                self.nova.narrate("contract", prio=2)

    def toggle_voice(self):
        self.voice.set_enabled(not self.voice.enabled)
        self.log("INFO", tx("Nova voice %s") % ("ON" if self.voice.enabled else "OFF"))
        self.sound.play("voice_on" if self.voice.enabled else "voice_off")
        if self.voice.enabled:
            self.nova.hello()

    def glitch(self, n=10):
        if self.alarm_on:
            return
        self.sound.play("glitch")
        base = T.name
        seq = [random.choice(THEME_ORDER + ["BLOOD"]) for _ in range(n)]

        def step(i=0):
            if self.alarm_on:
                return
            if i >= len(seq):
                T.set(base)
                return
            T.set(seq[i])
            self.root.after(random.randint(40, 95), step, i + 1)
        step()

    def quit(self):
        try:
            self.cfg.save()
            self.voice.shutdown()
            self.sound.shutdown()
        except Exception:
            pass
        self.root.destroy()

    def apply_home(self):
        p = self.net.pub
        if p and p.get("lat") is not None:
            CITIES["HAV"] = (p["lat"], p["lon"], p.get("city") or tx("Home"))
            self.globe.cv["HAV"] = vec(p["lat"], p["lon"])
            self.log("OK", tx("Geolocated home: %s, %s") % (p.get("city", "?"), p.get("country", "?")))

    def auto_log(self):
        lvl, tpl = random.choice(LOG_TEMPLATES)
        cs = random.sample(list(CITIES.values()), 3)
        msg = tx(tpl).format(ip=rip(), ip2=rip(), p=random.choice([22, 443, 3389, 8080]), host=random.choice(TARGETS),
                         city=cs[0][2], city2=cs[1][2], city3=cs[2][2], n=random.randint(10, 9999), hx=rhex(6))
        self.log(lvl, msg)
        if lvl == "CRIT":
            self.mission.trace = min(99, self.mission.trace + random.uniform(0.5, 2))

    def log(self, lvl, msg):
        self.events.append((datetime.datetime.now().strftime("%H:%M:%S"), lvl, msg))
        self.event_count += 1

    # ---- efectos ----
    def banner(self, title, sub, tone="ok", secs=4.0, snd=None):
        try:
            self.banner_w.show(title, sub, tone, secs)
        except Exception:
            pass
        if self.sound.hw:
            self.sound.play(snd or ("granted" if tone == "ok" else "denied"))
        else:
            self.beep([880, 1320] if tone == "ok" else [440, 330])

    def alarm(self, text="INTRUSION DETECTED", sub="COUNTERMEASURES ACTIVE", secs=7):
        if self.alarm_on:
            return
        text, sub = tx(text), tx(sub)
        try:
            self.nova.narrate("burned" if text.startswith(("TRACE", "RASTREO")) else "alarm", prio=2)
        except Exception:
            pass
        self.alarm_on = True
        self.prev_theme = T.name
        T.set("BLOOD")
        self.banner_w.show(text, sub, "bad", secs)
        self.log("CRIT", tx("ALARM: %s") % text)
        if self.sound.hw:
            self.sound.play("alarm")
        else:
            self.beep([900, 600, 900, 600, 900, 600])
        self.root.after(int(secs * 1000), self._end_alarm)

    def _end_alarm(self):
        T.set(self.prev_theme if self.prev_theme in THEMES else "MATRIX")
        self.alarm_on = False
        self.log("OK", tx("Alarm cleared. Systems nominal."))

    def beep(self, freqs):
        if self.muted or self.selftest:
            return

        def play():
            try:
                import winsound
                for f in freqs:
                    winsound.Beep(f, 110)
            except Exception:
                pass
        try:
            import winsound  # noqa
            threading.Thread(target=play, daemon=True).start()
        except ImportError:
            try:
                self.root.bell()
            except tk.TclError:
                pass

    def cycle_theme(self):
        if self.alarm_on:
            return
        i = THEME_ORDER.index(T.name) if T.name in THEME_ORDER else -1
        T.set(THEME_ORDER[(i + 1) % len(THEME_ORDER)])
        self.sound.play("theme")

    def toggle_sound(self):
        on = not self.cfg.get("sound")
        self.cfg.set("sound", on)
        self.log("INFO", tx("Sound %s") % ("ON" if on else "OFF"))
        if on:
            self.sound.play("ok")

    def set_fullscreen(self, v):
        self.fullscreen = v
        self.root.attributes("-fullscreen", v)

    def toggle_fullscreen(self):
        self.set_fullscreen(not self.fullscreen)

    def toggle_matrix_off(self):
        if self.matrix_w.active:
            self.matrix_w.stop()
            return True
        return False

    def on_key(self, e):
        if self.locked:
            return "break"
        if self.boot and not self.boot.done:
            self.boot.finish()
            return
        if self.toggle_matrix_off():
            return "break"
        return self.term.on_key(e)

    def report_error(self, panel):
        key = (panel.__class__.__name__, traceback.format_exc().splitlines()[-1])
        if key not in self._err_seen:
            self._err_seen.add(key)
            self.errors.append(key)
            traceback.print_exc()

    # ---- autoprueba ----
    def _selftest_step(self):
        if not hasattr(self, "_st"):
            self._st = iter(["help", "scan", "trace", "hack", "hash abc", "crack " + md5("abc"), "crack " + md5("x9k2"),
                             "sysinfo", "netstat", "ls", "cat shadow.bak", "decrypt vault.enc", "vpn", "ghost",
                             "theme amber", "status", "lockdown", "clear", "coffee", tx("encrypt hola"), "nikto", "tor", "hostinfo", "rank", "briefing",
                             "win cd", "disks", tx("voz estado")])
            self._st_t0 = time.time()
        if self.term.busy:
            if time.time() - self._st_t0 < 90:
                self.root.after(300, self._selftest_step)
                return
        cmd = next(self._st, None)
        if cmd is None:
            self.root.after(3000, self._selftest_end)
            return
        self.term.run_line(cmd)
        self.root.after(300, self._selftest_step)

    def _selftest_end(self):
        print("SELFTEST ERRORS:", self.errors if self.errors else "none")
        self.root.destroy()


def main():
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    app = App(root, selftest="--selftest" in sys.argv)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    return 1 if (app.errors and app.selftest) else 0


if __name__ == "__main__":
    sys.exit(main())
