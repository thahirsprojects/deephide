import os, random
from tkinter import filedialog, messagebox

def select_file_dialog():
    return filedialog.askopenfilename(title="Select File")

def select_cover_dialog():
    return filedialog.askopenfilename(
        title="Select Cover Image",
        filetypes=[
            ("Image Files", "*.png;*.jpg;*.jpeg"),
            ("PNG Image", "*.png"),
            ("JPEG Image", "*.jpg;*.jpeg")
        ]
    )

def pick_random_cover(stock_folder: str):
    try:
        stock_images = [f for f in os.listdir(stock_folder) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        if not stock_images:
            raise FileNotFoundError("No PNG/JPG images found in assets/stock/")
        return os.path.join(stock_folder, random.choice(stock_images))
    except Exception as e:
        messagebox.showerror("Error", f"Could not pick random cover:\n{e}")
        return None
