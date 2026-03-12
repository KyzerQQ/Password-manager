# =============================================================
# 🎲 utils/generator.py — Şifre Üretici ve Pano Kopyalama
# =============================================================
# Bu modül iki yardımcı araç sunar:
#
# 1) generate_password(length)
#    → Rastgele, güçlü şifre üretir
#    → En az 1 büyük harf, 1 küçük harf, 1 rakam garantiler
#    → Geriye kalanı harf+rakam+özel karakter karışımından seçer
#
# 2) copy_to_clipboard(text)
#    → pyperclip ile metni sistem panosuna kopyalar
#    → pyperclip kurulu değilse hata vermez, uyarı verir
# =============================================================

import sys                   # sys.path düzenlemesi için
import random                # Rastgele seçim fonksiyonları için
import string                # Harf, rakam, noktalama karakter setleri için
from pathlib import Path     # Platform bağımsız dosya yolu için

# -------------------------------------------------------------
# 🔧 SYS.PATH DÜZELTMESI
# -------------------------------------------------------------
# Path(__file__)   → /proje/utils/generator.py
# .parent          → /proje/utils/
# .parent          → /proje/  (proje kökü)
# -------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# -------------------------------------------------------------
# 📋 PYPERCLIP — OPSİYONEL BAĞIMLILIK
# -------------------------------------------------------------
# try/except ile import etmek → kütüphane kurulu olmasa da program çalışır
# CLIPBOARD_AVAILABLE bayrağı → pano özelliği var mı yok mu bunu belirler
# -------------------------------------------------------------
try:
    import pyperclip             # Pano kopyalama kütüphanesi (pip install pyperclip)
    CLIPBOARD_AVAILABLE = True   # Kütüphane başarıyla yüklendi
except ImportError:
    CLIPBOARD_AVAILABLE = False  # Kütüphane yok — pano özelliği devre dışı


def generate_password(length: int = 12) -> str:
    """
    Güçlü rastgele şifre üretir.

    Güçlü şifre kriterleri:
      ✅ En az 1 küçük harf  (a-z)
      ✅ En az 1 büyük harf  (A-Z)
      ✅ En az 1 rakam        (0-9)
      ✅ Gerisi harf+rakam+özel karakter karışımı

    Parametre : length → şifre uzunluğu (varsayılan: 12)
    Dönüş     : str    → üretilen şifre
    """
    # Uzunluk en az 3 olmalı (1 küçük + 1 büyük + 1 rakam)
    if length < 3:
        raise ValueError("Password length must be at least 3.")

    # string modülü hazır karakter setleri sağlar:
    # string.ascii_lowercase → "abcdefghijklmnopqrstuvwxyz"
    # string.ascii_uppercase → "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    # string.digits          → "0123456789"
    # string.punctuation     → "!@#$%^&*()..." gibi özel karakterler
    characters = string.ascii_letters + string.digits + string.punctuation
    #             ascii_letters = lowercase + uppercase (birleşimi)

    # Zorunlu karakterler: her tipten en az birer tane garantile
    password = [
        random.choice(string.ascii_lowercase),  # En az 1 küçük harf
        random.choice(string.ascii_uppercase),  # En az 1 büyük harf
        random.choice(string.digits),           # En az 1 rakam
    ]

    # Kalan karakterleri tüm havuzdan rastgele seç
    # length - 3 → zorunlu 3 karakteri düştükten sonra kaç tane daha lazım
    password += [random.choice(characters) for _ in range(length - 3)]
    # List comprehension: range(length-3) kadar döngü, her seferinde rastgele karakter ekle

    # Listeyi karıştır — zorunlu karakterlerin hep başta olmasını önler
    random.shuffle(password)

    # Karakter listesini birleştirerek string'e çevir
    # "".join(["a","B","3","!"]) → "aB3!"
    return "".join(password)


def copy_to_clipboard(text: str) -> bool:
    """
    Metni sistem panosuna kopyalar.

    Parametre : text → kopyalanacak metin
    Dönüş     : True  → kopyalama başarılı
                False → pyperclip yok veya hata oluştu
    """
    # pyperclip kurulu değilse kullanıcıyı bilgilendir
    if not CLIPBOARD_AVAILABLE:
        print("\n🚫 pyperclip is not installed. Install it with: pip install pyperclip")
        return False

    try:
        pyperclip.copy(text)   # Metni sistem panosuna kopyala
        return True            # Başarılı → True döndür
    except Exception as e:
        # Pano erişim hatası (örn: GUI ortamı yok, izin sorunu)
        print(f"\n🚫 Clipboard copy error: {e}")
        return False           # Başarısız → False döndür