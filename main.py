import json
import os
import hashlib
import customtkinter as ctk
import pyperclip
from cryptography.fernet import Fernet
from PIL import Image
import time

# Premium Ghost Palette
BG_COLOR = "#121212"
CARD_COLOR = "#1c1c1c"
ACCENT_COLOR = "#2d2d2d"
TEXT_MAIN = "#d1d1d1"

ctk.set_appearance_mode("Dark")


class PasswordManagerElite(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SecurePass Elite v3.6")
        self.geometry("550x750")
        self.resizable(False, False)
        self.configure(fg_color=BG_COLOR)

        # Altyapı
        self.key_file = "secret.key"
        self.data_file = "passwords.json"
        self.auth_file = "auth.hash"
        self.current_lang = "tr"
        self.expanded_key = None
        self.modal_window = None

        self.langs = {
            "tr": {
                "title": "Şifrelerim", "user": "Kullanıcı", "pass": "Şifre",
                "save": "KAYDET", "copied": "Kopyalandı!", "add": "Hesap Ekle",
                "settings": "Ayarlar", "lang_text": "Dil Seçeneği",
                "delete_confirm": "Bu kaydı silmek istediğine emin misin?"
            },
            "en": {
                "title": "My Passwords", "user": "Username", "pass": "Password",
                "save": "SAVE", "copied": "Copied!", "add": "Add Account",
                "settings": "Settings", "lang_text": "Language", "delete_confirm": "Are you sure?"
            }
        }

        self.key = self.load_or_generate_key()
        self.cipher = Fernet(self.key)
        self.icon_cache = {}

        self.show_login_screen()

    def load_or_generate_key(self):
        if os.path.exists(self.key_file):
            with open(self.key_file, "rb") as f: return f.read()
        key = Fernet.generate_key()
        with open(self.key_file, "wb") as f: f.write(key)
        return key

    def get_icon(self, name, size=(30, 30)):
        path = f"icons/{name.lower()}.png"
        if not os.path.exists(path): path = "icons/default.png"
        try:
            img = Image.open(path)
            return ctk.CTkImage(light_image=img, dark_image=img, size=size)
        except:
            return None

    def show_login_screen(self):
        self.clear_window()
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        self.login_entry = ctk.CTkEntry(frame, placeholder_text="••••••••", width=280, height=50, show="*",
                                        justify="center", corner_radius=15, border_color=ACCENT_COLOR,
                                        fg_color=CARD_COLOR, font=("Segoe UI", 16))
        self.login_entry.pack(pady=10)
        self.login_entry.focus()
        self.bind('<Return>', lambda e: self.handle_auth())

        ctk.CTkButton(frame, text="GİRİŞ", command=self.handle_auth, width=280, height=50,
                      fg_color=ACCENT_COLOR, text_color=TEXT_MAIN, hover_color="#3d3d3d", corner_radius=15,
                      font=("Segoe UI Bold", 14)).pack(pady=20)

    def handle_auth(self):
        pwd = self.login_entry.get()
        hashed = hashlib.sha256(pwd.encode()).hexdigest()
        if not os.path.exists(self.auth_file):
            with open(self.auth_file, "w") as f:
                f.write(hashed)
            self.setup_ui()
        else:
            with open(self.auth_file, "r") as f:
                if f.read() == hashed:
                    self.setup_ui()
                else:
                    self.login_entry.configure(border_color="#ff4d4d")

    def show_toast(self, message):
        toast = ctk.CTkLabel(self, text=message, fg_color=ACCENT_COLOR, text_color=TEXT_MAIN,
                             corner_radius=20, font=("Segoe UI", 12), width=160, height=35)
        toast.place(relx=0.5, rely=0.9, anchor="center")
        self.after(1500, toast.destroy)

    def setup_ui(self):
        self.clear_window()
        self.unbind('<Return>')
        l = self.langs[self.current_lang]

        header = ctk.CTkFrame(self, fg_color="#0d0d0d", height=80, corner_radius=0)
        header.pack(fill="x", side="top")

        ctk.CTkLabel(header, text=l["title"], font=("Segoe UI Bold", 24), text_color=TEXT_MAIN).pack(side="left",
                                                                                                     padx=30)

        btn_f = ctk.CTkFrame(header, fg_color="transparent")
        btn_f.pack(side="right", padx=25)

        ctk.CTkButton(btn_f, text="⚙", width=42, height=42, fg_color=CARD_COLOR, hover_color=ACCENT_COLOR,
                      command=self.open_settings, corner_radius=12).pack(side="left", padx=5)
        ctk.CTkButton(btn_f, text="+", width=42, height=42, fg_color=ACCENT_COLOR, text_color=TEXT_MAIN,
                      command=self.open_add_window, corner_radius=12, font=("Arial", 20, "bold")).pack(side="left",
                                                                                                       padx=5)

        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True, padx=15, pady=15)

        self.refresh_list()

    def refresh_list(self):
        for w in self.list_frame.winfo_children(): w.destroy()
        data = self.load_all_data()

        for key, info in sorted(data.items()):
            card = ctk.CTkFrame(self.list_frame, fg_color=CARD_COLOR, corner_radius=18, border_width=1,
                                border_color="#262626")
            card.pack(fill="x", pady=8, padx=10)

            top_f = ctk.CTkFrame(card, fg_color="transparent", height=70)
            top_f.pack(fill="x", padx=15)

            icon = self.get_icon(info.get('platform', 'Other'))
            ctk.CTkLabel(top_f, text="", image=icon).pack(side="left", padx=(5, 10))

            p_name = info.get('platform', 'Other').upper()
            u_name = info.get('username', 'User')
            ctk.CTkLabel(top_f, text=f"{p_name}  /  {u_name}", font=("Segoe UI Semibold", 14),
                         text_color=TEXT_MAIN).pack(side="left")

            btn_container = ctk.CTkFrame(top_f, fg_color="transparent")
            btn_container.pack(side="right")

            ctk.CTkButton(btn_container, text="✕", width=35, height=35, fg_color="transparent", text_color="#ff4d4d",
                          hover_color="#222",
                          command=lambda k=key: self.confirm_delete(k)).pack(side="left", padx=2)

            btn_txt = "▲" if self.expanded_key == key else "▼"
            ctk.CTkButton(btn_container, text=btn_txt, width=35, height=35, fg_color="transparent",
                          hover_color=ACCENT_COLOR,
                          command=lambda k=key: self.toggle_card(k)).pack(side="left", padx=2)

            if self.expanded_key == key:
                self.show_details(card, info)

    def toggle_card(self, key):
        self.expanded_key = key if self.expanded_key != key else None
        self.refresh_list()

    def confirm_delete(self, key):
        if self.modal_window: self.modal_window.destroy()
        self.modal_window = ctk.CTkToplevel(self)
        self.modal_window.geometry("320x180")
        self.modal_window.configure(fg_color=BG_COLOR)
        self.modal_window.attributes("-topmost", True)

        l = self.langs[self.current_lang]
        ctk.CTkLabel(self.modal_window, text=l["delete_confirm"], font=("Segoe UI", 13), wraplength=250).pack(pady=20)

        def delete():
            data = self.load_all_data()
            if key in data:
                del data[key]
                with open(self.data_file, "w") as f: json.dump(data, f)
            self.modal_window.destroy();
            self.refresh_list()

        f = ctk.CTkFrame(self.modal_window, fg_color="transparent")
        f.pack(pady=10)
        ctk.CTkButton(f, text="EVET", width=100, fg_color="#ff4d4d", command=delete).pack(side="left", padx=10)
        ctk.CTkButton(f, text="HAYIR", width=100, fg_color=ACCENT_COLOR, command=self.modal_window.destroy).pack(
            side="left", padx=10)

    def show_details(self, card, info):
        det_f = ctk.CTkFrame(card, fg_color="#141414", corner_radius=15)
        det_f.pack(fill="x", padx=15, pady=(0, 15))
        decrypted = self.cipher.decrypt(info["password"].encode()).decode()

        for text, val in [(self.langs[self.current_lang]["user"], info['username']),
                          (self.langs[self.current_lang]["pass"], decrypted)]:
            row = ctk.CTkFrame(det_f, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=5)
            ctk.CTkLabel(row, text=f"{text}: {val}", font=("Segoe UI", 12), text_color=TEXT_MAIN).pack(side="left")
            ctk.CTkButton(row, text="📋", width=30, height=25, fg_color=ACCENT_COLOR,
                          command=lambda v=val: [pyperclip.copy(v),
                                                 self.show_toast(self.langs[self.current_lang]["copied"])]).pack(
                side="right")

    def open_add_window(self):
        if self.modal_window: self.modal_window.destroy()
        self.modal_window = ctk.CTkToplevel(self)
        self.modal_window.geometry("400x520")
        self.modal_window.configure(fg_color=BG_COLOR)
        self.modal_window.attributes("-topmost", True)

        l = self.langs[self.current_lang]
        ctk.CTkLabel(self.modal_window, text=l["add"].upper(), font=("Segoe UI Bold", 20)).pack(pady=30)

        # SPOTIFY EKLENDİ
        p_choice = ctk.CTkOptionMenu(self.modal_window,
                                     values=["Google", "Instagram", "GitHub", "Discord", "X", "Spotify", "Diğer"],
                                     fg_color=CARD_COLOR, button_color=ACCENT_COLOR)
        p_choice.pack(pady=5)

        p_entry = ctk.CTkEntry(self.modal_window, placeholder_text="Platform İsmi", width=280, height=45,
                               corner_radius=12)
        p_entry.pack(pady=10);
        p_entry.pack_forget()

        def on_change(choice):
            if choice == "Diğer":
                p_entry.pack(after=p_choice, pady=10)
            else:
                p_entry.pack_forget()

        p_choice.configure(command=on_change)

        u_entry = ctk.CTkEntry(self.modal_window, placeholder_text=l["user"], width=280, height=45, corner_radius=12)
        u_entry.pack(pady=10)
        s_entry = ctk.CTkEntry(self.modal_window, placeholder_text=l["pass"], width=280, height=45, show="*",
                               corner_radius=12)
        s_entry.pack(pady=10)

        def save():
            plat = p_entry.get() if p_choice.get() == "Diğer" else p_choice.get()
            if not plat or not u_entry.get() or not s_entry.get(): return
            data = self.load_all_data()
            data[f"{plat}_{u_entry.get()}_{int(time.time())}"] = {"platform": plat, "username": u_entry.get(),
                                                                  "password": self.cipher.encrypt(
                                                                      s_entry.get().encode()).decode()}
            with open(self.data_file, "w") as f: json.dump(data, f)
            self.modal_window.destroy();
            self.refresh_list()

        ctk.CTkButton(self.modal_window, text=l["save"], command=save, fg_color=ACCENT_COLOR, text_color=TEXT_MAIN,
                      width=280, height=45, corner_radius=15).pack(pady=30)

    def open_settings(self):
        if self.modal_window: self.modal_window.destroy()
        self.modal_window = ctk.CTkToplevel(self)
        self.modal_window.geometry("320x220")
        self.modal_window.configure(fg_color=BG_COLOR)
        self.modal_window.attributes("-topmost", True)

        l = self.langs[self.current_lang]
        ctk.CTkLabel(self.modal_window, text=l["settings"].upper(), font=("Segoe UI Bold", 18)).pack(pady=20)
        ctk.CTkLabel(self.modal_window, text=l["lang_text"]).pack()
        ctk.CTkSegmentedButton(self.modal_window, values=["Türkçe", "English"],
                               command=lambda c: [setattr(self, 'current_lang', 'tr' if c == 'Türkçe' else 'en'),
                                                  self.modal_window.destroy(), self.setup_ui()], fg_color=CARD_COLOR,
                               selected_color=ACCENT_COLOR).pack(pady=10)

    def clear_window(self):
        for w in self.winfo_children(): w.destroy()

    def load_all_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    return json.load(f)
            except:
                return {}
        return {}


if __name__ == "__main__":
    app = PasswordManagerElite()
    app.mainloop()