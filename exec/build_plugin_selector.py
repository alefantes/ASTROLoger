import json
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PLUGIN_DIRECTORIES = (
    ("plugins", REPOSITORY_ROOT / "plugins"),
    ("plugins_external", REPOSITORY_ROOT / "plugins_external"),
)
LIST_BACKGROUND = "#f2f2f2"
REQUIRED_PLUGIN_FILES = (
    Path("manifest.json"),
    Path("backend") / "plugin.py",
    Path("frontend") / "PluginComponent.vue",
)


def plugin_details(plugin_directory: Path) -> tuple[str, str]:
    if not plugin_directory.is_dir():
        raise ValueError("plugin directory does not exist")

    for relative_path in REQUIRED_PLUGIN_FILES:
        if not (plugin_directory / relative_path).is_file():
            raise ValueError(f"missing required file: {relative_path}")

    try:
        with (plugin_directory / "manifest.json").open(encoding="utf-8") as manifest_file:
            manifest = json.load(manifest_file)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read manifest.json: {error}") from error

    if not isinstance(manifest, dict):
        raise ValueError("manifest.json must contain a JSON object")
    name = manifest.get("name")
    version = manifest.get("version")
    if not isinstance(name, str) or name != plugin_directory.name:
        raise ValueError("manifest name must match the plugin folder name")
    if not isinstance(version, str) or not version.strip():
        raise ValueError("manifest version must be a non-empty string")

    display_name = manifest.get("display_name")
    if not isinstance(display_name, str) or not display_name.strip():
        display_name = name
    return display_name, version


def selected_plugin_names(directory: Path) -> set[str]:
    selection_file = directory / "plugins.json"
    try:
        with selection_file.open(encoding="utf-8") as selection_handle:
            selection = json.load(selection_handle)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return set()

    if not isinstance(selection, list):
        return set()
    return {name for name in selection if isinstance(name, str)}


def child_plugins(directory: Path) -> list[tuple[str, str, str]]:
    if not directory.is_dir():
        return []

    plugins = []
    plugin_directories = sorted(
        path
        for path in directory.iterdir()
        if path.is_dir() and not path.name.startswith(".") and path.name != "__pycache__"
    )
    for plugin_directory in plugin_directories:
        try:
            display_name, version = plugin_details(plugin_directory)
        except ValueError:
            continue
        plugins.append((plugin_directory.name, display_name, version))
    return plugins


class PluginSelector:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Select plugins to build")
        self.root.geometry("900x500")
        self.root.minsize(900, 500)
        self.check_vars: dict[str, dict[str, tk.IntVar]] = {}
        saved_selections = {
            title: selected_plugin_names(directory)
            for title, directory in PLUGIN_DIRECTORIES
        }
        style = ttk.Style(root)
        style.configure("PluginList.TFrame", background=LIST_BACKGROUND)
        style.configure("PluginList.TLabel", background=LIST_BACKGROUND)
        style.configure("PluginList.TCheckbutton", background=LIST_BACKGROUND)

        columns = ttk.Frame(root, padding=14)
        columns.pack(fill="both", expand=True)
        columns.columnconfigure(0, weight=1, uniform="plugin-column")
        columns.columnconfigure(1, weight=1, uniform="plugin-column")
        columns.rowconfigure(0, weight=1)

        for column_index, (title, directory) in enumerate(PLUGIN_DIRECTORIES):
            section = ttk.LabelFrame(columns, text=title, padding=10)
            section.grid(row=0, column=column_index, sticky="nsew", padx=6)
            section.columnconfigure(0, weight=1)
            section.rowconfigure(0, weight=1)
            self.check_vars[title] = {}

            canvas = tk.Canvas(
                section,
                highlightthickness=0,
                borderwidth=0,
                background=LIST_BACKGROUND,
            )
            scrollbar = ttk.Scrollbar(section, orient="vertical", command=canvas.yview)
            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.grid(row=0, column=0, sticky="nsew")
            scrollbar.grid(row=0, column=1, sticky="ns")

            items = ttk.Frame(canvas, style="PluginList.TFrame")
            items.columnconfigure(1, weight=1)
            canvas_window = canvas.create_window((0, 0), window=items, anchor="nw")
            items.bind(
                "<Configure>",
                lambda _event, current_canvas=canvas: current_canvas.configure(
                    scrollregion=current_canvas.bbox("all")
                ),
            )
            canvas.bind(
                "<Configure>",
                lambda event, current_canvas=canvas, current_window=canvas_window: current_canvas.itemconfigure(
                    current_window, width=event.width
                ),
            )

            plugins = child_plugins(directory)
            if not plugins:
                message = "Папка не найдена" if not directory.is_dir() else "Подходящих плагинов нет"
                ttk.Label(items, text=message, style="PluginList.TLabel").pack(
                    anchor="w", pady=4
                )
                continue

            for row_index, (folder_name, display_name, version) in enumerate(plugins):
                variable = tk.IntVar(
                    master=root,
                    value=int(folder_name in saved_selections[title]),
                )
                self.check_vars[title][folder_name] = variable
                ttk.Checkbutton(
                    items,
                    text=display_name,
                    variable=variable,
                    onvalue=1,
                    offvalue=0,
                    style="PluginList.TCheckbutton",
                ).grid(row=row_index, column=0, sticky="w", pady=3)
                if version:
                    ttk.Label(
                        items,
                        text=f"v{version}",
                        style="PluginList.TLabel",
                    ).grid(
                        row=row_index, column=1, sticky="w", padx=(24, 0), pady=3
                    )

        ttk.Separator(columns, orient="horizontal").grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(12, 0)
        )
        footer = ttk.Frame(columns)
        footer.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        footer.columnconfigure(0, weight=1, uniform="footer-column")
        footer.columnconfigure(1, weight=1, uniform="footer-column")

        local_actions = ttk.Frame(footer)
        local_actions.grid(row=0, column=0, sticky="w", padx=6)
        ttk.Button(
            local_actions,
            text="Select all / Deselect all",
            command=lambda: self.toggle_group_selection("plugins"),
        ).pack(side="left")
        ttk.Button(
            local_actions,
            text="Build with app",
            command=self.build_with_app,
        ).pack(side="left", padx=(8, 0))

        external_actions = ttk.Frame(footer)
        external_actions.grid(row=0, column=1, sticky="w", padx=6)
        ttk.Button(
            external_actions,
            text="Select all / Deselect all",
            command=lambda: self.toggle_group_selection("plugins_external"),
        ).pack(side="left")
        ttk.Button(
            external_actions,
            text="Build External",
            command=self.build_external,
        ).pack(side="left", padx=(8, 0))

    def toggle_group_selection(self, group_name: str) -> None:
        variables = list(self.check_vars[group_name].values())
        should_select_all = not all(variable.get() for variable in variables)
        for variable in variables:
            variable.set(1 if should_select_all else 0)

    def selected_plugins(self, group_name: str) -> list[str] | None:
        selected = [
            folder_name
            for folder_name, variable in self.check_vars[group_name].items()
            if variable.get()
        ]
        plugin_directory = dict(PLUGIN_DIRECTORIES)[group_name]
        for folder_name in selected:
            try:
                plugin_details(plugin_directory / folder_name)
            except ValueError as error:
                messagebox.showerror(
                    "Invalid plugin",
                    f"Cannot build '{folder_name}': {error}",
                    parent=self.root,
                )
                return None
        return selected

    def build_with_app(self) -> None:
        selected_plugins = self.selected_plugins("plugins")
        if selected_plugins is None:
            return
        plugin_list_path = REPOSITORY_ROOT / "plugins" / "plugins.json"

        if sys.platform == "darwin":
            build_script = REPOSITORY_ROOT / "scripts" / "mac" / "build_release_macos.sh"
            command = ["/bin/bash", str(build_script)]
            creationflags = 0
        elif sys.platform == "win32":
            build_script = REPOSITORY_ROOT / "scripts" / "win" / "build_release_windows.bat"
            command = ["cmd.exe", "/c", str(build_script)]
            creationflags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
        else:
            messagebox.showerror(
                "Unsupported operating system",
                f"Build with app is not configured for {sys.platform}.",
                parent=self.root,
            )
            return

        try:
            plugin_list_path.write_text(
                json.dumps(selected_plugins, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            subprocess.Popen(
                command,
                cwd=REPOSITORY_ROOT,
                creationflags=creationflags,
            )
        except OSError as error:
            messagebox.showerror("Could not start build", str(error), parent=self.root)

    def build_external(self) -> None:
        selected_plugins = self.selected_plugins("plugins_external")
        if selected_plugins is None:
            return
        if not selected_plugins:
            messagebox.showinfo(
                "No plugins selected",
                "Select at least one external plugin to build.",
                parent=self.root,
            )
            return

        if sys.platform == "darwin":
            build_script = REPOSITORY_ROOT / "scripts" / "mac" / "build_plugins_external.sh"
            command = ["/bin/bash", str(build_script), *selected_plugins]
            creationflags = 0
        elif sys.platform == "win32":
            build_script = REPOSITORY_ROOT / "scripts" / "win" / "build_plugins_external.bat"
            command = ["cmd.exe", "/c", str(build_script), *selected_plugins]
            creationflags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
        else:
            messagebox.showerror(
                "Unsupported operating system",
                f"External plugin builds are not configured for {sys.platform}.",
                parent=self.root,
            )
            return

        plugin_list_path = REPOSITORY_ROOT / "plugins_external" / "plugins.json"
        try:
            plugin_list_path.write_text(
                json.dumps(selected_plugins, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            subprocess.Popen(
                command,
                cwd=REPOSITORY_ROOT,
                creationflags=creationflags,
            )
        except OSError as error:
            messagebox.showerror("Could not start build", str(error), parent=self.root)


def main() -> None:
    root = tk.Tk()
    selector = PluginSelector(root)
    root.mainloop()


if __name__ == "__main__":
    main()
