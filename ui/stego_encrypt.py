import base64
import os
import threading
import customtkinter as ctk
from tkinter import messagebox, filedialog
from stegano import lsb

from utils.crypto_utils import encrypt_with_password
from utils.lsb_custom import custom_lsb_hide
from utils.password_utils import validate_password
from utils.file_utils import select_cover_dialog, pick_random_cover


# -----------------------------
# CustomTkinter Theme
# -----------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


# -----------------------------
# Loading Window
# -----------------------------
class LoadingWindow(ctk.CTkToplevel):

    def __init__(self, parent, message="Processing..."):

        super().__init__(parent)

        self.title("Please wait")
        self.geometry("250x100")
        self.resizable(False, False)

        ctk.CTkLabel(
            self,
            text=message,
            font=("Arial", 14)
        ).pack(expand=True, pady=30)

        self.grab_set()

        # Disable close button
        self.protocol("WM_DELETE_WINDOW", lambda: None)


# -----------------------------
# Encrypt Window
# -----------------------------
class StegoEncryptWindow(ctk.CTkFrame):

    def __init__(self, parent, back_callback):

        super().__init__(parent)

        parent.geometry("500x430")

        self.pack(fill="both", expand=True, padx=20, pady=20)

        self.cover_image_path = None
        self.stock_folder = os.path.join("assets", "stock")

        # -----------------------------
        # Title
        # -----------------------------
        ctk.CTkLabel(
            self,
            text="Encrypt + Hide in Image",
            font=("Arial", 18, "bold")
        ).pack(pady=5)

        # -----------------------------
        # File Selection
        # -----------------------------
        self.file_entry = ctk.CTkEntry(
            self,
            state="disabled",
            width=320
        )

        self.file_entry.pack(pady=5)

        ctk.CTkButton(
            self,
            text="Select File",
            command=self.select_file
        ).pack(pady=5)

        # -----------------------------
        # Cover Image
        # -----------------------------
        self.cover_entry = ctk.CTkEntry(
            self,
            state="disabled",
            width=320
        )

        self.cover_entry.pack(pady=5)

        cover_buttons_frame = ctk.CTkFrame(self)
        cover_buttons_frame.pack(pady=5)

        ctk.CTkButton(
            cover_buttons_frame,
            text="Select Cover Image",
            command=self.select_cover,
            width=150
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            cover_buttons_frame,
            text="Use Random Cover",
            command=self.use_random_cover,
            width=150
        ).pack(side="left", padx=5)

        # -----------------------------
        # Password Section
        # -----------------------------
        ctk.CTkLabel(
            self,
            text="Enter Password:",
            font=("Arial", 14)
        ).pack(pady=(10, 2))

        self.password_entry = ctk.CTkEntry(
            self,
            show="*",
            width=320
        )

        self.password_entry.pack(pady=5)

        self.password_entry.bind(
            "<KeyRelease>",
            self.update_strength_label
        )

        # -----------------------------
        # Show Password Checkbox
        # -----------------------------
        self.show_password_var = ctk.BooleanVar()

        ctk.CTkCheckBox(
            self,
            text="Show Password",
            variable=self.show_password_var,
            command=self.toggle_password
        ).pack(pady=5)

        # -----------------------------
        # Password Strength Label
        # -----------------------------
        self.strength_label = ctk.CTkLabel(
            self,
            text="",
            font=("Arial", 12)
        )

        self.strength_label.pack(pady=(0, 10))

        # -----------------------------
        # Bottom Buttons
        # -----------------------------
        buttons_frame = ctk.CTkFrame(self)

        buttons_frame.pack(
            side="bottom",
            fill="x",
            pady=10
        )

        ctk.CTkButton(
            buttons_frame,
            text="Back",
            command=back_callback,
            hover_color="red",
            width=80
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons_frame,
            text="Hide",
            command=self.encrypt_and_hide,
            hover_color="green",
            width=140
        ).pack(side="right", padx=5)

    # =====================================================
    # Toggle Password Visibility
    # =====================================================
    def toggle_password(self):

        if self.show_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    # =====================================================
    # Select Text File
    # =====================================================
    def select_file(self):

        path = filedialog.askopenfilename(
            title="Select Text File",
            filetypes=[("Text Files", "*.txt")]
        )

        if path:

            self.file_entry.configure(state="normal")

            self.file_entry.delete(0, "end")

            self.file_entry.insert(0, path)

            self.file_entry.configure(state="disabled")

    # =====================================================
    # Select Cover Image
    # =====================================================
    def select_cover(self):

        path = select_cover_dialog()

        if path:

            self.cover_image_path = path

            self.cover_entry.configure(state="normal")

            self.cover_entry.delete(0, "end")

            self.cover_entry.insert(0, path)

            self.cover_entry.configure(state="disabled")

    # =====================================================
    # Use Random Cover
    # =====================================================
    def use_random_cover(self):

        path = pick_random_cover(self.stock_folder)

        if path:

            self.cover_image_path = path

            self.cover_entry.configure(state="normal")

            self.cover_entry.delete(0, "end")

            self.cover_entry.insert(0, path)

            self.cover_entry.configure(state="disabled")

    # =====================================================
    # Password Strength Checker
    # =====================================================
    def update_strength_label(self, event=None):

        password = self.password_entry.get()

        if not password:

            self.strength_label.configure(
                text="",
                text_color="lightgrey"
            )

            return

        valid, msg = validate_password(password)

        if valid:

            self.strength_label.configure(
                text="✅ Strong Password",
                text_color="lightgreen"
            )

        else:

            self.strength_label.configure(
                text=f"⚠️ Weak: {msg}",
                text_color="orange"
            )

    # =====================================================
    # Encrypt and Hide
    # =====================================================
    def encrypt_and_hide(self):

        file_path = self.file_entry.get()
        password = self.password_entry.get()

        # Validation
        if not file_path or not password:

            messagebox.showerror(
                "Error",
                "Select file and enter password."
            )

            return

        if not self.cover_image_path:

            messagebox.showerror(
                "Error",
                "No cover image selected."
            )

            return

        valid, msg = validate_password(password)

        if not valid:

            messagebox.showerror(
                "Weak Password",
                msg
            )

            return

        # Loading Window
        loading = LoadingWindow(
            self,
            message="Encrypting and hiding..."
        )

        def do_encrypt():

            try:
                # Read file
                with open(file_path, "r", encoding="utf-8") as f:
                    data = f.read().encode("utf-8")

                # Encrypt
                blob = encrypt_with_password(
                    data,
                    password
                )

                # Base64 encode
                encoded = base64.b64encode(blob).decode()

                # Save image
                save_path = filedialog.asksaveasfilename(
                    defaultextension=".png",
                    filetypes=[("PNG Image", "*.png")],
                    title="Save Image"
                )

                if save_path:

                    # Hide data
                    custom_lsb_hide(
                        self.cover_image_path,
                        encoded,
                        save_path
                    )

                    self.after(
                        0,
                        lambda: messagebox.showinfo(
                            "Success",
                            "Message encrypted and hidden successfully."
                        )
                    )

            except Exception as e:

                self.after(
                    0,
                    lambda: messagebox.showerror(
                        "Error",
                        f"Failed: {e}"
                    )
                )

            finally:

                self.after(0, loading.destroy)

        threading.Thread(
            target=do_encrypt,
            daemon=True
        ).start()