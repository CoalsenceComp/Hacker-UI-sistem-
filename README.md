<p align="center"><img src="assets/banner.svg" alt="NEXUS // GHOSTWIRE" width="100%"></p>

<p align="center">
  <img alt="version" src="https://img.shields.io/badge/version-14.0.0-19ff7a?style=flat-square&labelColor=010806">
  <img alt="python" src="https://img.shields.io/badge/python-3-00e5ff?style=flat-square&labelColor=010806">
  <img alt="dependencies" src="https://img.shields.io/badge/dependencies-none%20(stdlib%20only)-ffd000?style=flat-square&labelColor=010806">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-d6ffe6?style=flat-square&labelColor=010806">
  <img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%C2%B7%20Linux%20%C2%B7%20macOS-d6ffe6?style=flat-square&labelColor=010806">
</p>

<p align="center"><b>English</b> · <a href="README.es.md">Español</a></p>

# NEXUS // GHOSTWIRE

> A cinematic **"movie hacker" desktop interface** in a **single Python file**.
> Animated panels, a terminal with **320+ commands**, a hacking mini-game, a talking AI-style companion (**Nova**),
> synthesized sounds, a **PIN + face login**, and a UI that switches between **English and Spanish** with one command.

**Pure Python standard library. No `pip install`. One file: `hacker_ui.py`.**

<!-- TODO: add your demo here:  ![demo](assets/demo.gif) -->

> **It is theater.** The offensive commands (`hack`, `ddos`, `kerberoast`, `sqlmap`, `aircrack`…) are simulations: they print
> convincing output and **send nothing anywhere**. Only commands marked **REAL** read or measure something, locally or
> (for the network ones such as `myip`, `ping`, `dns`, `ssl`, `headers`, `cve`, `speedtest`) through your own internet connection.

## Quick start

```bash
python hacker_ui.py            # with internet (live NET INTEL / THREAT panels)
python hacker_ui.py --offline  # never touches the network; panels use demo data
```

- Needs **Python 3 with `tkinter`**. It ships with the standard Windows and macOS installers; on Debian/Ubuntu: `sudo apt install python3-tk`.
- Windows: `py hacker_ui.py`  ·  Linux/macOS: `python3 hacker_ui.py`
- First launch asks you to create a **5-digit PIN** (see [Login](#login)). Then type `help` in the console.
- The interface starts in **English**. Type `lang es` to switch *everything* (UI, command output, Nova) to Spanish.

## Highlights

| | |
|---|---|
| **Live dashboard** | Matrix rain, hex dump, password-cracker view, interactive globe with attack arcs, spectrum, radar, topology map, system core, processes, log feed, missions, **NET INTEL** and **THREAT FEED** panels |
| **Nova Ultra (v14)** | A full-screen, futuristic **AI chat** (`ultra`, `nova ultra`, `Ctrl+N`, or click the NOVA panel): animated orb and waveform, visible reasoning steps, cards, quick-reply chips, a live side panel (brain activity, mic, system, mission, timers, memory). **Type or talk** to it (Windows speech recognition, no install) and it can answer aloud. Its brain is a **local engine, no API and no internet**: it calculates (words, %, roots, bases, primes), converts units, tells the time in any country, counts days to dates, knows 168 countries (capital, population, distances, rankings, compare), explains 110+ security/network/computing topics, finds and runs any of the NEXUS commands, remembers your name/facts/notes/tasks between sessions, sets timers, and can learn answers you teach it. When it doesn't know, it says so |
| **Interactive globe (v13)** | 168 countries with names that appear as you zoom, wheel zoom, drag-to-rotate with inertia, click for a country card (capital, population, area, local time, distance and RTT from home), layer toggles, real day/night terminator, and a **full-window view with country search** (`Ctrl+G` or `globe`) |
| **Hover effects (v13)** | Every panel reacts to the mouse: border chase light, crosshair, rings, click ripples and per-zone tooltips (processes, log lines, spectrum bars, radar blips, network nodes…) |
| **Terminal** | **320+ commands** in 28 `help` categories: simulated offensive tools, **REAL** read-only network tools, calculators and converters, crypto utilities, games, info about your machine. Tab completion, history, mouse selection, copy/paste |
| **Two worlds** | `win` switches to the **real Windows `cmd`**, kept separate from NEXUS commands. `ssh` opens a simulated remote shell |
| **Nova** | AI-style companion that narrates and chats. Optional voice (Windows SAPI, or neural voices via `voice install`), **English and Spanish** |
| **Sound** | Synthesized in pure Python, no audio files: movie-style typing sounds and console entry. Extra effects are opt-in |
| **Progress** | XP, ranks, contracts, the `breach` mini-game, 6 themes (MATRIX, CYBER, AMBER, BLOOD, VAPOR, GHOST) |
| **Login** | 5-digit PIN (PBKDF2) + optional face recognition (OpenCV camera or Windows Hello), lockout after failed attempts, `lock` / `F12` |
| **Language** | `lang es` / `lang en` switches the whole program, including Nova |

## Command catalog (v12)

Run `help` to see everything, `help <word>` to filter, and **`Ctrl+↑ / Ctrl+↓`** to jump between categories.

| Category | Type | A few examples |
|---|---|---|
| Text tools | REAL | `upper` `slug` `camel` `vigenere` `wordfreq` `cowsay` `nato` `binary` |
| Math & convert | REAL | `calc` `convert` `base` `stats` `roman` `prime` `factor` `percent` |
| Random & fun | REAL | `dice` `coin` `pick` `8ball` `uuid` `joke` `quote` |
| Time | REAL | `timer` `countdown` `cal` `worldclock` `age` `epoch` `weekday` |
| Crypto & encoding | REAL | `sha256` `hmac` `totp` `jwt` `passphrase` `pwcheck` `urlencode` `b32` |
| Network calculators | REAL, offline | `ipcalc` `subnet` `ipv6` `portinfo` `httpstatus` `macvendor` `dnsrec` |
| Red team: Active Directory | SIM | `kerberoast` `dcsync` `goldenticket` `mimikatz` `bloodhound` `responder` |
| Web attacks | SIM | `sqlmap` `xsstrike` `ssrf` `xxe` `idor` `jwtforge` `graphql` |
| Wireless & physical | SIM | `aircrack` `deauth` `wpspixie` `evilportal` `rfidclone` `rubberducky` |
| Cloud & DevOps | SIM | `s3scan` `k8sescape` `gitdump` `secretscan` `iamescalate` `imdssteal` |
| Malware & forensics | SIM | `memdump` `volatility` `carve` `yara` `sandbox` `pcap` `timeline` |
| Blue team | SIM | `siem` `ids` `edr` `honeynet` `canary` `harden` `backupcheck` |
| OSINT | SIM | `sherlock` `harvester` `maltego` `exif` `breachcheck` `wayback` |
| ICS · IoT · radio | SIM | `modbus` `adsb` `ais` `sdr` `lora` `canbus` `powergrid` |
| Crypto economy | SIM | `wallettrace` `mixer` `hashrate` `flashloan` `rugscan` |
| AI & models | SIM | `deepfake` `voiceprint` `promptinject` `adversarial` `llmfuzz` |
| System & toys | SIM | `nexfetch` `overclock` `quantum` `reactor` `warp` `wormhole` |
| + earlier categories | SIM / REAL | `hack` `scan` `nmap` `trace` `ddos` `sqli` `wifi` · `myip` `ping` `dns` `ssl` `cve` `speedtest` · `breach` `rank` `briefing` |

Simulated commands produce **different values on every run** (IPs, users, hashes, timings, outcomes). Red-team commands
raise the *trace* of your mission, lower your stealth, give XP and fire arcs on the globe.

## Login

- **First run:** create a **5-digit PIN** → optionally add **face recognition** → choose how to log in.
- **Methods:** `PIN`, `FACE` (PIN as fallback) or `PIN + FACE`. Change it any time with `security method`.
- **Face recognition engines**
  - **Camera (OpenCV):** enrolled and verified inside the app. Run `security face install` once, then `security face enroll`.
  - **Windows Hello:** the verification is delegated to Windows.
- **Lockout:** 5 wrong PINs → 30 s lock, then 60 s, 120 s … up to 10 min (persists across restarts).
- The PIN is stored only as a salted **PBKDF2-HMAC-SHA256** hash (200 000 iterations) in `~/.nexus_security.json`. Weak PINs (`00000`, `12345`…) are rejected.

| Command | What it does |
|---|---|
| `security` | Show your login setup |
| `security method pin\|face\|both` | Choose how you log in |
| `security pin` | Change the PIN |
| `security face enroll\|remove\|install` | Add / remove face recognition, install the OpenCV module |
| `security wipe` | Delete the login setup |
| `lock` / **F12** | Lock the screen |

> ⚠️ **Honest limits.** This is a UI gate, not real access control: anyone who can edit the script or delete
> `~/.nexus_security.json` bypasses it (that is also the recovery path if you forget the PIN). A 5-digit PIN has low
> entropy. OpenCV matching has **no liveness check**, so a photo may fool it. Windows Hello may accept a fingerprint or
> Windows PIN depending on your hardware.

## Keys

| Key | Action | Key | Action |
|---|---|---|---|
| `F1` | Help | `F7` | Nova voice on/off |
| `F2` | Next theme | `F8` | Matrix effect |
| `F3` | Fake alarm | `F9` | Sound on/off |
| `F4` | Launch intrusion | `F11` | Fullscreen |
| `F5` | `breach` mini-game | `F12` | **Lock screen** |
| `F6` | Toggle real Windows cmd | `Ctrl+↑/↓` | Jump between `help` categories |
| `Ctrl+G` | Full-window globe + country search | `Ctrl+N` | **Nova Ultra** (AI chat, text + voice) |
| `Ctrl+Space` | (inside Nova Ultra) microphone on/off | `Ctrl+L` | (inside Nova Ultra) clear chat |

`Ctrl+Home/End` jump to the top/bottom of the console, `PgUp/PgDn` scroll, `Ctrl+C` copies a selection (or aborts a command), `Ctrl+V` pastes.

## Try these

```text
ultra          nova ultra     ultra mic      ultra web on
help           scan           hack           kerberoast
calc (2+3)^4   totp <secret>  ipcalc 10.1.2.3/20   timer 1m30s coffee
theme amber    sound on       voice on       lang es
security       lock           win            ssh
```

## Platform notes

| Feature | Windows | Linux / macOS |
|---|---|---|
| Dashboard, terminal, all commands, login (PIN) | ✅ | ✅ |
| Real `cmd` mode (`win`) | ✅ | n/a |
| Typing / console sounds | ✅ (`winsound`) | macOS via `afplay`; Linux silent |
| Nova voice | ✅ SAPI; neural voices with `voice install` (needs internet once) | text only |
| Face login | OpenCV camera or Windows Hello | OpenCV camera |

## Add your own command

Simulated commands are defined by data, so a new one takes a few lines. In `hacker_ui.py`, next to the other `S(...)` calls:

```python
S("mycmd", "web", "one-line description for help",
  "Probing {tgt} as {user}",                          # header (typed out)
  ["~scanning {n2} endpoints", "+Found {n} issues", "!Port {port} is open"],   # steps
  [">Result", "=Score|{pct}%", "·fix: {?patch|restrict|disable} it"],           # output
  kind="red")                                          # red | blue | osint | ics | fun | sys
```

Step prefixes: `~` progress bar · `+` ok · `!` warning · `-` error · `·` dim detail · none = typed line.
Output prefixes add `>` heading and `=Key|Value` rows. Placeholders: `{tgt} {ip} {user} {host} {hex32} {pw} {n} {pct} {port} {cve}…`
and `{?a|b|c}` picks a random alternative. For Spanish, add the English strings to `TRANS_ES`.
Categories are `ad web wifi cloud mal blue osint ics coin ai sys`.

## Nova Ultra (v14)

```text
ultra                 open the full-screen AI chat (Esc closes, Ctrl+N toggles)
ultra mic             check speech recognition: backend + installed languages
ultra web on|off      optional online lookup (public Wikipedia, no key, marked [WEB])
ultra memory|forget   show or wipe what Nova remembers
```

Things to say (English or Spanish, it follows you): `what is twelve times seven`, `15% of 240`, `convert 10 km to miles`,
`time in Japan`, `days until christmas`, `distance between Cuba and Japan`, `top 5 most populated countries`, `what is phishing`,
`run scan 10.0.0.5`, `how do I crack a password`, `remember that my cat is Luna`, `todo: buy coffee`, `timer 5 minutes`,
`when I say marco answer polo`, `generate password 20`, `sha256 of "hello"`, `morse of SOS`, `choose between pizza or sushi`.

**Voice input** uses the Windows built-in recognizer (`System.Speech`) through PowerShell, so nothing extra is installed. It needs a speech
recognizer for your language (Settings → Time & language → Language → add the language → *Speech recognition*); `ultra mic` shows which
ones you have. On other systems it uses the optional `speech_recognition` package if installed; typing always works.
Modes: **1×** (one phrase per click) or **AUTO** (hands-free); the mic is muted while Nova speaks.

> Honest note: Nova Ultra is **not** a neural language model. It is rules + retrieval + computation + memory, built to feel smart inside what it knows and to admit what it doesn't. The internals are structured so a real model/API can be plugged in later.

## Version history

- **v14** – **Nova Ultra**: full-screen futuristic AI chat with text **and voice**, visible reasoning, cards, side panel, persistent memory, timers, command execution inside the chat, and a local no-API brain (math, units, time, 168 countries, 110+ topics, command finder, teach-me). New: `ultra`, `nova ultra`, `Ctrl+N`, `ultra mic|web|memory|forget`.
- **v13** – **Interface overhaul**: dynamic hover effects on every panel, clickable footer keys, a rebuilt orbital globe (168 countries in EN/ES, zoom, drag, country cards, layers, real day/night) with a full-window searchable view (`Ctrl+G`, `globe`, `globe list|info|near|dist|regions`). Country data is approximate and offline.
- **v12** – **+200 commands**: 71 REAL offline tools (calculator, unit/base converters, TOTP, JWT decoder, ipcalc/subnet, timers, calendars, password checker…) and 129 simulated ones (Active Directory, web, wireless/physical, cloud/DevOps, malware & forensics, blue team, OSINT, ICS/radio, crypto economy, AI security, system toys). Fully translated (`lang es`).
- **v11.5** – Login screen: 5-digit PIN + optional face recognition (camera or Windows Hello), `security`, `lock`, F12; fast category jumping in the console (`Ctrl+↑/↓`).
- **v11** – English by default; `lang es` translates everything, Nova included.
- **v10** – Synthesized sounds (typing + effects) and a bilingual neural voice for Nova.
- **v9** – Real Windows `cmd` mode, simulated SSH, Nova chat/voice, XP and contracts, copy/paste.
- **v8** – NET INTEL / THREAT panels, `breach` mini-game, many more commands.

## Status & known limits

Developed and tested with simulated (stubbed) harnesses. **Camera enrollment, Windows Hello, audio playback and (v14) microphone speech recognition have not been
verified on real Windows hardware**: please [open an issue](../../issues) if something misbehaves. Voice and face-module installs need internet once.

## Contributing

Ideas for new commands, translations, themes and bug reports are welcome: open an issue or a pull request.
Please keep simulated commands harmless: they must print output only, never touch the network or the system.

## License

[MIT](LICENSE)

## Demo

![NEXUS GHOSTWIRE Demo](assets/demo.gif)

## Disclaimer

For entertainment and demos. Nothing here attacks, scans or breaks into anything. Do not use it to impersonate real security tooling.
