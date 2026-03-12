# =============================================================
# 🔐 core/auth.py — Master Şifre Doğrulama
# =============================================================
# Bu modül programın güvenlik kapısıdır.
# İlk çalıştırmada master şifre oluşturulur,
# sonraki çalıştırmalarda şifre hash'lenerek doğrulanır.
#
# Neden düz metin yerine hash saklıyoruz?
# → Şifre dosyası ele geçirilse bile gerçek şifre okunamaz
# → SHA-256: tek yönlü fonksiyon — hash'ten şifre üretilemez
# =============================================================

import sys                   # sys.path düzenlemesi için
import hashlib               # SHA-256 hash fonksiyonu için
from pathlib import Path     # Platform bağımsız dosya yolu yönetimi için

# -------------------------------------------------------------
# 🔧 SYS.PATH DÜZELTMESI
# -------------------------------------------------------------
# Path(__file__)   → /proje/core/auth.py
# .parent          → /proje/core/
# .parent          → /proje/  (proje kökü)
# -------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# -------------------------------------------------------------
# 📁 VERİ KLASÖRÜ VE MASTER ŞİFRE DOSYASI YOLU
# -------------------------------------------------------------
DATA_DIR    = Path(__file__).resolve().parent.parent / "data"
MASTER_FILE = DATA_DIR / "master_password.txt"


def _ensure_data_dir() -> None:
    """
    data/ klasörünün var olduğunu garantiler.
    Klasör yoksa oluşturur.

    parents=True  → üst klasörler de yoksa onları da oluştur
    exist_ok=True → klasör zaten varsa hata verme, sessizce geç
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _hash(password: str) -> str:
    """
    Verilen şifreyi SHA-256 ile hash'ler.

    Neden SHA-256?
    → 256 bit (64 karakter hex) çıktı üretir
    → Tek yönlüdür: hash'ten orijinal şifre elde edilemez
    → Aynı giriş her zaman aynı hash'i üretir (doğrulama için gerekli)

    Parametre : password → hash'lenecek düz metin şifre
    Dönüş     : str      → 64 karakterlik hex string
    """
    # .encode()    → string'i bytes'a çevirir (hashlib bytes ister)
    # .hexdigest() → hash sonucunu okunabilir hex string olarak döndürür
    return hashlib.sha256(password.encode()).hexdigest()


def master_login() -> None:
    """
    Programın giriş kapısı.
    → data/ klasörünü oluşturur (yoksa)
    → Master şifre dosyası yoksa: yeni şifre oluşturma akışına gider
    → Master şifre dosyası varsa: doğrulama akışına gider
    """
    _ensure_data_dir()   # data/ klasörü yoksa oluştur

    if not MASTER_FILE.exists():
        _create_master_password()   # İlk kez → şifre oluştur
    else:
        _verify_master_password()   # Sonraki → şifre doğrula


def _create_master_password() -> None:
    """
    İlk çalıştırmada kullanıcıdan master şifre alır ve hash'ini kaydeder.
    Düz metin şifre hiçbir zaman diske yazılmaz, sadece hash'i saklanır.
    """
    print("\n⚠️  First time login!")
    print("=" * 40)
    master = input("Please create a strong Master Password: ")

    # Hash'i dosyaya yaz
    # .write_text() → string içeriği dosyaya yazar (dosya yoksa oluşturur)
    MASTER_FILE.write_text(_hash(master))
    print("\n✅ Master password created!")


def _verify_master_password() -> None:
    """
    Kullanıcının girdiği şifreyi dosyadaki hash ile karşılaştırır.
    Eşleşme yoksa programı sonlandırır.
    """
    master = input("Enter your Master Password: ")

    # Kaydedilmiş hash'i oku
    # .read_text() → dosyanın tüm içeriğini string olarak okur
    # .strip()     → satır sonu karakterlerini temizler (\n gibi)
    stored = MASTER_FILE.read_text().strip()

    # Girilen şifrenin hash'ini kaydedilmiş hash ile karşılaştır
    if _hash(master) == stored:
        print("\n✅ Login successful!")
    else:
        print("\n❌ Incorrect master password! Closing program.")
        sys.exit()   # sys.exit() → Python sürecini tamamen sonlandırır