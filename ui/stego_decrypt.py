import base64
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from stegano import lsb
from utils.crypto_utils import decrypt_with_password
from utils.lsb_custom import custom_lsb_reveal

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


class StegoDecryptWindow(ctk.CTkFrame):
    def __init__(self, parent, back_callback):
        super().__init__(parent)
        parent.geometry("500x450")
        self.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            self,
            text="Extract from Image",
            font=("Arial", 18, "bold")
        ).pack(pady=5)

        # Select Image
        self.stego_entry = ctk.CTkEntry(self, state="disabled", width=300)
        self.stego_entry.pack(pady=5)

        ctk.CTkButton(
            self,
            text="Select Image",
            command=self.select_stego
        ).pack(pady=5)

        # Password Label
        ctk.CTkLabel(
            self,
            text="Enter Password:",
            font=("Arial", 14)
        ).pack(pady=5)

        # Password Entry
        self.password_entry = ctk.CTkEntry(
            self,
            show="*",
            width=300
        )
        self.password_entry.pack(pady=5)

        # Show Password Checkbox
        self.show_password_var = ctk.BooleanVar()

        ctk.CTkCheckBox(
            self,
            text="Show Password",
            variable=self.show_password_var,
            command=self.toggle_password
        ).pack(pady=5)

        # Status Label
        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=("Arial", 13),
            text_color="yellow"
        )
        self.status_label.pack(pady=10)

        # Buttons Frame
        buttons_frame = ctk.CTkFrame(self)
        buttons_frame.pack(side="bottom", fill="x", pady=5)

        ctk.CTkButton(
            buttons_frame,
            text="Back",
            command=back_callback,
            hover_color="red",
            width=80
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons_frame,
            text="Extract",
            command=self.extract_and_decrypt,
            hover_color="green",
            width=150
        ).pack(side="right", padx=5)

    def toggle_password(self):
        if self.show_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    def select_stego(self):
        path = filedialog.askopenfilename(
            title="Select PNG",
            filetypes=[("PNG Image", "*.png")]
        )

        if path:
            self.stego_entry.configure(state="normal")
            self.stego_entry.delete(0, "end")
            self.stego_entry.insert(0, path)
            self.stego_entry.configure(state="disabled")

    def extract_and_decrypt(self):

        stego_path = self.stego_entry.get()
        password = self.password_entry.get()

        if not stego_path or not password:
            messagebox.showerror(
                "Error",
                "Select an image and enter password."
            )
            return

        self.status_label.configure(
            text="Decrypting... Please wait..."
        )

        def do_decrypt():
            try:
                hidden = custom_lsb_reveal(stego_path)

                if not hidden:
                    self.after(
                        0,
                        lambda: messagebox.showerror(
                            "Error",
                            "No hidden data found."
                        )
                    )
                    self.after(
                        0,
                        lambda: self.status_label.configure(text="")
                    )
                    return

                blob = base64.b64decode(hidden)

                decrypted = decrypt_with_password(blob, password)

                save_path = filedialog.asksaveasfilename(
                    defaultextension=".txt",
                    filetypes=[("Text Files", "*.txt")],
                    title="Save Decrypted Text File"
                )

                if save_path:
                    with open(save_path, "w", encoding="utf-8") as f:
                        f.write(decrypted.decode("utf-8"))

                    self.after(
                        0,
                        lambda: self.status_label.configure(
                            text="Successfully Decrypted ✔",
                            text_color="lightgreen"
                        )
                    )

                    self.after(
                        0,
                        lambda: messagebox.showinfo(
                            "Success",
                            "File successfully decrypted."
                        )
                    )

            except Exception as e:
                err = str(e)

                self.after(
                    0,
                    lambda: self.status_label.configure(
                        text="Decryption Failed",
                        text_color="red"
                    )
                )

                self.after(
                    0,
                    lambda: messagebox.showerror(
                        "Error",
                        f"Failed: {err}"
                    )
                )

        threading.Thread(target=do_decrypt, daemon=True).start()