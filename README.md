# Loyverse Printer Relay

[![GitHub release](https://img.shields.io/github/v/release/Meowtys/loyverse-printer-relay)](https://github.com/Meowtys/loyverse-printer-relay/releases/latest)
[![License](https://img.shields.io/github/license/Meowtys/loyverse-printer-relay)](LICENSE)
![Python 3](https://img.shields.io/badge/python-3-blue?logo=python&logoColor=white)
![Platform: Windows](https://img.shields.io/badge/platform-Windows-0078D6)

Print receipts from **Loyverse POS running in BlueStacks** to a **USB thermal printer installed on Windows** (tested with the Xprinter XP-80).

BlueStacks can't see USB printers that are installed in Windows. Loyverse can, however, print to a network (Ethernet) printer on port 9100. This small script listens on port 9100 on your PC and passes the raw ESC/POS data straight to the Windows printer.

```
Loyverse (BlueStacks)  --TCP 9100-->  relay script (Windows)  --RAW-->  USB thermal printer
```

## Requirements

- Windows PC with BlueStacks and Loyverse
- Python 3 (tick "Add python.exe to PATH" during install)
- The printer installed in Windows and able to print a test page

## Setup

1. Install the dependency:

   ```
   pip install -r requirements.txt
   ```

2. Open `loyverse_printer_relay.py` and set `PRINTER_NAME`:

   - `PRINTER_NAME = None` uses the Windows default printer (set your thermal printer as default first), or
   - `PRINTER_NAME = "XP-80C"` uses the exact printer name shown in Windows Settings > Printers & scanners.

   To list the exact names:

   ```
   python -c "import win32print;print([p[2] for p in win32print.EnumPrinters(2)])"
   ```

3. Run the relay and keep the window open while you use Loyverse:

   ```
   python loyverse_printer_relay.py
   ```

   Allow Python through Windows Firewall (private networks) if asked.

## Loyverse settings (in BlueStacks)

Settings > Printers > Add printer:

| Field | Value |
| --- | --- |
| Interface | Ethernet |
| IP address | `10.0.2.2` (BlueStacks' alias for the host PC), or your PC's IPv4 from `ipconfig` |
| Port | `9100` |
| Paper width | 80 mm |

Then print a test receipt. The relay window shows `Connection from ...` and `Printed ... bytes`.

## Troubleshooting

- **`No module named 'win32print'`**: run `pip install pywin32` (or `python -m pip install pywin32`).
- **No `Connection from` line**: Loyverse isn't reaching the PC. Try the other IP address from the table, and check the firewall.
- **Connection appears but nothing prints**: check `PRINTER_NAME` matches Windows exactly, or set the printer as default and use `None`.
- **Garbled or cut-off text**: adjust the code page or characters per line in Loyverse's printer settings.
- The PC doesn't need internet for printing. Loyverse needs internet only to sync sales.

## Limitations

- Windows only (uses `pywin32`).
- One-way: the relay doesn't send printer status replies back to Loyverse.
- Tested only with an Xprinter XP-80 over USB.

## License

MIT
