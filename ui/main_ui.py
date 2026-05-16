import customtkinter as ctk
from ui.about_ui import AboutWindow
from ui.stego_encrypt import StegoEncryptWindow
from ui.stego_decrypt import StegoDecryptWindow
from PIL import Image
from utils.resource_path import resource_path

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class MainUI:
    def __init__(self, root):
        self.root = root
        self.main_menu()

    def main_menu(self):
        self.clear_frame()

        button_width = 130
        button_height = 50

        # Create a frame to hold the buttons
        button_frame = ctk.CTkFrame(self.root)
        button_frame.pack(pady=40)

        # Load images
        en_icon = ctk.CTkImage(Image.open(resource_path(r"assets\icons\en.png")), size=(70, 70))
        de_icon = ctk.CTkImage(Image.open(resource_path(r"assets\icons\de.png")), size=(70, 70))

        stego_encrypt_button = ctk.CTkButton(
            button_frame,
            fg_color="black",
            text="Encrypt (Stego)",
            image=en_icon,
            compound="top",
            command=self.open_stego_encrypt,
            width=button_width,
            height=button_height
        )
        stego_encrypt_button.grid(row=1, column=0, padx=10, pady=10)

        stego_decrypt_button = ctk.CTkButton(
            button_frame,
            fg_color="black",
            text="Decrypt (Stego)",
            image=de_icon,
            compound="top",
            command=self.open_stego_decrypt,
            width=button_width,
            height=button_height
        )
        stego_decrypt_button.grid(row=1, column=1, padx=10, pady=10)

        about_frame = ctk.CTkFrame(self.root)
        about_frame.pack(side="bottom", fill="x", pady=10)

        about_button = ctk.CTkButton(
            about_frame,
            text="About",
            command=self.open_about,
            width=50,
            height=15
        )
        about_button.pack(side="left", padx= 5)

    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def open_stego_encrypt(self):
        self.clear_frame()
        StegoEncryptWindow(self.root, self.main_menu)


    def open_stego_decrypt(self):
        self.clear_frame()
        StegoDecryptWindow(self.root, self.main_menu)

    def open_about(self):
        self.clear_frame()
        AboutWindow(self.root, self.main_menu)

