import difflib
import getpass
import os
import re
from urllib.parse import quote, quote_plus

if os.name == "nt":
    os.system("")

P = "\033[95m"
C = "\033[96m"
G = "\033[92m"
R = "\033[91m"
Y = "\033[93m"
B = "\033[1m"
D = "\033[90m"
W = "\033[0m"

GRAD = [
    "\033[38;5;93m",
    "\033[38;5;99m",
    "\033[38;5;105m",
    "\033[38;5;111m",
    "\033[38;5;81m",
    "\033[38;5;51m",
]

BANNER_LINES = [
    " ██████╗ ██╗  ██╗██████╗  █████╗ ███████╗ ██████╗ █████╗ ██╗      ██████╗ ",
    "██╔═████╗╚██╗██╔╝██╔══██╗██╔══██╗██╔════╝██╔════╝██╔══██╗██║     ██╔═████╗",
    "██║██╔██║ ╚███╔╝ ██████╔╝███████║███████╗██║     ███████║██║     ██║██╔██║",
    "████╔╝██║ ██╔██╗ ██╔═══╝ ██╔══██║╚════██║██║     ██╔══██║██║     ████╔╝██║",
    "╚██████╔╝██╔╝ ██╗██║     ██║  ██║███████║╚██████╗██║  ██║███████╗╚██████╔╝",
    " ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝ ╚═════╝╚═╝  ╚═╝╚══════╝ ╚═════╝ ",
]

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def get_pc_user() -> str:
    try:
        return getpass.getuser()
    except Exception:
        return os.environ.get("USER") or os.environ.get("USERNAME") or "user"


PC_USER = get_pc_user()
MODIFIERS = {"CTRL", "ALT", "SHIFT", "GUI"}

VALID_CMDS = {
    "REM", "ID", "DUCKY_LANG", "DEFAULT_DELAY", "DEFAULTDELAY", "DELAY",
    "STRING", "STRINGLN", "STRINGDELAY", "STRING_DELAY", "ALTCHAR", "ALTSTRING",
    "HOLD", "RELEASE", "WINDOWS", "GUI", "ENTER", "CTRL", "CONTROL", "ALT",
    "SHIFT", "TAB", "SPACE", "UP", "DOWN", "LEFT", "RIGHT", "UPARROW",
    "DOWNARROW", "LEFTARROW", "RIGHTARROW", "CAPSLOCK", "NUMLOCK", "SCROLLOCK",
    "ESC", "ESCAPE", "BACKSPACE", "DELETE", "DEL", "INSERT", "HOME", "END",
    "PAGEUP", "PAGEDOWN", "PRINTSCREEN", "SYSRQ", "MENU", "APP", "PAUSE",
    "BREAK", "REPEAT", "MEDIA", "VOLUMEUP", "VOLUMEDOWN", "MUTE",
    "PLAYPAUSE", "NEXTTRACK", "PREVTRACK", "STOP",
    "CTRL-ALT", "CTRL-SHIFT", "ALT-SHIFT", "GUI-SHIFT", "CTRL-GUI", "ALT-GUI",
    "CTRL-ALT-SHIFT", "CTRL-GUI-SHIFT",
    *(f"F{i}" for i in range(1, 13)),
}

SETTINGS_MAP = {
    ("privacy", "privacy settings"): ("ms-settings:privacy", "x-apple.systempreferences:com.apple.preference.security?Privacy", "gnome-control-center privacy"),
    ("camera", "webcam"): ("ms-settings:privacy-webcam", "x-apple.systempreferences:com.apple.preference.security?Privacy_Camera", "gnome-control-center privacy"),
    ("microphone", "mic"): ("ms-settings:privacy-microphone", "x-apple.systempreferences:com.apple.preference.security?Privacy_Microphone", "gnome-control-center privacy"),
    ("location",): ("ms-settings:privacy-location", "x-apple.systempreferences:com.apple.preference.security?Privacy_LocationServices", "gnome-control-center privacy"),
    ("notifications",): ("ms-settings:notifications", "x-apple.systempreferences:com.apple.preference.notifications", "gnome-control-center notifications"),
    ("windows update", "update", "updates"): ("ms-settings:windowsupdate", "x-apple.systempreferences:com.apple.preferences.softwareupdate", "update-manager"),
    ("check updates",): ("ms-settings:windowsupdate-action", "x-apple.systempreferences:com.apple.preferences.softwareupdate", "update-manager"),
    ("defender", "windows defender", "security"): ("ms-settings:windowsdefender", "x-apple.systempreferences:com.apple.preference.security", "gnome-control-center privacy"),
    ("bluetooth",): ("ms-settings:bluetooth", "x-apple.systempreferences:com.apple.preferences.Bluetooth", "gnome-control-center bluetooth"),
    ("wifi", "wi-fi", "wireless"): ("ms-settings:network-wifi", "x-apple.systempreferences:com.apple.preference.network", "gnome-control-center wifi"),
    ("ethernet",): ("ms-settings:network-ethernet", "x-apple.systempreferences:com.apple.preference.network", "gnome-control-center network"),
    ("network", "internet"): ("ms-settings:network-status", "x-apple.systempreferences:com.apple.preference.network", "gnome-control-center network"),
    ("vpn",): ("ms-settings:network-vpn", "x-apple.systempreferences:com.apple.preference.network", "gnome-control-center network"),
    ("proxy",): ("ms-settings:network-proxy", "x-apple.systempreferences:com.apple.preference.network", "gnome-control-center network"),
    ("airplane", "airplane mode"): ("ms-settings:network-airplanemode", "x-apple.systempreferences:com.apple.preference.network", "gnome-control-center network"),
    ("display", "screen", "monitor"): ("ms-settings:display", "x-apple.systempreferences:com.apple.preference.displays", "gnome-control-center display"),
    ("sound", "audio"): ("ms-settings:sound", "x-apple.systempreferences:com.apple.preference.sound", "gnome-control-center sound"),
    ("battery", "power"): ("ms-settings:batterysaver", "x-apple.systempreferences:com.apple.preference.battery", "gnome-control-center power"),
    ("storage", "disk space"): ("ms-settings:storagesense", "x-apple.systempreferences:com.apple.settings.Storage", "gnome-disks"),
    ("apps", "installed apps"): ("ms-settings:appsfeatures", "x-apple.systempreferences:com.apple.preference.general", "gnome-control-center applications"),
    ("startup", "startup apps"): ("ms-settings:startupapps", "x-apple.systempreferences:com.apple.LoginItems-Settings.extension", "gnome-session-properties"),
    ("default apps",): ("ms-settings:defaultapps", "x-apple.systempreferences:com.apple.preference.general", "gnome-control-center default-apps"),
    ("wallpaper", "background"): ("ms-settings:personalization-background", "x-apple.systempreferences:com.apple.preference.desktopscreeneffect", "gnome-control-center background"),
    ("colors", "theme", "appearance"): ("ms-settings:colors", "x-apple.systempreferences:com.apple.preference.general", "gnome-control-center appearance"),
    ("taskbar", "dock"): ("ms-settings:taskbar", "x-apple.systempreferences:com.apple.preference.dock", "gnome-control-center ubuntu"),
    ("clipboard",): ("ms-settings:clipboard", "x-apple.systempreferences:com.apple.preference.general", "gnome-control-center"),
    ("about", "pc info"): ("ms-settings:about", "x-apple.systempreferences:com.apple.SystemProfiler.AboutExtension", "gnome-control-center info-overview"),
    ("accounts", "user accounts", "users"): ("ms-settings:yourinfo", "x-apple.systempreferences:com.apple.preferences.users", "gnome-control-center user-accounts"),
    ("signin", "sign in", "password settings"): ("ms-settings:signinoptions", "x-apple.systempreferences:com.apple.preferences.users", "gnome-control-center user-accounts"),
    ("time", "date", "date and time"): ("ms-settings:dateandtime", "x-apple.systempreferences:com.apple.preference.datetime", "gnome-control-center datetime"),
    ("language", "region"): ("ms-settings:regionlanguage", "x-apple.systempreferences:com.apple.Localization", "gnome-control-center region"),
    ("printers", "scanners"): ("ms-settings:printers", "x-apple.systempreferences:com.apple.preference.printfax", "gnome-control-center printers"),
    ("mouse", "touchpad", "trackpad"): ("ms-settings:mousetouchpad", "x-apple.systempreferences:com.apple.preference.trackpad", "gnome-control-center mouse"),
    ("keyboard",): ("ms-settings:easeofaccess-keyboard", "x-apple.systempreferences:com.apple.preference.keyboard", "gnome-control-center keyboard"),
    ("developers", "developer mode"): ("ms-settings:developers", "x-apple.systempreferences:com.apple.preference.security", "gnome-control-center"),
    ("activation",): ("ms-settings:activation", "x-apple.systempreferences:com.apple.SystemProfiler.AboutExtension", "gnome-control-center info-overview"),
    ("recovery", "reset pc"): ("ms-settings:recovery", "x-apple.systempreferences:com.apple.Transfer-Reset-Settings.extension", "gnome-control-center"),
    ("sharing", "airdrop"): ("ms-settings:crossdevice", "x-apple.systempreferences:com.apple.preferences.sharing", "gnome-control-center sharing"),
    ("icloud", "apple id"): ("ms-settings:yourinfo", "x-apple.systempreferences:com.apple.preferences.AppleIDPrefPane", "gnome-control-center online-accounts"),
    ("accessibility",): ("ms-settings:easeofaccess-display", "x-apple.systempreferences:com.apple.preference.universalaccess", "gnome-control-center universal-access"),
}

APP_MAP = {
    ("notepad", "editor", "text edit", "textedit"): ("run", {"win": "notepad", "mac": "TextEdit", "linux": "gedit"}, 600),
    ("notepad++", "npp"): ("start", {"win": "Notepad++", "mac": "TextEdit", "linux": "notepadqq"}, 800),
    ("wordpad",): ("run", {"win": "write"}, 700),
    ("calculator", "calc"): ("run", {"win": "calc", "mac": "Calculator", "linux": "gnome-calculator"}, 600),
    ("paint", "draw"): ("run", {"win": "mspaint", "mac": "Preview", "linux": "gimp"}, 700),
    ("preview",): ("start", {"win": "Photos", "mac": "Preview", "linux": "evince"}, 700),
    ("snipping tool",): ("run", {"win": "snippingtool", "mac": "Screenshot", "linux": "gnome-screenshot"}, 700),
    ("cmd", "command prompt"): ("run", {"win": "cmd", "mac": "Terminal", "linux": "x-terminal-emulator"}, 700),
    ("terminal", "wt"): ("run", {"win": "wt", "mac": "Terminal", "linux": "x-terminal-emulator"}, 800),
    ("iterm", "iterm2"): ("start", {"win": "wt", "mac": "iTerm", "linux": "x-terminal-emulator"}, 800),
    ("warp",): ("start", {"win": "Warp", "mac": "Warp", "linux": "warp-terminal"}, 900),
    ("powershell", "ps"): ("run", {"win": "powershell -NoP", "mac": "Terminal", "linux": "x-terminal-emulator"}, 800),
    ("wsl",): ("run", {"win": "wsl"}, 900),
    ("task manager", "taskmgr", "activity monitor"): ("run", {"win": "taskmgr", "mac": "Activity Monitor", "linux": "gnome-system-monitor"}, 800),
    ("disk utility",): ("start", {"win": "diskmgmt.msc", "mac": "Disk Utility", "linux": "gnome-disks"}, 800),
    ("control panel",): ("run", {"win": "control", "mac": "System Settings", "linux": "gnome-control-center"}, 700),
    ("settings", "system settings", "system preferences"): ("run", {"win": "ms-settings:", "mac": "System Settings", "linux": "gnome-control-center"}, 800),
    ("device manager",): ("run", {"win": "devmgmt.msc"}, 800),
    ("disk management",): ("run", {"win": "diskmgmt.msc", "mac": "Disk Utility", "linux": "gnome-disks"}, 800),
    ("registry", "regedit"): ("run", {"win": "regedit"}, 900),
    ("services",): ("run", {"win": "services.msc"}, 800),
    ("event viewer", "console"): ("run", {"win": "eventvwr", "mac": "Console", "linux": "gnome-logs"}, 800),
    ("msinfo", "system information"): ("run", {"win": "msinfo32", "mac": "System Information"}, 800),
    ("resmon", "resource monitor"): ("run", {"win": "resmon", "mac": "Activity Monitor", "linux": "gnome-system-monitor"}, 800),
    ("dxdiag",): ("run", {"win": "dxdiag"}, 900),
    ("firewall",): ("run", {"win": "wf.msc"}, 800),
    ("network connections",): ("run", {"win": "ncpa.cpl"}, 800),
    ("programs", "appwiz"): ("run", {"win": "appwiz.cpl"}, 800),
    ("osk", "on screen keyboard"): ("run", {"win": "osk"}, 700),
    ("file explorer", "explorer", "files", "finder"): ("run", {"win": "explorer", "mac": "Finder", "linux": "nautilus"}, 700),
    ("chrome", "google chrome"): ("run", {"win": "chrome", "mac": "Google Chrome", "linux": "google-chrome"}, 1000),
    ("firefox",): ("run", {"win": "firefox", "mac": "Firefox", "linux": "firefox"}, 1000),
    ("edge", "msedge"): ("run", {"win": "msedge", "mac": "Microsoft Edge", "linux": "microsoft-edge"}, 1000),
    ("brave",): ("start", {"win": "Brave", "mac": "Brave Browser", "linux": "brave-browser"}, 1000),
    ("arc",): ("start", {"win": "Arc", "mac": "Arc", "linux": "firefox"}, 1000),
    ("opera gx",): ("start", {"win": "Opera GX", "mac": "Opera GX", "linux": "opera"}, 1100),
    ("opera",): ("start", {"win": "Opera", "mac": "Opera", "linux": "opera"}, 1000),
    ("safari",): ("start", {"win": "Safari", "mac": "Safari", "linux": "firefox"}, 1000),
    ("tor", "tor browser"): ("start", {"win": "Tor Browser", "mac": "Tor Browser", "linux": "torbrowser-launcher"}, 1500),
    ("mail", "apple mail", "thunderbird"): ("start", {"win": "Outlook", "mac": "Mail", "linux": "thunderbird"}, 1000),
    ("messages", "imessage"): ("start", {"win": "Phone Link", "mac": "Messages", "linux": "telegram-desktop"}, 1000),
    ("facetime",): ("start", {"win": "Camera", "mac": "FaceTime", "linux": "cheese"}, 1000),
    ("notes", "apple notes", "sticky notes"): ("start", {"win": "Sticky Notes", "mac": "Notes", "linux": "gedit"}, 800),
    ("reminders",): ("start", {"win": "Microsoft To Do", "mac": "Reminders", "linux": "gnome-todo"}, 800),
    ("pages",): ("start", {"win": "winword", "mac": "Pages", "linux": "libreoffice --writer"}, 1200),
    ("numbers",): ("start", {"win": "excel", "mac": "Numbers", "linux": "libreoffice --calc"}, 1200),
    ("keynote",): ("start", {"win": "powerpnt", "mac": "Keynote", "linux": "libreoffice --impress"}, 1200),
    ("apple music", "music"): ("start", {"win": "Apple Music", "mac": "Music", "linux": "rhythmbox"}, 1200),
    ("word", "winword"): ("run", {"win": "winword", "mac": "Microsoft Word", "linux": "libreoffice --writer"}, 1200),
    ("excel",): ("run", {"win": "excel", "mac": "Microsoft Excel", "linux": "libreoffice --calc"}, 1200),
    ("powerpoint", "ppt"): ("run", {"win": "powerpnt", "mac": "Microsoft PowerPoint", "linux": "libreoffice --impress"}, 1200),
    ("outlook",): ("run", {"win": "outlook", "mac": "Microsoft Outlook", "linux": "thunderbird"}, 1200),
    ("onenote",): ("start", {"win": "OneNote", "mac": "Microsoft OneNote", "linux": "obsidian"}, 1200),
    ("teams",): ("start", {"win": "Microsoft Teams", "mac": "Microsoft Teams", "linux": "teams"}, 1500),
    ("notion",): ("start", {"win": "Notion", "mac": "Notion", "linux": "notion"}, 1200),
    ("obsidian",): ("start", {"win": "Obsidian", "mac": "Obsidian", "linux": "obsidian"}, 1200),
    ("libreoffice",): ("start", {"win": "LibreOffice", "mac": "LibreOffice", "linux": "libreoffice"}, 1200),
    ("vscode", "vs code", "code"): ("start", {"win": "Visual Studio Code", "mac": "Visual Studio Code", "linux": "code"}, 1200),
    ("cursor",): ("start", {"win": "Cursor", "mac": "Cursor", "linux": "cursor"}, 1200),
    ("xcode",): ("start", {"win": "Visual Studio", "mac": "Xcode", "linux": "code"}, 1600),
    ("pycharm",): ("start", {"win": "PyCharm", "mac": "PyCharm", "linux": "pycharm"}, 1500),
    ("intellij",): ("start", {"win": "IntelliJ IDEA", "mac": "IntelliJ IDEA", "linux": "idea"}, 1500),
    ("sublime", "sublime text"): ("start", {"win": "Sublime Text", "mac": "Sublime Text", "linux": "subl"}, 1000),
    ("git bash",): ("start", {"win": "Git Bash", "mac": "Terminal", "linux": "x-terminal-emulator"}, 900),
    ("docker",): ("start", {"win": "Docker Desktop", "mac": "Docker", "linux": "docker"}, 1500),
    ("virtualbox", "vbox"): ("start", {"win": "Oracle VM VirtualBox", "mac": "VirtualBox", "linux": "virtualbox"}, 1200),
    ("wireshark",): ("start", {"win": "Wireshark", "mac": "Wireshark", "linux": "wireshark"}, 1200),
    ("kicad",): ("start", {"win": "KiCad", "mac": "KiCad", "linux": "kicad"}, 1400),
    ("arduino", "arduino ide"): ("start", {"win": "Arduino IDE", "mac": "Arduino IDE", "linux": "arduino"}, 1400),
    ("freecad",): ("start", {"win": "FreeCAD", "mac": "FreeCAD", "linux": "freecad"}, 1400),
    ("blender",): ("start", {"win": "Blender", "mac": "Blender", "linux": "blender"}, 1500),
    ("photoshop",): ("start", {"win": "Adobe Photoshop", "mac": "Adobe Photoshop", "linux": "gimp"}, 1800),
    ("gimp",): ("start", {"win": "GIMP", "mac": "GIMP", "linux": "gimp"}, 1300),
    ("obs", "obs studio"): ("start", {"win": "OBS Studio", "mac": "OBS", "linux": "obs"}, 1400),
    ("vlc", "media player"): ("start", {"win": "VLC media player", "mac": "VLC", "linux": "vlc"}, 1000),
    ("audacity",): ("start", {"win": "Audacity", "mac": "Audacity", "linux": "audacity"}, 1100),
    ("spotify",): ("start", {"win": "Spotify", "mac": "Spotify", "linux": "spotify"}, 1400),
    ("discord",): ("start", {"win": "Discord", "mac": "Discord", "linux": "discord"}, 1400),
    ("telegram",): ("start", {"win": "Telegram Desktop", "mac": "Telegram", "linux": "telegram-desktop"}, 1200),
    ("whatsapp",): ("start", {"win": "WhatsApp", "mac": "WhatsApp", "linux": "whatsapp"}, 1200),
    ("zoom",): ("start", {"win": "Zoom", "mac": "zoom.us", "linux": "zoom"}, 1200),
    ("slack",): ("start", {"win": "Slack", "mac": "Slack", "linux": "slack"}, 1200),
    ("steam",): ("start", {"win": "Steam", "mac": "Steam", "linux": "steam"}, 1500),
    ("epic games", "epic"): ("start", {"win": "Epic Games Launcher", "mac": "Epic Games Launcher", "linux": "heroic"}, 1500),
    ("minecraft",): ("start", {"win": "Minecraft Launcher", "mac": "Minecraft", "linux": "minecraft-launcher"}, 1500),
    ("roblox",): ("start", {"win": "Roblox Player", "mac": "Roblox", "linux": "roblox"}, 1500),
    ("app store", "store", "microsoft store"): ("start", {"win": "Microsoft Store", "mac": "App Store", "linux": "gnome-software"}, 1200),
    ("photos",): ("start", {"win": "Photos", "mac": "Photos", "linux": "eog"}, 900),
    ("calendar",): ("start", {"win": "Calendar", "mac": "Calendar", "linux": "gnome-calendar"}, 900),
    ("clock",): ("start", {"win": "Clock", "mac": "Clock", "linux": "gnome-clocks"}, 800),
    ("filezilla",): ("start", {"win": "FileZilla", "mac": "FileZilla", "linux": "filezilla"}, 1000),
    ("putty",): ("start", {"win": "PuTTY", "mac": "Terminal", "linux": "putty"}, 900),
}

SITE_MAP = {
    "youtube": ("https://www.youtube.com", "https://www.youtube.com/results?search_query="),
    "google": ("https://www.google.com", "https://www.google.com/search?q="),
    "gmail": ("https://mail.google.com", "https://mail.google.com/mail/u/0/#search/"),
    "drive": ("https://drive.google.com", None),
    "docs": ("https://docs.google.com", None),
    "sheets": ("https://sheets.google.com", None),
    "maps": ("https://maps.google.com", "https://www.google.com/maps/search/"),
    "translate": ("https://translate.google.com", "https://translate.google.com/?sl=auto&tl=en&text="),
    "github": ("https://www.github.com", "https://github.com/search?q="),
    "reddit": ("https://www.reddit.com", "https://www.reddit.com/search/?q="),
    "twitter": ("https://twitter.com", "https://twitter.com/search?q="),
    "x": ("https://x.com", "https://x.com/search?q="),
    "twitch": ("https://www.twitch.tv", "https://www.twitch.tv/search?term="),
    "wikipedia": ("https://www.wikipedia.org", "https://en.wikipedia.org/w/index.php?search="),
    "wiki": ("https://www.wikipedia.org", "https://en.wikipedia.org/w/index.php?search="),
    "amazon": ("https://www.amazon.com", "https://www.amazon.com/s?k="),
    "netflix": ("https://www.netflix.com", "https://www.netflix.com/search?q="),
    "prime video": ("https://www.primevideo.com", None),
    "disney+": ("https://www.disneyplus.com", None),
    "instagram": ("https://www.instagram.com", None),
    "tiktok": ("https://www.tiktok.com", "https://www.tiktok.com/search?q="),
    "facebook": ("https://www.facebook.com", None),
    "linkedin": ("https://www.linkedin.com", None),
    "whatsapp web": ("https://web.whatsapp.com", None),
    "telegram web": ("https://web.telegram.org", None),
    "discord web": ("https://discord.com/app", None),
    "spotify web": ("https://open.spotify.com", "https://open.spotify.com/search/"),
    "chatgpt": ("https://chatgpt.com", None),
    "claude": ("https://claude.ai", None),
    "gemini": ("https://gemini.google.com", None),
    "duckduckgo": ("https://duckduckgo.com", "https://duckduckgo.com/?q="),
    "stackoverflow": ("https://stackoverflow.com", "https://stackoverflow.com/search?q="),
    "pastebin": ("https://pastebin.com", None),
    "speedtest": ("https://www.speedtest.net", None),
}

FOLDER_MAP = {
    "desktop": ("%USERPROFILE%\\Desktop", "~/Desktop", "~/Desktop"),
    "downloads": ("%USERPROFILE%\\Downloads", "~/Downloads", "~/Downloads"),
    "documents": ("%USERPROFILE%\\Documents", "~/Documents", "~/Documents"),
    "pictures": ("%USERPROFILE%\\Pictures", "~/Pictures", "~/Pictures"),
    "movies": ("%USERPROFILE%\\Videos", "~/Movies", "~/Videos"),
    "music folder": ("%USERPROFILE%\\Music", "~/Music", "~/Music"),
    "applications": ("shell:AppsFolder", "/Applications", "/usr/share/applications"),
    "temp": ("%TEMP%", "/tmp", "/tmp"),
    "home": ("%USERPROFILE%", "~", "~"),
    "appdata": ("%APPDATA%", "~/Library/Application Support", "~/.config"),
    "startup": ("shell:startup", "~/Library/LaunchAgents", "~/.config/autostart"),
}

KEY_ALIASES = {
    "win": "GUI",
    "windows": "GUI",
    "cmd": "GUI",
    "command": "GUI",
    "super": "GUI",
    "meta": "GUI",
    "ctrl": "CTRL",
    "control": "CTRL",
    "alt": "ALT",
    "opt": "ALT",
    "option": "ALT",
    "shift": "SHIFT",
    "enter": "ENTER",
    "return": "ENTER",
    "esc": "ESC",
    "escape": "ESC",
    "space": "SPACE",
    "spacebar": "SPACE",
    "tab": "TAB",
    "del": "DELETE",
    "delete": "DELETE",
    "back": "BACKSPACE",
    "backspace": "BACKSPACE",
    "up": "UP",
    "down": "DOWN",
    "left": "LEFT",
    "right": "RIGHT",
    "home": "HOME",
    "end": "END",
    "pageup": "PAGEUP",
    "pagedown": "PAGEDOWN",
    "pgup": "PAGEUP",
    "pgdn": "PAGEDOWN",
    "insert": "INSERT",
    "capslock": "CAPSLOCK",
    "numlock": "NUMLOCK",
    "printscreen": "PRINTSCREEN",
    "menu": "MENU",
}

PRESETS = [
    ("System Info Dump", "Show OS and hardware overview", ["sysinfo"]),
    ("Network Config", "Inspect active IP and interfaces", ["show ip"]),
    ("Wi-Fi Profiles", "List saved wireless profiles", ["wifi profiles"]),
    ("Open Privacy Settings", "Jump directly to OS privacy settings", ["settings privacy"]),
    ("Notepad / TextEdit Hello", "Open text editor and type a message", ["open notepad", "write Hello from 0xPascal0!"]),
    ("Desktop Popup Alert", "Display a native OS dialog box", ['popup "Hello from 0xPascal0!"']),
    ("Rickroll", "Open classic video in browser", ["rickroll"]),
    ("Fake Windows Update", "Fullscreen simulated update screen", ["fake update"]),
    ("BSOD Prank", "Fullscreen simulated blue screen", ["bsod"]),
    ("Lock Screen", "Immediately lock the workstation", ["lock"]),
]

KNOWN_KEYWORDS = [
    "open", "open spotlight", "open start", "open run", "open emoji", "spotlight",
    "go to", "settings", "send email to", "draft email to", "new email", "reply",
    "write", "write!", "writeln", "altstring", "typefile", "copy text",
    "wait", "delay", "default delay", "press", "hold", "release", "repeat", "loop",
    "cmd", "cmd!", "ps", "terminal", "run", "download", "open folder",
    "create folder", "create file", "delete file", "list files", "cd", "cat",
    "zip", "unzip", "git status", "git pull", "git push", "git clone", "git commit",
    "python", "pip install", "npm", "ssh",
    "speak", "notify", "popup", "alert", "beep", "dark mode", "empty trash",
    "search", "youtube", "google", "wiki", "maps", "translate",
    "new tab", "close tab", "reopen tab", "next tab", "prev tab", "tab 1",
    "address bar", "refresh", "hard refresh", "incognito", "fullscreen",
    "extensions", "chrome extensions", "firefox addons", "devtools", "console",
    "history", "downloads", "bookmark", "find on page", "scroll up", "scroll down",
    "zoom in", "zoom out", "zoom reset", "back", "forward", "reader mode",
    "copy", "paste", "paste plain", "cut", "select all", "save", "save as",
    "find", "replace", "bold", "italic", "underline", "comment line",
    "duplicate line", "delete line", "select line", "delete 5 chars",
    "clipboard history", "close", "quit app", "hide app", "force quit",
    "switch window", "task view", "desktop", "minimize", "maximize",
    "snap left", "snap right", "new desktop", "next desktop", "prev desktop",
    "screenshot", "snip", "record screen", "lock", "sleep", "hibernate",
    "logout", "restart", "shutdown", "cancel shutdown",
    "set volume", "volume up", "volume down", "mute", "unmute",
    "brightness up", "brightness down", "play", "pause", "next track", "prev track",
    "sysinfo", "show ip", "public ip", "wifi profiles", "whoami", "hostname",
    "processes", "netstat", "ping", "nslookup", "tracert", "curl", "flush dns",
    "uptime", "env", "drives", "date", "lang", "id", "rem", "raw",
]

OS_LIST = ["win", "mac", "linux"]
BOX_WIDTH = 74


def visible_len(text: str) -> int:
    return len(ANSI_RE.sub("", text))


def draw_box(title: str, lines: list[str], color: str = P, width: int = BOX_WIDTH):
    title_len = visible_len(title)
    inner_w = max(width - 2, max((visible_len(l) for l in lines), default=0) + 2, title_len + 6)
    if title:
        top_fill = inner_w - title_len - 3
        print(f"{color}╭─ {B}{W}{title}{W} {color}{'─' * top_fill}╮{W}")
    else:
        print(f"{color}╭{'─' * inner_w}╮{W}")
    for line in lines:
        pad = inner_w - visible_len(line) - 2
        print(f"{color}│{W} {line}{' ' * max(0, pad)} {color}│{W}")
    print(f"{color}╰{'─' * inner_w}╯{W}")


def print_banner(target_os: str):
    os.system("clear" if os.name != "nt" else "cls")
    print()
    for i, line in enumerate(BANNER_LINES):
        print(f"{GRAD[i]}{line}{W}")
    status = (
        f"{B}{C}DUCKY STUDIO{W}   {D}│{W}   "
        f"TARGET: {Y}{B}{target_os.upper()}{W}   {D}│{W}   "
        f"{D}v4.0{W}   {D}│{W}   "
        f"{P}by 0xPascal0{W}"
    )
    print()
    draw_box("", [status], color=D, width=BOX_WIDTH)


def word_in(text: str, word: str) -> bool:
    return re.search(rf"\b{re.escape(word)}\b", text) is not None


def strip_quotes(text: str) -> str:
    t = text.strip()
    if len(t) >= 2 and t[0] == t[-1] and t[0] in {"'", '"'}:
        return t[1:-1]
    return t


def esc_dq(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def esc_sq(text: str) -> str:
    return text.replace("'", "''")


def mod_key(target_os: str) -> str:
    return "GUI" if target_os == "mac" else "CTRL"


def fullscreen_key(target_os: str) -> str:
    return "CTRL-GUI f\n" if target_os == "mac" else "F11\n"


def launch_app(target_os: str, mode: str, app_name: str, delay_time: int) -> str:
    if target_os == "mac":
        return f"GUI SPACE\nDELAY 500\nSTRING {app_name}\nDELAY 400\nENTER\nDELAY {delay_time}\n"
    if target_os == "linux":
        if mode == "run":
            return f"ALT F2\nDELAY 500\nSTRING {app_name}\nENTER\nDELAY {delay_time}\n"
        return f"GUI\nDELAY 500\nSTRING {app_name}\nDELAY 400\nENTER\nDELAY {delay_time}\n"
    if mode == "run":
        return f"GUI r\nDELAY 500\nSTRING {app_name}\nENTER\nDELAY {delay_time}\n"
    return f"GUI\nDELAY 600\nSTRING {app_name}\nDELAY 600\nENTER\nDELAY {delay_time}\n"


def open_url(target_os: str, url: str) -> str:
    if target_os == "mac":
        return f'GUI SPACE\nDELAY 500\nSTRING Terminal\nDELAY 400\nENTER\nDELAY 800\nSTRING open "{url}"\nENTER\n'
    if target_os == "linux":
        return f'CTRL-ALT t\nDELAY 800\nSTRING xdg-open "{url}"\nENTER\n'
    return f"GUI r\nDELAY 500\nSTRING {url}\nENTER\n"


def open_setting(target_os: str, uris: tuple[str, str, str]) -> str:
    win_uri, mac_uri, linux_cmd = uris
    if target_os == "mac":
        return open_url(target_os, mac_uri) + "DELAY 900\n"
    if target_os == "linux":
        return launch_app(target_os, "run", linux_cmd, 900)
    return f"GUI r\nDELAY 500\nSTRING {win_uri}\nENTER\nDELAY 900\n"


def run_shell(target_os: str, win_cmd: str, mac_cmd: str, linux_cmd: str, powershell: bool = False, close: bool = False) -> str:
    if target_os == "mac":
        suffix = " && exit" if close else ""
        return f"GUI SPACE\nDELAY 500\nSTRING Terminal\nDELAY 400\nENTER\nDELAY 800\nSTRING {mac_cmd}{suffix}\nENTER\n"
    if target_os == "linux":
        suffix = " && exit" if close else ""
        return f"CTRL-ALT t\nDELAY 800\nSTRING {linux_cmd}{suffix}\nENTER\n"
    if powershell:
        flag = "-Command" if close else "-NoExit -Command"
        return f"GUI r\nDELAY 500\nSTRING powershell -NoP {flag} {win_cmd}\nENTER\n"
    flag = "/c" if close else "/k"
    return f"GUI r\nDELAY 500\nSTRING cmd {flag} {win_cmd}\nENTER\n"


def parse_wait_ms(raw_val: str, is_wait_word: bool) -> int:
    val_str = raw_val.lower().strip()
    if val_str.endswith("ms"):
        return max(50, int(float(val_str[:-2])))
    if val_str.endswith("s"):
        return max(50, int(float(val_str[:-1]) * 1000))
    num = float(val_str)
    if is_wait_word and num <= 60:
        return max(50, int(num * 1000))
    return max(50, int(num))


def format_press(keys_str: str) -> str:
    tokens = re.split(r"[\s+]+", keys_str.strip())
    mods = []
    keys = []
    for t in tokens:
        if not t:
            continue
        low = t.lower()
        mapped = KEY_ALIASES.get(low)
        if mapped in MODIFIERS and not keys:
            if mapped not in mods:
                mods.append(mapped)
        elif mapped:
            keys.append(mapped)
        elif re.fullmatch(r"f(?:[1-9]|1[0-2])", low):
            keys.append(low.upper())
        elif len(t) == 1:
            keys.append(low)
        else:
            keys.append(t.upper())
    if mods and keys:
        return f"{'-'.join(mods)} {' '.join(keys)}"
    if mods:
        return "-".join(mods)
    return " ".join(keys)


def match_setting(text: str):
    clean = re.sub(r"^(?:go\s+to|open|show|settings?|system\s+settings?)\s+", "", text.strip(), flags=re.IGNORECASE)
    clean = re.sub(r"\s+settings?$", "", clean, flags=re.IGNORECASE).strip().lower()
    best = None
    best_len = 0
    for aliases, uris in SETTINGS_MAP.items():
        for alias in aliases:
            if (clean == alias or word_in(clean, alias)) and len(alias) > best_len:
                best = uris
                best_len = len(alias)
    return best


def match_app_or_site(p: str):
    best = None
    best_len = 0
    for site_key, (base_url, _) in SITE_MAP.items():
        if word_in(p, site_key) and len(site_key) > best_len:
            best = ("site", base_url, site_key)
            best_len = len(site_key)
    for aliases, entry in APP_MAP.items():
        for alias in aliases:
            if word_in(p, alias) and len(alias) > best_len:
                best = ("app", entry, aliases)
                best_len = len(alias)
    return best


def resolve_file(raw_path: str) -> str | None:
    candidates = [
        os.path.abspath(os.path.expanduser(raw_path)),
        os.path.abspath(raw_path),
        os.path.abspath(os.path.join("payloads", raw_path)),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def parse_email_intent(s: str, target_os: str) -> str | None:
    m = re.match(
        r"^(send|draft|compose|write|email)\s+(?:(?:an?|the)\s+)?(?:e-?mail\s+)?(?:to\s+)?([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})(.*)$",
        s,
        flags=re.IGNORECASE,
    )
    if not m:
        return None
    verb = m.group(1).lower()
    addr = m.group(2).strip()
    rest = m.group(3).strip()

    subject = ""
    body = ""
    m_subj = re.search(r'\bsubject\s+(?:"([^"]*)"|\'([^\']*)\'|([^\s]+))', rest, flags=re.IGNORECASE)
    if m_subj:
        subject = m_subj.group(1) or m_subj.group(2) or m_subj.group(3) or ""
        rest = (rest[:m_subj.start()] + " " + rest[m_subj.end():]).strip()

    m_body = re.search(r'(?:with|body|saying|message|text)\s+(.+)$', rest, flags=re.IGNORECASE)
    if m_body:
        body = strip_quotes(m_body.group(1))
    elif rest:
        body = strip_quotes(rest)

    params = []
    if subject:
        params.append(f"subject={quote(subject)}")
    if body:
        params.append(f"body={quote(body)}")
    mailto = f"mailto:{addr}" + (f"?{'&'.join(params)}" if params else "")

    code = open_url(target_os, mailto) + "DELAY 1500\n"
    if verb == "send":
        code += "GUI-SHIFT d\n" if target_os == "mac" else "CTRL ENTER\n"
    return code


def parse_single_action(raw: str, target_os: str, depth: int = 0) -> str | None:
    s = raw.strip()
    if not s:
        return None
    p = s.lower()
    m = mod_key(target_os)

    m_loop = re.match(r"^loop\s+(\d+)\s*:\s*(.+)$", s, flags=re.IGNORECASE)
    if m_loop and depth < 2:
        count = min(50, max(1, int(m_loop.group(1))))
        sub_parts = [x.strip() for x in m_loop.group(2).split(";") if x.strip()]
        chunk = []
        for sub in sub_parts:
            res = parse_single_action(sub, target_os, depth + 1)
            if res is None:
                return None
            chunk.append(res)
        return "".join(chunk) * count

    for prefix in ("write! ", "type! "):
        if p.startswith(prefix):
            return f"STRING {strip_quotes(s[len(prefix):])}\n"

    for prefix in ("writeln ", "stringln "):
        if p.startswith(prefix):
            return f"STRINGLN {strip_quotes(s[len(prefix):])}\n"

    if p.startswith("altstring "):
        return f"ALTSTRING {strip_quotes(s[10:])}\n"

    email_code = parse_email_intent(s, target_os)
    if email_code:
        return email_code

    for prefix in ("write ", "type "):
        if p.startswith(prefix):
            return f"STRING {strip_quotes(s[len(prefix):])}\nENTER\n"

    if p.startswith("raw "):
        return f"{s[4:].strip()}\n"

    if p.startswith(("rem ", "comment ", "note ")):
        return f"REM {s.split(maxsplit=1)[1]}\n"

    if p.startswith("lang "):
        return f"DUCKY_LANG {s[5:].strip().upper()}\n"

    if p.startswith("id "):
        return f"ID {s[3:].strip()}\n"

    if p.startswith("hold "):
        return f"HOLD {format_press(s[5:])}\n"

    if p.startswith("release "):
        return f"RELEASE {format_press(s[8:])}\n"

    if p.startswith("typefile "):
        path = resolve_file(s[9:].strip().strip("'\""))
        if not path:
            return None
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            file_lines = f.read().splitlines()
        return "".join(f"STRING {l}\nENTER\n" if l else "ENTER\n" for l in file_lines)

    m_def = re.match(r"^default\s*delay\s+(\d+(?:\.\d+)?(?:ms|s)?)$", p)
    if m_def:
        return f"DEFAULT_DELAY {parse_wait_ms(m_def.group(1), False)}\n"

    m_wait = re.match(r"^(wait|sleep|delay|pause)\s+(?:for\s+)?(\d+(?:\.\d+)?)\s*(ms|milliseconds?|s|sec|secs|seconds?)?$", p)
    if m_wait:
        unit = m_wait.group(3) or ""
        unit_norm = "ms" if unit.startswith("m") else ("s" if unit.startswith("s") else "")
        ms = parse_wait_ms(m_wait.group(2) + unit_norm, m_wait.group(1) != "delay")
        return f"DELAY {ms}\n"

    m_rep = re.match(r"^repeat\s+(\d+)(?:\s+times?)?$", p)
    if m_rep:
        return f"REPEAT {m_rep.group(1)}\n"

    m_del_chars = re.match(r"^(?:delete|erase|backspace)\s+(\d+)\s*(?:chars?|characters?|letters?)$", p)
    if m_del_chars:
        n = min(200, int(m_del_chars.group(1)))
        return "BACKSPACE\n" if n == 1 else f"BACKSPACE\nREPEAT {n - 1}\n"

    m_del_words = re.match(r"^(?:delete|erase)\s+(\d+)\s*words?$", p)
    if m_del_words:
        n = min(100, int(m_del_words.group(1)))
        combo = "ALT BACKSPACE" if target_os == "mac" else "CTRL BACKSPACE"
        return f"{combo}\n" if n == 1 else f"{combo}\nREPEAT {n - 1}\n"

    m_newline = re.match(r"^(?:newline|new\s+line)(?:\s+(\d+))?$", p)
    if m_newline:
        n = int(m_newline.group(1)) if m_newline.group(1) else 1
        return "ENTER\n" if n <= 1 else f"ENTER\nREPEAT {n - 1}\n"

    m_scroll = re.match(r"^scroll\s+(up|down)(?:\s+(\d+))?$", p)
    if m_scroll:
        key = "PAGEUP" if m_scroll.group(1) == "up" else "PAGEDOWN"
        n = int(m_scroll.group(2)) if m_scroll.group(2) else 1
        return f"{key}\n" if n <= 1 else "".join(f"{key}\nDELAY 120\n" for _ in range(n))

    m_press_times = re.match(r"^press\s+(.+?)\s+(\d+)\s+times?$", p)
    if m_press_times:
        combo = format_press(m_press_times.group(1))
        n = min(100, max(1, int(m_press_times.group(2))))
        return f"{combo}\n" if n == 1 else "".join(f"{combo}\nDELAY 80\n" for _ in range(n))

    m_press = re.match(r"^press\s+(.+)$", p)
    if m_press:
        return f"{format_press(m_press.group(1))}\n"

    m_stab = re.match(r"^shift\s+tab(?:\s+(\d+))?(?:\s+times?)?$", p)
    if m_stab:
        count = int(m_stab.group(1)) if m_stab.group(1) else 1
        return "SHIFT TAB\n" if count <= 1 else "".join("SHIFT TAB\nDELAY 80\n" for _ in range(count))

    m_goto_tab = re.match(r"^(?:(?:go\s+to|switch\s+to)\s+)?tab\s+#?([1-9])$", p)
    if m_goto_tab and any(w in p for w in ("go", "switch", "#")):
        return f"{m} {m_goto_tab.group(1)}\n"

    m_single_key = re.match(
        r"^(enter|return|tab|esc|escape|space|spacebar|backspace|delete|del|insert|up|down|left|right|home|end|pageup|pagedown|pgup|pgdn|menu|capslock|f(?:[1-9]|1[0-2]))(?:\s+(\d+))?(?:\s+times?)?$",
        p,
    )
    if m_single_key:
        key = format_press(m_single_key.group(1))
        count = int(m_single_key.group(2)) if m_single_key.group(2) else 1
        if count <= 1:
            return f"{key}\n"
        return "".join(f"{key}\nDELAY 80\n" for _ in range(count))

    if p in {"open spotlight", "spotlight", "start menu", "open start", "open launcher"}:
        return "GUI SPACE\nDELAY 500\n" if target_os == "mac" else "GUI\nDELAY 500\n"

    if p.startswith("spotlight! "):
        q = strip_quotes(s[11:])
        return ("GUI SPACE\nDELAY 500\n" if target_os == "mac" else "GUI\nDELAY 500\n") + f"STRING {q}\nDELAY 400\nENTER\n"

    if p.startswith("spotlight "):
        q = strip_quotes(s[10:])
        return ("GUI SPACE\nDELAY 500\n" if target_os == "mac" else "GUI\nDELAY 500\n") + f"STRING {q}\n"

    if p in {"open run", "run dialog", "win r"}:
        return "GUI SPACE\nDELAY 500\n" if target_os == "mac" else ("ALT F2\nDELAY 500\n" if target_os == "linux" else "GUI r\nDELAY 500\n")

    if p in {"open emoji", "emoji", "emoji picker"}:
        return "CTRL-GUI SPACE\n" if target_os == "mac" else "GUI .\n"

    if p in {"force quit", "open force quit"}:
        return "ALT-GUI ESC\n" if target_os == "mac" else "CTRL-SHIFT ESC\n"

    if p in {"open task manager", "task manager"}:
        return launch_app(target_os, "run", "Activity Monitor" if target_os == "mac" else ("gnome-system-monitor" if target_os == "linux" else "taskmgr"), 800)

    shortcuts = {
        ("new tab", "open a new tab", "open new tab"): f"{m} t\n",
        ("close tab",): f"{m} w\n",
        ("reopen tab",): f"{m}-SHIFT t\n",
        ("next tab",): "CTRL TAB\n",
        ("prev tab", "previous tab"): "CTRL-SHIFT TAB\n",
        ("last tab",): f"{m} 9\n",
        ("address bar", "url bar", "focus url"): f"{m} l\n",
        ("refresh", "reload", "reload page"): f"{m} r\n" if target_os == "mac" else "F5\n",
        ("hard refresh", "force reload"): f"{m}-SHIFT r\n" if target_os == "mac" else "CTRL F5\n",
        ("incognito", "private", "private window", "open incognito"): f"{m}-SHIFT n\n",
        ("fullscreen", "toggle fullscreen"): fullscreen_key(target_os),
        ("devtools", "inspect", "developer tools"): "ALT-GUI i\n" if target_os == "mac" else "CTRL-SHIFT i\n",
        ("console", "js console"): "ALT-GUI j\n" if target_os == "mac" else "CTRL-SHIFT j\n",
        ("view source",): "ALT-GUI u\n" if target_os == "mac" else "CTRL u\n",
        ("history", "browser history"): f"{m} y\n" if target_os == "mac" else "CTRL h\n",
        ("downloads", "browser downloads"): f"{m}-SHIFT j\n" if target_os == "mac" else "CTRL j\n",
        ("bookmarks", "show bookmarks"): f"{m}-SHIFT b\n",
        ("bookmark", "bookmark page"): f"{m} d\n",
        ("clear cache", "clear browsing data"): f"{m}-SHIFT BACKSPACE\n" if target_os == "mac" else "CTRL-SHIFT DELETE\n",
        ("reader mode",): "GUI-SHIFT r\n" if target_os == "mac" else "F9\n",
        ("back", "browser back", "go back"): "GUI LEFT\n" if target_os == "mac" else "ALT LEFT\n",
        ("forward", "browser forward", "go forward"): "GUI RIGHT\n" if target_os == "mac" else "ALT RIGHT\n",
        ("zoom in",): f"{m} +\n",
        ("zoom out",): f"{m} -\n",
        ("zoom reset", "reset zoom"): f"{m} 0\n",
        ("print", "print page"): f"{m} p\n",
        ("copy",): f"{m} c\n",
        ("paste",): f"{m} v\n",
        ("paste plain", "paste without formatting"): f"{m}-SHIFT v\n",
        ("cut",): f"{m} x\n",
        ("select all",): f"{m} a\n",
        ("save file", "save doc", "save"): f"{m} s\n",
        ("save as",): f"{m}-SHIFT s\n",
        ("key undo", "ctrl z"): f"{m} z\n",
        ("redo",): f"{m}-SHIFT z\n" if target_os == "mac" else "CTRL y\n",
        ("new file", "new window", "new email"): f"{m} n\n",
        ("reply", "reply email"): f"{m} r\n",
        ("reply all",): f"{m}-SHIFT r\n",
        ("forward email",): f"{m}-SHIFT f\n",
        ("send email", "send mail"): "GUI-SHIFT d\n" if target_os == "mac" else "CTRL ENTER\n",
        ("open file",): f"{m} o\n",
        ("find",): f"{m} f\n",
        ("replace",): "ALT-GUI f\n" if target_os == "mac" else "CTRL h\n",
        ("bold",): f"{m} b\n",
        ("italic",): f"{m} i\n",
        ("underline",): f"{m} u\n",
        ("comment line", "toggle comment"): f"{m} /\n",
        ("duplicate line",): "ALT-SHIFT DOWN\n",
        ("delete line",): f"{m}-SHIFT k\n",
        ("select line",): f"{m} l\n",
        ("jump start", "line start"): "GUI LEFT\n" if target_os == "mac" else "HOME\n",
        ("jump end", "line end"): "GUI RIGHT\n" if target_os == "mac" else "END\n",
        ("top of file", "scroll top"): "GUI UP\n" if target_os == "mac" else "CTRL HOME\n",
        ("bottom of file", "scroll bottom"): "GUI DOWN\n" if target_os == "mac" else "CTRL END\n",
        ("clipboard history",): "GUI v\n",
        ("close", "close window"): "GUI w\n" if target_os == "mac" else "ALT F4\n",
        ("quit app", "close app"): "GUI q\n" if target_os == "mac" else "ALT F4\n",
        ("hide app",): "GUI h\n" if target_os == "mac" else "GUI DOWN\n",
        ("switch window", "alt tab"): "GUI TAB\n" if target_os == "mac" else "ALT TAB\n",
        ("task view", "mission control"): "CTRL UP\n" if target_os == "mac" else "GUI TAB\n",
        ("minimize all", "show desktop", "desktop"): "F11\n" if target_os == "mac" else "GUI d\n",
        ("minimize", "minimize window"): "GUI m\n" if target_os == "mac" else "GUI DOWN\n",
        ("maximize", "maximize window"): "CTRL-GUI f\n" if target_os == "mac" else "GUI UP\n",
        ("snap left",): "GUI LEFT\n",
        ("snap right",): "GUI RIGHT\n",
        ("new desktop",): "CTRL-GUI d\n",
        ("next desktop",): "CTRL RIGHT\n" if target_os == "mac" else "CTRL-GUI RIGHT\n",
        ("prev desktop", "previous desktop"): "CTRL LEFT\n" if target_os == "mac" else "CTRL-GUI LEFT\n",
        ("close desktop",): "CTRL-GUI F4\n",
        ("screenshot", "take screenshot", "take a screenshot"): "GUI-SHIFT 3\n" if target_os == "mac" else "PRINTSCREEN\n",
        ("snip", "screen snip", "screenshot area"): "GUI-SHIFT 4\n" if target_os == "mac" else "GUI-SHIFT s\n",
        ("record screen", "screen record"): "GUI-SHIFT 5\n" if target_os == "mac" else "ALT-GUI r\n",
        ("lock", "lock screen", "lock pc", "lock computer", "lock mac"): (
            "CTRL-GUI q\n" if target_os == "mac" else ("CTRL-ALT l\n" if target_os == "linux" else "GUI l\n")
        ),
        ("mute", "silence"): "MUTE\n",
        ("play", "pause", "play pause"): "PLAYPAUSE\n",
        ("next track", "next song"): "NEXTTRACK\n",
        ("prev track", "previous track", "prev song"): "PREVTRACK\n",
    }
    for triggers, code in shortcuts.items():
        if p in triggers:
            return code

    if p.startswith("find on page "):
        q = strip_quotes(s[13:])
        return f"{m} f\nDELAY 300\nSTRING {q}\nENTER\n"

    if p in {"extensions", "chrome extensions", "browser extensions"}:
        return f"{m} t\nDELAY 400\nSTRING chrome://extensions\nENTER\n"

    if p == "edge extensions":
        return f"{m} t\nDELAY 400\nSTRING edge://extensions\nENTER\n"

    if p in {"firefox addons", "firefox extensions"}:
        return f"{m} t\nDELAY 400\nSTRING about:addons\nENTER\n"

    m_set_vol = re.match(r"^(?:set\s+)?volume\s+(?:to\s+)?(\d{1,3})%?$", p)
    if m_set_vol:
        lvl = min(100, max(0, int(m_set_vol.group(1))))
        return run_shell(
            target_os,
            f"$w=New-Object -ComObject WScript.Shell;1..50|%{{$w.SendKeys([char]174)}};1..{lvl//2}|%{{$w.SendKeys([char]175)}}",
            f"osascript -e 'set volume output volume {lvl}'",
            f"pactl set-sink-volume @DEFAULT_SINK@ {lvl}%",
            powershell=(target_os == "win"),
            close=True,
        )

    if p == "unmute":
        return run_shell(
            target_os,
            "powershell -c \"(New-Object -ComObject WScript.Shell).SendKeys([char]173)\"",
            "osascript -e 'set volume without output muted'",
            "pactl set-sink-mute @DEFAULT_SINK@ 0",
            close=True,
        )

    m_vol = re.match(r"^(?:volume|vol)\s+(up|down)(?:\s+(\d+))?$", p)
    if m_vol:
        cmd = "VOLUMEUP" if m_vol.group(1) == "up" else "VOLUMEDOWN"
        steps = int(m_vol.group(2)) if m_vol.group(2) else 5
        return f"{cmd}\nDELAY 80\n" * steps

    m_bright = re.match(r"^brightness\s+(up|down)(?:\s+(\d+))?$", p)
    if m_bright:
        direction = m_bright.group(1)
        steps = int(m_bright.group(2)) if m_bright.group(2) else 3
        if target_os == "mac":
            key = "F2" if direction == "up" else "F1"
            return f"{key}\nDELAY 100\n" * steps
        delta = 10 * steps if direction == "up" else -10 * steps
        return run_shell(
            target_os,
            f"$b=(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness;$n=[Math]::Max(0,[Math]::Min(100,$b+{delta}));(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,$n)",
            "",
            f"brightnessctl set {'+' if delta > 0 else ''}{abs(delta)}%{'-' if delta < 0 else ''}",
            powershell=(target_os == "win"),
            close=True,
        )

    if p in {"dark mode", "toggle dark mode"}:
        return run_shell(
            target_os,
            "ms-settings:colors",
            "osascript -e 'tell app \"System Events\" to tell appearance preferences to set dark mode to not dark mode'",
            "gsettings set org.gnome.desktop.interface color-scheme prefer-dark",
            close=True,
        )

    if p in {"empty trash", "empty recycle bin"}:
        return run_shell(
            target_os,
            "Clear-RecycleBin -Force",
            "osascript -e 'tell application \"Finder\" to empty trash'",
            "rm -rf ~/.local/share/Trash/*",
            powershell=(target_os == "win"),
            close=True,
        )

    if p.startswith(("speak ", "say out loud ", "tts ")):
        txt = strip_quotes(re.sub(r"^(?:speak|say\s+out\s+loud|tts)\s+", "", s, flags=re.IGNORECASE))
        return run_shell(
            target_os,
            f"Add-Type -AssemblyName System.Speech;(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{esc_sq(txt)}')",
            f'say "{esc_dq(txt)}"',
            f'spd-say "{esc_dq(txt)}"',
            powershell=(target_os == "win"),
            close=True,
        )

    if p.startswith(("notify ", "notification ", "show notification ")):
        raw_n = re.sub(r"^(?:show\s+)?notif(?:y|ication)\s+", "", s, flags=re.IGNORECASE).strip()
        if ":" in raw_n:
            title, msg = [strip_quotes(x) for x in raw_n.split(":", 1)]
        else:
            title, msg = "Notification", strip_quotes(raw_n)
        return run_shell(
            target_os,
            f"Add-Type -AssemblyName System.Windows.Forms;[System.Windows.Forms.MessageBox]::Show('{esc_sq(msg)}','{esc_sq(title)}')",
            f'osascript -e \'display notification "{esc_dq(msg)}" with title "{esc_dq(title)}"\'',
            f'notify-send "{esc_dq(title)}" "{esc_dq(msg)}"',
            powershell=(target_os == "win"),
            close=True,
        )

    if p.startswith(("popup ", "alert ", "msgbox ")):
        msg = strip_quotes(s.split(maxsplit=1)[1])
        return run_shell(
            target_os,
            f"Add-Type -AssemblyName System.Windows.Forms;[System.Windows.Forms.MessageBox]::Show('{esc_sq(msg)}','Alert')",
            f'osascript -e \'display dialog "{esc_dq(msg)}" buttons {{"OK"}} default button "OK"\'',
            f'zenity --info --text="{esc_dq(msg)}"',
            powershell=(target_os == "win"),
            close=True,
        )

    m_beep = re.match(r"^beep(?:\s+(\d+))?$", p)
    if m_beep:
        n = min(10, int(m_beep.group(1))) if m_beep.group(1) else 1
        return run_shell(
            target_os,
            f"1..{n}|%{{[console]::beep(800,250)}}",
            f"osascript -e 'beep {n}'",
            "printf '\\a'",
            powershell=(target_os == "win"),
            close=True,
        )

    if p.startswith("copy text "):
        txt = strip_quotes(s[10:])
        return run_shell(
            target_os,
            f"Set-Clipboard '{esc_sq(txt)}'",
            f'printf "%s" "{esc_dq(txt)}" | pbcopy',
            f'printf "%s" "{esc_dq(txt)}" | xclip -selection clipboard',
            powershell=(target_os == "win"),
            close=True,
        )

    m_restart = re.match(r"^(?:restart|reboot)(?:\s+(?:pc|computer|mac|system|machine))?(?:\s+(now|\d+))?$", p)
    if m_restart:
        sec = "0" if m_restart.group(1) == "now" else (m_restart.group(1) or "10")
        if target_os == "win":
            return f"GUI r\nDELAY 500\nSTRING shutdown /r /t {sec}\nENTER\n"
        return run_shell(
            target_os,
            f"shutdown /r /t {sec}",
            "osascript -e 'tell app \"System Events\" to restart'",
            "systemctl reboot",
            close=True,
        )

    m_shut = re.match(r"^(?:shutdown|shut\s+down|power\s*off|turn\s+off)(?:\s+(?:pc|computer|mac|system|machine))?(?:\s+(now|\d+))?$", p)
    if m_shut:
        sec = "0" if m_shut.group(1) == "now" else (m_shut.group(1) or "10")
        if target_os == "win":
            return f"GUI r\nDELAY 500\nSTRING shutdown /s /t {sec}\nENTER\n"
        return run_shell(
            target_os,
            f"shutdown /s /t {sec}",
            "osascript -e 'tell app \"System Events\" to shut down'",
            "systemctl poweroff",
            close=True,
        )

    if p in {"cancel shutdown", "abort shutdown", "cancel restart"}:
        if target_os == "win":
            return "GUI r\nDELAY 500\nSTRING shutdown /a\nENTER\n"
        return run_shell(target_os, "shutdown /a", "sudo killall shutdown", "shutdown -c", close=True)

    if p in {"sleep", "sleep pc", "sleep mac", "suspend"}:
        return run_shell(
            target_os,
            "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
            "pmset sleepnow",
            "systemctl suspend",
            close=True,
        )

    if p in {"hibernate", "hibernate pc"}:
        return run_shell(target_os, "shutdown /h", "pmset sleepnow", "systemctl hibernate", close=True)

    if p in {"logout", "log out", "sign out", "logoff", "log off"}:
        if target_os == "win":
            return "GUI r\nDELAY 500\nSTRING shutdown /l\nENTER\n"
        return run_shell(
            target_os,
            "shutdown /l",
            "osascript -e 'tell app \"System Events\" to log out'",
            "loginctl terminate-user $USER",
            close=True,
        )

    m_mkdir = re.match(r"^(?:create\s+(?:a\s+)?folder|mkdir)(?:\s+called|\s+named)?\s+(.+)$", s, flags=re.IGNORECASE)
    if m_mkdir:
        name = strip_quotes(m_mkdir.group(1))
        return run_shell(target_os, f'mkdir "{name}"', f'mkdir -p "{name}"', f'mkdir -p "{name}"')

    m_mkfile = re.match(r"^(?:create\s+(?:a\s+)?file|touch)\s+(\S+)(?:\s+(?:with|containing)\s+(.+))?$", s, flags=re.IGNORECASE)
    if m_mkfile:
        fname = strip_quotes(m_mkfile.group(1))
        content = strip_quotes(m_mkfile.group(2)) if m_mkfile.group(2) else ""
        if content:
            return run_shell(
                target_os,
                f'echo {content} > "{fname}"',
                f'printf "%s\\n" "{esc_dq(content)}" > "{fname}"',
                f'printf "%s\\n" "{esc_dq(content)}" > "{fname}"',
            )
        return run_shell(target_os, f'type nul > "{fname}"', f'touch "{fname}"', f'touch "{fname}"')

    if p.startswith(("delete file ", "rm ")):
        target = strip_quotes(re.sub(r"^(?:delete\s+file|rm)\s+", "", s, flags=re.IGNORECASE))
        return run_shell(target_os, f'del "{target}"', f'rm -i "{target}"', f'rm -i "{target}"')

    if p == "list files" or p.startswith("list files "):
        path = strip_quotes(s[10:].strip()) if len(s) > 10 else ""
        return run_shell(
            target_os,
            f"dir {path}".strip(),
            f"ls -la {path}".strip(),
            f"ls -la {path}".strip(),
        )

    if p.startswith("cd "):
        path = strip_quotes(s[3:])
        return f'STRING cd "{path}"\nENTER\n'

    if p.startswith("cat "):
        fname = strip_quotes(s[4:])
        return run_shell(target_os, f'type "{fname}"', f'cat "{fname}"', f'cat "{fname}"')

    if p.startswith("zip "):
        parts = s[4:].strip().split()
        if parts:
            src = parts[0]
            dst = parts[1] if len(parts) > 1 else f"{src}.zip"
            return run_shell(
                target_os,
                f"Compress-Archive -Path '{src}' -DestinationPath '{dst}'",
                f'zip -r "{dst}" "{src}"',
                f'zip -r "{dst}" "{src}"',
                powershell=(target_os == "win"),
            )

    if p.startswith("unzip "):
        src = strip_quotes(s[6:])
        return run_shell(
            target_os,
            f"Expand-Archive -Path '{src}' -DestinationPath .",
            f'unzip "{src}"',
            f'unzip "{src}"',
            powershell=(target_os == "win"),
        )

    if p.startswith(("git ", "python ", "python3 ", "pip ", "npm ", "ssh ", "curl ")):
        return run_shell(target_os, s, s, s)

    if p.startswith("cmd! "):
        cmd = s[5:].strip()
        return run_shell(target_os, cmd, cmd, cmd, close=True)

    if p.startswith(("cmd ", "terminal ")):
        cmd = s.split(maxsplit=1)[1].strip()
        return run_shell(target_os, cmd, cmd, cmd)

    if p.startswith(("ps ", "powershell ")):
        cmd = s.split(maxsplit=1)[1].strip()
        return run_shell(target_os, cmd, cmd, cmd, powershell=True)

    if p.startswith(("run ", "exec ")):
        cmd = s.split(maxsplit=1)[1].strip()
        return launch_app(target_os, "run", cmd, 800)

    if p.startswith("download "):
        parts = s[9:].strip().split()
        if parts:
            url = parts[0]
            out_flag = f'-o "{parts[1]}"' if len(parts) > 1 else "-O"
            dl_cmd = f'curl -L "{url}" {out_flag}'
            return run_shell(target_os, dl_cmd, dl_cmd, dl_cmd)

    if p.startswith("open folder "):
        folder_arg = s[12:].strip()
        key = folder_arg.lower()
        if key in FOLDER_MAP:
            win_p, mac_p, lin_p = FOLDER_MAP[key]
            target_path = win_p if target_os == "win" else (mac_p if target_os == "mac" else lin_p)
        else:
            target_path = folder_arg
        if target_os == "win":
            return f"GUI r\nDELAY 500\nSTRING explorer {target_path}\nENTER\nDELAY 800\n"
        if target_os == "mac":
            return open_url(target_os, target_path)
        return launch_app(target_os, "run", f"xdg-open {target_path}", 800)

    if p.startswith("open ") and p[5:].strip() in FOLDER_MAP:
        key = p[5:].strip()
        win_p, mac_p, lin_p = FOLDER_MAP[key]
        if target_os == "win":
            return f"GUI r\nDELAY 500\nSTRING explorer {win_p}\nENTER\nDELAY 800\n"
        if target_os == "mac":
            return open_url(target_os, mac_p)
        return launch_app(target_os, "run", f"xdg-open {lin_p}", 800)

    if p.startswith("ping "):
        host = s[5:].strip()
        return run_shell(target_os, f"ping {host}", f"ping -c 4 {host}", f"ping -c 4 {host}")

    if p.startswith("nslookup "):
        host = s[9:].strip()
        return run_shell(target_os, f"nslookup {host}", f"nslookup {host}", f"nslookup {host}")

    if p.startswith(("tracert ", "traceroute ")):
        host = s.split(maxsplit=1)[1].strip()
        return run_shell(target_os, f"tracert {host}", f"traceroute {host}", f"traceroute {host}")

    info_cmds = {
        ("sysinfo", "system info", "systeminfo"): ("systeminfo", "sw_vers && uname -a", "uname -a && uptime"),
        ("ip", "show ip", "get ip", "what is my ip"): ("ipconfig /all", "ifconfig", "ip -brief a || ifconfig"),
        ("public ip", "my public ip", "external ip"): ("curl ifconfig.me", "curl ifconfig.me", "curl ifconfig.me"),
        ("wifi profiles", "wifi list"): (
            "netsh wlan show profiles",
            "networksetup -listpreferredwirelessnetworks en0",
            "nmcli -f NAME,TYPE connection show",
        ),
        ("whoami", "current user"): ("whoami /all", "whoami && id", "whoami && id"),
        ("hostname",): ("hostname", "hostname", "hostname"),
        ("processes", "tasklist", "list processes"): ("tasklist", "ps aux | head -n 30", "ps aux | head -n 30"),
        ("netstat", "open ports", "connections"): ("netstat -ano", "lsof -i -P -n", "ss -tulnp"),
        ("flush dns", "clear dns"): (
            "ipconfig /flushdns",
            "sudo dscacheutil -flushcache && sudo killall -HUP mDNSResponder",
            "sudo resolvectl flush-caches",
        ),
        ("uptime",): ("net statistics workstation", "uptime", "uptime"),
        ("date", "time"): ("date /t && time /t", "date", "date"),
        ("env", "environment"): ("set", "env", "env"),
        ("drives", "disks"): ("wmic logicaldisk get name,freespace,size", "df -h", "lsblk"),
    }
    for triggers, (w_cmd, m_cmd, l_cmd) in info_cmds.items():
        if p in triggers:
            return run_shell(target_os, w_cmd, m_cmd, l_cmd)

    if any(k in p for k in ["rickroll", "never gonna give you up"]):
        return open_url(target_os, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    if any(k in p for k in ["fake update", "fake windows update"]):
        return open_url(target_os, "https://fakeupdate.net/win10ue/") + "DELAY 2500\n" + fullscreen_key(target_os)

    if any(k in p for k in ["bsod", "blue screen"]):
        return open_url(target_os, "https://geekprank.com/blue-death/") + "DELAY 2500\n" + fullscreen_key(target_os)

    if p.startswith(("go to ", "settings ", "setting ")) or p.endswith(" settings"):
        setting_uris = match_setting(p)
        if setting_uris:
            return open_setting(target_os, setting_uris)

    for quick_site in ("youtube ", "google ", "wiki ", "wikipedia ", "maps ", "translate "):
        if p.startswith(quick_site):
            key = quick_site.strip()
            query = strip_quotes(s[len(quick_site):])
            _, search_base = SITE_MAP[key]
            return open_url(target_os, f"{search_base}{quote_plus(query)}")

    if p.startswith("search "):
        body = s[7:].strip()
        if body.lower().startswith("for "):
            body = body[4:].strip()
        target = "google"
        query = body
        m_site = re.search(r"\s+(?:on|in)\s+([\w+ ]+)$", body, flags=re.IGNORECASE)
        if m_site and m_site.group(1).strip().lower() in SITE_MAP:
            target = m_site.group(1).strip().lower()
            query = body[:m_site.start()].strip()
        _, search_base = SITE_MAP[target]
        base = search_base or SITE_MAP["google"][1]
        return open_url(target_os, f"{base}{quote_plus(query)}")

    no_email = EMAIL_RE.sub("", s)
    url_match = re.search(
        r"(https?://\S+|www\.\S+|\b[a-zA-Z0-9.-]+\.(?:com|org|net|io|it|ch|de|fr|gg|tv|ai|dev|app|edu|gov|co|uk)\b\S*)",
        no_email,
    )
    if url_match:
        url = url_match.group(1)
        if not url.startswith("http"):
            url = "https://" + url
        return open_url(target_os, url)

    matched = match_app_or_site(no_email.lower())
    if matched:
        kind, data, key_info = matched
        if kind == "site":
            return open_url(target_os, data)
        mode, os_bins, delay_time = data
        bin_name = os_bins.get(target_os) or next(iter(os_bins.values()))
        remainder = no_email
        for alias in key_info:
            remainder = re.sub(rf"\b{re.escape(alias)}\b", "", remainder, flags=re.IGNORECASE)
        remainder = re.sub(r"^\s*(?:open|launch|start)\b", "", remainder, flags=re.IGNORECASE).strip()
        remainder = re.sub(r"^\s*and\b", "", remainder, flags=re.IGNORECASE).strip()
        payload = launch_app(target_os, mode, bin_name, delay_time)
        if remainder:
            payload += f"STRING {remainder}\nENTER\n"
        return payload

    m_open = re.match(r"^(?:open|launch|start)\s+(.+)$", s, flags=re.IGNORECASE)
    if m_open:
        target = m_open.group(1).strip()
        setting_uris = match_setting(target)
        if setting_uris:
            return open_setting(target_os, setting_uris)
        return launch_app(target_os, "start", target, 1000)

    return None


def suggest_commands(raw: str) -> list[str]:
    low = raw.strip().lower()
    words = low.split()
    pool = list(KNOWN_KEYWORDS)
    for aliases in SETTINGS_MAP:
        pool.extend(f"settings {a}" for a in aliases)
    suggestions = difflib.get_close_matches(low, pool, n=3, cutoff=0.45)
    if not suggestions and words:
        suggestions = difflib.get_close_matches(words[0], KNOWN_KEYWORDS, n=3, cutoff=0.5)
    return suggestions


def compile_steps(steps: list[tuple[str, str]]) -> str:
    body = "".join(code for _, code in steps)
    first_line = next((l.strip().upper() for l in body.splitlines() if l.strip()), "")
    if first_line.startswith(("DELAY", "DEFAULT_DELAY", "DEFAULTDELAY", "ID", "DUCKY_LANG")):
        return body
    return "DELAY 1000\n" + body


def estimate_ms(payload: str) -> int:
    total = 0
    default_d = 0
    for raw in payload.splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split(maxsplit=1)
        cmd = parts[0].upper()
        if cmd in {"DEFAULT_DELAY", "DEFAULTDELAY"} and len(parts) > 1 and parts[1].isdigit():
            default_d = int(parts[1])
        elif cmd == "DELAY" and len(parts) > 1 and parts[1].isdigit():
            total += int(parts[1])
        elif cmd in {"STRING", "STRINGLN", "ALTSTRING"} and len(parts) > 1:
            total += len(parts[1]) * 15
        if cmd not in {"REM", "ID", "DUCKY_LANG"}:
            total += default_d
    return total


def colorize_line(line: str) -> str:
    parts = line.split(maxsplit=1)
    cmd = parts[0].upper()
    arg = f" {parts[1]}" if len(parts) > 1 else ""
    if cmd in {"REM", "ID", "DUCKY_LANG"}:
        return f"{D}{line}{W}"
    if cmd in {"DELAY", "DEFAULT_DELAY", "DEFAULTDELAY"}:
        return f"{Y}{cmd}{W}{arg}"
    if cmd in {"STRING", "STRINGLN", "ALTSTRING"}:
        return f"{G}{cmd}{W}{arg}"
    return f"{C}{cmd}{W}{arg}"


def show_code(payload: str):
    lines = [l for l in payload.splitlines() if l.strip()]
    est = estimate_ms(payload) / 1000
    formatted = [f"{D}{i:02d}{W} {D}│{W} {colorize_line(line)}" for i, line in enumerate(lines, 1)]
    draw_box(f"PREVIEW • {len(lines)} lines • ~{est:.2f}s", formatted, color=C)


def preview_and_save(payload: str, default_name: str = "payload.txt"):
    print()
    show_code(payload)
    name = input(f"\n{P}▸{W} Save as [{C}{default_name}{W}] ({D}n to skip{W}): ").strip()
    if name.lower() == "n":
        return
    filename = name or default_name
    if not filename.endswith((".txt", ".dd")):
        filename += ".txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(payload)

    print(f"\n{G}✔ Saved to {B}{os.path.abspath(filename)}{W}")
    input(f"\n{D}[Press Enter to continue]{W}")


def print_builder_help(topic: str = ""):
    t = topic.strip().lower()
    print()
    if t in {"email", "mail", "comms"}:
        draw_box(
            "SYNTAX • EMAIL & COMMUNICATION",
            [
                f'{G}send email to <addr> with "msg"{W}              Compose & send via mailto',
                f'{G}send email to <addr> subject "hi" with "msg"{W} With subject + body',
                f'{G}draft email to <addr> with "msg"{W}             Open draft without sending',
                f"{G}new email / reply / reply all / forward email / send email{W}",
                f'{G}speak "hello" / notify "Title : Msg" / popup "Msg" / beep 3{W}',
            ],
            color=C,
        )
    elif t in {"settings", "set"}:
        draw_box(
            "SYNTAX • SETTINGS & FOLDERS",
            [
                f"{G}settings <page>  /  go to <page>{W}",
                f"  {C}privacy, camera, mic, location, notifications, defender{W}",
                f"  {C}update, check updates, bluetooth, wifi, ethernet, vpn, proxy{W}",
                f"  {C}airplane, display, sound, battery, storage, apps, startup{W}",
                f"  {C}default apps, wallpaper, colors, taskbar, dock, clipboard{W}",
                f"  {C}about, accounts, signin, time, language, printers, mouse{W}",
                f"  {C}keyboard, developers, activation, recovery, sharing, icloud{W}",
                "",
                f"{G}open folder <name/path>{W}  or  {G}open <folder>{W}",
                f"  {C}desktop, downloads, documents, pictures, movies, applications{W}",
                f"  {C}temp, home, appdata, startup{W}",
            ],
            color=C,
        )
    elif t in {"browser", "web"}:
        draw_box(
            "SYNTAX • BROWSER & WEB",
            [
                f"{G}open <site / url>{W}           youtube, github, reddit, https://...",
                f"{G}search <q> on <site>{W}        Search Google, YouTube, GitHub, Reddit...",
                f"{G}youtube / google / wiki / maps / translate <query>{W}",
                f"{G}new tab / close tab / reopen tab / next tab / prev tab / last tab{W}",
                f"{G}go to tab 1..9 / address bar / refresh / hard refresh / reader mode{W}",
                f"{G}incognito / fullscreen / devtools / console / view source{W}",
                f"{G}extensions / edge extensions / firefox addons{W}",
                f"{G}history / downloads / bookmarks / bookmark / clear cache{W}",
                f"{G}find on page <text> / scroll up [n] / scroll down [n]{W}",
                f"{G}back / forward / zoom in / zoom out / zoom reset{W}",
            ],
            color=C,
        )
    elif t in {"shell", "cmd", "files", "dev"}:
        draw_box(
            "SYNTAX • SHELL, FILES, DEV & NETWORK",
            [
                f"{G}cmd <c> / cmd! <c> / ps <c> / terminal <c> / run <exe>{W}",
                f"{G}create folder <name> / create file <name> [with \"txt\"] / delete file <f>{W}",
                f"{G}list files [path] / cd <path> / cat <file> / zip <src> / unzip <file>{W}",
                f"{G}download <url> [file] / copy text \"hello\"{W}",
                f"{G}git <args> / python <file> / pip <args> / npm <args> / ssh <host>{W}",
                f"{G}ping / nslookup / tracert / curl <host>{W}",
                f"{G}sysinfo / show ip / public ip / wifi profiles / netstat / flush dns{W}",
                f"{G}whoami / hostname / processes / uptime / env / drives / date{W}",
            ],
            color=C,
        )
    elif t in {"keys", "typing", "edit"}:
        draw_box(
            "SYNTAX • KEYS, EDITING & BADUSB",
            [
                f"{G}write <text> / write! <text> / writeln <text> / altstring <text>{W}",
                f"{G}typefile <path> / wait <n> [s|ms] / default delay <ms>{W}",
                f"{G}press <combo> [n times] / hold <key> / release <key> / repeat <n>{W}",
                f"{G}loop <n> : <step1; step2>{W}   Repeat a sequence N times",
                f"{G}enter / tab / down [n] / shift tab [n] / newline [n]{W}",
                f"{G}delete <n> chars / delete <n> words / delete line / duplicate line{W}",
                f"{G}copy / paste / paste plain / cut / select all / select line / save{W}",
                f"{G}find / replace / bold / italic / underline / comment line{W}",
                f"{G}jump start / jump end / top of file / bottom of file{W}",
                f"{G}lang <code> / id <vid:pid> / rem <note> / raw <ducky>{W}",
            ],
            color=C,
        )
    elif t in {"system", "sys", "media"}:
        draw_box(
            "SYNTAX • SYSTEM, WINDOWS & MEDIA",
            [
                f"{G}open spotlight / spotlight <q> / open start / open run / open emoji{W}",
                f"{G}lock / sleep / hibernate / logout / restart [now|sec] / shutdown [sec]{W}",
                f"{G}cancel shutdown / dark mode / empty trash / force quit{W}",
                f"{G}close / quit app / hide app / switch window / task view / desktop{W}",
                f"{G}minimize / maximize / snap left / snap right / new/next/prev desktop{W}",
                f"{G}screenshot / snip / record screen{W}",
                f"{G}set volume <0-100> / volume up/down [n] / mute / unmute{W}",
                f"{G}brightness up/down [n] / play / pause / next track / prev track{W}",
            ],
            color=C,
        )
    else:
        draw_box(
            "BUILDER SYNTAX OVERVIEW",
            [
                f"{G}open <app / site / url>{W}   Launch app, website, folder, or URL",
                f"{G}open spotlight / go to <setting>{W}  Open launcher or OS settings page",
                f'{G}send email to <addr> with "msg"{W}   Compose/send email via mailto',
                f"{G}write <text> / wait 2s / press ctrl+c{W}  Typing, timing & combos",
                f"{G}cmd / ps / git / python / create file{W}  Shell, files & dev tools",
                f'{G}speak "hi" / popup "hi" / set volume 50{W}  Audio, dialogs & system',
                f"{G}loop 3 : tab; write hi{W}    Repeat chained actions",
                f"{D}{'─' * 68}{W}",
                f"{C}Categories:{W}  {Y}help email{W}  {Y}help settings{W}  {Y}help browser{W}",
                f"             {Y}help shell{W}  {Y}help keys{W}      {Y}help system{W}",
                f"{D}{'─' * 68}{W}",
                f"{Y}done{W} save {D}│{W} {Y}undo{W} pop {D}│{W} {Y}del <n>{W} remove {D}│{W} {Y}os <win|mac|linux>{W}",
                f"{Y}load <file>{W} import {D}│{W} {Y}clear{W} reset {D}│{W} {Y}quit{W} exit {D}│{W} chain with '{C};{W}'",
            ],
            color=C,
        )


def build_payload(target_os: str) -> str:
    steps: list[tuple[str, str]] = []
    notice: list[str] = []

    while True:
        print_banner(target_os)
        print()
        if steps:
            step_lines = [f"{Y}{idx:02d}{W} {P}▸{W} {label}" for idx, (label, _) in enumerate(steps, 1)]
            draw_box("ACTIVE STEPS", step_lines, color=P)
            print()
            show_code(compile_steps(steps))
        else:
            draw_box(
                "INTERACTIVE PAYLOAD BUILDER",
                [
                    f"{D}Build valid DuckyScript step by step without memorizing syntax.{W}",
                    "",
                    f"{C}Example flow:{W}",
                    f'  {Y}01{W} {P}▸{W} send email to friend@example.com subject "Hey" with "hi"',
                    f"  {Y}02{W} {P}▸{W} wait 2 seconds",
                    f"  {Y}03{W} {P}▸{W} go to privacy",
                    f"  {Y}04{W} {P}▸{W} youtube lofi beats",
                    f"  {Y}05{W} {P}▸{W} done",
                    "",
                    f"{D}Type '{W}help{D}' for all categories or '{W}os win/mac/linux{D}' to switch OS.{W}",
                ],
                color=P,
            )

        if notice:
            print()
            draw_box("NOTICE", notice, color=R)
            notice = []

        print(f"\n{D}[help [cat] | os <win/mac/linux> | undo | del <n> | load <f> | done | quit]{W}")
        raw = input(f"{P}{B}{PC_USER}{W}{D}@{C}builder{W} [{Y}{len(steps)+1}{W}] ▸ ").strip()
        if not raw:
            continue

        low = raw.lower()
        if low in {"help", "?"} or low.startswith("help "):
            topic = raw[5:] if low.startswith("help ") else ""
            print_builder_help(topic)
            input(f"\n{D}[Press Enter to continue]{W}")
            continue
        if low.startswith("os "):
            new_os = low[3:].strip()
            if new_os in OS_LIST:
                target_os = new_os
            else:
                notice = [f"{R}✖ Choose one of: win, mac, linux{W}"]
            continue
        if low in {"quit", "exit", "cancel"}:
            return target_os
        if low in {"clear", "reset"}:
            steps.clear()
            continue
        if low in {"undo", "u"}:
            if steps:
                steps.pop()
            continue
        if low.startswith("del "):
            idx_str = raw.split(maxsplit=1)[1].strip()
            if idx_str.isdigit() and 1 <= int(idx_str) <= len(steps):
                steps.pop(int(idx_str) - 1)
            else:
                notice = [f"{R}✖ Invalid step number '{idx_str}'{W}"]
            continue
        if low.startswith("load "):
            path = resolve_file(raw[5:].strip().strip("'\""))
            if path:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read().strip()
                if content:
                    steps.append((f"loaded {os.path.basename(path)}", content + "\n"))
            else:
                notice = [f"{R}✖ File not found{W}"]
            continue
        if low in {"done", "save"}:
            if not steps:
                notice = [f"{Y}! Add at least one step before saving{W}"]
                continue
            preview_and_save(compile_steps(steps))
            return target_os

        if re.match(r"^loop\s+\d+\s*:", raw, flags=re.IGNORECASE):
            parts = [raw]
        else:
            parts = [x.strip() for x in raw.split(";") if x.strip()]

        for part in parts:
            code = parse_single_action(part, target_os)
            if code is None:
                sugg = suggest_commands(part)
                notice.append(f"{R}✖ Unknown command:{W} '{part}'")
                if sugg:
                    notice.append(f"{Y}Did you mean:{W} {', '.join(sugg)}")
                notice.append(f"{D}Tip: type 'help' or 'help <email|settings|browser|shell|keys|system>'{W}")
            else:
                steps.append((part, code))


def presets_menu(target_os: str):
    print_banner(target_os)
    print()
    lines = [
        f"{Y}{i:02d}{W} {P}▸{W} {B}{title:<24}{W} {D}{desc}{W}"
        for i, (title, desc, _) in enumerate(PRESETS, 1)
    ]
    draw_box("QUICK PRESETS", lines, color=P)
    sel = input(f"\n{P}▸{W} Select preset ({D}Enter to go back{W}): ").strip()
    if not sel.isdigit() or not (1 <= int(sel) <= len(PRESETS)):
        return
    title, _, actions = PRESETS[int(sel) - 1]
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    steps = []
    for a in actions:
        code = parse_single_action(a, target_os)
        if code:
            steps.append((a, code))
    preview_and_save(compile_steps(steps), f"{slug}.txt")


def text_to_ducky(target_os: str):
    print_banner(target_os)
    print()
    draw_box(
        "TEXT TO DUCKY CONVERTER",
        [
            f"{Y}01{W} {P}▸{W} Paste multi-line text directly",
            f"{Y}02{W} {P}▸{W} Load text from a local file",
        ],
        color=P,
    )
    mode = input(f"\n{P}▸{W} Choice: ").strip()
    lines = []

    if mode == "1":
        print(f"\n{D}Type or paste your lines. Enter '{W}EOF{D}' on a new line to finish:{W}")
        while True:
            line = input()
            if line.strip() == "EOF":
                break
            lines.append(line)
    elif mode == "2":
        raw_path = input(f"\n{P}▸{W} File path: ").strip().strip("'\"")
        path = resolve_file(raw_path)
        if not path:
            print(f"{R}✖ File not found{W}")
            input(f"\n{D}[Press Enter]{W}")
            return
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.read().splitlines()
    else:
        return

    if not lines:
        return

    use_strln = input(f"\n{P}▸{W} Use STRINGLN instead of STRING + ENTER? [y/N]: ").strip().lower() == "y"
    out = ["DELAY 1000\n"]
    for line in lines:
        if line:
            out.append(f"STRINGLN {line}\n" if use_strln else f"STRING {line}\nENTER\n")
        else:
            out.append("ENTER\n")

    preview_and_save("".join(out), "typed_payload.txt")


def explain_line(line: str, target_os: str) -> str:
    parts = line.split(maxsplit=1)
    cmd = parts[0].upper()
    arg = parts[1] if len(parts) > 1 else ""
    upper = line.upper()

    if cmd == "REM":
        return f"Comment: {arg}"
    if cmd == "DELAY":
        return f"Wait {arg}ms ({int(arg)/1000:.2f}s)" if arg.isdigit() else f"Wait {arg}"
    if cmd in {"DEFAULT_DELAY", "DEFAULTDELAY"}:
        return f"Set default pause between commands to {arg}ms"
    if cmd == "STRING":
        return f'Type "{arg}"'
    if cmd == "STRINGLN":
        return f'Type "{arg}" + Enter'
    if cmd == "ALTSTRING":
        return f'Type "{arg}" using Alt-codes'
    if cmd == "ENTER":
        return "Press Enter"
    if cmd == "REPEAT":
        return f"Repeat previous command {arg}x"
    if upper == "GUI R":
        return "Press Win + R (Open Windows Run dialog)"
    if upper == "GUI SPACE":
        return "Press Cmd + Space (Open macOS Spotlight)"
    if upper == "GUI L":
        return "Press Win + L (Lock Windows screen)"
    if upper == "CTRL-GUI Q":
        return "Press Ctrl + Cmd + Q (Lock macOS screen)"
    if upper == "GUI-SHIFT D":
        return "Press Cmd + Shift + D (Send email in Apple Mail)"
    if upper == "GUI":
        return "Press Windows/Super key (Open Start / Launcher)"
    if upper == "ALT F4":
        return "Press Alt + F4 (Close active window)"
    if upper == "GUI Q":
        return "Press Cmd + Q (Quit active macOS app)"
    if upper == "F11":
        return "Press F11 (Toggle fullscreen on Win/Linux)"
    return f"Press {line}"


def explain_payload(target_os: str):
    print_banner(target_os)
    raw_path = input(f"\n{P}▸{W} Payload file to explain: ").strip().strip("'\"")
    if not raw_path:
        return
    filepath = resolve_file(raw_path)
    if not filepath:
        print(f"\n{R}✖ File not found{W}")
        input(f"\n{D}[Press Enter]{W}")
        return

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        lines = [l.strip() for l in f.read().splitlines() if l.strip()]

    out = [
        f"{D}{i:02d}{W} {C}│{W} {explain_line(l, target_os)}"
        for i, l in enumerate(lines, 1)
    ]
    print()
    draw_box(f"SIMULATOR • {os.path.basename(filepath)}", out, color=C)
    input(f"\n{D}[Press Enter to continue]{W}")


def auto_fix_lines(lines: list[str]) -> list[str]:
    src = list(lines)
    fixed = []
    launchers = {"GUI", "WINDOWS", "GUI R", "WINDOWS R", "GUI SPACE", "ALT F2", "CTRL-ALT T"}

    if src and not src[0].upper().startswith(("DELAY", "REM", "DEFAULT_DELAY", "DEFAULTDELAY", "ID", "DUCKY_LANG")):
        fixed.append("DELAY 1000")

    i = 0
    while i < len(src):
        line = src[i]
        upper = line.upper()
        fixed.append(line)

        if upper in launchers:
            next_line = src[i + 1] if i + 1 < len(src) else ""
            next_parts = next_line.split(maxsplit=1)
            if not next_parts or next_parts[0].upper() != "DELAY":
                fixed.append("DELAY 500")
            elif len(next_parts) > 1 and next_parts[1].isdigit() and int(next_parts[1]) < 300:
                src[i + 1] = "DELAY 400"
        i += 1
    return fixed


def scale_delay_lines(lines: list[str], factor: float) -> list[str]:
    scaled = []
    for line in lines:
        parts = line.split(maxsplit=1)
        cmd = parts[0].upper()
        if cmd in {"DELAY", "DEFAULT_DELAY", "DEFAULTDELAY"} and len(parts) > 1 and parts[1].isdigit():
            val = max(50, int(int(parts[1]) * factor))
            scaled.append(f"{cmd} {val}")
        else:
            scaled.append(line)
    return scaled


def analyze_payload(target_os: str):
    print_banner(target_os)
    raw_path = input(f"\n{P}▸{W} Payload file path: ").strip().strip("'\"")
    if not raw_path:
        return
    filepath = resolve_file(raw_path)
    if not filepath:
        print(f"\n{R}✖ File not found{W}")
        input(f"\n{D}[Press Enter]{W}")
        return

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        lines = [l.strip() for l in f.read().splitlines() if l.strip()]

    errors = []
    warnings = []
    default_delay = 0
    explicit_delay = 0
    typing_ms = 0
    launchers = {"GUI", "WINDOWS", "GUI R", "WINDOWS R", "GUI SPACE", "ALT F2", "CTRL-ALT T"}

    if lines and not lines[0].upper().startswith(("DELAY", "REM", "DEFAULT_DELAY", "DEFAULTDELAY", "ID", "DUCKY_LANG")):
        warnings.append("Missing initial DELAY (recommend DELAY 1000 at line 1)")

    for i, line in enumerate(lines):
        parts = line.split(maxsplit=1)
        cmd = parts[0].upper()

        if cmd not in VALID_CMDS:
            errors.append(f"Line {i+1:02d}: unknown command '{cmd}'")
            continue

        if cmd in {"DEFAULT_DELAY", "DEFAULTDELAY"}:
            if len(parts) < 2 or not parts[1].isdigit():
                errors.append(f"Line {i+1:02d}: invalid {cmd} parameter")
            else:
                default_delay = int(parts[1])
            continue

        if cmd == "DELAY":
            if len(parts) < 2 or not parts[1].isdigit():
                errors.append(f"Line {i+1:02d}: invalid DELAY parameter")
            else:
                explicit_delay += int(parts[1])
        elif cmd == "REPEAT":
            if i == 0:
                errors.append("Line 01: REPEAT cannot be the first command")
            elif len(parts) < 2 or not parts[1].isdigit():
                errors.append(f"Line {i+1:02d}: invalid REPEAT parameter")
        elif cmd in {"STRING", "STRINGLN", "ALTSTRING"}:
            if len(parts) < 2:
                warnings.append(f"Line {i+1:02d}: empty {cmd}")
            else:
                typing_ms += len(parts[1]) * 15

        if line.upper() in launchers:
            next_line = lines[i + 1].upper() if i + 1 < len(lines) else ""
            if not next_line.startswith("DELAY"):
                warnings.append(f"Line {i+1:02d}: add DELAY >= 400ms after '{line}'")
            else:
                next_parts = next_line.split(maxsplit=1)
                if len(next_parts) > 1 and next_parts[1].isdigit() and int(next_parts[1]) < 300:
                    warnings.append(f"Line {i+2:02d}: low DELAY ({next_parts[1]}ms), recommend >= 400ms")

        if cmd not in {"REM", "ID", "DUCKY_LANG"}:
            explicit_delay += default_delay

    total_ms = explicit_delay + typing_ms
    status_badge = f"{R}{B}FAIL ({len(errors)}){W}" if errors else f"{G}{B}PASS{W}"

    print()
    draw_box(
        "ANALYSIS REPORT",
        [
            f"Target   {D}│{W} {C}{filepath}{W}",
            f"Status   {D}│{W} {status_badge}   {D}│{W}   Lines: {B}{len(lines)}{W}",
            f"Timing   {D}│{W} Delays: {Y}{explicit_delay}ms{W}   Typing: {C}~{typing_ms}ms{W}   Total: {G}{B}{total_ms/1000:.2f}s{W}",
        ],
        color=G if not errors else R,
    )

    if errors:
        print()
        draw_box("ERRORS", [f"{R}✖{W} {e}" for e in errors], color=R)

    if warnings:
        print()
        draw_box("SUGGESTIONS", [f"{Y}!{W} {w}" for w in warnings], color=Y)

    action = input(f"\n{P}▸{W} [{C}f{W}] auto-fix  [{C}s{W}] scale delays  [{C}v{W}] view code  [{D}Enter{W}] back: ").strip().lower()
    if action == "f":
        fixed = auto_fix_lines(lines)
        preview_and_save("\n".join(fixed) + "\n", os.path.basename(filepath))
    elif action == "s":
        raw_factor = input(f"{P}▸{W} Delay multiplier (e.g. 0.5 or 1.5): ").strip()
        try:
            factor = float(raw_factor)
            if factor > 0:
                scaled = scale_delay_lines(lines, factor)
                preview_and_save("\n".join(scaled) + "\n", os.path.basename(filepath))
        except ValueError:
            print(f"{R}✖ Invalid number{W}")
            input(f"\n{D}[Press Enter]{W}")
    elif action == "v":
        print()
        show_code("\n".join(lines) + "\n")
        input(f"\n{D}[Press Enter]{W}")


def main():
    os_idx = 0
    while True:
        target_os = OS_LIST[os_idx]
        print_banner(target_os)
        print()
        draw_box(
            "MAIN MENU",
            [
                f"{Y}01{W} {P}▸{W} {B}Payload Builder{W}       {D}Step-by-step generator (no syntax needed){W}",
                f"{Y}02{W} {P}▸{W} {B}Quick Presets{W}         {D}Ready-to-use templates{W}",
                f"{Y}03{W} {P}▸{W} {B}Text to Ducky{W}         {D}Convert text or files into STRING lines{W}",
                f"{Y}04{W} {P}▸{W} {B}Analyze & Fix{W}         {D}Validate, auto-fix delays, scale speed{W}",
                f"{Y}05{W} {P}▸{W} {B}Explain / Simulator{W}   {D}Translate any payload into plain English{W}",
                f"{Y}06{W} {P}▸{W} {B}Switch Target OS{W}      {D}Current target: {Y}{target_os.upper()}{W}",
                f"{Y}07{W} {P}▸{W} {B}Exit{W}                  {D}Close Ducky Studio{W}",
            ],
            color=P,
        )

        choice = input(f"\n{P}{B}{PC_USER}{W}{D}@{C}ducky{W}:~$ ").strip()

        if choice in {"1", "01"}:
            target_os = build_payload(target_os)
            os_idx = OS_LIST.index(target_os)
        elif choice in {"2", "02"}:
            presets_menu(target_os)
        elif choice in {"3", "03"}:
            text_to_ducky(target_os)
        elif choice in {"4", "04"}:
            analyze_payload(target_os)
        elif choice in {"5", "05"}:
            explain_payload(target_os)
        elif choice in {"6", "06"}:
            os_idx = (os_idx + 1) % len(OS_LIST)
        elif choice in {"7", "07", "q", "exit"}:
            break


if __name__ == "__main__":
    main()