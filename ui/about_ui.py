import customtkinter as ctk
from PIL import Image
from utils.resource_path import resource_path
import webbrowser

class AboutWindow(ctk.CTkFrame):
    def __init__(self, parent, back_callback, **kwargs):
        super().__init__(parent, **kwargs)
        self.back_callback = back_callback
        self.pack(fill="both", expand=True)

        title_label = ctk.CTkLabel(self, text="DeepHide", font=ctk.CTkFont(size=24, weight="bold"))
        title_label.pack(pady=(20, 10))

        version_label = ctk.CTkLabel(self, text="Version 1.0.0")
        version_label.pack(pady=(0, 10))

        # Description
        desc_text = (
            "DeepHide is a secure and lightweight tool\n"
            "designed to protect your sensitive data.\n\n"
            "Developed By Mohamed Thahir"
        )
        desc_label = ctk.CTkLabel(self, text=desc_text, justify="center")
        desc_label.pack(pady=(0, 10))

        logo_image = ctk.CTkImage(Image.open(resource_path("assets/icons/logo.png")), size=(100,100))
        logo_label = ctk.CTkLabel(self, image=logo_image, text="")
        logo_label.pack(pady=(0, 20))

        github_button = ctk.CTkButton(
            self,
            text="GitHub Repository",
            fg_color= "black",       
            hover_color="#6355FF",    
            command=lambda: webbrowser.open_new("https://github.com/thahirsprojects/deephide"),
        )
        github_button.pack(pady=(0, 20))

        close_btn = ctk.CTkButton(self, text="Back", command=self.go_back)
        close_btn.pack(pady=(0, 20))

    def go_back(self):
        self.pack_forget()
        self.back_callback()
