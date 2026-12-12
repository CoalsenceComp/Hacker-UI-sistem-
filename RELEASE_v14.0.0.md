# v14.0.0 — Nova Ultra

Nova gets a full-screen mode: a futuristic AI-chat interface you can **type to or talk to**, backed by a **local brain that needs no API, no token and no internet**.

## What's new

**Nova Ultra interface** — `ultra` · `nova ultra` · `Ctrl+N` · click the NOVA panel
- Animated orb that reacts to listening / thinking / speaking, live waveform and a particle network
- **Visible reasoning**: each answer shows the language, the intent it chose (with confidence) and what it used
- Cards (country data, comparisons, system, memory, briefing), quick-reply chips, streamed typing
- Side panel: brain activity (top candidate skills), mic and voice levels, CPU/RAM, mission target & trace, timers, memory
- NEXUS commands run **inside the chat** and their output is captured (commands that need the full terminal close Nova Ultra first)
- Header toggles: MIC · mic mode (1× / AUTO) · SPK · THINK · WEB · language · clear · close

**Talk to her** — Windows speech recognition through PowerShell (`System.Speech`), nothing to install
- Push-to-talk style (1×) or hands-free (AUTO); the mic is muted while Nova speaks
- Spoken answers through the existing Nova voice (SAPI / neural)
- `ultra mic` lists installed recognizers; falls back to the optional `speech_recognition` package elsewhere; typing always works

**A brain that is actually useful (offline)**
- Math in words or symbols (`twelve times seven`, `15% of 240`, `sqrt`, factorial, primes, gcd/lcm, bases, roman numerals) with a safe AST evaluator
- 100+ unit conversions, time in any country, days until a date or holiday, timers & reminders
- 168 countries: capital, population, area, distances, nearby countries, compare, rankings, open on the globe
- 110+ knowledge topics (security, networking, computing, AI, history) in English and Spanish, with typo tolerance
- Finds, explains and runs NEXUS commands (`how do I crack a password`, `run scan 10.0.0.5`, `scna` → did you mean scan?)
- Memory across sessions: name, facts, notes, tasks, birthday, and answers you teach (`when I say marco answer polo`)
- Follow-ups (`and its capital?`, `times 3`), confirmations, safety refusal for real people/accounts, honest "I don't know"
- Utilities: password generator & strength, hashes, base64, morse, Caesar/ROT13, dice, coin, decisions, riddles
- Optional `ultra web on`: public Wikipedia lookup (no key), clearly marked `[WEB]`

## Honest limits
- Not a neural language model: it is rules + retrieval + computation + memory. It will not improvise beyond what it knows.
- Tested in simulation only (fake-tkinter harness, mocked microphone and Wikipedia). **Not yet verified on real Windows**: the window rendering, microphone/speech recognition (needs a recognizer for your language), audio output, and the optional online lookup.
- Country data and local times are approximate.

Upgrade: replace `hacker_ui.py`. Your settings and the new `~/.nexus_nova_ultra.json` memory file are created automatically.
