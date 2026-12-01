# Ducky Studio v4.0 — by `0xPascal0`

A no-nonsense terminal studio to build, preview, and sanity-check DuckyScript payloads before plugging a microcontroller into a live machine and watching it type into the wrong window.

Runs natively on **macOS**, **Windows**, and **Linux** using nothing more than Python 3's standard library.

---

### Release History (The Honest Version)
- **v2 – v3.0**: Scrapped before ever seeing GitHub. Mostly because I kept forgetting to upload them, and partly because they deserved to stay buried on a local drive.
- **v4.0 (First Public Release)**: Rebuilt from the ground up with an interactive step-by-step builder, OS-aware command translation, a dry-run simulator, and actual error checking.

---

### The Problem It Solves
Writing raw DuckyScript blindfolded usually ends with a missing `DELAY` after `GUI r`, an OS timing hiccup, and your payload proudly pasting terminal commands into a Discord chat. Ducky Studio lets you describe actions in plain English, inspects the timing math, and shows you what every line will actually trigger on the target OS.

---

### Features
- **Interactive Payload Builder**: Stack actions one step at a time (`open chrome`, `go to privacy`, `send email to ...`, `wait 2s`, `loop 3 : ...`) without memorizing keycode syntax.
- **180+ Plain-English Commands**: Supports 80+ apps, 30+ sites, direct system settings URIs, `mailto:` email drafting/sending, shell & PowerShell runners, file ops, media keys, and fuzzy typo suggestions.
- **Cross-Platform Target Toggle**: Switch between `WIN`, `MAC`, and `LINUX` on the fly—launchers, modifier keys (`CTRL` vs `GUI`), and fullscreen shortcuts adapt automatically.
- **Dry-Run Simulator (`Explain`)**: Reads any `.txt` or `.dd` payload and translates every instruction into plain English so you can audit Windows scripts directly from macOS or Linux.
- **Linter, Auto-Fix & Speed Scaler**: Flags unknown commands, missing startup delays, and tight launcher timings—with one-key auto-repair (`f`) and a global delay multiplier (`s`) for slower hardware.
- **Text-to-Ducky & Presets**: Convert multi-line text or local files into `STRING` / `STRINGLN` blocks, or start from built-in diagnostic templates.
- **Zero Dependencies**: Pure Python 3. No virtual environments, no `pip install`, no bloat.

---

### Quick Start

```bash
python3 ducky_tool.py


Type `help` ( or `help email`, `help settings`, `help browser`, `help shell`, `help keys`, `help system` ) inside the builder to explore all commands, or chain multiple steps on one line separated by ;.
Notice

Intended strictly for authorized testing, personal workflow automation, and educational diagnostics on systems you own or have explicit permission to use.
