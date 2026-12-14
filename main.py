"""Karadelik Analiz Sistemi ana giriş noktası."""

from src.arayuz import arayuzu_baslat


def main():
    """Programı başlatır; Ctrl+C ile çıkışta hata yığını göstermez."""
    print("Karadelik Analiz Sistemi'ne hoş geldiniz!")
    try:
        arayuzu_baslat()
    except KeyboardInterrupt:
        print("\nProgram kullanıcı tarafından sonlandırıldı.")


if __name__ == "__main__":
    main()
