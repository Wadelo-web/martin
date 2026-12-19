import tkinter as tk
from tkinter import font
import math

class DesktopCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Scientific & Standard Calculator")
        self.root.geometry("360x540")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.expression = ""
        self.display_text = tk.StringVar(value="0")
        self.history_text = tk.StringVar(value="")

        self.create_widgets()
        self.bind_keyboard()

    def create_widgets(self):
        # --- Display Frame ---
        display_frame = tk.Frame(self.root, bg="#1e1e2e", pady=20, padx=15)
        display_frame.pack(fill="both")

        history_label = tk.Label(
            display_frame,
            textvariable=self.history_text,
            font=("Segoe UI", 12),
            bg="#1e1e2e",
            fg="#a6adc8",
            anchor="e"
        )
        history_label.pack(fill="x")

        main_display = tk.Label(
            display_frame,
            textvariable=self.display_text,
            font=("Segoe UI", 32, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
            anchor="e"
        )
        main_display.pack(fill="x", pady=(5, 0))

        # --- Buttons Frame ---
        buttons_frame = tk.Frame(self.root, bg="#181825", padx=10, pady=10)
        buttons_frame.pack(expand=True, fill="both")

        # Button layout: (Text, Row, Column, Color_Type)
        buttons = [
            ("C", 0, 0, "danger"), ("⌫", 0, 1, "action"), ("(", 0, 2, "action"), (")", 0, 3, "action"),
            ("√", 1, 0, "action"), ("x²", 1, 1, "action"), ("%", 1, 2, "action"), ("÷", 1, 3, "operator"),
            ("7", 2, 0, "number"), ("8", 2, 1, "number"), ("9", 2, 2, "number"), ("×", 2, 3, "operator"),
            ("4", 3, 0, "number"), ("5", 3, 1, "number"), ("6", 3, 2, "number"), ("-", 3, 3, "operator"),
            ("1", 4, 0, "number"), ("2", 4, 1, "number"), ("3", 4, 2, "number"), ("+", 4, 3, "operator"),
            ("±", 5, 0, "number"), ("0", 5, 1, "number"), (".", 5, 2, "number"), ("=", 5, 3, "equals"),
        ]

        colors = {
            "number":   {"bg": "#313244", "fg": "#cdd6f4", "active": "#45475a"},
            "operator": {"bg": "#fab387", "fg": "#11111b", "active": "#f9e2af"},
            "action":   {"bg": "#45475a", "fg": "#89b4fa", "active": "#585b70"},
            "danger":   {"bg": "#f38ba8", "fg": "#11111b", "active": "#eba0ac"},
            "equals":   {"bg": "#a6e3a1", "fg": "#11111b", "active": "#94e2d5"},
        }

        for (text, row, col, btn_type) in buttons:
            style = colors[btn_type]
            btn = tk.Button(
                buttons_frame,
                text=text,
                font=("Segoe UI", 16, "bold"),
                bg=style["bg"],
                fg=style["fg"],
                activebackground=style["active"],
                activeforeground=style["fg"],
                bd=0,
                cursor="hand2",
                command=lambda t=text: self.on_button_click(t)
            )
            btn.grid(row=row, column=col, sticky="nsew", padx=4, pady=4)

        # Make all rows and columns stretch evenly
        for i in range(6):
            buttons_frame.grid_rowconfigure(i, weight=1)
        for j in range(4):
            buttons_frame.grid_columnconfigure(j, weight=1)

    def on_button_click(self, char):
        if char == "C":
            self.expression = ""
            self.display_text.set("0")
            self.history_text.set("")

        elif char == "⌫":
            self.expression = self.expression[:-1]
            self.display_text.set(self.expression if self.expression else "0")

        elif char == "=":
            self.calculate()

        elif char == "√":
            try:
                val = eval(self.sanitize_expression(self.expression))
                if val < 0:
                    raise ValueError("Negative root")
                result = round(math.sqrt(val), 8)
                self.history_text.set(f"√({self.expression})")
                self.expression = str(self.format_number(result))
                self.display_text.set(self.expression)
            except Exception:
                self.show_error()

        elif char == "x²":
            try:
                val = eval(self.sanitize_expression(self.expression))
                result = round(val ** 2, 8)
                self.history_text.set(f"({self.expression})²")
                self.expression = str(self.format_number(result))
                self.display_text.set(self.expression)
            except Exception:
                self.show_error()

        elif char == "±":
            if self.expression.startswith("-"):
                self.expression = self.expression[1:]
            elif self.expression:
                self.expression = "-" + self.expression
            self.display_text.set(self.expression if self.expression else "0")

        else:
            # Prevent leading multiple zeros
            if self.expression == "0" and char.isdigit():
                self.expression = char
            else:
                self.expression += char
            self.display_text.set(self.expression)

    def sanitize_expression(self, expr):
        # Convert visual symbols into valid Python math operators
        return expr.replace("×", "*").replace("÷", "/").replace("%", "/100")

    def format_number(self, num):
        # Strip trailing .0 for whole numbers (e.g., 5.0 -> 5)
        return int(num) if num == int(num) else num

    def calculate(self):
        if not self.expression:
            return
        try:
            sanitized = self.sanitize_expression(self.expression)
            result = eval(sanitized)
            result = self.format_number(round(result, 10))
            self.history_text.set(self.expression + " =")
            self.expression = str(result)
            self.display_text.set(self.expression)
        except ZeroDivisionError:
            self.display_text.set("Cannot divide by 0")
            self.expression = ""
        except Exception:
            self.show_error()

    def show_error(self):
        self.display_text.set("Syntax Error")
        self.expression = ""

    def bind_keyboard(self):
        # Allow typing directly from your physical keyboard
        self.root.bind("<Return>", lambda event: self.calculate())
        self.root.bind("<BackSpace>", lambda event: self.on_button_click("⌫"))
        self.root.bind("<Escape>", lambda event: self.on_button_click("C"))
        for key in "0123456789.+-()":
            self.root.bind(key, lambda event, k=key: self.on_button_click(k))
        self.root.bind("*", lambda event: self.on_button_click("×"))
        self.root.bind("/", lambda event: self.on_button_click("÷"))

if __name__ == "__main__":
    root = tk.Tk()
    app = DesktopCalculator(root)
    root.mainloop()