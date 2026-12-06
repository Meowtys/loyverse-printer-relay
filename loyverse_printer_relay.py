"""
Loyverse (BlueStacks) -> Windows USB printer relay.

Listens on TCP port 9100 and forwards the raw ESC/POS data it receives
to a printer installed in Windows (e.g. Xprinter XP-80).

Setup:
    1. pip install pywin32
    2. Set PRINTER_NAME below (exact name from Windows Settings > Printers),
       or leave it as None to use the Windows default printer.
    3. python loyverse_printer_relay.py
    4. In Loyverse: Printers > Ethernet > your PC's IP (ipconfig), port 9100.
"""

import socket
import threading

import win32print

PRINTER_NAME = None  # e.g. "XP-80C" ; None = Windows default printer
LISTEN_HOST = "0.0.0.0"
LISTEN_PORT = 9100
IDLE_SECONDS = 1.0  # flush a job after this much silence


def send_to_printer(data: bytes) -> None:
    name = PRINTER_NAME or win32print.GetDefaultPrinter()
    handle = win32print.OpenPrinter(name)
    try:
        win32print.StartDocPrinter(handle, 1, ("Loyverse receipt", None, "RAW"))
        try:
            win32print.StartPagePrinter(handle)
            win32print.WritePrinter(handle, data)
            win32print.EndPagePrinter(handle)
        finally:
            win32print.EndDocPrinter(handle)
    finally:
        win32print.ClosePrinter(handle)
    print(f"Printed {len(data)} bytes to '{name}'")


def handle_client(conn: socket.socket, addr) -> None:
    print(f"Connection from {addr[0]}")
    conn.settimeout(IDLE_SECONDS)
    buffer = b""
    try:
        while True:
            try:
                chunk = conn.recv(65536)
            except socket.timeout:
                if buffer:
                    send_to_printer(buffer)
                    buffer = b""
                continue
            if not chunk:  # client closed the connection
                break
            buffer += chunk
    except Exception as exc:
        print(f"Error: {exc}")
    finally:
        if buffer:
            try:
                send_to_printer(buffer)
            except Exception as exc:
                print(f"Print error: {exc}")
        conn.close()


def main() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((LISTEN_HOST, LISTEN_PORT))
    server.listen(5)
    print(f"Relay running on port {LISTEN_PORT}. Press Ctrl+C to stop.")
    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        server.close()


if __name__ == "__main__":
    main()
