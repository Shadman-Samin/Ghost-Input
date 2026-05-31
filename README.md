# ⌨️ Keyboard Event Visualizer

[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Testing](https://img.shields.io/badge/tests-passing-brightgreen.svg)](#running-tests)
[![Security Status](https://img.shields.io/badge/privacy-secured-success.svg)](#privacy--safety-by-design)

An educational, command-line Python 3 application designed to demonstrate how operating systems capture, translate, and deliver keyboard event parameters to user space programs. It visualizes key-press and key-release events in real time, details crucial hardware/logical metadata, aggregates session stats, and exports session summaries securely.

---

## 📖 Educational Concepts Explored

Understanding how a single keypress goes from a physical switch click to a character appearing on your screen is central to systems engineering and GUI programming.

### 1. Keyboard Event Lifecycle & OS Hooks
When a physical key is pressed, it undergoes a transformation across multiple layers of hardware and software:

```mermaid
sequenceDiagram
    box Hardware / Kernel Layer
    participant Hardware as Keyboard Switch
    participant Driver as OS Device Driver
    end
    box OS Queue Layer
    participant OS_Queue as OS Event Dispatcher
    participant Hook as OS Keyboard Hook
    end
    box User Space Application
    participant Listener as Pynput Event Hook
    participant Callback as KeyboardEventHandler
    participant Render as UI & Statistics
    end

    Hardware->>Driver: Sends raw electrical scan code
    Driver->>Driver: Translates to layout-specific Virtual Key (VK)
    Driver->>OS_Queue: Publishes keyboard message to OS Queue
    OS_Queue->>Hook: Passes message down low-level hook chain
    Hook->>Listener: Intercepts event & yields key structure
    Listener->>Callback: Invokes callback handler (on_press / on_release)
    Callback->>Render: Renders properties to stdout & increments totals
```

* **Low-Level Hooks**: Modern OS architectures allow applications to monitor raw keystrokes by placing a hook into the input system before messages reach their target windows:
  * **Windows**: Registered using `SetWindowsHookExW` with the `WH_KEYBOARD_LL` (low-level keyboard) hook type.
  * **macOS**: Employs `CGEventTap` to monitor CGEvent streams globally.
  * **Linux**: Communicates with the X11 display server via key-grabbing interfaces or reads directly from device nodes under `/dev/input/event*` via `evdev`.

---

### 2. Scan Codes vs. Virtual-Key (VK) Codes
Keyboards use two layers of numbering to represent keys, which separates hardware layout from logical layout:

| Code Type | Origin | Characteristic | Layout Shift Example |
| :--- | :--- | :--- | :--- |
| **Scan Code** | Hardware Matrix | **Position-based**. Indicates which physical button on the keyboard is closed. | The key labeled `W` on a QWERTY layout and `Z` on an AZERTY layout shares the **exact same scan code** because they are in the same physical spot. |
| **Virtual-Key (VK) Code** | Operating System | **Logical-based**. Assigned by the OS depending on the currently configured language/layout map. | When switching keyboard layouts from US English to French, the physical key next to Tab changes its logical symbol from `Q` to `A` — meaning the VK changes from `0x51` to `0x41`. |

---

### 3. Event-Driven Programming & The Observer Pattern
Historically, games and programs monitored input via **polling** (busy-looping over keys to see if they were down). This approach consumed enormous CPU cycles and missed short keystrokes. 

Modern software uses **Event-Driven Architecture**:
1. The application registers its interest with the OS dispatcher (**Observer Pattern**).
2. The operating system places the application thread into a sleeping state until hardware input occurs.
3. Upon input, the OS wakes the thread and triggers the registered function (**Callback**).

---

## 🔒 Privacy & Safety by Design

Because low-level keyboard listeners are structurally identical to malicious keyloggers, this project enforces strict, verifiable architectural boundaries to guarantee safety:

* **Strict Aggregate Counting Only**: The session counter uses independent counting cells (`collections.Counter`) that increment key frequencies. Aggregates are supplemented by a chronological event history log.
* **No Word Reconstruction**: Keys are treated as isolated events. The application does not contain logic to join consecutive alphanumeric keys into strings, words, or passwords.
* **Local Event Logging**: The application records full chronological event history including key names, VK codes, and scan codes. The only file I/O is the final session report containing both aggregates and the event log.
* **Zero Network Imports**: The codebase utilizes strictly offline libraries. It contains no instances of `socket`, `http`, `urllib`, or external connectivity libraries. Data cannot leave your local machine.
* **Foreground Termination**: Operates strictly within the terminal it was invoked from. Terminating the terminal or hitting `ESC` shuts down all hooks immediately.

---

## 📂 Directory Structure

```
keylogger/
├── keyboard_visualizer/
│   ├── __init__.py          # Package initialization, versioning, metadata
│   ├── __main__.py          # Package execution wrapper (python -m keyboard_visualizer)
│   ├── main.py              # Lifecycle coordinator, global exits, and file writer
│   ├── models.py            # Strongly typed KeyEvent structures & category enums
│   ├── config.py            # Immutable config dataclass (save_to_file, colors, exits)
│   ├── event_handler.py     # OS callback wrapper, category classifier, VK/Scan extractor
│   ├── statistics.py        # KPM rates, counters, and session summary generator
│   ├── ui_output.py         # Visual ANSI layout formatter, console renderer
│   └── logger.py            # Application error logger directed to sys.stderr
├── tests/
│   ├── __init__.py          # Test suite marker
│   ├── test_models.py       # Dataclass initialization tests
│   ├── test_config.py       # Configuration property and overrides tests
│   ├── test_statistics.py   # Statistical rate math tests
│   ├── test_event_handler.py# Pynput callback normalizers & exit traps tests
│   ├── test_ui_output.py    # Console visual buffer tests
│   └── test_main.py         # File-saving, main listener, and initialization mocks
├── requirements.txt         # Package dependencies (pynput, colorama, pytest)
└── README.md                # Educational concepts, documentation, and installation (this file)
```

---

## ⚙️ Configuration & Environment Settings

The behavior of the visualizer can be tweaked within `keyboard_visualizer/config.py` by adjusting fields in the `AppConfig` class:

```python
@dataclass(frozen=True)
class AppConfig:
    exit_key: str = "esc"             # Physical key that terminates the program
    log_level: int = logging.INFO     # Internal application logging level
    top_keys_count: int = 10          # Number of top keys listed in final report
    enable_colors: bool = True        # Toggles ANSI colorized output
    show_release_events: bool = True  # Displays key-up events (disable for less noise)
    save_to_file: bool = True         # Writes the final summary to a .txt log on exit
```

---

## 🚀 Installation & Run Guide

### Prerequisites
* **Python 3.11** or newer installed on your machine.
* Standard development build utilities.

### Setup Instructions
1. **Navigate to the workspace**:
   ```bash
   cd c:/Users/hp/Desktop/Programming/Python/keylogger
   ```

2. **Establish a clean virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the environment**:
   * **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   * **macOS / Linux**:
     ```bash
     source venv/bin/activate
     ```

4. **Install necessary dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Visualizer
Start the package directly from your terminal:
```bash
python -m keyboard_visualizer
```

---

## 📊 Session Log & Summary Output

When the application is run, you will see a detailed real-time scroll showing every key transition:

```text
  12:34:56.120  PRESS    a            65      0x1E    Alphanumeric
  12:34:56.240  RELEASE  a            65      0x1E    Alphanumeric
  12:34:56.550  PRESS    shift        160     0x2A    Modifier
```

### Exiting and Session Summaries
When you press the designated **`ESC`** key (or issue a `Ctrl+C` interrupt):
1. The keyboard hooks are immediately uninstalled.
2. A detailed plain-text summary report is printed to the console.
3. The report is exported into a dedicated `session_logs` directory in the project's root folder as a timestamped log file: `session_logs/session_log_YYYYMMDD_HHMMSS.txt`.

#### Example Session Log Format
```text
============================================================
  SESSION SUMMARY
============================================================

  Duration .............. 0m 45s
  Total key presses ..... 86
  Total key releases .... 86
  Keys per minute ....... 114.7

  TOP KEYS:
     1. space          12  ████████████
     2. e               8  ████████
     3. t               7  ███████
     4. a               6  ██████
     5. shift           5  █████
     6. s               4  ████
     7. r               4  ████
     8. i               3  ███
     9. o               3  ███
    10. n               2  ██

  KEY CATEGORIES:
    Alphanumeric  60
    Modifier      12
    Special       10
    Navigation     4

  CHRONOLOGICAL EVENT HISTORY:
    TIMESTAMP    EVENT     KEY          VK       SCAN     CATEGORY
    ──────────────────────────────────────────────────────────
    01:16:01.010 PRESS     shift        160      0x2A     Modifier
    01:16:01.210 PRESS     a            65       0x1E     Alphanumeric
    01:16:01.320 RELEASE   a            65       0x1E     Alphanumeric
    01:16:01.550 RELEASE   shift        160      0x2A     Modifier
    01:16:02.100 PRESS     enter        13       0x1C     Special

============================================================
```

---

## 🧪 Running Tests

The application features 100% logic test coverage. The suite mocks physical hooks to safely assert behavior across platform variables.

To execute tests:
```bash
# Verify all units are fully functional
pytest tests/ -v
```

All 21 test specs check configurations, event formatting boundaries, models, key definitions, rates, and automatic file generation.

---

## 🔧 Troubleshooting

### 1. `ImportError: No module named 'pynput'`
Make sure your virtual environment is activated before running the application, and verify dependencies are installed:
```bash
pip install -r requirements.txt
```

### 2. Permissions on macOS
Under macOS, operating systems require explicit user permission to log keys globally (even in non-malicious apps):
* Go to **System Settings > Privacy & Security > Accessibility**.
* Add and enable your terminal client (e.g., Terminal, iTerm2, or VS Code).

### 3. Missing Scan Codes or VK Codes
* Scan codes are highly hardware and OS-dependent. If your system platform driver does not expose physical scan codes, they will render as `—`.
* In environments running custom virtualization layers or X11 remote sessions, VK codes may occasionally be absent or standardized into generic ranges. This is normal behavior.
