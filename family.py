import tkinter as tk
from PIL import Image, ImageTk
import os


class ImageDisplayApp:
    def __init__(self, root, image_path):
        self.root = root
        self.root.title("Family Portrait")
        self.root.configure(bg="#1e1e2e")
        self.root.geometry("620x800")

        if not os.path.exists(image_path):
            self.show_error_message(
                f"Could not find image: '{image_path}'\nMake sure the image file is in this folder!"
            )
            return

        try:
            self.original_image = Image.open(image_path)
            self.image_label = tk.Label(root, bg="#1e1e2e")
            self.image_label.pack(expand=True, fill="both", padx=20, pady=20)
            self.root.bind("<Configure>", self.resize_image)
        except Exception as e:
            self.show_error_message(f"Error loading image:\n{str(e)}")

    def resize_image(self, event=None):
        win_width = max(self.root.winfo_width() - 40, 100)
        win_height = max(self.root.winfo_height() - 40, 100)

        img_width, img_height = self.original_image.size
        ratio = min(win_width / img_width, win_height / img_height)
        new_width = int(img_width * ratio)
        new_height = int(img_height * ratio)

        resized_img = self.original_image.resize(
            (new_width, new_height), Image.Resampling.LANCZOS
        )
        self.photo = ImageTk.PhotoImage(resized_img)
        self.image_label.config(image=self.photo)

    def show_error_message(self, message):
        error_label = tk.Label(
            self.root,
            text=message,
            fg="#f38ba8",
            bg="#1e1e2e",
            font=("Segoe UI", 14, "bold"),
            padx=20,
            pady=20,
        )
        error_label.pack(expand=True)


if __name__ == "__main__":
    root = tk.Tk()
    app = ImageDisplayApp(root, "family.jpg")
    root.mainloop()