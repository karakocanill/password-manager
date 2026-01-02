import json
import os
import hashlib
from cryptography.fernet import Fernet


class PasswordManager:
    def __init__(self, key_file="secret.key", data_file="passwords.json", auth_file="auth.hash"):
        self.key_file = key_file
        self.data_file = data_file
        self.auth_file = auth_file
        self.key = self.load_or_generate_key()
        self.cipher = Fernet(self.key)

    def load_or_generate_key(self):
        """Şifreleme anahtarını yükler veya yoksa oluşturur."""
        if os.path.exists(self.key_file):
            with open(self.key_file, "rb") as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as f:
                f.write(key)
            return key

    def check_master_password(self):
        """Uygulama girişinde ana şifre kontrolü yapar."""
        if not os.path.exists(self.auth_file):
            print("\n=== [İLK KURULUM] ===")
            new_pwd = input("Lütfen bir Ana Şifre belirleyin: ")
            hashed_pwd = hashlib.sha256(new_pwd.encode()).hexdigest()
            with open(self.auth_file, "w") as f:
                f.write(hashed_pwd)
            print("[!] Ana şifre başarıyla kaydedildi. Artık giriş yapabilirsiniz.\n")
            return True

        entered_pwd = input("\nGiriş yapmak için Ana Şifreyi girin: ")
        hashed_entered = hashlib.sha256(entered_pwd.encode()).hexdigest()

        with open(self.auth_file, "r") as f:
            stored_hash = f.read()

        return hashed_entered == stored_hash

    def save_password(self, platform, username, password):
        """Yeni şifreyi şifreleyerek JSON dosyasına kaydeder."""
        data = self.load_all_data()
        encrypted_password = self.cipher.encrypt(password.encode()).decode()
        data[platform.lower()] = {"username": username, "password": encrypted_password}

        with open(self.data_file, "w") as f:
            json.dump(data, f, indent=4)
        print(f"\n[+] {platform} bilgileri güvenli bir şekilde kaydedildi.")

    def get_password(self, platform):
        """İstenen platformun şifresini çözer ve ekrana basar."""
        data = self.load_all_data()
        platform_key = platform.lower()
        if platform_key in data:
            entry = data[platform_key]
            try:
                decrypted_password = self.cipher.decrypt(entry["password"].encode()).decode()
                print(f"\n--- {platform.upper()} BİLGİLERİ ---")
                print(f"Kullanıcı Adı: {entry['username']}")
                print(f"Şifre       : {decrypted_password}")
            except Exception:
                print("\n[!] Hata: Şifre çözülemedi. 'secret.key' dosyası değişmiş olabilir.")
        else:
            print(f"\n[-] '{platform}' için kayıt bulunamadı.")

    def load_all_data(self):
        """JSON dosyasındaki verileri okur."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}


def main():
    pm = PasswordManager()

    print("=== Şifre Yöneticisine Hoş Geldiniz ===")
    if not pm.check_master_password():
        print("[X] Hatalı ana şifre! Program kapatılıyor.")
        return

    while True:
        print("\n--- MENÜ ---")
        print("1. Yeni Şifre Ekle")
        print("2. Şifre Sorgula")
        print("3. Çıkış")
        secim = input("Seçiminiz (1/2/3): ")

        if secim == "1":
            p = input("Platform (örn: Instagram): ")
            u = input("Kullanıcı Adı/E-posta: ")
            s = input("Şifre: ")
            pm.save_password(p, u, s)
        elif secim == "2":
            p = input("Sorgulamak istediğiniz platform: ")
            pm.get_password(p)
        elif secim == "3":
            print("Güvenli çıkış yapıldı.")
            break
        else:
            print("Lütfen geçerli bir seçenek girin.")


if __name__ == "__main__":
    main()