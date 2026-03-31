# GALAGA: Rift Vanguard (İlk Taslak)

Bu proje, klasik Galaga'dan ilham alan ama farklı bir mekanik içeren ilk prototiptir.

## Farklılık (Yeni Tür Yaklaşımı)
- **Rift Orb (Zaman Yarığı):** `SHIFT` basılıyken enerji harcanır ve düşman mermileri yavaşlar.
- **Dalga tabanlı ritim:** Dalga ilerledikçe düşmanların salınım paterni hızlanır.
- **Arcade + taktik hibrit:** Hızlı refleks + doğru anda Rift kullanımı.

## Kontroller
- `A` / `D` veya `←` / `→`: Hareket
- `SPACE`: Ateş
- `SHIFT`: Zaman yarığı

## Windows 11'de Çalıştırma
1. [Python 3.11+](https://www.python.org/downloads/windows/) kur.
2. Terminalde proje klasöründe:
   ```bash
   py -m pip install -r requirements.txt
   py game.py
   ```

## Sonraki Adım Önerileri
- Boss gemisi ve özel saldırılar
- Güçlendirmeler (multi-shot, shield, EMP)
- Ses efektleri / müzik
- Menü ve kayıt sistemi
