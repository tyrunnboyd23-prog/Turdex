▌TurDex

Your terminal. Reimagined.

A lightweight, desktop-inspired terminal environment for Linux.

TurDex transforms your terminal into an interactive desktop with windows, workspaces, built-in applications and customization.

<p align="center">
  <img src="https://img.shields.io/badge/PLATFORM-LINUX-ff7900?style=for-the-badge" />
  <img src="https://img.shields.io/badge/BUILT_WITH-PYTHON-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/STATUS-EXPERIMENTAL-orange?style=for-the-badge" />
</p>---

Preview

┌──────────────────────────────────────────────────────────┐
│  TurDex     CPU 12%    RAM 54%       1   2   3   4       │
├──────────────┬──────────────────────────────┬────────────┤
│ START        │                              │ RUNNING    │
│              │       TERMINAL               │            │
│ Applications │  $ Welcome to TurDex         │ Terminal   │
│              │                              │ Settings   │
│  Terminal    │  $                            │ Dextch     │
│  Dextch      │                              │            │
│  Pong        │                              │            │
│  Settings    │                              │            │
│  Tutorial    │                              │            │
├──────────────┴──────────────────────────────┴────────────┤
│  START       TERM       DEXTCH       PONG       EXIT      │
└──────────────────────────────────────────────────────────┘

Illustrative concept, not an actual screenshot.

Features

Feature| Description
Window manager| Open, move, resize, minimize and maximize windows
Workspaces| Four separate numbered workspaces
Hypr mode| Tiled desktop layout
Custom apps| Load your own Python applications
Terminal| Execute real shell commands
System monitor| View CPU, RAM and system information
Themes| Customize TurDex's appearance
Compact mode| Thinner desktop layout
Mouse support| Interact with windows
Settings| Configure your environment

Installation

One-command installer

curl -fsSL https://raw.githubusercontent.com/tyrunnboyd23-prog/Turdex/master/install.sh | bash

Requirements

- Linux
- Python 3
- Git
- pip
- Python venv support

Textual is installed automatically by the installer.

Required packages

Debian / Ubuntu / Linux Mint

sudo apt update
sudo apt install python3 python3-pip python3-venv git

Arch Linux / CachyOS

sudo pacman -S python python-pip git

Fedora

sudo dnf install python3 python3-pip git

openSUSE

sudo zypper install python3 python3-pip git

Launch

Run:

python ~/turdex.py

Why isn't there a "turdex" command?

We couldn't afford making it a command.

Custom applications

TurDex supports custom Python applications.

Place your ".py" files inside:

~/TurDexApps/

Example:

TurDexApps/
├── calculator.py
├── notes.py
└── my_app.py

Your applications will appear in the TurDex app list.

Keyboard controls

Shortcut| Action
"Ctrl + Q"| Quit TurDex
Arrow keys| Move or resize selected window
"Enter"| Finish current action
"Escape"| Cancel current action

Project structure

Turdex/
├── turdex.py
├── install.sh
├── requirements.txt
├── README.md
└── assets/

Roadmap

- [ ] More built-in applications
- [ ] Improved window management
- [ ] More workspace features
- [ ] Custom ".tdex" themes
- [ ] More desktop customization
- [ ] Additional layouts
- [ ] Better installer and update system

Bug reports

Found something broken?

Open a GitHub Issue and include:

- What happened
- What you expected
- Your Linux distribution
- Any error messages

Author

Created by "@tyrunnboyd23-prog" (https://github.com/tyrunnboyd23-prog).

Repository: "github.com/tyrunnboyd23-prog/Turdex" (https://github.com/tyrunnboyd23-prog/Turdex)

---

<p align="center">TurDex

"~ :]>"

A desktop in your terminal.

Made with Python, Textual and questionable funding.

</p>
