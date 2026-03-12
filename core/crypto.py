# =============================================================
# 🔒 core/crypto.py — Şifreleme ve Çözme İşlemleri
# =============================================================
# Bu modül tüm şifreleme/çözme işlemlerini yönetir.
# Fernet algoritması kullanır:
#   → Simetrik şifreleme: aynı anahtar hem şifreler hem çözer
#   → Her şifrelemede farklı sonuç üretir (güvenli)
#   → Değiştirilmiş veriyi otomatik reddeder (bütünlük kontrolü)
# =============================================================

import sys                       # sys.path düzenlemesi için gerekli
from pathlib import Path         # Dosya yollarını platform bağımsız yönetmek için

# -------------------------------------------------------------
# 🔧 SYS.PATH DÜZELTMESI
# -------------------------------------------------------------
# Path(__file__)   → /proje/core/crypto.py
# .parent          → /proje/core/
# .parent          → /proje/  (proje kökü)
# -------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cryptography.fernet import Fernet   # Fernet simetrik şifreleme kütüphanesi

# -------------------------------------------------------------
# 📁 VERİ KLASÖRÜ VE ANAHTAR DOSYASI YOLU
# -------------------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
KEY_FILE = DATA_DIR / "secret.key"


def _ensure_data_dir() -> None:
    """
    data/ klasörünün var olduğunu garantiler.
    Klasör yoksa oluşturur.

    parents=True  → üst klasörler de yoksa onları da oluştur
    exist_ok=True → klasör zaten varsa hata verme, sessizce geç
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load_key() -> bytes:
    """
    Şifreleme anahtarını data/secret.key dosyasından yükler.
    Dosya yoksa yeni bir anahtar oluşturur ve kaydeder.
    Her iki durumda da data/ klasörünü otomatik oluşturur.

    Dönüş: bytes → ham anahtar verisi
    """
    _ensure_data_dir()   # data/ klasörü yoksa oluştur

    if KEY_FILE.exists():
        # Anahtar zaten varsa oku ve döndür
        # "rb" → read binary (ikili okuma modu, ham byte okur)
        return KEY_FILE.read_bytes()

    # Anahtar yoksa yeni oluştur
    key = Fernet.generate_key()   # 32 byte'lık rastgele URL-safe base64 anahtar üretir
    KEY_FILE.write_bytes(key)     # Anahtarı dosyaya ikili formatta yaz
    print("🔑 New encryption key created!")
    return key


# -------------------------------------------------------------
# 🔐 GLOBAL FERNET NESNESİ
# -------------------------------------------------------------
# Modül ilk import edildiğinde bir kez çalışır.
# _fernet nesnesi tüm encrypt/decrypt çağrılarında paylaşılır.
# Alt çizgi (_) → bu değişkenin modül dışından kullanılmaması gerektiğini belirtir
# -------------------------------------------------------------
_fernet = Fernet(_load_key())


def encrypt(password: str) -> str | None:
    """
    Düz metin şifreyi Fernet ile şifreler.

    Parametre : password → şifrelenecek düz metin string
    Dönüş     : str      → base64 formatında şifreli metin
                None     → hata durumunda
    """
    try:
        # .encode()  → string'i bytes'a çevirir (Fernet bytes ister)
        # .encrypt() → bytes'ı şifreler, şifreli bytes döner
        # .decode()  → şifreli bytes'ı tekrar string'e çevirir (dosyaya yazmak için)
        return _fernet.encrypt(password.encode()).decode()
    except Exception as e:
        print(f"🚫 Encryption error: {e}")
        return None


def decrypt(encrypted_password: str) -> str | None:
    """
    Şifreli metni çözerek düz metne dönüştürür.

    Parametre : encrypted_password → şifreli base64 string
    Dönüş     : str                → çözülmüş düz metin
                None               → hata durumunda (yanlış anahtar, bozuk veri vb.)
    """
    try:
        # .encode()  → şifreli string'i bytes'a çevirir
        # .decrypt() → bytes'ı çözer, düz metin bytes döner
        # .decode()  → düz metin bytes'ı string'e çevirir
        return _fernet.decrypt(encrypted_password.encode()).decode()
    except Exception as e:
        print(f"🚫 Decryption error: {e}")
        print("   The file may be corrupted or the wrong key is being used.")
        return None