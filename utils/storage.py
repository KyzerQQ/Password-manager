# =============================================================
# 💾 utils/storage.py — Dosya Okuma / Yazma ve Bellek Yönetimi
# =============================================================
# Bu modül iki sorumluluğu üstlenir:
#
# 1) IN-MEMORY STORE (passwords listesi)
#    → Tüm şifre kayıtları program çalışırken bu listede tutulur
#    → Liste tüm modüller arasında paylaşılır (global state)
#    → Her kayıt bir dict: {"site": ..., "username": ..., "password": ...}
#
# 2) DOSYA İŞLEMLERİ
#    → load()          : dosyadan belleğe yükle (başlangıçta bir kez)
#    → append_record() : yeni kayıt ekle (dosya sonuna yaz)
#    → rewrite_all()   : tüm dosyayı baştan yaz (silme işlemi sonrası)
#
# Veri formatı (vault.dat):
#    site,username,encrypted_password
#    github,johndoe,gAAAAAB...
# =============================================================

import sys                   # sys.path düzenlemesi için
from pathlib import Path     # Platform bağımsız dosya yolu için

# -------------------------------------------------------------
# 🔧 SYS.PATH DÜZELTMESI
# -------------------------------------------------------------
# Path(__file__)   → /proje/utils/storage.py
# .parent          → /proje/utils/
# .parent          → /proje/  (proje kökü)
#
# utils/storage.py kendi başına import edildiğinde
# proje kökü sys.path'te olmayabilir. Bu satır bunu garanti eder.
# -------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# -------------------------------------------------------------
# 📁 VERİ KLASÖRÜ VE VAULT DOSYASI YOLU
# -------------------------------------------------------------
# Tüm hassas veriler data/ klasöründe tutulur.
# DATA_DIR → klasör yolu, program başlangıcında otomatik oluşturulur.
# VAULT_FILE → şifreli kayıtların saklandığı vault.dat dosyası.
# -------------------------------------------------------------
DATA_DIR   = Path(__file__).resolve().parent.parent / "data"
VAULT_FILE = DATA_DIR / "vault.dat"


def _ensure_data_dir() -> None:
    """
    data/ klasörünün var olduğunu garantiler.
    Klasör yoksa oluşturur — her dosya işleminden önce çağrılır.

    parents=True  → üst klasörler de yoksa onları da oluştur
    exist_ok=True → klasör zaten varsa hata verme, sessizce geç
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)


# -------------------------------------------------------------
# 🧠 IN-MEMORY STORE
# -------------------------------------------------------------
# Tüm şifre kayıtları bu listede tutulur.
# passwords listesi diğer modüller tarafından import edilir:
#   from utils.storage import passwords
# Python'da list import edildiğinde referans kopyalanır,
# yani tüm modüller AYNI listeyi paylaşır — değişiklikler her yerden görünür.
# -------------------------------------------------------------
passwords: list[dict] = []


def load() -> None:
    """
    data/vault.dat dosyasını okur ve her satırı passwords listesine ekler.
    Program başlangıcında bir kez çağrılır.

    Dosya formatı: site,username,encrypted_password
    data/ klasörü yoksa otomatik oluşturur.
    """
    _ensure_data_dir()   # data/ klasörü yoksa oluştur

    # Vault dosyası henüz oluşmadıysa (ilk çalıştırma) sessizce çık
    if not VAULT_FILE.exists():
        return

    try:
        # .read_text()     → dosyanın tüm içeriğini string olarak okur
        # .splitlines()    → satırlara böler (\n karakterine göre)
        for line in VAULT_FILE.read_text().splitlines():

            # Her satırı virgüle göre böl
            # "github,johndoe,gAAAAAB..." → ["github", "johndoe", "gAAAAAB..."]
            parts = line.strip().split(",")

            # Tam olarak 3 parça olmalı: site, username, password
            # Eksik/bozuk satırları atla
            if len(parts) == 3:
                site, username, password = parts   # Unpacking: listeyi 3 değişkene dağıt

                # Dict olarak bellek listesine ekle
                passwords.append({
                    "site": site,
                    "username": username,
                    "password": password,    # Bu hâlâ şifreli — decrypt edilmedi
                })

        print(f"✅ {len(passwords)} record(s) loaded!")

    except Exception as e:
        print(f"🚫 File read error: {e}")


def append_record(site: str, username: str, encrypted_password: str) -> None:
    """
    Tek bir yeni kaydı vault.dat dosyasının SONUNA ekler.
    Mevcut kayıtlara dokunmaz — sadece yeni satır yazar.

    "a" modu (append): dosya varsa sonuna ekle, yoksa oluştur.
    data/ klasörü yoksa otomatik oluşturur.
    """
    _ensure_data_dir()   # data/ klasörü yoksa oluştur

    # "a" → append modu: dosyanın sonuna yaz, mevcut içeriği silme
    with VAULT_FILE.open("a") as f:
        f.write(f"{site},{username},{encrypted_password}\n")
        # \n → satır sonu karakteri, bir sonraki kayıt yeni satırda başlar


def rewrite_all() -> None:
    """
    Tüm vault.dat dosyasını mevcut bellek listesiyle baştan yazar.
    Silme işlemi sonrası çağrılır çünkü append ile satır silinemez.

    "w" modu (write): dosyayı sıfırdan yazar, eski içerik silinir.
    data/ klasörü yoksa otomatik oluşturur.
    """
    _ensure_data_dir()   # data/ klasörü yoksa oluştur

    # "w" → write modu: dosyayı sıfırla ve baştan yaz
    with VAULT_FILE.open("w") as f:
        for r in passwords:
            # Bellekteki her kaydı dosyaya yaz
            f.write(f"{r['site']},{r['username']},{r['password']}\n")