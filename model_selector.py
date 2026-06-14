import os
import tkinter as tk
from pathlib import Path


class ModelSelector:
    def __init__(self):
        self.path = self.path = Path(__file__).parent / "models"
        self.files = []
        self.selected_file = None

    def load_files(self):
        allowed_extensions = ('.exe', '.llamafile')
        self.files = [
            f for f in os.listdir(self.path)
            if os.path.isfile(os.path.join(self.path, f))
            and f.lower().endswith(allowed_extensions)
        ]

    def on_select(self):
        index = self.listbox.curselection()
        if index:
            self.selected_file = self.files[index[0]]
            self.root.destroy()

    def show(self):
        self.load_files()

        if not self.files:
            print("Not found any models")
            return None

        self.root = tk.Tk()
        self.root.title("Select the model")
        self.root.geometry("400x300")

        self.listbox = tk.Listbox(self.root, selectmode=tk.SINGLE)
        for file_name in self.files:
            self.listbox.insert(tk.END, file_name)
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)

        select_button = tk.Button(self.root, text="Select", command=self.on_select)
        select_button.pack(pady=10)

        self.root.mainloop()
        return self.selected_file