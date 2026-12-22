import asyncio
import os
import time
import shutil
import platform
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Static, Button, Input, RichLog
from textual import events


HOME = Path.home()
THEME_DIR = HOME / ".config" / "turdex" / "themes"


def make_default_theme():
    THEME_DIR.mkdir(parents=True, exist_ok=True)
    default = THEME_DIR / "theme.tdex"
    if not default.exists():
        default.write_text(
            "name=TurDex Default\n"
            "background=#100d0a\n"
            "panel=#21150e\n"
            "window=#19120d\n"
            "accent=#ff7900\n"
            "text=#eeeeee\n"
        )


class DesktopWindow(Container):
    def __init__(self, owner, key, title):
        super().__init__(id=f"window-{key}", classes="desktop-window")
        self.owner = owner
        self.key = key
        self.title = title
        self.minimized = False
        self.full = False

    def compose(self):
        yield Horizontal(
            Static(self.title, classes="window-title"),
            Button("M", id=f"move-{self.key}", classes="window-control"),
            Button("R", id=f"resize-{self.key}", classes="window-control"),
            Button("□", id=f"full-{self.key}", classes="window-control"),
            Button("_", id=f"min-{self.key}", classes="window-control"),
            Button("X", id=f"close-{self.key}", classes="window-control"),
            classes="window-bar",
        )

    def on_mount(self):
        self.styles.display = "block"


class TerminalWindow(DesktopWindow):
    def compose(self):
        yield from super().compose()
        yield Input(placeholder="Enter a command...", id=f"input-{self.key}")
        yield RichLog(id=f"log-{self.key}", wrap=True, markup=False)

    def on_mount(self):
        super().on_mount()
        self.query_one(RichLog).write("TurDex Terminal")
        self.query_one(RichLog).write("Type a command and press Enter.")


class DextchWindow(DesktopWindow):
    def system_report(self):
        lines = []

        # CPU and load
        try:
            cpu_count = os.cpu_count() or 1
            load = os.getloadavg()
            lines.append(f"CPU CORES       {cpu_count}")
            lines.append(
                f"LOAD AVERAGE    {load[0]:.2f} / {load[1]:.2f} / {load[2]:.2f}"
            )
        except Exception:
            lines.append("CPU LOAD        unavailable")

        # Memory
        try:
            data = Path("/proc/meminfo").read_text()
            vals = {}
            for line in data.splitlines():
                parts = line.split()
                if len(parts) >= 2:
                    vals[parts[0].rstrip(":")] = int(parts[1])
            total = vals["MemTotal"] / 1024
            available = vals.get("MemAvailable", vals.get("MemFree", 0)) / 1024
            used = total - available
            percent = used / total * 100 if total else 0
            lines.append(f"RAM USED        {used:.0f} MB / {total:.0f} MB")
            lines.append(f"RAM LOAD        {percent:.1f}%")
        except Exception:
            lines.append("RAM             unavailable")

        # Storage
        try:
            disk = shutil.disk_usage(HOME)
            total = disk.total / (1024 ** 3)
            used = disk.used / (1024 ** 3)
            free = disk.free / (1024 ** 3)
            lines.append(f"HOME STORAGE    {used:.1f} / {total:.1f} GB")
            lines.append(f"STORAGE FREE    {free:.1f} GB")
        except Exception:
            lines.append("STORAGE         unavailable")

        # Uptime
        try:
            seconds = float(Path("/proc/uptime").read_text().split()[0])
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            lines.append(f"UPTIME          {hours}h {minutes}m")
        except Exception:
            lines.append("UPTIME          unavailable")

        lines.extend([
            "",
            f"OS              {platform.system()}",
            f"RELEASE         {platform.release()}",
            f"ARCHITECTURE    {platform.machine()}",
            f"PYTHON          {platform.python_version()}",
            f"TERMUX HOME     {HOME}",
            f"HOST            {platform.node() or 'Android'}",
            "",
            "TURDEX SYSTEM MONITOR",
            "---------------------",
            "Dextch reports live system information",
            "when this window is opened.",
        ])

        return "\n".join(lines)

    def compose(self):
        yield from super().compose()
        yield Static(
            self.system_report(),
            id=f"dextch-info-{self.key}",
        )


class PongWindow(DesktopWindow):
    def compose(self):
        yield from super().compose()
        yield Static(
            "P O N G\n\n"
            "A tiny desktop game placeholder.\n\n"
            "PLAYER 1       PLAYER 2\n"
            "   |              |\n"
            "   |       o      |\n"
            "   |              |\n\n"
            "Use the buttons below to play.",
            id=f"pong-info-{self.key}",
        )
        yield Button("MOVE BALL", id=f"pong-play-{self.key}")


class TutorialWindow(DesktopWindow):
    def compose(self):
        yield Static(
            """TURDEX TUTORIAL

KEYBOARD CONTROLS
Arrow keys: move or resize a selected window
Enter: finish moving or resizing
Escape: cancel the current action
Ctrl + Q: quit TurDex

WINDOW BUTTONS
M: minimize
R: restore
□: maximize
_: minimize
X: close

DESKTOP MODES
Normal: freely arranged windows
Hyprland: tiled windows, enabled in Settings
Compact: smaller desktop layout

CUSTOM APPS
Your custom apps folder:
~/TurDexApps/

Create a Python file there, for example hello.py.
Open Terminal and run:
python ~/TurDexApps/hello.py

Custom apps currently need to be launched
through Terminal.

TURDEX
Have fun exploring!
""",
            markup=False
        )


class SettingsWindow(DesktopWindow):
    def compose(self):
        yield from super().compose()
        yield Button("Rounded corners: ON", id="setting-rounded")
        yield Button("Compact desktop: OFF", id="setting-compact")
        yield Button("Hyprland mode: OFF", id="setting-hypr")
        yield Button("Next theme", id="setting-theme")
        yield Button("Open theme folder", id="setting-folder")
        yield Static(
            "Themes are stored in ~/.config/turdex/themes/\n"
            "The default launch theme is theme.tdex.",
            id="settings-info",
        )


class CustomScriptWindow(DesktopWindow):
    def __init__(self, owner, key, title, script_path):
        self.script_path = Path(script_path)
        super().__init__(owner, key, title)

    def compose(self):
        yield Static(f"Running: {self.script_path.name}")
        yield RichLog(id="custom-output", wrap=True, markup=False)

    async def on_mount(self):
        self.run_worker(self.run_script(), exclusive=True)

    async def run_script(self):
        output = self.query_one("#custom-output", RichLog)
        try:
            process = await asyncio.create_subprocess_exec(
                "python",
                str(self.script_path),
                cwd=str(self.script_path.parent),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
            async for line in process.stdout:
                output.write(line.decode(errors="replace").rstrip())
            code = await process.wait()
            output.write(f"\n[TurDex] Process finished with exit code {code}")
        except Exception as error:
            output.write(f"Could not launch app: {error}")


class TurDex(App):
    TITLE = "TurDex"
    CSS = """
    Screen {
        background: #100d0a;
        color: #eeeeee;
    }

    #root {
        height: 100%;
        width: 100%;
        background: #100d0a;
    }

    #topbar {
        height: 3;
        background: #21150e;
        color: #ff7900;
        padding: 0 1;
        border-bottom: solid #ff7900;
    }

    #brand {
        width: 15;
        content-align: left middle;
        text-style: bold;
    }

    #stats {
        width: 1fr;
        content-align: center middle;
    }

    #top-apps {
        width: 10;
        height: 3;
        margin: 0;
        border: round #ff7900;
        background: #38200f;
        color: #ffad52;
    }

    #active-title {
        width: 1fr;
        content-align: right middle;
    }

    #workspace {
        height: 1fr;
        width: 100%;
    }

    #start-sidebar, #running-sidebar {
        width: 20;
        background: #21150e;
        padding: 1;
    }

    #start-sidebar {
        border-right: solid #8a420c;
    }

    #running-sidebar {
        border-left: solid #8a420c;
    }

    #window-area {
        width: 1fr;
        height: 1fr;
        padding: 1;
        background: #100d0a;
    }

    .desktop-window {
        width: 1fr;
        height: 1fr;
        min-width: 30;
        min-height: 8;
        border: round #ff7900;
        background: #19120d;
        margin: 0 0 1 0;
        padding: 0 1;
    }

    .window-bar {
        height: 3;
        background: #21150e;
        color: #ff7900;
        padding: 0 1;
    }

    .window-title {
        width: 1fr;
        content-align: left middle;
        text-style: bold;
    }

    .window-control {
        min-width: 4;
        width: 4;
        height: 3;
        margin: 0;
        padding: 0;
        background: #38200f;
        color: #ffad52;
        border: none;
    }

    Input {
        height: 3;
        margin: 1 0;
        border: round #ff7900;
        background: #24180f;
        color: #eeeeee;
    }

    RichLog {
        height: 1fr;
        background: #100d0a;
        color: #eeeeee;
        border: none;
    }

    Button {
        width: 100%;
        margin: 0 0 1 0;
        background: #38200f;
        color: #ffad52;
        border: round #a65a20;
    }

    Button:hover {
        background: #60300e;
        color: white;
    }


    .hypr #topbar {
        margin: 1 2 0 2;
        border: round #ff7900;
        border-bottom: round #ff7900;
        height: 3;
        background: #21150e;
    }

.hypr #workspace {
        margin: 1 1;
    }

    #window-area {
        background: #100d0a;
    }
#bottom-dock {
        height: 3;
        background: #21150e;
        border-top: solid #ff7900;
        padding: 0 1;
    }

    #bottom-dock Button {
        width: 1fr;
        min-width: 7;
        height: 3;
        margin: 0;
        border: none;
    }

    #mode-message {
        display: none;
        height: 1;
        color: #ff7900;
        background: #100d0a;
        content-align: center middle;
    }

    .compact .desktop-window {
        margin: 0;
        padding: 0;
    }

    .compact #start-sidebar, .compact #running-sidebar {
        width: 15;
    }

    .hypr #window-area {
        layout: grid;
        grid-size: 2 2;
        grid-gutter: 1;
    }

    .hypr .window-bar {
        display: block;
        layout: horizontal;
        width: 100%;
        height: 3;
        min-width: 12;
        background: #21150e;
        color: #ff7900;
    }

    .hypr .window-title {
        display: block;
        width: 1fr;
        min-width: 8;
        height: 3;
        color: #ffad52;
        content-align: left middle;
        text-style: bold;
    }

    .hypr .desktop-window {
        width: 1fr;
        height: 1fr;
        margin: 0;
    }
    /* Sidebars start closed; their existing click handlers open them */
    #start-sidebar,
    #running-sidebar {
        display: none;
    }

    /* Small, borderless clickable terminal icon */
    #top-apps {
        width: 4;
        min-width: 4;
        height: 1;
        min-height: 1;
        margin: 0;
        padding: 0;
        border: none;
        background: transparent;
        color: #ffad52;
        content-align: center middle;
    }

    #top-apps:hover {
        border: none;
        background: transparent;
        color: #ffffff;
    }

    /* Thinner normal-mode top bar */
    #topbar {
        height: 2;
        min-height: 2;
    }

    /* Keep Hyprland top bar at its floating height */
    .hypr #topbar {
        height: 3;
        min-height: 3;
    }



    #workspace-switcher {
        background: transparent;
        border: none;
        padding: 0;
        height: 1;
    }

    #workspace-switcher Button {
        width: 3;
        min-width: 3;
        height: 1;
        padding: 0;
        margin: 0;
        border: none;
        background: transparent;
        color: #aaaaaa;
    }

    #workspace-switcher Button:focus {
        border: none;
        background: transparent;
    }
"""

    def __init__(self):
        super().__init__()
        make_default_theme()
        self.windows = {}
        self.current_workspace = 1
        self.counts = {}
        self.focused_window = None
        self.move_target = None
        self.resize_target = None
        self.rounded = True
        self.compact = False
        self.hyprland = False
        self.running_visible = True
        self.start_visible = True
        self.active_tdex = "theme"
        self.theme_values = {}
        self.pong_score = 0

    def compose(self):
        with Vertical(id="root"):
            with Horizontal(id="topbar"):
                yield Static("T U R D E X", id="brand")
                yield Static("TIME | RAM | CPU", id="stats")
                yield Static("DESKTOP", id="active-title")
                yield Button(">_", id="top-apps")

                with Horizontal(id="workspace-switcher"):
                    yield Button("1", id="workspace-1")
                    yield Button("2", id="workspace-2")
                    yield Button("3", id="workspace-3")
                    yield Button("4", id="workspace-4")
            with Horizontal(id="workspace"):
                with Vertical(id="start-sidebar"):
                    yield Static("APP LIST", classes="side-heading")
                    yield Button("Terminal", id="launch-terminal")
                    yield Button("Dextch", id="launch-dextch")
                    yield Button("Pong", id="launch-pong")
                    yield Button("Settings", id="launch-settings")
                    yield Button("About", id="launch-about")
                    yield Button("Tutorial", id="launch-tutorial")

                    # Discover custom Python apps
                    self.custom_apps = {}
                    apps_folder = Path.home() / "TurDexApps"
                    apps_folder.mkdir(exist_ok=True)
                    for index, script in enumerate(sorted(apps_folder.glob("*.py"))):
                        button_id = f"custom-app-{index}"
                        self.custom_apps[button_id] = script
                        yield Button(script.stem, id=button_id)

                with Vertical(id="window-area"):
                    pass

                with Vertical(id="running-sidebar"):
                    yield Static("RUNNING APPS", classes="side-heading")
                    yield Static("No open apps", id="running-list")

            with Horizontal(id="bottom-dock"):
                yield Button("START", id="dock-start")
                yield Button("TERM", id="dock-terminal")
                yield Button("DEXTCH", id="dock-dextch")
                yield Button("PONG", id="dock-pong")
                # Hyprland is controlled from Settings
                yield Button("SET", id="dock-settings")
                yield Button("EXIT", id="dock-exit")

            yield Static("Welcome to TurDex", id="mode-message")

    async def on_mount(self):
        self.apply_theme()
        self.set_interval(1, self.update_topbar)
        await self.open_app("terminal")

    def next_key(self, app):
        self.counts[app] = self.counts.get(app, 0) + 1
        return f"{app}-{self.counts[app]}"

    def switch_workspace(self, number):
        self.current_workspace = number

        for win in self.windows.values():
            if not hasattr(win, "workspace"):
                win.workspace = 1
            win.display = (win.workspace == number)

        for number_id in range(1, 5):
            button = self.query_one(f"#workspace-{number_id}", Button)
            button.set_class(number_id == number, "active-workspace")

        self.update_running()

    async def open_app(self, app):
        key = self.next_key(app)
        titles = {
            "terminal": "Terminal",
            "dextch": "Dextch",
            "pong": "Pong",
            "settings": "Settings",
            "about": "About TurDex",
            "tutorial": "TurDex Tutorial",
        }
        classes = {
            "terminal": TerminalWindow,
            "dextch": DextchWindow,
            "pong": PongWindow,
            "settings": SettingsWindow,
            "about": DextchWindow,
            "tutorial": TutorialWindow,
        }

        cls = classes.get(app)
        if not cls:
            return

        win = cls(self, key, titles.get(app, app.title()))
        area = self.query_one("#window-area")

        await area.mount(win)

        self.windows[key] = win
        win.workspace = self.current_workspace
        self.focused_window = key
        win.display = True

        self.update_running()

    async def open_custom_app(self, script):
        key = self.next_key("custom")
        win = CustomScriptWindow(
            self, key, script.stem, script
        )
        await self.query_one("#window-area").mount(win)
        self.windows[key] = win
        self.focused_window = key
        win.display = True
        self.update_running()

    def update_running(self):
        names = []
        for key, win in self.windows.items():
            state = " [MIN]" if win.minimized else ""
            names.append(f"{key}: {win.title}{state}")
        label = "\n".join(names) if names else "No open apps"
        self.query_one("#running-list").update(label)

    def update_topbar(self):
        now = time.strftime("%H:%M:%S")
        try:
            mem = "RAM: " + self.get_ram()
        except Exception:
            mem = "RAM: N/A"
        self.query_one("#stats").update(f"{now} | {mem}")
        title = self.windows.get(self.focused_window)
        self.query_one("#active-title").update(
            title.title if title else "DESKTOP"
        )

    def get_ram(self):
        try:
            data = Path("/proc/meminfo").read_text()
            vals = {}
            for line in data.splitlines():
                parts = line.split()
                if len(parts) >= 2:
                    vals[parts[0].rstrip(":")] = int(parts[1])
            total = vals["MemTotal"]
            free = vals.get("MemAvailable", vals.get("MemFree", 0))
            used = (total - free) / 1024
            return f"{used:.0f} MB"
        except Exception:
            return "N/A"

    async def on_input_submitted(self, event: Input.Submitted):
        ident = event.input.id or ""
        if not ident.startswith("input-"):
            return
        key = ident[6:]
        win = self.windows.get(key)
        if not win:
            return

        command = event.value.strip()
        event.input.value = ""
        if not command:
            return

        log = self.query_one(f"#log-{key}", RichLog)
        log.write(f"$ {command}")
        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
                cwd=str(HOME),
            )
            output, _ = await process.communicate()
            result = output.decode(errors="replace").strip()
            if result:
                for line in result.splitlines():
                    log.write(line)
            log.write(f"[exit {process.returncode}]")
        except Exception as exc:
            log.write(f"Command error: {exc}")

    def remove_window(self, key):
        win = self.windows.pop(key, None)
        if win:
            win.remove()

        self.focused_window = next(iter(self.windows), None)
        self.update_running()

    def toggle_minimize(self, key):
        win = self.windows.get(key)
        if not win:
            return
        win.minimized = not win.minimized
        win.display = not win.minimized
        if not win.minimized:
            self.focused_window = key
        self.update_running()

    def toggle_full(self, key):
        win = self.windows.get(key)
        if not win:
            return
        win.full = not win.full
        win.styles.height = "1fr" if win.full else "1fr"
        win.styles.width = "1fr"

    def start_move(self, key):
        self.move_target = key
        self.resize_target = None
        self.query_one("#mode-message").update(
            "MOVE MODE: arrow keys move focus between windows, Enter to finish"
        )

    def start_resize(self, key):
        self.resize_target = key
        self.move_target = None
        self.query_one("#mode-message").update(
            "RESIZE MODE: arrows adjust window size, Enter to finish"
        )

    def finish_window_mode(self):
        self.move_target = None
        self.resize_target = None
        self.query_one("#mode-message").update("Ready")

    def tile_windows(self):
        self.hyprland = True
        self.query_one("#window-area").add_class("hypr")
        self.query_one("#mode-message").update("Tiling mode enabled")

    def toggle_rounded(self):
        self.rounded = not self.rounded
        for win in self.windows.values():
            win.styles.border = (
                ("round", "#ff7900")
                if self.rounded else
                ("solid", "#ff7900")
            )
        self.query_one("#mode-message").update(
            "ROUNDED CORNERS ON" if self.rounded
            else "ROUNDED CORNERS OFF"
        )

    def toggle_compact(self):
        self.compact = not self.compact
        root = self.query_one("#root")

        if self.compact:
            root.add_class("compact")
            message = "COMPACT MODE ON"
        else:
            root.remove_class("compact")
            message = "COMPACT MODE OFF"

        self.query_one("#mode-message").update(message)
        self.update_running()

    def toggle_hypr(self):
        self.hyprland = not self.hyprland
        area = self.query_one("#window-area")
        root = self.query_one("#root")

        if self.hyprland:
            root.add_class("hypr")
            area.styles.layout = "grid"
            area.styles.grid_size = (2, 2)
            area.styles.grid_gutter = 1
            self.query_one("#mode-message").update(
                "HYPRLAND MODE: TILING ON"
            )
        else:
            root.remove_class("hypr")
            area.styles.layout = "vertical"
            area.styles.grid_size = (1, 1)
            area.styles.grid_gutter = 0
            self.query_one("#mode-message").update(
                "HYPRLAND MODE OFF: NORMAL WINDOWS"
            )

        self.update_running()

    def apply_theme(self):
        path = THEME_DIR / f"{self.active_tdex}.tdex"
        if not path.exists():
            make_default_theme()
        try:
            values = {}
            for line in path.read_text().splitlines():
                if "=" in line and not line.lstrip().startswith("#"):
                    k, v = line.split("=", 1)
                    values[k.strip()] = v.strip()
            required = ["background", "panel", "window", "accent", "text"]
            if not all(k in values for k in required):
                raise ValueError("Missing theme colours")
            self.theme_values = values
            self.styles.background = values["background"]
            self.query_one("#root").styles.background = values["background"]
            self.query_one("#topbar").styles.background = values["panel"]
            self.query_one("#bottom-dock").styles.background = values["panel"]
            self.query_one("#topbar").styles.color = values["accent"]
        except Exception as exc:
            self.query_one("#mode-message").update(f"Theme error: {exc}")

    def next_theme(self):
        files = sorted(THEME_DIR.glob("*.tdex"))
        if not files:
            return
        names = [f.stem for f in files]
        index = names.index(self.active_tdex) if self.active_tdex in names else -1
        self.active_tdex = names[(index + 1) % len(names)]
        self.apply_theme()
        self.query_one("#mode-message").update(
            f"Theme loaded: {self.active_tdex}"
        )

    def open_theme_folder(self):
        try:
            os.system(f'am start -a android.intent.action.VIEW -d "{THEME_DIR}" >/dev/null 2>&1')
        except Exception:
            pass
        self.query_one("#mode-message").update(str(THEME_DIR))

    async def on_button_pressed(self, event: Button.Pressed):
        bid = event.button.id or ""

        actions = {
            "dock-terminal": "terminal",
            "dock-dextch": "dextch",
            "dock-pong": "pong",
            "dock-settings": "settings",
        }

        if bid in getattr(self, "custom_apps", {}):
            await self.open_custom_app(self.custom_apps[bid])
        elif bid.startswith("workspace-"):
            self.switch_workspace(int(bid.split("-")[1]))

        elif bid.startswith("launch-"):
            await self.open_app(bid[7:])
        elif bid in actions:
            await self.open_app(actions[bid])
        elif bid == "dock-start":
            side = self.query_one("#start-sidebar")
            side.display = not side.display
        elif bid == "top-apps":
            side = self.query_one("#running-sidebar")
            side.display = not side.display
        elif bid == "dock-exit":
            self.exit()
        elif bid.startswith("close-"):
            self.remove_window(bid[6:])
        elif bid.startswith("min-"):
            self.toggle_minimize(bid[4:])
        elif bid.startswith("full-"):
            self.toggle_full(bid[5:])
        elif bid.startswith("move-"):
            self.start_move(bid[5:])
        elif bid.startswith("resize-"):
            self.start_resize(bid[7:])
        elif bid.startswith("pong-play-"):
            self.play_pong(bid[10:])
        elif bid == "setting-rounded":
            self.toggle_rounded()
        elif bid == "setting-compact":
            self.toggle_compact()
        elif bid == "setting-hypr":
            self.toggle_hypr()
        elif bid == "setting-theme":
            self.next_theme()
        elif bid == "setting-folder":
            self.open_theme_folder()

    def on_key(self, event: events.Key):
        if event.key == "escape" and (self.move_target or self.resize_target):
            self.finish_window_mode()
            event.stop()
            return

        if event.key == "enter" and (self.move_target or self.resize_target):
            self.finish_window_mode()
            event.stop()
            return

        if self.resize_target:
            win = self.windows.get(self.resize_target)
            if win:
                try:
                    w = win.styles.width.value
                    h = win.styles.height.value
                    if event.key == "right":
                        win.styles.width = min(100, (w or 50) + 2)
                    elif event.key == "left":
                        win.styles.width = max(20, (w or 50) - 2)
                    elif event.key == "down":
                        win.styles.height = min(100, (h or 20) + 1)
                    elif event.key == "up":
                        win.styles.height = max(6, (h or 20) - 1)
                    else:
                        return
                    event.stop()
                except Exception:
                    pass

    BINDINGS = [
        ("ctrl+t", "toggle_tiling", "Toggle tiling"),
        ("ctrl+h", "toggle_hypr", "Toggle Hyprland"),
        ("ctrl+q", "quit", "Quit"),
    ]

    def action_toggle_tiling(self):
        self.toggle_hypr()

    def action_toggle_hypr(self):
        self.toggle_hypr()


if __name__ == "__main__":
    TurDex().run()
