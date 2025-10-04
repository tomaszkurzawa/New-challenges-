#!/usr/bin/env python3
"""Utility to print the URL from the active browser window on Windows."""

import sys
import time
import psutil
from pywinauto import Desktop, findwindows, timings


SUPPORTED_BROWSERS = {
    "chrome.exe": (
        "Address and search bar",          # EN Chrome
        "Adres i wyszukiwanie Google",     # PL Chrome
    ),
    "msedge.exe": (
        "Address and search bar",
        "Wpisz adres internetowy lub szukaj",
    ),
    "firefox.exe": (
        "Search with Google or enter address",
        "Wyszukaj w Google lub wpisz adres",
    ),
}


def get_active_window():
    """Return a pywinauto specification for the currently active window."""
    desktop = Desktop(backend="uia")
    try:
        handle = findwindows.get_active()
    except (findwindows.WindowNotFoundError, RuntimeError) as err:
        raise RuntimeError("Nie mogę pobrać aktywnego okna.") from err

    window = desktop.window(handle=handle)
    try:
        window.wait("exists ready", timeout=1)
    except timings.TimeoutError as err:
        raise RuntimeError("Aktywne okno nie jest gotowe do odczytu.") from err
    return window


def resolve_process_name(window):
    pid = window.process_id()
    try:
        name = psutil.Process(pid).name().lower()
    except psutil.Error as err:
        raise RuntimeError(f"Nie mogę odczytać nazwy procesu: {err}") from err
    return name


def try_fetch_url(window, patterns):
    for title in patterns:
        try:
            edit = window.child_window(title=title, control_type="Edit")
            if edit.exists():
                wrapper = edit.wrapper_object()
                value = wrapper.get_value()
                if value:
                    return value.strip()
        except Exception:  # noqa: BLE001 - fallback to next title
            continue
    return None


def main():
    print("Przełącz się na obsługiwaną przeglądarkę w ciągu 3 sekund...")
    time.sleep(3)

    try:
        window = get_active_window()
        process_name = resolve_process_name(window)
    except RuntimeError as err:
        print(err)
        return 1

    patterns = SUPPORTED_BROWSERS.get(process_name)
    if not patterns:
        print(f"Aktywne okno to {process_name}, którego skrypt nie obsługuje.")
        return 1

    url = try_fetch_url(window, patterns)
    if url:
        print(f"Proces: {process_name}")
        print(f"URL: {url}")
        return 0

    print(
        "Nie odnalazłem paska adresu. Uruchom narzędzie Inspect.exe "
        "(wchodzi w skład Windows SDK) i sprawdź dokładną nazwę kontrolki "
        "paska adresu, po czym dopisz ją do SUPPORTED_BROWSERS."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
