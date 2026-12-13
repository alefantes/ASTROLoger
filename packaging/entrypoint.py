from __future__ import annotations

from builtins import int
import os
import queue
import socket
import subprocess
import shutil
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser
from pathlib import Path


APP_NAME = "ASTROLoger"
HOST = os.environ.get("ASTROLOGER_HOST", "127.0.0.1")
PORT = int(os.environ.get("ASTROLOGER_PORT", "8000"))
IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"
CLOSE_WINDOW_MESSAGE = (
    "Cannot close this window here. Use Stop and close to close ASTROLoger."
)

if IS_WINDOWS:
    WINDOW_SIZE = (1200, 800)
    UI_FONT = "Segoe UI"
    MONO_FONT = "Consolas"
    BUTTON_CURSOR = "hand2"
elif IS_MACOS:
    WINDOW_SIZE = (900, 600)
    UI_FONT = "Helvetica Neue"
    MONO_FONT = "Menlo"
    BUTTON_CURSOR = "pointinghand"
else:
    WINDOW_SIZE = (900, 600)
    UI_FONT = "TkDefaultFont"
    MONO_FONT = "TkFixedFont"
    BUTTON_CURSOR = "hand2"


def server_url(port: int) -> str:
    return f"http://{HOST}:{port}"


def browser_launch_url(url: str) -> str:
    separator = "&" if "?" in url else "?"
    return f"{url}{separator}_astrologer_launch={time.time_ns()}"


def app_version() -> str:
    try:
        from app.version import BACKEND_VERSION

        return BACKEND_VERSION
    except Exception:
        return "unknown"


class LogWriter:
    encoding = "utf-8"

    def __init__(self, log_file, output_queue: queue.Queue | None = None):
        self.log_file = log_file
        self.output_queue = output_queue
        self.lock = threading.Lock()

    def write(self, text: str) -> int:
        if not text:
            return 0
        with self.lock:
            self.log_file.write(text)
            self.log_file.flush()
        if self.output_queue is not None:
            self.output_queue.put(text)
        return len(text)

    def flush(self) -> None:
        with self.lock:
            self.log_file.flush()

    def isatty(self) -> bool:
        return False


def resource_root() -> Path:
    bundled_root = getattr(sys, "_MEIPASS", None)
    if bundled_root:
        return Path(bundled_root)
    return Path(__file__).resolve().parents[1]


def external_plugins_root() -> Path | None:
    if IS_WINDOWS and getattr(sys, "_MEIPASS", None):
        return Path(sys.executable).resolve().parent / "plugins"
    if not IS_MACOS or not getattr(sys, "_MEIPASS", None):
        return None
    executable = Path(sys.executable).resolve()
    app_bundle = executable.parents[2]
    return app_bundle.parent / "plugins"


def app_icon_path(resources: Path) -> Path | None:
    if IS_WINDOWS:
        icon_path = resources / "icons" / "astrologer.ico"
        if icon_path.exists():
            return icon_path
    return None


def data_root() -> Path:
    configured = os.environ.get("ASTROLOGER_DATA_DIR")
    if configured:
        return Path(configured).expanduser()
    if IS_WINDOWS:
        appdata = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / APP_NAME
        return Path.home() / "AppData" / "Local" / APP_NAME
    if IS_MACOS:
        return Path.home() / "Library" / "Application Support" / APP_NAME
    return Path.home() / ".local" / "share" / APP_NAME


def configure_runtime() -> tuple[Path, Path]:
    resources = resource_root()
    data = data_root()

    for directory in (
        data,
        data / "backups",
        data / "logs",
        data / "uploads" / "sessions",
        data / "uploads" / "equipment",
        data / "uploads" / "guide_logs",
        data / "wallpapers",
    ):
        directory.mkdir(parents=True, exist_ok=True)

    if IS_WINDOWS or IS_MACOS:
        locales_dir = data / "locales"
        locales_dir.mkdir(parents=True, exist_ok=True)
        bundled_english = resources / "locales" / "en.json"
        if not bundled_english.is_file():
            bundled_english = Path(__file__).resolve().parents[1] / "frontend" / "src" / "locales" / "en.json"
        installed_english = locales_dir / "en.json"
        if bundled_english.is_file() and not installed_english.exists():
            shutil.copy2(bundled_english, installed_english)
        os.environ.setdefault("ASTROLOGER_LOCALES_DIR", str(locales_dir))

    os.environ.setdefault("ASTROLOGER_DATA_DIR", str(data))
    os.environ.setdefault("ASTROLOGER_FRONTEND_DIST", str(resources / "frontend_dist"))
    os.environ.setdefault("ASTROLOGER_PLUGINS_DIR", str(resources / "plugins"))
    external_plugins = external_plugins_root()
    if external_plugins is not None:
        os.environ.setdefault("ASTROLOGER_EXTERNAL_PLUGINS_DIR", str(external_plugins))
    os.environ.setdefault("ASTROLOGER_LICENSES_DIR", str(resources / "Licenses"))
    if getattr(sys, "_MEIPASS", None):
        os.environ.setdefault("ASTROLOGER_REQUIRE_EULA", "1")
    os.environ.setdefault("ASTROLOGER_DEPENDENCIES_FILE", str(resources / "dependencies.json"))
    os.environ.setdefault(
        "ASTROLOGER_LIGHT_POLLUTION_FILE",
        str(data / "lightpollution.tif"),
    )
    os.environ.setdefault("ASTROLOGER_WALLPAPERS_DIR", str(data / "wallpapers"))

    os.chdir(data)
    return resources, data


def configure_output(data: Path, output_queue: queue.Queue | None = None) -> Path:
    log_path = data / "logs" / "astrologer.log"
    log_file = log_path.open("a", encoding="utf-8", buffering=1)
    writer = LogWriter(log_file, output_queue)
    sys.stdout = writer
    sys.stderr = writer
    return log_path


def port_is_available(port: int) -> bool:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind((HOST, port))
        return True
    except OSError:
        return False


def find_available_port(start_port: int = PORT, increments: int = 2) -> int | None:
    last_port = min(start_port + increments, 65535)
    for port in range(start_port, last_port + 1):
        if port_is_available(port):
            return port
    return None


def open_browser_when_ready(url: str) -> None:
    health_url = f"{url}/api/v1/version/"
    for _ in range(120):
        try:
            with urllib.request.urlopen(health_url, timeout=0.5):
                if os.environ.get("ASTROLOGER_OPEN_BROWSER", "1") == "1":
                    webbrowser.open(browser_launch_url(url))
                return
        except Exception:
            time.sleep(0.5)


class ServerLauncher:
    BG = "#151a24"
    PANEL = "#20283a"
    BORDER = "#3a4560"
    FG = "#f1f4fb"
    MUTED = "#b3bccd"
    PRIMARY = "#5d7df0"
    PRIMARY_HOVER = "#4367d6"
    SECONDARY_HOVER = "#2b3449"
    DANGER = "#ff6f8c"
    DANGER_HOVER = "#e55d78"
    SUCCESS = "#74d99f"
    ERROR = "#ff6f8c"

    def __init__(self, resources: Path, data: Path, log_path: Path, output_queue: queue.Queue):
        import tkinter as tk
        from tkinter import scrolledtext

        self.tk = tk
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        icon_path = app_icon_path(resources)
        if icon_path is not None:
            try:
                self.root.iconbitmap(default=str(icon_path))
            except self.tk.TclError:
                pass
        width, height = WINDOW_SIZE
        self.root.geometry(f"{width}x{height}")
        self.root.minsize(width, height)
        self.root.maxsize(width, height)
        self.root.configure(bg=self.BG)

        self.data = data
        self.log_path = log_path
        self.output_queue = output_queue
        self.server = None
        self.server_thread = None
        self.shutdown_requested = False
        self.close_after_stop = False
        self.running_announced = False
        self.port = PORT
        self.url = server_url(self.port)

        self.status_var = tk.StringVar(value="Starting server...")
        self.url_var = tk.StringVar(value=self.url)
        self.status_color = self.MUTED

        outer = tk.Frame(self.root, bg=self.BG, padx=24, pady=20)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=self.BG)
        header.pack(fill="x")
        title_block = tk.Frame(header, bg=self.BG)
        title_block.pack(side="left")
        tk.Label(
            title_block,
            text=APP_NAME,
            bg=self.BG,
            fg=self.FG,
            font=(UI_FONT, 24, "bold"),
        ).pack(side="left")
        tk.Label(
            title_block,
            text=app_version(),
            bg=self.BG,
            fg=self.MUTED,
            font=(MONO_FONT, 12, "bold"),
        ).pack(side="left", padx=(12, 0), pady=(10, 0))
        tk.Label(
            header,
            textvariable=self.url_var,
            bg=self.BG,
            fg=self.MUTED,
            font=(MONO_FONT, 12),
        ).pack(side="right", pady=(8, 0))

        status_panel = tk.Frame(
            outer,
            bg=self.PANEL,
            highlightbackground=self.BORDER,
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        status_panel.pack(fill="x", pady=(18, 14))
        self.status_label = tk.Label(
            status_panel,
            textvariable=self.status_var,
            bg=self.PANEL,
            fg=self.status_color,
            font=(UI_FONT, 13, "bold"),
            anchor="w",
        )
        self.status_label.pack(fill="x")

        self.log_view = scrolledtext.ScrolledText(
            outer,
            wrap="word",
            bg="#0f1420",
            fg="#d4dcf1",
            insertbackground=self.FG,
            selectbackground="#2f467c",
            relief="flat",
            highlightbackground=self.BORDER,
            highlightthickness=1,
            font=(MONO_FONT, 11),
            padx=12,
            pady=10,
            state="disabled",
        )
        self.log_view.pack(fill="both", expand=True)

        actions = tk.Frame(outer, bg=self.BG)
        actions.pack(fill="x", pady=(14, 0))
        self.browser_button = self._button(
            actions,
            "Open in browser",
            self.open_browser,
            self.PRIMARY,
            state="disabled",
        )
        self.browser_button.pack(side="left")
        self._button(actions, "Show App folder", self.show_app_folder, self.PANEL).pack(
            side="left", padx=(10, 0)
        )
        self.stop_button = self._button(
            actions,
            "Stop and close",
            self.request_shutdown,
            self.DANGER,
        )
        self.stop_button.pack(side="right")
        self.server_control_button = self._button(
            actions,
            "Stop",
            self.toggle_server,
            self.PANEL,
            state="disabled",
        )
        self.server_control_button.pack(side="right", padx=(0, 10))

        if IS_WINDOWS or IS_MACOS:
            self.root.protocol("WM_DELETE_WINDOW", self.request_window_close)
        else:
            self.root.protocol("WM_DELETE_WINDOW", self.request_shutdown)
        if IS_MACOS:
            try:
                self.root.createcommand("tk::mac::Quit", self.request_window_close)
            except self.tk.TclError:
                pass
        self.root.after(100, self.start_server)
        self.root.after(100, self.poll_state)

    def _button(self, parent, text, command, background, state="normal"):
        tk = self.tk
        fg = "#111827" if background == self.DANGER else self.FG
        border = self.BORDER
        disabled_bg = "#2b3244"
        disabled_fg = "#7f8798"
        if background == self.PRIMARY:
            hover_bg = self.PRIMARY_HOVER
        elif background == self.DANGER:
            hover_bg = self.DANGER_HOVER
        else:
            hover_bg = self.SECONDARY_HOVER

        class LauncherButton(tk.Frame):
            def __init__(self):
                super().__init__(
                    parent,
                    bg=background,
                    highlightbackground=self._border_for_state(state),
                    highlightthickness=1,
                    cursor=BUTTON_CURSOR if state == "normal" else "arrow",
                )
                self._state = state
                self._background = background
                self._label = tk.Label(
                    self,
                    text=text,
                    bg=background,
                    fg=fg,
                    width=18,
                    padx=20,
                    pady=13,
                    font=(UI_FONT, 12, "bold"),
                    cursor=BUTTON_CURSOR if state == "normal" else "arrow",
                )
                self._label.pack(fill="both", expand=True)

                for widget in (self, self._label):
                    widget.bind("<Enter>", self._on_enter)
                    widget.bind("<Leave>", self._on_leave)
                    widget.bind("<Button-1>", self._on_click)

                self.configure(state=state)

            def _border_for_state(self, state_value):
                return disabled_bg if state_value == "disabled" else border

            def _apply_colors(self, bg, text_color):
                super().configure(bg=bg)
                self._label.configure(bg=bg, fg=text_color)

            def _on_enter(self, _event):
                if self._state == "normal":
                    self._apply_colors(hover_bg, fg)

            def _on_leave(self, _event):
                if self._state == "normal":
                    self._apply_colors(self._background, fg)

            def _on_click(self, _event):
                if self._state == "normal":
                    command()

            def configure(self, cnf=None, **kwargs):
                cnf = cnf or {}
                if cnf:
                    kwargs.update(cnf)

                state_value = kwargs.pop("state", None)
                text_value = kwargs.pop("text", None)
                if kwargs:
                    super().configure(**kwargs)

                if text_value is not None:
                    self._label.configure(text=text_value)

                if state_value is not None:
                    self._state = state_value
                    cursor = BUTTON_CURSOR if state_value == "normal" else "arrow"
                    super().configure(cursor=cursor)
                    self._label.configure(cursor=cursor)
                    if state_value == "disabled":
                        self._apply_colors(disabled_bg, disabled_fg)
                    else:
                        self._apply_colors(self._background, fg)

            config = configure

        return LauncherButton()

    def set_status(self, text: str, color: str) -> None:
        self.status_var.set(text)
        self.status_label.configure(fg=color)

    def append_log(self, text: str) -> None:
        self.log_view.configure(state="normal")
        self.log_view.insert("end", text)
        self.log_view.see("end")
        self.log_view.configure(state="disabled")

    def prompt_for_available_port(
        self,
        initial_port: int,
        ports_exhausted: bool,
    ) -> int | None:
        tk = self.tk
        dialog = tk.Toplevel(self.root)
        dialog.title(f"{APP_NAME} - Server port")
        dialog.configure(bg=self.BG)
        dialog.resizable(False, False)
        dialog.transient(self.root)

        width = 520
        height = 290
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - width) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - height) // 2
        dialog.geometry(f"{width}x{height}+{x}+{y}")

        content = tk.Frame(dialog, bg=self.BG, padx=24, pady=22)
        content.pack(fill="both", expand=True)
        tk.Label(
            content,
            text="Choose server port",
            bg=self.BG,
            fg=self.FG,
            font=(UI_FONT, 20, "bold"),
            anchor="w",
        ).pack(fill="x")

        if ports_exhausted:
            message = (
                f"Ports {PORT}, {PORT + 1}, and {PORT + 2} are already in use. "
                "Enter another port for ASTROLoger."
            )
        else:
            message = "Enter the port ASTROLoger should use for the local website."
        tk.Label(
            content,
            text=message,
            bg=self.BG,
            fg=self.MUTED,
            font=(UI_FONT, 12),
            anchor="w",
            justify="left",
            wraplength=470,
        ).pack(fill="x", pady=(8, 16))

        port_var = tk.StringVar(value=str(initial_port))
        entry = tk.Entry(
            content,
            textvariable=port_var,
            bg="#0f1420",
            fg=self.FG,
            insertbackground=self.FG,
            selectbackground="#2f467c",
            relief="flat",
            highlightbackground=self.BORDER,
            highlightcolor=self.PRIMARY,
            highlightthickness=1,
            font=(MONO_FONT, 15),
        )
        entry.pack(fill="x", ipady=10)

        error_var = tk.StringVar()
        tk.Label(
            content,
            textvariable=error_var,
            bg=self.BG,
            fg=self.ERROR,
            font=(UI_FONT, 11),
            anchor="w",
        ).pack(fill="x", pady=(7, 0))

        result = None

        def close_dialog() -> None:
            dialog.destroy()

        def use_port() -> None:
            nonlocal result
            try:
                port = int(port_var.get().strip())
            except ValueError:
                error_var.set("Enter a whole number from 1 to 65535.")
                return
            if not 1 <= port <= 65535:
                error_var.set("Port must be between 1 and 65535.")
                return
            if not port_is_available(port):
                error_var.set(f"Port {port} is already in use.")
                return
            result = port
            dialog.destroy()

        actions = tk.Frame(content, bg=self.BG)
        actions.pack(fill="x", side="bottom")
        self._button(actions, "Cancel", close_dialog, self.PANEL).pack(side="left")
        self._button(actions, "Use port", use_port, self.PRIMARY).pack(side="right")

        dialog.protocol("WM_DELETE_WINDOW", close_dialog)
        dialog.bind("<Escape>", lambda _event: close_dialog())
        dialog.bind("<Return>", lambda _event: use_port())
        dialog.grab_set()
        entry.focus_set()
        entry.selection_range(0, "end")
        self.root.wait_window(dialog)
        return result

    def start_server(self) -> None:
        port = find_available_port()
        if port is None:
            port = self.prompt_for_available_port(
                initial_port=self.port,
                ports_exhausted=True,
            )
        if port is None:
            self.set_status("Server start cancelled: no port selected", self.MUTED)
            self.server_control_button.configure(text="Start", state="normal")
            self.stop_button.configure(state="disabled")
            return

        self.port = port
        self.url = server_url(port)
        self.url_var.set(self.url)
        os.environ["ASTROLOGER_PORT"] = str(port)
        if port != PORT:
            print(f"Port {PORT} is unavailable. Using port {port}.\n", end="")

        self.server = None
        self.close_after_stop = False
        self.shutdown_requested = False
        self.running_announced = False
        self.browser_button.configure(state="disabled")
        self.server_control_button.configure(text="Stop", state="disabled")
        self.stop_button.configure(state="normal")
        self.set_status("Starting server...", self.MUTED)
        self.server_thread = threading.Thread(target=self.run_server, daemon=True)
        self.server_thread.start()

    def run_server(self) -> None:
        try:
            import uvicorn
            from app.main import app

            config_kwargs = {
                "host": HOST,
                "port": self.port,
                "log_level": "info",
            }
            if IS_WINDOWS:
                config_kwargs["loop"] = "asyncio"
            config = uvicorn.Config(app, **config_kwargs)
            self.server = uvicorn.Server(config)
            if self.shutdown_requested:
                self.server.should_exit = True
                return
            self.server.run()
        except Exception:
            traceback.print_exc()

    def poll_state(self) -> None:
        while True:
            try:
                self.append_log(self.output_queue.get_nowait())
            except queue.Empty:
                break

        if self.server is not None and self.server.started and not self.running_announced:
            self.running_announced = True
            self.set_status("Server is running", self.SUCCESS)
            self.browser_button.configure(state="normal")
            self.server_control_button.configure(text="Stop", state="normal")
            self.stop_button.configure(state="normal")
            threading.Thread(
                target=open_browser_when_ready,
                args=(self.url,),
                daemon=True,
            ).start()

        if self.server_thread is not None and not self.server_thread.is_alive():
            if self.close_after_stop:
                self.root.destroy()
                return
            if self.shutdown_requested:
                self.set_status(CLOSE_WINDOW_MESSAGE, self.MUTED)
            elif self.running_announced:
                self.set_status("Server stopped", self.ERROR)
            else:
                self.set_status("Server failed to start. Check the log below.", self.ERROR)
            self.server = None
            self.server_thread = None
            self.running_announced = False
            self.browser_button.configure(state="disabled")
            self.server_control_button.configure(text="Start", state="normal")
            self.stop_button.configure(
                state="normal" if self.shutdown_requested else "disabled"
            )

        self.root.after(100, self.poll_state)

    def open_browser(self) -> None:
        webbrowser.open(browser_launch_url(self.url))

    def show_app_folder(self) -> None:
        if IS_WINDOWS:
            command = ["explorer", str(self.data)]
        elif IS_MACOS:
            command = ["open", str(self.data)]
        else:
            command = ["xdg-open", str(self.data)]
        subprocess.Popen(command)

    def toggle_server(self) -> None:
        if self.server_thread is not None and self.server_thread.is_alive():
            self.stop_server(close_window=False)
            return

        self.start_server()

    def stop_server(self, close_window: bool) -> None:
        if self.shutdown_requested:
            if close_window:
                self.close_after_stop = True
                if self.server_thread is None or not self.server_thread.is_alive():
                    self.root.destroy()
            return
        self.shutdown_requested = True
        self.close_after_stop = close_window
        self.browser_button.configure(state="disabled")
        self.server_control_button.configure(state="disabled")
        self.stop_button.configure(state="disabled" if close_window else "normal")

        if self.server is not None:
            if close_window:
                self.set_status("Stopping server...", self.MUTED)
            else:
                self.set_status(CLOSE_WINDOW_MESSAGE, self.MUTED)
            self.server.should_exit = True
        elif self.server_thread is None or not self.server_thread.is_alive():
            if close_window:
                self.root.destroy()
            else:
                self.set_status(CLOSE_WINDOW_MESSAGE, self.MUTED)
                self.server_control_button.configure(text="Start", state="normal")
                self.stop_button.configure(state="normal")

    def request_shutdown(self) -> None:
        self.stop_server(close_window=True)

    def request_window_close(self) -> None:
        server_is_active = (
            self.server_thread is not None and self.server_thread.is_alive()
        )
        if server_is_active or self.shutdown_requested:
            self.set_status(CLOSE_WINDOW_MESSAGE, self.MUTED)
            return
        self.request_shutdown()

    def run(self) -> None:
        self.root.mainloop()


def run_headless() -> None:
    import uvicorn
    from app.main import app

    port = find_available_port()
    if port is None:
        raise RuntimeError(f"Ports {PORT}-{PORT + 2} are already in use")
    url = server_url(port)
    threading.Thread(target=open_browser_when_ready, args=(url,), daemon=True).start()
    run_kwargs = {"host": HOST, "port": port, "log_level": "info"}
    if IS_WINDOWS:
        run_kwargs["loop"] = "asyncio"
    uvicorn.run(app, **run_kwargs)


def run_smoke_import() -> None:
    from app.main import app

    print(f"ASTROLOGER_SMOKE_IMPORT_OK {app.title}")


def main() -> None:
    resources, data = configure_runtime()
    if os.environ.get("ASTROLOGER_SMOKE_IMPORT", "0") == "1":
        run_smoke_import()
        return

    if os.environ.get("ASTROLOGER_HEADLESS", "0") == "1":
        configure_output(data)
        run_headless()
        return

    output_queue: queue.Queue = queue.Queue()
    log_path = configure_output(data, output_queue)
    ServerLauncher(resources, data, log_path, output_queue).run()


if __name__ == "__main__":
    main()
