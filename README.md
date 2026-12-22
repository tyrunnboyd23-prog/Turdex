# Turdex
A desktop environment in your terminal. Run the script it will make the files and it will make it just run it and tadaa

"TurDex"

A tiny terminal desktop. A whole lot of possibilities.

<p align="center">
  <strong>Terminal-powered desktop environment for Termux and Linux.</strong>
</p><p align="center">
  <img src="https://img.shields.io/badge/Platform-Termux%20%7C%20Linux-ff7900?style=flat-square" />
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=flat-square" />
  <img src="https://img.shields.io/badge/Status-Experimental-orange?style=flat-square" />
</p>---

What is TurDex?

TurDex is a desktop-inspired TUI built with Python and Textual.

It brings desktop-style windows, applications, workspaces and settings into your terminal.

No graphical desktop required. Just your terminal, with a desktop twist.

Features

- Window manager - Open, close, minimize and maximize windows.
- Multiple workspaces - Switch between workspaces 1, 2, 3 and 4.
- Hyprland-inspired mode - A tiled window layout.
- Custom applications - Add your own Python apps.
- Terminal - Run actual terminal commands.
- System information - View system stats.
- Themes - Customize the appearance.
- Compact mode - A thinner desktop layout.
- Mouse support - Interact with windows.
- Settings - Customize your TurDex experience.

Installation

Termux

Run this command:

curl -fsSL https://raw.githubusercontent.com/tyrunnboyd23-prog/Turdex/master/install.sh | bash

Linux

curl -fsSL https://raw.githubusercontent.com/tyrunnboyd23-prog/Turdex/master/install.sh | bash

Then launch:

turdex

Custom applications

TurDex supports custom Python applications.

Put your ".py" files inside:

~/TurDexApps/

They will appear in the TurDex application list.

Keyboard shortcuts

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

Requirements

- Python 3
- Textual
- Termux or Linux
- Git

Screenshots

Screenshots coming soon.

Roadmap

- [ ] More built-in applications
- [ ] More themes
- [ ] Improved window management
- [ ] More workspace features
- [ ] Custom theme support (".tdex")
- [ ] More desktop customization

Credits

Created by "@tyrunnboyd23-prog" (https://github.com/tyrunnboyd23-prog).

---

<p align="center">
  <strong>TurDex</strong><br/>
  <code>~ :]></code><br/>
  Made for the terminal.
</p>
