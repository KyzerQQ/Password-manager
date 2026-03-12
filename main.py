# =============================================================
# 🚀 main.py — Entry Point & Main Menu
# =============================================================
# Bu dosya programın başlangıç noktasıdır.
# Kullanıcıya menüyü gösterir ve seçime göre ilgili fonksiyonu çağırır.
# Diğer tüm modüller buradan koordine edilir.
# =============================================================

import sys                          # Python'ın sistem modülü — sys.path düzenlemesi için gerekli
from pathlib import Path            # Dosya yollarını platform bağımsız yönetmek için (Windows/Mac/Linux)

# -------------------------------------------------------------
# 🔧 SYS.PATH DÜZELTMESI
# -------------------------------------------------------------
# Path(__file__)          → bu dosyanın tam yolu         → /proje/main.py
# .resolve()              → sembolik linkleri çöz         → /proje/main.py (mutlak yol)
# .parent                 → bir üst dizin                 → /proje/
# str(...)                → Path nesnesini string'e çevir → "/proje"
# sys.path.insert(0, ...) → bu yolu arama listesinin BAŞINA ekle
#
# Neden gerekli?
# Python bir modül import etmek istediğinde sys.path listesindeki
# dizinlere sırayla bakar. Bu satır olmadan Python core/ ve utils/
# paketlerini bulamaz ve "ModuleNotFoundError" hatası verir.
# -------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Kendi yazdığımız modülleri import ediyoruz
# Bu importlar ancak yukarıdaki sys.path düzeltmesinden SONRA çalışır
from core.auth import master_login          # Şifre doğrulama fonksiyonu
from core.passwords import (                # Tüm şifre işlemleri
    add_password,
    show_passwords,
    search_passwords,
    delete_password,
    clipboard_copy,
)
from utils.storage import load              # Dosyadan şifreleri belleğe yükle
from utils.generator import generate_password  # Rastgele şifre üretici

# -------------------------------------------------------------
# 📋 MENÜ METNİ
# -------------------------------------------------------------
# Triple-quote string ile çok satırlı sabit bir metin tanımladık.
# Her çalışmada yeniden oluşturulmamak için döngü dışında tutuldu.
# -------------------------------------------------------------
MENU = """
----------------------------------------
1. ➕ Add password
2. 📋 Show passwords
3. 🔍 Search password
4. ⚡ Copy to clipboard
5. 🗑️  Delete password
6. 💡 Generate random password
7. 🚪 Exit
----------------------------------------"""


def main() -> None:
    """
    Programın ana fonksiyonu.
    → Başlık yazdırır
    → Master şifre doğrulaması yapar
    → Kayıtlı şifreleri dosyadan belleğe yükler
    → Sonsuz döngüde menüyü gösterir ve kullanıcı seçimini işler
    """

    # Program başlık ekranı
    print("\n" + "=" * 60)
    print("           🔐 SECURE PASSWORD MANAGER v2.0")
    print("=" * 60)

    master_login()   # Kullanıcıdan master şifre al, doğrula (core/auth.py)
    load()           # data/passwords.txt'den şifreleri belleğe yükle (utils/storage.py)

    # -------------------------------------------------------------
    # 🔁 ANA DÖNGÜ
    # -------------------------------------------------------------
    # while True → kullanıcı "7" girene kadar sonsuza döner
    # Her turda menü yazdırılır, kullanıcıdan seçim alınır,
    # ilgili fonksiyon çağrılır.
    # -------------------------------------------------------------
    while True:
        print(MENU)
        choice = input("Enter your choice (1-7): ").strip()  # .strip() → baştaki/sondaki boşlukları temizler

        if choice == "1":
            add_password()       # Yeni şifre kaydet

        elif choice == "2":
            show_passwords()     # Tüm şifreleri göster

        elif choice == "3":
            search_passwords()   # Site adına göre ara

        elif choice == "4":
            clipboard_copy()     # Şifreyi panoya kopyala

        elif choice == "5":
            delete_password()    # Şifre kaydını sil

        elif choice == "6":
            # Rastgele 12 karakterli şifre üret ve ekrana yaz
            # generate_password(12) → utils/generator.py'deki fonksiyonu çağırır
            password = generate_password(12)
            print(f"\n🔐 Generated password: {password}")

        elif choice == "7":
            # Döngüden çık ve programı sonlandır
            print("\n" + "=" * 60)
            print("          Exiting program... 👋")
            print("=" * 60)
            break                # while True döngüsünü kırar

        else:
            # 1-7 dışında bir şey girilirse uyar
            print("\n🚫 Invalid choice, please try again.")

    print("\nProgram terminated. Goodbye!")


# -------------------------------------------------------------
# ▶️ ÇALIŞTIRMA KORUMASI
# -------------------------------------------------------------
# if __name__ == "__main__" kontrolü:
# → Bu dosya doğrudan çalıştırıldığında (python main.py) main() çağrılır
# → Başka bir dosya tarafından import edildiğinde main() çağrılmaz
# Bu sayede modül olarak da kullanılabilir hale gelir.
# -------------------------------------------------------------
if __name__ == "__main__":
    main()