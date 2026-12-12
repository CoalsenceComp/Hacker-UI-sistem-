<p align="center"><img src="assets/banner.svg" alt="NEXUS // GHOSTWIRE" width="100%"></p>

<p align="center">
  <img alt="versión" src="https://img.shields.io/badge/versi%C3%B3n-14.0.0-19ff7a?style=flat-square&labelColor=010806">
  <img alt="python" src="https://img.shields.io/badge/python-3-00e5ff?style=flat-square&labelColor=010806">
  <img alt="dependencias" src="https://img.shields.io/badge/dependencias-ninguna%20(solo%20stdlib)-ffd000?style=flat-square&labelColor=010806">
  <img alt="licencia" src="https://img.shields.io/badge/licencia-MIT-d6ffe6?style=flat-square&labelColor=010806">
  <img alt="plataforma" src="https://img.shields.io/badge/plataforma-Windows%20%C2%B7%20Linux%20%C2%B7%20macOS-d6ffe6?style=flat-square&labelColor=010806">
</p>

<p align="center"><a href="README.md">English</a> · <b>Español</b></p>

# NEXUS // GHOSTWIRE

> Una interfaz de escritorio de **"hacker de película"** en **un solo archivo de Python**.
> Paneles animados, una terminal con **más de 320 comandos**, un minijuego de hackeo, una compañera tipo IA que habla (**Nova**),
> sonidos sintetizados, **login con PIN + reconocimiento facial** y una interfaz que cambia entre **inglés y español** con un comando.

**Solo librería estándar de Python. Sin `pip install`. Un único archivo: `hacker_ui.py`.**

<!-- TODO: añade aquí tu demo:  ![demo](assets/demo.gif) -->

> **Es teatro.** Los comandos ofensivos (`hack`, `ddos`, `kerberoast`, `sqlmap`, `aircrack`…) son simulaciones: muestran una salida
> convincente y **no envían nada** a ningún sitio. Solo los comandos marcados como **REAL** leen o miden algo, en local o
> (los de red como `myip`, `ping`, `dns`, `ssl`, `headers`, `cve`, `speedtest`) a través de tu propia conexión a internet.

## Inicio rápido

```bash
python hacker_ui.py            # con internet (paneles NET INTEL / THREAT en vivo)
python hacker_ui.py --offline  # no toca la red; los paneles usan datos de demostración
```

- Necesita **Python 3 con `tkinter`**. Viene en los instaladores de Windows y macOS; en Debian/Ubuntu: `sudo apt install python3-tk`.
- Windows: `py hacker_ui.py`  ·  Linux/macOS: `python3 hacker_ui.py`
- La primera vez te pide crear un **PIN de 5 dígitos** (ver [Login](#login)). Luego escribe `help` en la consola.
- La interfaz arranca en **inglés**. Escribe `lang es` para pasar *todo* (interfaz, salida de comandos y Nova) a español.

## Lo más destacado

| | |
|---|---|
| **Panel en vivo** | Lluvia matrix, volcado hex, vista de crackeo de contraseñas, globo interactivo con arcos de ataque, espectro, radar, mapa de topología, núcleo del sistema, procesos, registro de eventos, misiones y paneles **NET INTEL** y **THREAT FEED** |
| **Nova Ultra (v14)** | **Chat de IA** futurista a pantalla completa (`ultra`, `nova ultra`, `Ctrl+N` o clic en el panel NOVA): orbe animado y ondas de voz, pasos de razonamiento visibles, tarjetas, respuestas rápidas, panel lateral en vivo (actividad cerebral, micrófono, sistema, misión, temporizadores, memoria). **Escríbele o háblale** (reconocimiento de voz de Windows, sin instalar nada) y puede responder en voz alta. Su cerebro es un **motor local, sin API y sin internet**: calcula (palabras, %, raíces, bases, primos), convierte unidades, da la hora de cualquier país, cuenta días hasta fechas, conoce 168 países (capital, población, distancias, rankings, comparar), explica más de 110 temas de seguridad/redes/informática, encuentra y ejecuta cualquier comando de NEXUS, recuerda tu nombre/datos/notas/tareas entre sesiones, pone temporizadores y aprende respuestas que le enseñes. Cuando no sabe algo, lo dice |
| **Globo interactivo (v13)** | 168 países con nombres que aparecen al ampliar, zoom con rueda, arrastrar para girar con inercia, clic para abrir la ficha del país (capital, población, área, hora local, distancia y RTT desde casa), capas, terminador día/noche real y una **vista a pantalla completa con buscador** (`Ctrl+G` o `globe`) |
| **Efectos al pasar el mouse (v13)** | Todos los paneles reaccionan al mouse: luz que recorre el borde, retícula, anillos, ondas al hacer clic y tooltips por zona (procesos, líneas del log, barras del espectro, blips del radar, nodos de red…) |
| **Terminal** | **Más de 320 comandos** en 28 categorías de `help`: herramientas ofensivas simuladas, herramientas de red **REALES** de solo lectura, calculadoras y conversores, utilidades cripto, juegos e información de tu equipo. Autocompletado con Tab, historial, selección con ratón, copiar/pegar |
| **Dos mundos** | `win` pasa al **`cmd` real de Windows**, separado de los comandos de NEXUS. `ssh` abre una shell remota simulada |
| **Nova** | Compañera tipo IA que narra y conversa. Voz opcional (SAPI de Windows, o voces neuronales con `voz instalar`), en **inglés y español** |
| **Sonido** | Sintetizado en Python puro, sin archivos de audio: sonidos de teclado estilo película y de entrada a la consola. Los efectos extra son opcionales |
| **Progreso** | XP, rangos, contratos, el minijuego `breach`, 6 temas (MATRIX, CYBER, AMBER, BLOOD, VAPOR, GHOST) |
| **Login** | PIN de 5 dígitos (PBKDF2) + reconocimiento facial opcional (cámara con OpenCV o Windows Hello), bloqueo tras intentos fallidos, `lock` / `F12` |
| **Idioma** | `lang es` / `lang en` cambia todo el programa, Nova incluida |

## Catálogo de comandos (v12)

Escribe `help` para verlo todo, `help <palabra>` para filtrar y **`Ctrl+↑ / Ctrl+↓`** para saltar entre categorías.

| Categoría | Tipo | Algunos ejemplos |
|---|---|---|
| Herramientas de texto | REAL | `upper` `slug` `camel` `vigenere` `wordfreq` `cowsay` `nato` `binary` |
| Matemáticas y conversión | REAL | `calc` `convert` `base` `stats` `roman` `prime` `factor` `percent` |
| Azar y diversión | REAL | `dice` `coin` `pick` `8ball` `uuid` `joke` `quote` |
| Tiempo | REAL | `timer` `countdown` `cal` `worldclock` `age` `epoch` `weekday` |
| Cripto y codificación | REAL | `sha256` `hmac` `totp` `jwt` `passphrase` `pwcheck` `urlencode` `b32` |
| Calculadoras de red | REAL, sin internet | `ipcalc` `subnet` `ipv6` `portinfo` `httpstatus` `macvendor` `dnsrec` |
| Red team: Active Directory | SIM | `kerberoast` `dcsync` `goldenticket` `mimikatz` `bloodhound` `responder` |
| Ataques web | SIM | `sqlmap` `xsstrike` `ssrf` `xxe` `idor` `jwtforge` `graphql` |
| Inalámbrico y físico | SIM | `aircrack` `deauth` `wpspixie` `evilportal` `rfidclone` `rubberducky` |
| Cloud y DevOps | SIM | `s3scan` `k8sescape` `gitdump` `secretscan` `iamescalate` `imdssteal` |
| Malware y forense | SIM | `memdump` `volatility` `carve` `yara` `sandbox` `pcap` `timeline` |
| Blue team | SIM | `siem` `ids` `edr` `honeynet` `canary` `harden` `backupcheck` |
| OSINT | SIM | `sherlock` `harvester` `maltego` `exif` `breachcheck` `wayback` |
| ICS · IoT · radio | SIM | `modbus` `adsb` `ais` `sdr` `lora` `canbus` `powergrid` |
| Economía cripto | SIM | `wallettrace` `mixer` `hashrate` `flashloan` `rugscan` |
| IA y modelos | SIM | `deepfake` `voiceprint` `promptinject` `adversarial` `llmfuzz` |
| Sistema y juguetes | SIM | `nexfetch` `overclock` `quantum` `reactor` `warp` `wormhole` |
| + categorías anteriores | SIM / REAL | `hack` `scan` `nmap` `trace` `ddos` `sqli` `wifi` · `myip` `ping` `dns` `ssl` `cve` `speedtest` · `breach` `rank` `briefing` |

Los comandos simulados dan **valores distintos en cada ejecución** (IPs, usuarios, hashes, tiempos, resultados). Los de red team
suben el *trace* de tu misión, bajan tu sigilo, dan XP y lanzan arcos en el globo.

## Login

- **Primera vez:** crea un **PIN de 5 dígitos** → añade opcionalmente **reconocimiento facial** → elige cómo quieres entrar.
- **Métodos:** `PIN`, `CARA` (con PIN de respaldo) o `PIN + CARA`. Cámbialo cuando quieras con `security method`.
- **Motores de reconocimiento facial**
  - **Cámara (OpenCV):** se registra y verifica dentro de la app. Ejecuta `security face install` una vez y luego `security face enroll`.
  - **Windows Hello:** la verificación se delega en Windows.
- **Bloqueo:** 5 PIN incorrectos → 30 s de bloqueo, luego 60 s, 120 s… hasta 10 min (se mantiene al reiniciar).
- El PIN solo se guarda como un hash **PBKDF2-HMAC-SHA256** con sal (200 000 iteraciones) en `~/.nexus_security.json`. Se rechazan PIN débiles (`00000`, `12345`…).

| Comando | Qué hace |
|---|---|
| `security` | Muestra tu configuración de acceso |
| `security method pin\|face\|both` | Elige cómo inicias sesión |
| `security pin` | Cambia el PIN |
| `security face enroll\|remove\|install` | Añade / quita el reconocimiento facial, instala el módulo OpenCV |
| `security wipe` | Borra la configuración de acceso |
| `lock` / **F12** | Bloquea la pantalla |

> ⚠️ **Límites honestos.** Es una barrera de interfaz, no un control de acceso real: quien pueda editar el script o borrar
> `~/.nexus_security.json` la salta (y esa es también la vía de recuperación si olvidas el PIN). Un PIN de 5 dígitos tiene poca
> entropía. La comparación facial con OpenCV **no tiene prueba de vida**, así que una foto podría engañarla. Windows Hello puede
> aceptar huella o PIN de Windows según tu hardware.

## Teclas

| Tecla | Acción | Tecla | Acción |
|---|---|---|---|
| `F1` | Ayuda | `F7` | Voz de Nova on/off |
| `F2` | Siguiente tema | `F8` | Efecto matrix |
| `F3` | Alarma falsa | `F9` | Sonido on/off |
| `F4` | Lanzar intrusión | `F11` | Pantalla completa |
| `F5` | Minijuego `breach` | `F12` | **Bloquear pantalla** |
| `F6` | Alternar cmd real de Windows | `Ctrl+↑/↓` | Saltar entre categorías de `help` |
| `Ctrl+G` | Globo a pantalla completa + buscador | `Ctrl+N` | **Nova Ultra** (chat de IA, texto + voz) |
| `Ctrl+Espacio` | (dentro de Nova Ultra) micrófono sí/no | `Ctrl+L` | (dentro de Nova Ultra) limpiar chat |

`Ctrl+Inicio/Fin` van al principio/final de la consola, `RePág/AvPág` desplazan, `Ctrl+C` copia la selección (o aborta un comando), `Ctrl+V` pega.

## Prueba esto

```text
ultra          nova ultra     ultra mic      ultra web on
help           scan           hack           kerberoast
calc (2+3)^4   totp <secreto> ipcalc 10.1.2.3/20   timer 1m30s café
theme amber    sound on       voice on       lang es
security       lock           win            ssh
```

## Notas por plataforma

| Función | Windows | Linux / macOS |
|---|---|---|
| Panel, terminal, todos los comandos, login (PIN) | ✅ | ✅ |
| Modo `cmd` real (`win`) | ✅ | no aplica |
| Sonidos de teclado / consola | ✅ (`winsound`) | macOS con `afplay`; Linux sin sonido |
| Voz de Nova | ✅ SAPI; voces neuronales con `voice install` (internet una vez) | solo texto |
| Login facial | Cámara con OpenCV o Windows Hello | Cámara con OpenCV |

## Añade tu propio comando

Los comandos simulados se definen con datos, así que uno nuevo son pocas líneas. En `hacker_ui.py`, junto a las demás llamadas `S(...)`:

```python
S("micmd", "web", "descripción de una línea para help",
  "Sondeando {tgt} como {user}",                      # cabecera (se teclea)
  ["~escaneando {n2} endpoints", "+{n} problemas", "!El puerto {port} está abierto"],   # pasos
  [">Resultado", "=Puntuación|{pct}%", "·arreglo: {?parchear|restringir|desactivar} esto"],  # salida
  kind="red")                                          # red | blue | osint | ics | fun | sys
```

Prefijos de los pasos: `~` barra de progreso · `+` ok · `!` aviso · `-` error · `·` detalle tenue · sin prefijo = línea tecleada.
En la salida existen además `>` título y filas `=Clave|Valor`. Marcadores: `{tgt} {ip} {user} {host} {hex32} {pw} {n} {pct} {port} {cve}…`
y `{?a|b|c}` elige una alternativa al azar. Para el español, añade los textos en inglés a `TRANS_ES`.
Categorías: `ad web wifi cloud mal blue osint ics coin ai sys`.

## Nova Ultra (v14)

```text
ultra                 abre el chat de IA a pantalla completa (Esc cierra, Ctrl+N alterna)
ultra mic             comprueba el reconocimiento de voz: motor + idiomas instalados
ultra web on|off      búsqueda online opcional (Wikipedia pública, sin clave, marcada [WEB])
ultra memory|forget   muestra o borra lo que Nova recuerda
```

Cosas que decirle (español o inglés, te sigue): `cuánto es doce por siete`, `15% de 240`, `convierte 10 km a millas`,
`hora en Japón`, `días para navidad`, `distancia entre Cuba y Japón`, `top 5 países más poblados`, `qué es el phishing`,
`ejecuta scan 10.0.0.5`, `cómo puedo crackear una contraseña`, `recuerda que mi gato se llama Luna`, `tarea: comprar café`, `temporizador 5 minutos`,
`cuando diga marco responde polo`, `genera contraseña de 20`, `sha256 de "hola"`, `morse de SOS`, `elige entre pizza o sushi`.

**La entrada de voz** usa el reconocedor integrado de Windows (`System.Speech`) vía PowerShell, así que no se instala nada. Necesita un reconocedor
para tu idioma (Configuración → Hora e idioma → Idioma → añade el idioma → *Reconocimiento de voz*); `ultra mic` muestra cuáles tienes.
En otros sistemas usa el paquete opcional `speech_recognition` si está instalado; escribir siempre funciona.
Modos: **1×** (una frase por clic) o **AUTO** (manos libres); el micrófono se silencia mientras Nova habla.

> Nota honesta: Nova Ultra **no** es un modelo de lenguaje neuronal. Es reglas + búsqueda + cálculo + memoria, hecha para sentirse lista dentro de lo que sabe y admitir lo que no sabe. Por dentro está estructurada para poder enchufarle un modelo/API real en el futuro.

## Historial de versiones

- **v14** – **Nova Ultra**: chat de IA futurista a pantalla completa con texto **y voz**, razonamiento visible, tarjetas, panel lateral, memoria persistente, temporizadores, ejecución de comandos dentro del chat y un cerebro local sin API (cálculo, unidades, hora, 168 países, 110+ temas, buscador de comandos, «enséñame»). Nuevo: `ultra`, `nova ultra`, `Ctrl+N`, `ultra mic|web|memory|forget`.
- **v13** – **Renovación de interfaz**: efectos dinámicos al pasar el mouse en todos los paneles, teclas del pie clicables, globo orbital rehecho (168 países en ES/EN, zoom, arrastre, fichas, capas, día/noche real) y vista ampliada con buscador (`Ctrl+G`, `globe`, `globe list|info|near|dist|regions`). Los datos de países son aproximados y sin conexión.
- **v12** – **+200 comandos**: 71 herramientas REALES sin red (calculadora, conversores de unidades y bases, TOTP, decodificador JWT, ipcalc/subnet, temporizadores, calendarios, analizador de contraseñas…) y 129 simuladas (Active Directory, web, inalámbrico/físico, cloud/DevOps, malware y forense, blue team, OSINT, ICS/radio, economía cripto, seguridad de IA, juguetes de sistema). Totalmente traducido (`lang es`).
- **v11.5** – Pantalla de login: PIN de 5 dígitos + reconocimiento facial opcional (cámara o Windows Hello), `security`, `lock`, F12; salto rápido entre categorías en la consola (`Ctrl+↑/↓`).
- **v11** – Inglés por defecto; `lang es` traduce todo, incluida Nova.
- **v10** – Sonidos sintetizados (teclado + efectos) y voz neuronal bilingüe para Nova.
- **v9** – Modo `cmd` real de Windows, SSH simulado, chat/voz de Nova, XP y contratos, copiar/pegar.
- **v8** – Paneles NET INTEL / THREAT, minijuego `breach`, muchos más comandos.

## Estado y límites conocidos

Desarrollado y probado con arneses simulados. **El registro por cámara, Windows Hello, la reproducción de audio y (v14) el reconocimiento de voz del micrófono no se han
verificado en hardware real con Windows**: por favor [abre un issue](../../issues) si algo falla. La voz neuronal y la instalación del módulo facial necesitan internet una vez.

## Contribuir

Se agradecen ideas de comandos nuevos, traducciones, temas y reportes de errores: abre un issue o un pull request.
Mantén los comandos simulados inofensivos: solo deben imprimir texto, nunca tocar la red ni el sistema.

## Licencia

[MIT](LICENSE)

## Aviso

Para entretenimiento y demostraciones. Nada de esto ataca, escanea ni vulnera nada. No lo uses para hacerte pasar por herramientas de seguridad reales.
