"""Karadelik Analiz Sistemi ana giriş noktası."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.arayuz import arayuzu_baslat


def main():
    """Programı başlatır; Ctrl+C ile çıkışta hata yığını göstermez."""
    try:
        arayuzu_baslat()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram kullanıcı tarafından sonlandırıldı.")


if __name__ == "__main__":
    main()