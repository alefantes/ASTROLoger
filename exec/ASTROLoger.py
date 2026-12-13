#ASTROLoger/ASTROLoger.py

import subprocess
import sys
import os
import threading
import shutil
import signal
import platform
import re
import glob
from tkinter import *
from tkinter import scrolledtext, messagebox, filedialog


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
    "bg": "#f8f6f2",
    "fg": "#222834",
    "muted": "#6c7280",

    "panel": "#ffffff",
    "panel_alt": "#eef3fa",
    "border": "#d0d7e4",

    "primary": "#4a74df",
    "primary_dark": "#315bc6",
    "accent": "#f3c98a",
    "danger": "#e33d5a",

    "log_bg": "#ffffff",
    "log_fg": "#222834",
    "log_muted": "#6c7280",
    "log_select_bg": "#dce7ff",
    "log_select_fg": "#222834",

    "insert": "#222834",
}

# ========== THEMES ==========
def apply_theme():
    theme = LIGHT_THEME

    root.configure(bg=theme["bg"])

    # Main containers
    for widget in [
        control_frame,
        logs_frame,
    ]:
        try:
            widget.configure(bg=theme["bg"])
        except Exception:
            pass

    # Frames and section labels
    for widget in [
        frame_backend,
        frame_frontend_controls,
        left_frame,
        right_frame,
    ]:
        try:
            widget.configure(
                bg=theme["bg"],
                fg=theme["fg"],
                bd=1,
                relief="solid",
                highlightthickness=1,
                highlightbackground=theme["border"],
                highlightcolor=theme["primary"],
            )
        except Exception:
            pass

    # Only update radio background/text, not system button states
    try:
        rb_dev.configure(
            bg=theme["bg"],
            fg=theme["fg"],
            activebackground=theme["bg"],
            activeforeground=theme["fg"],
            selectcolor=theme["bg"],
            highlightthickness=0,
        )
    except Exception:
        pass

    # Logs
    for log_widget in [
        log_backend_text,
        log_frontend_text,
    ]:
        try:
            log_widget.configure(
                bg=theme["log_bg"],
                fg=theme["log_fg"],
                insertbackground=theme["insert"],
                selectbackground=theme["log_select_bg"],
                selectforeground=theme["log_select_fg"],
                relief="flat",
                bd=0,
                highlightthickness=1,
                highlightbackground=theme["border"],
                highlightcolor=theme["primary"],
            )
        except Exception:
            pass

    # ANSI log tags
    for log_widget in [
        log_backend_text,
        log_frontend_text,
    ]:
        try:
            log_widget.tag_config("ansi_0", foreground=theme["log_fg"], font=("TkFixedFont", 10))
            log_widget.tag_config("ansi_30", foreground=theme["log_muted"])
            log_widget.tag_config("ansi_90", foreground=theme["log_muted"])

            log_widget.tag_config("ansi_31", foreground=theme["danger"])
            log_widget.tag_config("ansi_91", foreground=theme["danger"])

            log_widget.tag_config("ansi_32", foreground="#74d99f")
            log_widget.tag_config("ansi_92", foreground="#8ee8b5")

            log_widget.tag_config("ansi_33", foreground=theme["accent"])
            log_widget.tag_config("ansi_93", foreground="#ffc65c")

            log_widget.tag_config("ansi_34", foreground=theme["primary"])
            log_widget.tag_config("ansi_94", foreground="#8ea6ff")

            log_widget.tag_config("ansi_35", foreground="#c99cff")
            log_widget.tag_config("ansi_95", foreground="#ddbaff")

            log_widget.tag_config("ansi_36", foreground="#7fd7ff")
            log_widget.tag_config("ansi_96", foreground="#a6e6ff")

            log_widget.tag_config("ansi_37", foreground=theme["log_fg"])
            log_widget.tag_config("ansi_97", foreground=theme["fg"])
        except Exception:
            pass

    root.update_idletasks()

# ========== ANSI AND \r ==========
def create_ansi_tags(text_widget):
    """Create tags for ANSI colors and styles."""
    # Colors (normal and bright): Tkinter standard names only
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
    # Bold font
    text_widget.tag_config('ansi_1', font=('TkFixedFont', 10, 'bold'))
    # Reset (normal font and default color)
    text_widget.tag_config('ansi_0', foreground=LIGHT_THEME['log_fg'], font=('TkFixedFont', 10))

def parse_ansi_and_insert(text_widget, text):
    """Parse ANSI sequences and insert tagged text."""
    if not text:
        return
    # Handle carriage return \r at line end (progress bars)
    if text.endswith('\r'):
        try:
            last_line_start = text_widget.index("end-2c linestart")
            text_widget.delete(last_line_start, "end-1c")
        except TclError:
            pass
        text = text.rstrip('\r')
    # Replace internal \r with \n (simplified)
    text = text.replace('\r', '\n')

    ansi_re = re.compile(r'\033\[([0-9;]*?)m')
    pos = 0
    current_tags = []
    # Find all ANSI sequences
    for match in ansi_re.finditer(text):
        start, end = match.span()
        # Text before the sequence
        if start > pos:
            chunk = text[pos:start]
            if chunk:
                text_widget.insert(END, chunk, tuple(current_tags) if current_tags else ())
        # Update current tags from codes
        codes = match.group(1).split(';')
        for code in codes:
            if code == '' or code == '0':
                current_tags = ['ansi_0']
            elif code == '1':
                if 'ansi_1' not in current_tags:
                    current_tags.append('ansi_1')
            elif code in ('30','31','32','33','34','35','36','37','90','91','92','93','94','95','96','97'):
                # Remove previous color tag
                current_tags = [t for t in current_tags if not t.startswith('ansi_3') and not t.startswith('ansi_9')]
                current_tags.append(f'ansi_{code}')
        pos = end
    # Remaining text after the last sequence
    if pos < len(text):
        chunk = text[pos:]
        if chunk:
            text_widget.insert(END, chunk, tuple(current_tags) if current_tags else ())
    # Auto-scroll down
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

# ========== NPM SEARCH (IMPROVED MACOS VERSION) ==========
def find_npm():
    """Find npm with macOS, Homebrew, and NVM support."""
    global NPM_PATH
    
    # 1. Direct search through shutil
    npm_exe = shutil.which("npm")
    if npm_exe and os.path.exists(npm_exe):
        NPM_PATH = npm_exe
        log_backend(f"[SYSTEM] npm found (shutil): {NPM_PATH}")
        return True
    
    # 2. Shell search (works in GUI apps)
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
    
    # 3. macOS-specific paths
    possible_paths = [
        "/usr/local/bin/npm",           # Standard path
        "/opt/homebrew/bin/npm",        # Homebrew with Apple Silicon
        "/usr/local/homebrew/bin/npm",  # Homebrew with Intel
        f"{os.path.expanduser('~')}/.nvm/versions/node/*/bin/npm",  # NVM
        f"{os.path.expanduser('~')}/.npm-global/bin/npm",           # npm global
    ]
    
    # Resolve real paths with wildcards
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
    
    # Hint for macOS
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

# ========== FUNCTION FOR FORCIBLY TERMINATING A PROCESS AND ITS CHILDREN ==========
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
    
    # Check package.json
    if not os.path.exists(os.path.join(FRONTEND_DIR, "package.json")):
        log_frontend("[FRONTEND] package.json not found!")
        messagebox.showerror("Error", "package.json was not found in the frontend folder")
        return

    # Find npm
    if not NPM_PATH or not os.path.exists(NPM_PATH):
        if not find_npm():
            # Try again through shell in terminal (for GUI)
            if sys.platform == "darwin":  # macOS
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

    # Extra macOS check: create a symbolic link if needed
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
            # Use npx for serve
            cmd = [NPM_PATH, "x", "serve", "dist"]
        
        # Start process
        if platform.system() == "Windows":
            creationflags = subprocess.CREATE_NEW_PROCESS_GROUP
            start_new_session = False
        else:
            creationflags = 0
            start_new_session = True
        
        # On macOS the correct environment must be passed
        env = os.environ.copy()
        if sys.platform == "darwin" and NPM_PATH:
            # Add npm path to PATH for child processes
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
        
        # Port notification for dev mode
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
        # For macOS: open Terminal.app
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
        # For macOS: open Terminal.app
        script = f'''
        tell application "Terminal"
            do script "cd '{FRONTEND_DIR}'; {NPM_PATH} install; echo 'Installation finished. Press Enter to close'; read"
            activate
        end tell
        '''
        subprocess.Popen(["osascript", "-e", script])
        log_frontend("[NPM INSTALL] Installation started in Terminal.app")
    else:
        # Linux
        cmd = f'gnome-terminal -- bash -c "cd {FRONTEND_DIR}; {NPM_PATH} install; echo \'Press Enter to close\'; read"'
        subprocess.Popen(cmd, shell=True)
        log_frontend("[NPM INSTALL] Starting npm install in a separate terminal")

# ========== COPY FROM LOGS ==========
def copy_backend_log():
    copy_log(log_backend_text, "backend")

def copy_frontend_log():
    copy_log(log_frontend_text, "frontend")

def clear_backend_log():
    clear_log(log_backend_text)

def clear_frontend_log():
    clear_log(log_frontend_text)

def clear_log(text_widget):
    text_widget.delete("1.0", END)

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

# ========== BUILD GUI ==========
root = Tk()
root.title("ASTROlog site control (Backend + Frontend)")
root.geometry(GEOMETRY)

control_frame = Frame(root)
control_frame.pack(fill="x", expand=True, padx=10, pady=5)  # expand=True to stretch horizontally

# Grid setup: two equal-width columns
control_frame.columnconfigure(0, weight=1)
control_frame.columnconfigure(1, weight=1)

frame_backend = LabelFrame(control_frame, text="Backend (run.py)", padx=10, pady=5)
frame_backend.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)  # sticky="nsew" for stretching

frame_frontend_controls = LabelFrame(control_frame, text="Frontend (Vite)", padx=10, pady=5)
frame_frontend_controls.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

# Backend block contents
btn_start_backend = Button(frame_backend, text="Start server (1)", command=start_backend, width=20)
btn_start_backend.pack(side="left", padx=5, pady=5)
btn_stop_backend = Button(frame_backend, text="Stop server (2)", command=stop_backend, width=20)
btn_stop_backend.pack(side="left", padx=5, pady=5)
btn_clear_backend = Button(frame_backend, text="Clear Backend", command=clear_backend_log, width=20)
btn_clear_backend.pack(side="left", padx=5, pady=5)

# Frontend block contents
mode_var = StringVar(value="dev")
#Radiobutton(frame_frontend_controls, text="dev (npm run dev)", variable=mode_var, value="dev", command=lambda: set_mode("dev")).pack(anchor="w")
rb_dev = Radiobutton(
    frame_frontend_controls,
    text="dev (npm run dev)",
    variable=mode_var,
    value="dev",
    command=lambda: set_mode("dev")
)
rb_dev.pack(anchor="w")

def set_mode(mode):
    global frontend_mode
    frontend_mode = mode
    log_frontend(f"[FRONTEND] Selected mode: {mode}")

btn_start_frontend = Button(frame_frontend_controls, text="Start frontend (2)", command=start_frontend, width=20)
btn_start_frontend.pack(side="left", padx=5, pady=5)
btn_stop_frontend = Button(frame_frontend_controls, text="Stop frontend (1)", command=stop_frontend, width=20)
btn_stop_frontend.pack(side="left", padx=5, pady=5)
btn_clear_frontend = Button(frame_frontend_controls, text="Clear Frontend", command=clear_frontend_log, width=20)
btn_clear_frontend.pack(side="left", padx=5, pady=5)

# Log block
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

# Create ANSI tags for logs
create_ansi_tags(log_backend_text)
create_ansi_tags(log_frontend_text)

# Ctrl+C bindings for copying
log_backend_text.bind("<Control-c>", lambda event: copy_backend_log())
log_backend_text.bind("<Command-c>", lambda event: copy_backend_log())
log_frontend_text.bind("<Control-c>", lambda event: copy_frontend_log())
log_frontend_text.bind("<Command-c>", lambda event: copy_frontend_log())

# Align top frame heights
root.update_idletasks()  # Force geometry update
max_height = max(frame_backend.winfo_reqheight(), frame_frontend_controls.winfo_reqheight())
frame_backend.config(height=max_height)
frame_frontend_controls.config(height=max_height)
# Disable automatic resizing so height does not shrink
frame_backend.pack_propagate(False)
frame_frontend_controls.pack_propagate(False)

update_ui_state()
root.protocol("WM_DELETE_WINDOW", on_closing)
find_npm()
apply_theme()

root.mainloop()
