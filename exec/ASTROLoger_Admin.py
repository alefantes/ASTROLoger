#ASTROLoger/ASTROLoger_Admin.py

import subprocess
import sys
import os
import threading
import shutil
import signal
import platform
import re
import glob
import json
from tkinter import *
from tkinter import scrolledtext, messagebox, filedialog
import re

# ========== PATH SETTINGS ==========
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")

# ========== GLOBAL VARIABLES ==========
backend_process = None
frontend_process = None
frontend_mode = "dev"

backend_log_h = 30
frontend_log_h = 30
GEOMETRY = "1400x900"

# Path to npm (auto-detected or selected manually)
NPM_PATH = None

# ========== THEMES ==========

LIGHT_THEME = {
    "bg": "#f5f5f5",
    "fg": "#202020",
    "panel": "#ffffff",
    "button": "#e0e0e0",
    "button_fg": "#202020",
    "log_bg": "#ffffff",
    "log_fg": "#000000",
    "border": "#d0d0d0"
}

# ========== THEMES ==========
def apply_theme():
    theme = LIGHT_THEME

    widgets = [
        root,
        main_frame,
        logs_frame,
        frame_backend,
        frame_frontend,
        frame_deps,
        frame_git,
        frame_versions,
        left_frame,
        right_frame,
        versions_row,
        backend_block,
        frontend_block,
        api_block,
    ]

    for widget in widgets:
        try:
            widget.configure(bg=theme["bg"])
        except Exception:
            pass

    buttons = [
        btn_start_backend,
        btn_stop_backend,
        btn_start_frontend,
        btn_stop_frontend,
        btn_check,
        btn_pip,
        btn_npm,
        btn_git_st,
        btn_git_pl,
        btn_git_pu,
        btn_git_pc,
        btn_set_backend,
        btn_set_frontend,
        btn_copy_backend,
        btn_copy_frontend,
        btn_clear_backend,
        btn_clear_frontend,
    ]

    for btn in buttons:
        try:
            btn.configure(
                bg=theme["button"],
                fg=theme["button_fg"],
                activebackground=theme["panel"],
                activeforeground=theme["fg"]
            )
        except Exception:
            pass

    text_widgets = [
        log_backend_text,
        log_frontend_text,
    ]

    for tw in text_widgets:
        try:
            tw.configure(
                bg=theme["log_bg"],
                fg=theme["log_fg"],
                insertbackground=theme["fg"]
            )
        except Exception:
            pass

    label_widgets = [
        label_api_value,
    ]

    for lbl in label_widgets:
        try:
            lbl.configure(
                bg=theme["bg"],
                fg=theme["fg"]
            )
        except Exception:
            pass

    log_backend_text.tag_config('ansi_0', foreground=theme["log_fg"])
    log_frontend_text.tag_config('ansi_0', foreground=theme["log_fg"])


# ========== ANSI AND \r ==========
def create_ansi_tags(text_widget):
    """Create tags for ANSI colors and styles."""
    colors = {
        '30': 'black',      '90': 'gray50',
        '31': 'red',        '91': 'lightcoral',
        '32': 'green',      '92': 'lightgreen',
        '33': 'orange',     '93': 'yellow',
        '34': 'blue',       '94': 'lightblue',
        '35': 'purple',     '95': 'magenta',
        '36': 'cyan',       '96': 'lightcyan',
        '37': 'gray',       '97': 'white',
    }
    for code, color in colors.items():
        text_widget.tag_config(f'ansi_{code}', foreground=color)
    text_widget.tag_config('ansi_1', font=('TkFixedFont', 10, 'bold'))
    text_widget.tag_config('ansi_0', foreground=LIGHT_THEME['log_fg'], font=('TkFixedFont', 10))

def parse_ansi_and_insert(text_widget, text):
    """Parse ANSI sequences and insert tagged text."""
    if not text:
        return
    if text.endswith('\r'):
        try:
            last_line_start = text_widget.index("end-2c linestart")
            text_widget.delete(last_line_start, "end-1c")
        except TclError:
            pass
        text = text.rstrip('\r')
    text = text.replace('\r', '\n')

    ansi_re = re.compile(r'\033\[([0-9;]*?)m')
    pos = 0
    current_tags = []
    for match in ansi_re.finditer(text):
        start, end = match.span()
        if start > pos:
            chunk = text[pos:start]
            if chunk:
                text_widget.insert(END, chunk, tuple(current_tags) if current_tags else ())
        codes = match.group(1).split(';')
        for code in codes:
            if code == '' or code == '0':
                current_tags = ['ansi_0']
            elif code == '1':
                if 'ansi_1' not in current_tags:
                    current_tags.append('ansi_1')
            elif code in ('30','31','32','33','34','35','36','37','90','91','92','93','94','95','96','97'):
                current_tags = [t for t in current_tags if not t.startswith('ansi_3') and not t.startswith('ansi_9')]
                current_tags.append(f'ansi_{code}')
        pos = end
    if pos < len(text):
        chunk = text[pos:]
        if chunk:
            text_widget.insert(END, chunk, tuple(current_tags) if current_tags else ())
    text_widget.see(END)

# ========== LOGGING FUNCTIONS WITH ANSI HANDLING ==========
def log_backend(message):
    def _log():
        parse_ansi_and_insert(log_backend_text, message + "\n")
        root.update_idletasks()
    root.after(0, _log)

def log_frontend(message):
    def _log():
        parse_ansi_and_insert(log_frontend_text, message + "\n")
        root.update_idletasks()
    root.after(0, _log)

def clear_backend_log():
    clear_log(log_backend_text)

def clear_frontend_log():
    clear_log(log_frontend_text)

def clear_log(text_widget):
    text_widget.delete("1.0", END)

# ========== NPM SEARCH ==========
def find_npm():
    """Find npm with macOS, Homebrew, and NVM support."""
    global NPM_PATH
    
    npm_exe = shutil.which("npm")
    if npm_exe and os.path.exists(npm_exe):
        NPM_PATH = npm_exe
        log_backend(f"[SYSTEM] npm found (shutil): {NPM_PATH}")
        return True
    
    try:
        result = subprocess.run(
            ["/bin/bash", "-c", "which npm"],
            capture_output=True,
            text=True,
            timeout=2
        )
        if result.returncode == 0 and result.stdout.strip():
            NPM_PATH = result.stdout.strip()
            log_backend(f"[SYSTEM] npm found (which): {NPM_PATH}")
            return True
    except Exception:
        pass
    
    possible_paths = [
        "/usr/local/bin/npm",
        "/opt/homebrew/bin/npm",
        "/usr/local/homebrew/bin/npm",
        f"{os.path.expanduser('~')}/.nvm/versions/node/*/bin/npm",
        f"{os.path.expanduser('~')}/.npm-global/bin/npm",
    ]
    
    for pattern in possible_paths:
        matches = glob.glob(pattern)
        for match in matches:
            if os.path.exists(match) and os.access(match, os.X_OK):
                NPM_PATH = match
                log_backend(f"[SYSTEM] npm found (search): {NPM_PATH}")
                return True
    
    log_backend("[SYSTEM] npm not found. Manual path selection will be offered.")
    return False

def ask_npm_path():
    """Open the npm file selection dialog."""
    global NPM_PATH
    
    default_path = "/usr/local/bin/npm"
    if not os.path.exists(default_path):
        default_path = "/opt/homebrew/bin/npm"
    
    path = filedialog.askopenfilename(
        title="Select the npm executable",
        initialdir=os.path.dirname(default_path) if os.path.exists(os.path.dirname(default_path)) else "/",
        filetypes=[("Executable", "npm"), ("All files", "*.*")]
    )
    if path:
        NPM_PATH = path
        log_backend(f"[SYSTEM] npm path set manually: {NPM_PATH}")
        return True
    return False

# ========== FUNCTION FOR FORCIBLY TERMINATING A PROCESS ==========
def terminate_process_tree(process, log_func):
    """Terminate a process and all of its children."""
    if process is None or process.poll() is not None:
        return
    try:
        if platform.system() == "Windows":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(process.pid)],
                capture_output=True,
                check=False
            )
            log_func("[SYSTEM] Process and child processes were terminated through taskkill")
        else:
            os.killpg(os.getpgid(process.pid), signal.SIGTERM)
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(process.pid), signal.SIGKILL)
                log_func("[SYSTEM] Process was forcibly killed (SIGKILL)")
            else:
                log_func("[SYSTEM] Process terminated (SIGTERM)")
    except Exception as e:
        log_func(f"[SYSTEM] Error terminating process: {e}")

# ========== BACKEND START / STOP ==========
def start_backend():
    global backend_process
    if backend_process and backend_process.poll() is None:
        log_backend("[BACKEND] Already running")
        return
    run_path = os.path.join(BACKEND_DIR, "run.py")
    if not os.path.exists(run_path):
        log_backend(f"[BACKEND] File {run_path} not found!")
        messagebox.showerror("Error", f"{run_path} not found")
        return
    try:
        env = os.environ.copy()
        pythonpath = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = BACKEND_DIR + os.pathsep + pythonpath

        log_backend(f"[BACKEND] Interpreter: {sys.executable}")
        
        if platform.system() == "Windows":
            creationflags = subprocess.CREATE_NEW_PROCESS_GROUP
            start_new_session = False
        else:
            creationflags = 0
            start_new_session = True
        
        backend_process = subprocess.Popen(
            [sys.executable, run_path],
            cwd=BACKEND_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env=env,
            creationflags=creationflags,
            start_new_session=start_new_session
        )
        log_backend("[BACKEND] Started")
        def read_output():
            for line in iter(backend_process.stdout.readline, ''):
                if not line:
                    break
                log_backend(f"{line.strip()}")
        threading.Thread(target=read_output, daemon=True).start()
        update_ui_state()
    except Exception as e:
        log_backend(f"[BACKEND] Startup error: {e}")
        messagebox.showerror("Error", f"Could not start backend:\n{e}")

def stop_backend():
    global backend_process
    if backend_process and backend_process.poll() is None:
        log_backend("[BACKEND] Stopping...")
        terminate_process_tree(backend_process, log_backend)
        backend_process = None
        log_backend("[BACKEND] Stopped")
    else:
        log_backend("[BACKEND] Not running")
    update_ui_state()

# ========== FRONTEND START / STOP ==========
def start_frontend():
    global frontend_process, NPM_PATH
    
    if frontend_process and frontend_process.poll() is None:
        log_frontend("[FRONTEND] Already running")
        return
    
    if not os.path.exists(os.path.join(FRONTEND_DIR, "package.json")):
        log_frontend("[FRONTEND] package.json not found!")
        messagebox.showerror("Error", "package.json was not found in the frontend folder")
        return

    if not NPM_PATH or not os.path.exists(NPM_PATH):
        if not find_npm():
            if sys.platform == "darwin":
                log_frontend("[FRONTEND] npm not found. Opening settings...")
                response = messagebox.askyesno(
                    "npm not found",
                    "npm was not found in the system. Do you want to:\n\n"
                    "• 'Yes' - select the npm path manually\n"
                    "• 'No' - open npm installation instructions"
                )
                if response:
                    if not ask_npm_path():
                        return
                else:
                    messagebox.showinfo(
                        "Instructions",
                        "1. Install Node.js from https://nodejs.org/\n"
                        "2. OR use Terminal: brew install node\n"
                        "3. OR use NVM: curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash\n"
                        "4. Restart the application"
                    )
                    return
            else:
                if not ask_npm_path():
                    log_frontend("[FRONTEND] Cannot start: npm not found.")
                    messagebox.showerror("Error", "Could not find npm. Select the path manually.")
                    return

    if sys.platform == "darwin" and NPM_PATH and not os.path.exists(NPM_PATH):
        log_frontend(f"[FRONTEND] Selected path does not exist: {NPM_PATH}")
        if not ask_npm_path():
            return

    try:
        if frontend_mode == "dev":
            cmd = [NPM_PATH, "run", "dev"]
            log_frontend("[FRONTEND] Starting dev server (npm run dev)")
        else:
            log_frontend("[FRONTEND] Building project (npm run build)...")
            build_proc = subprocess.run(
                [NPM_PATH, "run", "build"],
                cwd=FRONTEND_DIR,
                capture_output=True,
                text=True
            )
            if build_proc.returncode != 0:
                log_frontend(f"[FRONTEND] Build error:\n{build_proc.stderr}")
                messagebox.showerror("Error", "Frontend build failed")
                return
            log_frontend("[FRONTEND] Build finished, starting preview")
            cmd = [NPM_PATH, "x", "serve", "dist"]
        
        if platform.system() == "Windows":
            creationflags = subprocess.CREATE_NEW_PROCESS_GROUP
            start_new_session = False
        else:
            creationflags = 0
            start_new_session = True
        
        env = os.environ.copy()
        if sys.platform == "darwin" and NPM_PATH:
            npm_dir = os.path.dirname(NPM_PATH)
            env["PATH"] = f"{npm_dir}:{env.get('PATH', '')}"
        
        frontend_process = subprocess.Popen(
            cmd,
            cwd=FRONTEND_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env=env,
            creationflags=creationflags,
            start_new_session=start_new_session
        )
        log_frontend(f"[FRONTEND] Started (mode {frontend_mode})")
        
        def read_output():
            for line in iter(frontend_process.stdout.readline, ''):
                if not line:
                    break
                log_frontend(f"{line.strip()}")
        threading.Thread(target=read_output, daemon=True).start()
        update_ui_state()
        
        if frontend_mode == "dev":
            log_frontend("[FRONTEND] Wait for http://localhost:5173 to start (usually 5-10 seconds)")
            
    except Exception as e:
        log_frontend(f"[FRONTEND] Error: {e}")
        messagebox.showerror("Error", f"Could not start frontend:\n{e}")

def stop_frontend():
    global frontend_process
    if frontend_process and frontend_process.poll() is None:
        log_frontend("[FRONTEND] Stopping...")
        terminate_process_tree(frontend_process, log_frontend)
        frontend_process = None
        log_frontend("[FRONTEND] Stopped")
    else:
        log_frontend("[FRONTEND] Not running")
    update_ui_state()

# ========== DEPENDENCY CHECK AND INSTALLATION ==========
def check_dependencies():
    log_backend("[DEPENDENCY CHECK]")
    req_file = os.path.join(BACKEND_DIR, "requirements.txt")
    if os.path.exists(req_file):
        log_backend("  requirements.txt found. Use 'Install Python dependencies' to install packages")
    else:
        log_backend("  requirements.txt not found. Skipping Python package check.")
    node_modules = os.path.join(FRONTEND_DIR, "node_modules")
    if os.path.exists(node_modules):
        log_frontend("  node_modules found. Frontend dependencies are installed.")
    else:
        log_frontend("  node_modules not found. Click 'Install npm dependencies'.")
    if NPM_PATH and os.path.exists(NPM_PATH):
        log_frontend(f"  npm available: {NPM_PATH}")
    else:
        log_frontend("  npm NOT found! Click 'Install npm dependencies' or select the path manually.")

def install_python_deps():
    req_file = os.path.join(BACKEND_DIR, "requirements.txt")
    if not os.path.exists(req_file):
        log_backend("[PYTHON INSTALL] requirements.txt not found.")
        messagebox.showwarning("Warning", "requirements.txt is missing")
        return
    if sys.platform == "win32":
        cmd = f'start cmd /k "cd /d {BACKEND_DIR} && pip install -r requirements.txt && echo Installation finished. Close this window."'
    elif sys.platform == "darwin":
        script = f'''
        tell application "Terminal"
            do script "cd '{BACKEND_DIR}'; pip install -r requirements.txt; echo 'Installation finished. Press Enter to close'; read"
            activate
        end tell
        '''
        subprocess.Popen(["osascript", "-e", script])
        log_backend("[PYTHON INSTALL] Installation started in Terminal.app")
    else:
        cmd = f'gnome-terminal -- bash -c "cd {BACKEND_DIR}; pip install -r requirements.txt; echo \'Press Enter to close\'; read"'
        subprocess.Popen(cmd, shell=True)
        log_backend("[PYTHON INSTALL] Starting installation in a separate console...")

def install_node_deps():
    global NPM_PATH
    if not os.path.exists(os.path.join(FRONTEND_DIR, "package.json")):
        log_frontend("[NPM INSTALL] package.json not found.")
        messagebox.showwarning("Warning", "package.json is missing")
        return
    
    if not NPM_PATH or not os.path.exists(NPM_PATH):
        if not find_npm():
            if not ask_npm_path():
                log_frontend("[NPM INSTALL] npm not found. Installation is not possible.")
                messagebox.showerror("Error", "npm not found. Select the path manually.")
                return
    
    if sys.platform == "win32":
        cmd = f'start cmd /k "cd /d {FRONTEND_DIR} && {NPM_PATH} install && echo Installation finished. Close this window."'
        subprocess.Popen(cmd, shell=True)
    elif sys.platform == "darwin":
        script = f'''
        tell application "Terminal"
            do script "cd '{FRONTEND_DIR}'; {NPM_PATH} install; echo 'Installation finished. Press Enter to close'; read"
            activate
        end tell
        '''
        subprocess.Popen(["osascript", "-e", script])
        log_frontend("[NPM INSTALL] Installation started in Terminal.app")
    else:
        cmd = f'gnome-terminal -- bash -c "cd {FRONTEND_DIR}; {NPM_PATH} install; echo \'Press Enter to close\'; read"'
        subprocess.Popen(cmd, shell=True)
        log_frontend("[NPM INSTALL] Starting npm install in a separate terminal")

# ========== COPY FROM LOGS ==========
def copy_backend_log():
    copy_log(log_backend_text, "backend")

def copy_frontend_log():
    copy_log(log_frontend_text, "frontend")

def copy_log(text_widget, name):
    try:
        if text_widget.tag_ranges("sel"):
            selected = text_widget.get("sel.first", "sel.last")
        else:
            selected = text_widget.get(1.0, END).rstrip("\n")
    except TclError:
        selected = text_widget.get(1.0, END).rstrip("\n")
    if selected.strip():
        root.clipboard_clear()
        root.clipboard_append(selected)
        root.update()
        log_backend(f"[SYSTEM] Text from {name} log copied to clipboard")
    else:
        log_backend(f"[SYSTEM] Nothing to copy in {name} log")

# ========== UI UPDATE ==========
def update_ui_state():
    backend_running = backend_process and backend_process.poll() is None
    frontend_running = frontend_process and frontend_process.poll() is None
    btn_start_backend.config(state=NORMAL if not backend_running else DISABLED)
    btn_stop_backend.config(state=NORMAL if backend_running else DISABLED)
    btn_start_frontend.config(state=NORMAL if not frontend_running else DISABLED)
    btn_stop_frontend.config(state=NORMAL if frontend_running else DISABLED)

def on_closing():
    if backend_process and backend_process.poll() is None:
        terminate_process_tree(backend_process, log_backend)
    if frontend_process and frontend_process.poll() is None:
        terminate_process_tree(frontend_process, log_frontend)
    root.destroy()
    




# ========== VERSION MANAGEMENT ==========
def split_build_version(version):
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:[-_ ]?(.*))?$", version or "")
    if not match:
        return "0", "0", "0", ""
    suffix = (match.group(4) or "").strip()
    return match.group(1), match.group(2), match.group(3), suffix


def build_backend_version():
    base_version = f"{major_var.get()}.{minor_var.get()}.{patch_var.get()}"
    suffix = backend_suffix_var.get().strip()
    if not suffix:
        return base_version
    suffix = re.sub(r"[^0-9A-Za-z._-]+", "-", suffix).strip(".-_")
    return f"{base_version}-{suffix}" if suffix else base_version


def base_semver(version):
    major, minor, patch, _suffix = split_build_version(version)
    return f"{major}.{minor}.{patch}"


def load_versions():
    """Read backend/app/version.py and return BACKEND_VERSION and API_VERSION."""
    version_file = os.path.join(BACKEND_DIR, "app", "version.py")
    backend_ver = "0.0.0"
    api_ver = "v1"
    if os.path.exists(version_file):
        try:
            with open(version_file, "r", encoding="utf-8") as f:
                content = f.read()
            # Safe exec in a restricted namespace.
            namespace = {}
            exec(content, namespace)
            backend_ver = namespace.get("BACKEND_VERSION", "0.0.0")
            api_ver = namespace.get("API_VERSION", "v1")
        except Exception as e:
            log_backend(f"[VERSIONS] Error reading version.py: {e}")
    return backend_ver, api_ver






def save_backend_version(new_version):
    """Update BACKEND_VERSION in backend/app/version.py while preserving API_VERSION."""
    version_file = os.path.join(BACKEND_DIR, "app", "version.py")
    if not os.path.exists(version_file):
        log_backend(f"[VERSIONS] File {version_file} not found, creating it.")
        with open(version_file, "w", encoding="utf-8") as f:
            f.write(f'BACKEND_VERSION = "{new_version}"\nAPI_VERSION = "v1"\n')
        sync_frontend_package_version(new_version)
        return
    
    # Read the current API_VERSION.
    try:
        with open(version_file, "r", encoding="utf-8") as f:
            content = f.read()
        namespace = {}
        exec(content, namespace)
        api_ver = namespace.get("API_VERSION", "v1")
    except Exception as e:
        log_backend(f"[VERSIONS] Error reading API_VERSION: {e}, keeping v1")
        api_ver = "v1"
    
    # Rewrite the file with the new BACKEND_VERSION.
    new_content = f'BACKEND_VERSION = "{new_version}"\nAPI_VERSION = "{api_ver}"\n'
    try:
        with open(version_file, "w", encoding="utf-8") as f:
            f.write(new_content)
        log_backend(f"[VERSIONS] BACKEND_VERSION updated to {new_version}")
        sync_frontend_package_version(new_version)
    except Exception as e:
        log_backend(f"[VERSIONS] Error saving version.py: {e}")


def sync_frontend_package_version(new_version):
    """Sync frontend package files from BACKEND_VERSION for release naming."""
    package_version = base_semver(new_version)
    package_file = os.path.join(FRONTEND_DIR, "package.json")
    if not os.path.exists(package_file):
        log_frontend(f"[VERSIONS] package.json not found, package version was not updated")
        return

    try:
        with open(package_file, "r", encoding="utf-8") as f:
            package_data = json.load(f)

        package_data["version"] = package_version

        with open(package_file, "w", encoding="utf-8") as f:
            json.dump(package_data, f, ensure_ascii=False, indent=2)
            f.write("\n")

        log_frontend(f"[VERSIONS] frontend/package.json version updated to {package_version}")
    except Exception as e:
        log_frontend(f"[VERSIONS] Error updating package.json: {e}")

    package_lock_file = os.path.join(FRONTEND_DIR, "package-lock.json")
    if not os.path.exists(package_lock_file):
        return

    try:
        with open(package_lock_file, "r", encoding="utf-8") as f:
            lock_data = json.load(f)

        lock_data["version"] = package_version
        if isinstance(lock_data.get("packages"), dict) and isinstance(lock_data["packages"].get(""), dict):
            lock_data["packages"][""]["version"] = package_version

        with open(package_lock_file, "w", encoding="utf-8") as f:
            json.dump(lock_data, f, ensure_ascii=False, indent=2)
            f.write("\n")

        log_frontend(f"[VERSIONS] frontend/package-lock.json version updated to {package_version}")
    except Exception as e:
        log_frontend(f"[VERSIONS] Error updating package-lock.json: {e}")


'''
def on_set_version():
    new_ver = build_backend_version()
    save_backend_version(new_ver)
    log_backend(f"[VERSION] New Backend version set: {new_ver}")
'''


def on_set_backend_version():
    new_ver = build_backend_version()
    save_backend_version(new_ver)
    log_backend(f"[VERSION] New Backend version set: {new_ver}")


# Load current versions.
def update_versions_display():
    # Backend and API.
    backend_ver, api_ver = load_versions()
    major, minor, patch, suffix = split_build_version(backend_ver)
    if backend_ver:
        major_var.set(major); minor_var.set(minor); patch_var.set(patch); backend_suffix_var.set(suffix)
    else:
        major_var.set("0"); minor_var.set("0"); patch_var.set("0"); backend_suffix_var.set("")
        log_backend(f"[VERSIONS] Unexpected BACKEND_VERSION format: {backend_ver}")
    label_api_value.config(text=api_ver)

    # Frontend
    frontend_ver = load_frontend_version()
    parts = frontend_ver.split('.')
    if len(parts) == 3:
        fe_major_var.set(parts[0]); fe_minor_var.set(parts[1]); fe_patch_var.set(parts[2])
    else:
        fe_major_var.set("0"); fe_minor_var.set("0"); fe_patch_var.set("0")
        log_frontend(f"[VERSIONS] Unexpected FRONTEND_VERSION format: {frontend_ver}")

def on_set_frontend_version():
    new_ver = f"{fe_major_var.get()}.{fe_minor_var.get()}.{fe_patch_var.get()}"
    save_frontend_version(new_ver)
    log_frontend(f"[VERSION] New Frontend version set: {new_ver}")

def load_frontend_version():
    """Read frontend/src/version.js and return FRONTEND_VERSION."""
    version_file = os.path.join(FRONTEND_DIR, "src", "version.js")
    default_ver = "0.0.0"
    if not os.path.exists(version_file):
        log_frontend(f"[VERSIONS] File {version_file} not found")
        return default_ver
    try:
        with open(version_file, "r", encoding="utf-8") as f:
            content = f.read()
        import re
        match = re.search(r'FRONTEND_VERSION\s*=\s*["\']([\d.]+)["\']', content)
        if match:
            return match.group(1)
        else:
            log_frontend(f"[VERSIONS] Could not find FRONTEND_VERSION in {version_file}")
            return default_ver
    except Exception as e:
        log_frontend(f"[VERSIONS] Error reading version.js: {e}")
        return default_ver


def save_frontend_version(new_version):
    """Update FRONTEND_VERSION in frontend/src/version.js by rewriting the file."""
    version_file = os.path.join(FRONTEND_DIR, "src", "version.js")
    # New content: one line only.
    new_content = f'// frontend/src/version.js\nexport const FRONTEND_VERSION = "{new_version}"\n'
    try:
        with open(version_file, "w", encoding="utf-8") as f:
            f.write(new_content)
        log_frontend(f"[VERSIONS] FRONTEND_VERSION updated to {new_version}")
    except Exception as e:
        log_frontend(f"[VERSIONS] Error saving version.js: {e}")



def execute_git_commands_in_terminal(commit_message):
    """Open a terminal and run git add -A, git commit -m message, git push."""
    project_root = PROJECT_ROOT
    
    if platform.system() == "Windows":
        safe_msg = commit_message.replace('"', '\\"')
        commands = f'cd /d "{project_root}" && git add -A && git commit -m "{safe_msg}" && git push'
        full_cmd = f'cmd /k "{commands} && echo. && echo Press any key to close... && pause > nul"'
        subprocess.Popen(full_cmd, shell=True)
    elif platform.system() == "Darwin":   # macOS
        safe_msg = commit_message.replace("'", "'\\''")
        script = f'''
        tell application "Terminal"
            do script "cd '{project_root}'; git add -A; git commit -m '{safe_msg}'; git push; echo 'Press Enter to close'; read"
            activate
        end tell
        '''
        subprocess.Popen(["osascript", "-e", script])
    else:                                 # Linux
        safe_msg = commit_message.replace("'", "'\\''")
        commands = f'cd {project_root} && git add -A && git commit -m \'{safe_msg}\' && git push'
        cmd = f'gnome-terminal -- bash -c "{commands}; echo \'Press Enter to close\'; read" 2>/dev/null || xterm -e "{commands}; echo \'Press Enter to close\'; read"'
        subprocess.Popen(cmd, shell=True)


def set_mode(mode):
    global frontend_mode
    frontend_mode = mode
    log_frontend(f"[FRONTEND] Selected mode: {mode}")



def open_git_status():
    """Run gsf/status.bat in a separate console window."""
    project_root = PROJECT_ROOT
    bat_path = os.path.join(project_root, "gsf", "status.bat")

    if not os.path.exists(bat_path):
        log_backend(f"[GIT] File not found: {bat_path}")
        messagebox.showerror("Error", f"{bat_path} not found\nCheck that the gsf folder and status.bat file exist")
        return

    try:
        if platform.system() == "Windows":
            # Create a new process in a separate console window
            subprocess.Popen(
                [bat_path],
                cwd=project_root,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            log_backend("[GIT] status.bat started in a new window")
        else:
            # For macOS/Linux, keep the old method or show a warning
            log_backend("[GIT] status.bat works only on Windows")
            messagebox.showinfo("Not supported", "The .bat file is intended for Windows.\nUse the terminal manually.")
    except Exception as e:
        log_backend(f"[GIT] Error starting status.bat: {e}")
        messagebox.showerror("Error", f"Could not start {bat_path}\n{str(e)}")
 


        
def open_git_pull():
    """Run gsf/pull.bat in a separate console window."""
    project_root = PROJECT_ROOT
    bat_path = os.path.join(project_root, "gsf", "pull.bat")

    if not os.path.exists(bat_path):
        log_backend(f"[GIT] File not found: {bat_path}")
        messagebox.showerror("Error", f"{bat_path} not found\nCheck that the gsf folder and pull.bat file exist")
        return

    try:
        if platform.system() == "Windows":
            subprocess.Popen(
                [bat_path],
                cwd=project_root,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            log_backend("[GIT] pull.bat started in a new window")
        else:
            log_backend("[GIT] pull.bat works only on Windows")
            messagebox.showinfo("Not supported", "The .bat file is intended for Windows.\nUse the terminal manually.")
    except Exception as e:
        log_backend(f"[GIT] Error starting pull.bat: {e}")
        messagebox.showerror("Error", f"Could not start {bat_path}\n{str(e)}")
        


# ========== GIT FUNCTION FOR THE SH BUTTON ==========
def git_stash():
    """Run git stash after user confirmation."""
    if not messagebox.askyesno(
        "Confirmation",
        "Are you sure you want to run git stash (hide all unsaved changes)?"
    ):
        return
    
    project_root = PROJECT_ROOT
    try:
        result = subprocess.run(
            ["git", "stash"],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=10
        )
        output = result.stdout + result.stderr
        if not output.strip():
            output = "no output"
    except subprocess.TimeoutExpired:
        output = "Error: git stash timed out"
    except FileNotFoundError:
        output = "Error: git was not found in the system"
    except Exception as e:
        output = f"Error: {e}"
    
    win = Toplevel(root)
    win.title("Git Stash")
    win.geometry("700x500")
    
    text_area = scrolledtext.ScrolledText(win, wrap=WORD, font=("Courier", 10))
    text_area.pack(fill=BOTH, expand=True, padx=5, pady=5)
    text_area.insert(END, output)
    text_area.config(state=DISABLED)
    
    btn_close = Button(win, text="Close", command=win.destroy)
    btn_close.pack(pady=5)




def open_git_push_all():
    """Run gsf/push_upd.bat in a separate console window."""
    project_root = PROJECT_ROOT
    bat_path = os.path.join(project_root, "gsf", "push_upd.bat")

    if not os.path.exists(bat_path):
        log_backend(f"[GIT] File not found: {bat_path}")
        messagebox.showerror("Error", f"{bat_path} not found\nCheck that the gsf folder and push_upd.bat file exist")
        return

    try:
        if platform.system() == "Windows":
            subprocess.Popen(
                [bat_path],
                cwd=project_root,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            log_backend("[GIT] push_upd.bat started in a new window")
        else:
            log_backend("[GIT] push_upd.bat works only on Windows")
            messagebox.showinfo("Not supported", "The .bat file is intended for Windows.\nUse the terminal manually.")
    except Exception as e:
        log_backend(f"[GIT] Error starting push_upd.bat: {e}")
        messagebox.showerror("Error", f"Could not start {bat_path}\n{str(e)}")




def open_git_push_with_commit():
    """Open a commit message dialog, then run git add -A, git commit, git push in a terminal."""
    dialog = Toplevel(root)
    dialog.title("Enter commit message")
    dialog.geometry("500x300")
    
    Label(dialog, text="Commit message:").pack(pady=5)
    
    text_edit = scrolledtext.ScrolledText(dialog, wrap=WORD, height=10, font=("Courier", 10))
    text_edit.pack(fill=BOTH, expand=True, padx=5, pady=5)
    
    commit_msg = ""
    
    def on_ok():
        nonlocal commit_msg
        commit_msg = text_edit.get("1.0", END).strip()
        if not commit_msg:
            messagebox.showwarning("Warning", "Commit message cannot be empty")
            return
        dialog.destroy()
        execute_git_commands_in_terminal(commit_msg)
    
    def on_cancel():
        dialog.destroy()
    
    btn_frame = Frame(dialog)
    btn_frame.pack(pady=5)
    Button(btn_frame, text="OK", command=on_ok, width=10).pack(side=LEFT, padx=5)
    Button(btn_frame, text="Cancel", command=on_cancel, width=10).pack(side=LEFT, padx=5)
    
    dialog.transient(root)
    dialog.grab_set()
    root.wait_window(dialog)



    

# ========== BUILD GUI (2x2 GRID) ==========
root = Tk()
root.title("ASTROlog site control (Backend + Frontend)")
root.geometry(GEOMETRY)

# Main container for all control blocks (2 rows, 2 columns)
main_frame = Frame(root)
main_frame.pack(fill="x", padx=10, pady=5)
main_frame.columnconfigure(0, weight=1)
main_frame.columnconfigure(1, weight=1)

# ---- Row 0: Backend and Frontend ----
frame_backend = LabelFrame(main_frame, text="Backend (run.py)", padx=10, pady=5)
frame_backend.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

frame_frontend = LabelFrame(main_frame, text="Frontend (Vite)", padx=10, pady=5)
frame_frontend.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

# Backend contents
btn_start_backend = Button(frame_backend, text="Start server (1)", command=start_backend, width=20)
btn_start_backend.pack(side="left", padx=5, pady=5)
btn_stop_backend = Button(frame_backend, text="Stop server (2)", command=stop_backend, width=20)
btn_stop_backend.pack(side="left", padx=5, pady=5)
btn_clear_backend = Button(frame_backend, text="Clear Backend", command=clear_backend_log, width=20)
btn_clear_backend.pack(side="left", padx=5, pady=5)

# Frontend contents
mode_var = StringVar(value="dev")
Radiobutton(frame_frontend, text="dev (npm run dev)", variable=mode_var, value="dev", command=lambda: set_mode("dev")).pack(anchor="w")

'''Radiobutton(frame_frontend, text="prod (build + preview)", variable=mode_var, value="prod", command=lambda: set_mode("prod")).pack(anchor="w")'''


#UI

btn_start_frontend = Button(frame_frontend, text="Start frontend (2)", command=start_frontend, width=20)
btn_start_frontend.pack(side="left", padx=5, pady=5)
btn_stop_frontend = Button(frame_frontend, text="Stop frontend (1)", command=stop_frontend, width=20)
btn_stop_frontend.pack(side="left", padx=5, pady=5)
btn_clear_frontend = Button(frame_frontend, text="Clear Frontend", command=clear_frontend_log, width=20)
btn_clear_frontend.pack(side="left", padx=5, pady=5)

# ---- Row 1: Dependencies and GIT ----
frame_deps = LabelFrame(main_frame, text="Dependencies", padx=10, pady=5)
frame_deps.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

frame_git = LabelFrame(main_frame, text="GIT", padx=10, pady=5)
frame_git.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

# Dependency buttons
btn_check = Button(frame_deps, text="Check dependencies", command=check_dependencies, width=20)
btn_check.pack(side="left", padx=5, pady=5)
btn_pip = Button(frame_deps, text="Install Python dependencies", command=install_python_deps, width=25)
btn_pip.pack(side="left", padx=5, pady=5)
btn_npm = Button(frame_deps, text="Install npm dependencies", command=install_node_deps, width=25)
btn_npm.pack(side="left", padx=5, pady=5)

# GIT buttons
btn_git_st = Button(frame_git, text="status", width=5, command=open_git_status)
btn_git_st.pack(side="left", padx=3, pady=5)
btn_git_pl = Button(frame_git, text="pull", width=5, command=open_git_pull)
btn_git_pl.pack(side="left", padx=3, pady=5)
btn_git_pu = Button(frame_git, text="push upd", width=9, command=open_git_push_all)
btn_git_pu.pack(side="left", padx=3, pady=5)
btn_git_pc = Button(frame_git, text="push commit", width=12, command=open_git_push_with_commit)
btn_git_pc.pack(side="left", padx=3, pady=5)
#btn_git_sh = Button(frame_git, text="SH", width=5, command=git_stash)
#btn_git_sh.pack(side="left", padx=3, pady=5)

# ========== SOFTWARE VERSION BLOCK (horizontal row) ==========
frame_versions = LabelFrame(main_frame, text="Software versions", padx=10, pady=5)
frame_versions.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)

versions_row = Frame(frame_versions)
versions_row.pack(side="top", fill="x", pady=5)

# ---- Backend (spinboxes + button) ----
backend_block = Frame(versions_row)
backend_block.pack(side="left", padx=10)
Label(backend_block, text="Backend version:").pack(side="left", padx=(0, 5))

major_var = StringVar(value="0")
minor_var = StringVar(value="0")
patch_var = StringVar(value="0")
backend_suffix_var = StringVar(value="")

major_spin = Spinbox(backend_block, from_=0, to=99, width=3, textvariable=major_var, state='readonly')
major_spin.pack(side="left", padx=1)
Label(backend_block, text=".").pack(side="left")
minor_spin = Spinbox(backend_block, from_=0, to=99, width=3, textvariable=minor_var, state='readonly')
minor_spin.pack(side="left", padx=1)
Label(backend_block, text=".").pack(side="left")
patch_spin = Spinbox(backend_block, from_=0, to=99, width=3, textvariable=patch_var, state='readonly')
patch_spin.pack(side="left", padx=1)

Label(backend_block, text="Build text:").pack(side="left", padx=(8, 5))
backend_suffix_entry = Entry(backend_block, width=18, textvariable=backend_suffix_var)
backend_suffix_entry.pack(side="left", padx=1)



btn_set_backend = Button(backend_block, text="Set", command=on_set_backend_version)
btn_set_backend.pack(side="left", padx=10)



# ---- Frontend (spinboxes + button) ----
frontend_block = Frame(versions_row)
frontend_block.pack(side="left", padx=10)
Label(frontend_block, text="Frontend version:").pack(side="left", padx=(0, 5))

fe_major_var = StringVar(value="0")
fe_minor_var = StringVar(value="0")
fe_patch_var = StringVar(value="0")

fe_major_spin = Spinbox(frontend_block, from_=0, to=99, width=3, textvariable=fe_major_var, state='readonly')
fe_major_spin.pack(side="left", padx=1)
Label(frontend_block, text=".").pack(side="left")
fe_minor_spin = Spinbox(frontend_block, from_=0, to=99, width=3, textvariable=fe_minor_var, state='readonly')
fe_minor_spin.pack(side="left", padx=1)
Label(frontend_block, text=".").pack(side="left")
fe_patch_spin = Spinbox(frontend_block, from_=0, to=99, width=3, textvariable=fe_patch_var, state='readonly')
fe_patch_spin.pack(side="left", padx=1)



btn_set_frontend = Button(frontend_block, text="Set", command=on_set_frontend_version)
btn_set_frontend.pack(side="left", padx=10)


# ---- API (read-only) ----
api_block = Frame(versions_row)
api_block.pack(side="left", padx=20)
Label(api_block, text="API version:").pack(side="left", padx=(0, 5))
label_api_value = Label(api_block, text="unknown")
label_api_value.pack(side="left")

update_versions_display()


# ========== LOG BLOCK ==========
logs_frame = Frame(root)
logs_frame.pack(fill="both", expand=True, padx=10, pady=5)

left_frame = LabelFrame(logs_frame, text="Server log (Backend)", padx=5, pady=5)
left_frame.pack(side="left", fill="both", expand=True, padx=5)
log_backend_text = scrolledtext.ScrolledText(left_frame, height=backend_log_h, state="normal")
log_backend_text.pack(fill="both", expand=True)
btn_copy_backend = Button(left_frame, text="Copy server log", command=copy_backend_log)
btn_copy_backend.pack(pady=5)

right_frame = LabelFrame(logs_frame, text="Frontend log", padx=5, pady=5)
right_frame.pack(side="left", fill="both", expand=True, padx=5)
log_frontend_text = scrolledtext.ScrolledText(right_frame, height=frontend_log_h, state="normal")
log_frontend_text.pack(fill="both", expand=True)
btn_copy_frontend = Button(right_frame, text="Copy frontend log", command=copy_frontend_log)
btn_copy_frontend.pack(pady=5)

create_ansi_tags(log_backend_text)
create_ansi_tags(log_frontend_text)

log_backend_text.bind("<Control-c>", lambda event: copy_backend_log())
log_backend_text.bind("<Command-c>", lambda event: copy_backend_log())
log_frontend_text.bind("<Control-c>", lambda event: copy_frontend_log())
log_frontend_text.bind("<Command-c>", lambda event: copy_frontend_log())

# Align frame heights in each row
root.update_idletasks()
max_top_height = max(frame_backend.winfo_reqheight(), frame_frontend.winfo_reqheight())
frame_backend.config(height=max_top_height)
frame_frontend.config(height=max_top_height)
frame_backend.pack_propagate(False)
frame_frontend.pack_propagate(False)

max_bottom_height = max(frame_deps.winfo_reqheight(), frame_git.winfo_reqheight())
frame_deps.config(height=max_bottom_height)
frame_git.config(height=max_bottom_height)
frame_deps.pack_propagate(False)
frame_git.pack_propagate(False)

update_ui_state()
root.protocol("WM_DELETE_WINDOW", on_closing)
find_npm()

root.mainloop()
