import tkinter as tk


class ActivationWindow:
    def __init__(self):
        self.key = None

    def show(self) -> str | None:
        self.root = tk.Tk()
        self.root.title("Agent Activation")

        tk.Label(self.root, text="Registration Key").pack(pady=10)

        self.entry = tk.Entry(self.root, width=50)
        self.entry.pack(padx=20)

        tk.Button(
            self.root,
            text="Activate",
            command=self.submit,
        ).pack(pady=10)

        self.root.mainloop()
        return self.key

    def submit(self):
        self.key = self.entry.get().strip()
        self.root.destroy()
