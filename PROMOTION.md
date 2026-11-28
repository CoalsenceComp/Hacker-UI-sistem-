# Promotion kit: ready-to-paste posts

Replace `[LINK]` with your repo URL and attach the demo GIF/video. Read each community's self-promotion rules first and
post at a good local hour (weekday mornings in US/EU work best). **Don't post the same text everywhere on the same day**:
space them out and answer every comment. Never buy stars/likes: it gets accounts and repos flagged.

Key message to repeat: *it's a simulation for fun, nothing attacks anything, no dependencies, single file.*

---

## 1. Reddit: r/Python  (flair: **Showcase**)

**Title:** `I built a movie-style hacker interface in a single Python file (tkinter only, zero dependencies)`

**Body:**
```
NEXUS // GHOSTWIRE is a cinematic "movie hacker" desktop UI: animated panels (matrix rain, globe, radar, hex dump,
topology map) plus a terminal with 320+ commands.

What's in it:
- Pure stdlib: tkinter + a few standard modules. Run `python hacker_ui.py`, no pip install.
- 71 REAL offline utilities (calculator, unit/base converters, TOTP, JWT decoder, ipcalc/subnet, timers...) and 200+ SIMULATED
  hacking commands (Active Directory, web, cloud, forensics, OSINT, ICS...). The simulated ones print convincing output
  but send nothing anywhere.
- Sounds are synthesized in Python (no audio files): typing + console sounds.
- Login screen with a 5-digit PIN (PBKDF2) and optional face recognition (OpenCV or Windows Hello).
- Nova, an AI-style companion with optional voice; whole UI switches between English and Spanish.
- A `win` mode that drops to the real Windows cmd, kept separate from the fake commands.

Honest notes: it's theater, the login is a UI gate (not real security), and camera/Hello/audio are only tested with
stubs so far; I'd love feedback from real Windows machines.

Repo: [LINK]
Happy to answer questions about the tkinter tricks (canvas panels, threaded commands via generators, synth sounds).
```

## 2. Reddit: r/tkinter

**Title:** `Pushing tkinter to the limit: a full "movie hacker" UI in one file (canvas panels, generators as commands, synthesized sound)`

**Body:**
```
I wanted to see how far plain tkinter can go. Result: animated Canvas panels (globe, radar, matrix rain), a terminal
widget with history/completion/selection, commands written as Python generators so long-running output never freezes the
UI, background threads that talk to Tk only through a queue, and a full-window login overlay with an on-screen keypad.

No third-party packages. [LINK]
Tips I learned the hard way (overlays with place + lift, avoiding attribute-name clashes with tk.Misc, etc.) are in the
code; ask me anything.
```

## 3. Hacker News

**Title:** `Show HN: A movie-style hacker interface in one Python file (stdlib only)`

**First comment (post it yourself right after submitting):**
```
Author here. I built this for fun: a cinematic hacker UI with animated panels and a terminal with 320+ commands. About 70
are real offline utilities (calculator, TOTP, ipcalc...); the rest are simulations that print plausible output and send
nothing anywhere. Single file, tkinter only, `python hacker_ui.py`.

Things I enjoyed building: commands as generators (so long outputs animate without blocking), sounds synthesized with the
stdlib, and a PIN/face login overlay. Known limits: the login is a UI gate (not real access control), and camera/Windows
Hello/audio paths have only been tested with stubs. Feedback welcome, especially from real Windows setups.
```

## 4. X / Twitter (thread)

```
1/ I built a movie-style hacker interface in ONE Python file.
tkinter only. Zero dependencies. 320+ commands. 🧵 [GIF]

2/ Animated panels: matrix rain, rotating globe, radar, hex dump, network map...

3/ Terminal with 71 real offline tools (calc, TOTP, JWT decoder, ipcalc) + 200+ fake-but-convincing hacking commands. The simulated ones send nothing anywhere.

4/ New: login with a 5-digit PIN + optional face recognition. Lock it any time with F12.

5/ Nova, an AI-style companion, can talk to you in English or Spanish. `lang es` flips the whole UI.

6/ Try it: python hacker_ui.py
Code + demo: [LINK]
Feedback and command ideas welcome ⭐
```

## 5. LinkedIn (short)

```
Weekend project that grew: a movie-style hacker interface written in a single Python file, with no dependencies.
Animated dashboards, 320+ commands (71 real offline utilities, the rest simulated for fun), PIN + face login and a bilingual
AI-style companion. A great playground for learning tkinter, threading with queues, and UI state machines. [LINK]
```

## 6. Spanish: Reddit / Telegram / Discord / foros

**Título:** `Hice una interfaz de hacker de película en un solo archivo de Python (solo tkinter, sin dependencias)`

```
NEXUS // GHOSTWIRE: paneles animados (lluvia matrix, globo, radar, hexdump) y una terminal con más de 320 comandos.
- Solo librería estándar: python hacker_ui.py y listo.
- 71 herramientas REALES sin internet (calculadora, TOTP, decodificador JWT, ipcalc...) y más de 200 comandos SIMULADOS de
  hacking que no envían nada a ningún sitio.
- Sonidos sintetizados en Python, login con PIN + reconocimiento facial opcional, y Nova, una compañera tipo IA con voz.
- Toda la interfaz cambia entre inglés y español con `lang es`.
Es teatro: no ataca nada. Probado con simulaciones; me vendrían bien opiniones de gente con Windows real. [ENLACE]
```

---

## Checklist before posting
- [ ] LICENSE added with your name, social preview uploaded (Settings → Social preview)
- [ ] README shows the demo GIF at the top; topics and description filled in
- [ ] Release `v12.0.0` published with the notes from `RELEASE_v12.0.0.md`
- [ ] You're ready to reply to comments in the first 2 hours (this decides how far a post goes)
- [ ] Space posts out: one community per day
