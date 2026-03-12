# =============================================================
# 🗂️ core/passwords.py — Şifre İşlemleri
# =============================================================
# Bu modül kullanıcının şifreler üzerinde yapabileceği tüm
# işlemleri barındırır:
#   → Ekleme    (add_password)
#   → Gösterme  (show_passwords)
#   → Arama     (search_passwords)
#   → Silme     (delete_password)
#   → Kopyalama (clipboard_copy)
#
# Şifreleme için core/crypto.py'ye,
# dosya işlemleri için utils/storage.py'ye,
# üretim/kopyalama için utils/generator.py'ye bağımlıdır.
# =============================================================

import sys                   # sys.path düzenlemesi için
from pathlib import Path     # Platform bağımsız dosya yolu için

# -------------------------------------------------------------
# 🔧 SYS.PATH DÜZELTMESI
# -------------------------------------------------------------
# Path(__file__)   → /proje/core/passwords.py
# .parent          → /proje/core/
# .parent          → /proje/  (proje kökü)
#
# Bu satır olmadan Python, utils/ paketini bulamaz.
# Çünkü core/ içinden import yapıldığında Python proje kökünü
# otomatik olarak sys.path'e eklemez.
# -------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.crypto import encrypt, decrypt              # Şifreleme/çözme fonksiyonları
from utils.storage import passwords, append_record, rewrite_all  # Bellek listesi + dosya işlemleri
from utils.generator import generate_password, copy_to_clipboard  # Üretici + pano kopyalama


def add_password() -> None:
    """
    Kullanıcıdan site/kullanıcı adı/şifre bilgisi alır,
    şifreyi şifreler ve hem belleğe hem dosyaya kaydeder.

    Şifre seçeneği:
      a) Kullanıcı kendi şifresini girer
      b) Otomatik 12 karakterli güçlü şifre üretilir
    """
    site     = input("Site: ").strip()      # .strip() → baştaki/sondaki boşlukları temizler
    username = input("Username: ").strip()

    print("\nPassword type:")
    print("  a) Enter your own password")
    print("  b) Auto-generate a strong password (12 characters)")
    pw_choice = input("Your choice (a/b): ").lower()   # .lower() → büyük/küçük harf duyarsız yapar

    if pw_choice == "b":
        # utils/generator.py → generate_password(12) ile 12 karakterli şifre üret
        password = generate_password(12)
        print(f"\n🔐 Generated password: {password}")
    else:
        password = input("Enter your password: ").strip()

    # Şifreyi Fernet ile şifrele (core/crypto.py)
    encrypted = encrypt(password)

    # encrypt() hata verirse None döner, işlemi iptal et
    if encrypted is None:
        return

    # Yeni kaydı bellek listesine ekle (dict formatında)
    passwords.append({"site": site, "username": username, "password": encrypted})

    # Aynı kaydı data/passwords.txt dosyasına da ekle (utils/storage.py)
    append_record(site, username, encrypted)

    print(f"\n✅ Password for '{site}' saved successfully!")


def show_passwords() -> None:
    """
    Kayıtlı tüm şifreleri listeler.
    Kullanıcı onay vermeden şifreler ekrana yazdırılmaz (gizlilik ekranı).
    """
    # Bellek listesi boşsa uyar ve çık
    if not passwords:
        print("\n⚠️  No saved passwords found.")
        return

    # Kullanıcıdan onay al
    reveal = input("\n🔒 Do you want to reveal the passwords? (Y/N): ")

    if reveal.lower() != "y":
        print("👁️  Passwords hidden.")
        return   # "y" girilmemişse fonksiyondan çık, hiçbir şey gösterme

    print("\n" + "=" * 60)
    print("              📋 SAVED PASSWORDS")
    print("=" * 60)

    # enumerate(passwords, 1) → listeyi dolaşırken 1'den başlayan sayaç ekler
    for i, record in enumerate(passwords, 1):

        # Şifreli veriyi çöz (core/crypto.py)
        decrypted = decrypt(record["password"])

        if decrypted:
            # Sıra numarası, site adı, kullanıcı adı ve şifreyi yazdır
            print(f"\n[{i}] {record['site']}")
            print(f"    Username : {record['username']}")
            print(f"    Password : {decrypted}")

    print("=" * 60)


def search_passwords() -> None:
    """
    Site adına göre kayıtları arar.
    Kısmi eşleşme desteklenir: "git" → "github", "gitlab" gibi sonuçlar döner.
    Bulunan kayıtlarda şifre yıldız (*) ile gizli gösterilir.
    """
    # .lower() → büyük/küçük harf duyarsız arama için
    query = input("Enter the site to search: ").strip().lower()
    found = False   # En az bir sonuç bulundu mu?

    for record in passwords:
        # "in" operatörü → query, site adının içinde geçiyor mu? (kısmi eşleşme)
        if query in record["site"].lower():
            decrypted = decrypt(record["password"])

            if decrypted:
                print(f"\n🔍 Match found:")
                print(f"   Site     : {record['site']}")
                print(f"   Username : {record['username']}")
                # '*' * len(decrypted) → şifre uzunluğu kadar yıldız üretir
                print(f"   Password : {'*' * len(decrypted)}")
                found = True

    if not found:
        print("\n⚠️  No record found for the searched site.")


def delete_password() -> None:
    """
    Site adına göre kaydı siler.
    Silme işlemi öncesinde kullanıcıdan onay alır.
    Silme sonrası dosya baştan yazılır (append yerine rewrite).
    """
    target = input("Enter the site to delete: ").strip().lower()

    # enumerate → silme işlemi için index'e ihtiyaç var (passwords.pop(i))
    for i, record in enumerate(passwords):
        if record["site"].lower() == target:

            # Onay al — kazara silmeyi önlemek için
            confirm = input(f"⚠️  Delete password for '{record['site']}'? (Y/N): ")

            if confirm.lower() == "y":
                passwords.pop(i)    # Bellekten sil (index ile)
                rewrite_all()       # Dosyayı güncel bellek listesiyle baştan yaz
                print(f"\n✅ Password for '{record['site']}' deleted!")

            return   # Kayıt bulundu, işlem bitti — döngüden çık

    # Döngü bitti ama eşleşme bulunamadı
    print("\n🚫 Site not found.")


def clipboard_copy() -> None:
    """
    Belirtilen sitenin şifresini çözer ve sistem panosuna kopyalar.
    pyperclip kütüphanesi kurulu değilse uyarı verir.
    """
    site = input("Site to copy password for: ").strip().lower()

    for record in passwords:
        if record["site"].lower() == site:

            # Şifreli veriyi çöz
            decrypted = decrypt(record["password"])

            if decrypted:
                # copy_to_clipboard True döndürürse kopyalama başarılı
                if copy_to_clipboard(decrypted):
                    print(f"\n✅ Password for '{record['site']}' copied to clipboard!")
                    print("⚠️  Clipboard data may pose a security risk, use with caution.")
            else:
                print("\n❌ Could not decrypt password.")

            return   # Kayıt bulundu — döngüden çık

    print(f"\n🚫 No record found for '{site}'!")