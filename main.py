import customtkinter as ctk
import tkinter as tk
from ui.main_ui import MainUI
from utils.resource_path import resource_path


if __name__ == "__main__":
    app = ctk.CTk()
    app.title("DeepHide")
    app.geometry("500x400")
    app.minsize(500, 400)
    app.resizable(False, False)
    app.iconbitmap(resource_path("assets/icons/logo.ico"))
    MainUI(app)

    app.mainloop()