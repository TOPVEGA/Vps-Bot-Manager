<div align="center">

# 🖥️ VEGA VPS Management Bot

**A Telegram-based VPS administration bot for server monitoring, system information, service management, and administrator-controlled maintenance actions.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Telegram](https://img.shields.io/badge/Platform-Telegram-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org/)
[![Python Telegram Bot](https://img.shields.io/badge/Framework-python--telegram--bot-2CA5E0?style=for-the-badge)](https://python-telegram-bot.org/)
[![psutil](https://img.shields.io/badge/Monitoring-psutil-4B5563?style=for-the-badge)](https://psutil.readthedocs.io/)

**VEGA & Logic** · By [@TopVeGa](https://t.me/TopVeGa)

</div>

## Overview

VEGA VPS Management Bot is a Python Telegram bot that provides an administrator-only control panel for viewing VPS resource information and performing selected server maintenance operations.

The project uses `python-telegram-bot` for Telegram interaction and `psutil` to collect system metrics. The main launcher is `main.py`, while the bot handlers, control-panel interface, monitoring functions, and system actions are implemented in `ons.py`.

## Features

### Server monitoring
- View CPU utilization.
- View CPU frequency, statistics, and logical CPU count.
- View RAM usage, including total, used, free, and percentage values.
- View SWAP usage.
- View disk capacity, used space, available space, and utilization percentage.
- View system uptime, boot time, and elapsed time since startup.
- List the five processes with the highest reported CPU usage.

### Telegram control panel
- Inline keyboard dashboard for server operations.
- Separate buttons for server information, disk usage, uptime, and top processes.
- Refresh the control panel message.
- Help text for the service-restart command.
- Confirmation and cancellation buttons before a reboot action.

### Server administration
- Request an operating-system package update using `apt update && apt -y upgrade`.
- Restart a named system service through the `service` command.
- Request a server reboot.
- Restrict commands and callback actions to the configured administrator ID.
- Validate service names against an allowlist-style character pattern before invoking the service command.

### Resource alerts
- Run a scheduled resource check every two hours.
- Send an administrator notification when CPU usage exceeds 80%.
- Send an administrator notification when RAM usage exceeds 80%.

## Project structure

```text
VPS-Bot/
├── main.py   # Bot startup, command registration, polling, and scheduled job
└── ons.py    # Configuration, admin checks, menus, monitoring, and server actions
```

## Technology stack

- **Python** — application runtime.
- **python-telegram-bot** — Telegram Bot API integration using the `Updater`, dispatcher, handlers, and JobQueue interfaces.
- **psutil** — CPU, memory, disk, uptime, and process information.
- **subprocess** — execution of system package and service commands.
- **Linux system utilities** — `apt`, `service`, and `reboot`.

## Requirements

- Python 3.
- A Telegram bot token from [@BotFather](https://t.me/BotFather).
- A numeric Telegram user ID for the administrator.
- A Linux VPS with the system utilities used by the project.
- Python packages:
  - `python-telegram-bot` compatible with the legacy `Updater` / `use_context=True` API used in the source.
  - `psutil`

The supplied ZIP does not contain a `requirements.txt` or dependency lock file. Install compatible packages in a virtual environment and verify the `python-telegram-bot` version against the API used by this code.

Example:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "python-telegram-bot<20" psutil
```

## Configuration

The bot reads its configuration from environment variables in `ons.py`:

| Variable | Description |
|---|---|
| `FACTORY_TOKEN` | Telegram bot token |
| `ADMIN_ID` | Numeric Telegram user ID authorized to use the bot |

Both values must be set before launching the application. The source includes placeholder defaults; the `ADMIN_ID` value is converted to an integer during module import, so leaving the placeholder unchanged will cause startup to fail.

Example:

```bash
export FACTORY_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
export ADMIN_ID="123456789"
```

Replace the example administrator ID with your own numeric Telegram user ID. Do not publish bot tokens or store real credentials in a public repository.

## Installation and startup

1. Extract the project archive.
2. Open a terminal in the `VPS-Bot/` directory.
3. Create and activate a virtual environment.
4. Install the compatible dependencies.
5. Set `FACTORY_TOKEN` and `ADMIN_ID`.
6. Start the bot:

   ```bash
   python3 main.py
   ```

The application starts Telegram polling and schedules the resource-alert job. The first scheduled check is configured to run shortly after startup, then repeat every 7,200 seconds (two hours).

## Bot commands

| Command | Description |
|---|---|
| `/start` | Open the administrator control panel |
| `/panel` | Open the administrator control panel |
| `/info` | Display CPU, RAM, and SWAP information |
| `/reboot` | Request a server reboot |
| `/restart_service <service>` | Restart a named system service |
| `/upgrade` | Run the configured APT package update and upgrade |

Additional actions are available through the inline keyboard.

## Access control

The source checks the chat ID against the configured `ADMIN_ID` before allowing access to the control panel, commands, and callback actions. Other users receive an access-denied response.

Keep the administrator ID accurate and protect the Telegram account that controls the bot. The bot's permissions on the VPS are determined by the operating-system user that runs the Python process.

## Important operational and security notes

- **High-impact actions:** The reboot, package-upgrade, and service-restart features execute operating-system commands. Use them only on servers you administer and understand. A reboot interrupts the bot and other services; package upgrades may change installed software.
- **Run with least privilege:** Do not run the bot as root unless the required administrative actions have been deliberately reviewed and secured. Prefer narrowly scoped system permissions for the required operations.
- **Protect the bot token:** Anyone with the token may control the Telegram bot. Keep it in a protected environment configuration and rotate it if exposed.
- **Protect administrator access:** Restrict access to the Telegram account and verify the configured numeric administrator ID.
- **Command execution:** The service name is checked against letters, digits, dots, underscores, `@`, and hyphens before being passed as an argument to `subprocess.run`.
- **APT execution:** The package-upgrade handler uses a shell command with `shell=True`. Review this implementation and the permissions of the bot process before deployment.
- **Platform assumptions:** The update command uses APT, so it is intended for Debian/Ubuntu-based systems. The `service` and `reboot` commands must also be available on the target VPS.
- **Monitoring scope:** The alert job checks CPU and RAM only. Disk usage, SWAP, and process rankings are available on demand through the panel.

## Project limitations

- The supplied archive contains only `main.py` and `ons.py`; it does not include a dependency file, deployment service, Docker configuration, or automated tests.
- The code uses the legacy `python-telegram-bot` `Updater` and `use_context=True` interface. Newer major releases use a different application API and are not drop-in replacements.
- The project reports system metrics but does not provide historical graphs, persistent monitoring logs, or configurable alert thresholds.
- The scheduled alert checks CPU and RAM every two hours; it does not continuously monitor the server.
- The bot does not include a general-purpose shell terminal or arbitrary command execution interface.

## Credits

**VEGA & Logic**  
Developer: [@TopVeGa](https://t.me/TopVeGa)

Third-party libraries and services remain the property of their respective owners. Review their licenses and terms before redistribution.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
<!--                       Copyright | Footer                              -->
<!-- ═══════════════════════════════════════════════════════════════════════ -->
<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=0:3B82F6,100:0F172A&height=4&width=40%&section=header" />
  <br><br>
  <p style="color: #9CA3AF; font-size: 14px;">
    <b style="color: #3B82F6;">Brand:</b> VEGA &amp; Logic &nbsp;|&nbsp;
    <b style="color: #3B82F6;">Copyright:</b> © 2015 - 2025
  </p>
  <p style="color: #6B7280; font-size: 12px;">
  </p>
</div>
<br>
<!-- Smooth Gradient Footer Background -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:3B82F6,50:1E3A8A,100:0F172A&height=120&section=footer" width="100%" />
