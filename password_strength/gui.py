from __future__ import annotations

import json
import sys
from pathlib import Path

from .analyzer import PasswordStrength
from .config import APP_NAME

try:
    from tkinter import filedialog, messagebox
    import tkinter as tk
    from tkinter import ttk
except ModuleNotFoundError:
    filedialog = messagebox = tk = ttk = None


class PasswordStrengthGUI:
    """Modern, compact Tk UI."""

    def __init__(self, root: "tk.Tk") -> None:
        self.root = root
        self.service = PasswordStrength()
        self.history: list[dict[str, object]] = []
        self.password_visible = tk.BooleanVar(value=False)
        self.memorable = tk.BooleanVar(value=False)
        self.root.title(APP_NAME)
        self.root.geometry("760x640")
        self.root.minsize(680, 560)
        self.root.configure(bg="#0f172a")
        self._setup_theme()
        self._build()

    def _setup_theme(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#0f172a")
        style.configure("Card.TFrame", background="#111827", relief="flat")
        style.configure("Title.TLabel", background="#0f172a", foreground="#f8fafc", font=("Segoe UI", 24, "bold"))
        style.configure("Sub.TLabel", background="#0f172a", foreground="#94a3b8", font=("Segoe UI", 10))
        style.configure("Card.TLabel", background="#111827", foreground="#e5e7eb", font=("Segoe UI", 10))
        style.configure("Result.TLabel", background="#111827", foreground="#f8fafc", font=("Segoe UI", 18, "bold"))
        style.configure("Accent.TButton", padding=10, font=("Segoe UI", 10, "bold"))
        style.configure("Horizontal.TProgressbar", troughcolor="#1f2937", background="#22c55e")

    def _build(self) -> None:
        outer = ttk.Frame(self.root, style="App.TFrame", padding=24)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text=APP_NAME, style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Local-first 2026 password analysis. Nothing leaves your computer.", style="Sub.TLabel").pack(anchor="w", pady=(2, 18))

        card = ttk.Frame(outer, style="Card.TFrame", padding=18)
        card.pack(fill="x")
        card.columnconfigure(0, weight=1)
        ttk.Label(card, text="Password", style="Card.TLabel").grid(row=0, column=0, sticky="w")

        entry_row = ttk.Frame(card, style="Card.TFrame")
        entry_row.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(8, 12))
        entry_row.columnconfigure(0, weight=1)
        self.password_entry = ttk.Entry(entry_row, show="•", font=("Consolas", 14))
        self.password_entry.grid(row=0, column=0, sticky="ew", ipady=8)
        self.password_entry.bind("<KeyRelease>", lambda _event: self.check_password())
        self.password_entry.bind("<Return>", lambda _event: self.check_password())
        ttk.Button(entry_row, text="Show", command=self.toggle_visibility).grid(row=0, column=1, padx=(8, 0))
        ttk.Button(entry_row, text="Copy", command=self.copy_password).grid(row=0, column=2, padx=(8, 0))

        ttk.Button(card, text="Generate", style="Accent.TButton", command=self.generate_password).grid(row=2, column=0, sticky="w")
        ttk.Checkbutton(card, text="Memorable", variable=self.memorable).grid(row=2, column=1, sticky="w", padx=12)
        ttk.Button(card, text="Export safe report", command=self.export_results).grid(row=2, column=2, sticky="w")
        ttk.Button(card, text="Clear", command=self.clear).grid(row=2, column=3, sticky="w", padx=(12, 0))

        result_card = ttk.Frame(outer, style="Card.TFrame", padding=18)
        result_card.pack(fill="both", expand=True, pady=(18, 0))
        self.result_label = ttk.Label(result_card, text="Start typing", style="Result.TLabel")
        self.result_label.pack(anchor="w")
        self.progress = ttk.Progressbar(result_card, maximum=100, value=0, style="Horizontal.TProgressbar")
        self.progress.pack(fill="x", pady=(12, 16))
        self.meta_label = ttk.Label(result_card, text="Score, entropy, and crack-time hint will appear here.", style="Card.TLabel")
        self.meta_label.pack(anchor="w")

        self.checks_text = tk.Text(result_card, height=9, wrap="word", bg="#0b1220", fg="#d1d5db", insertbackground="#f8fafc", relief="flat", padx=12, pady=12, font=("Segoe UI", 10))
        self.checks_text.pack(fill="both", expand=True, pady=(14, 0))
        self.checks_text.configure(state="disabled")
        ttk.Label(outer, text="Tip: use a password manager and unique passwords for every account.", style="Sub.TLabel").pack(anchor="w", pady=(12, 0))

    def check_password(self) -> None:
        password = self.password_entry.get()
        result = self.service.analyze(password)
        self.progress.configure(value=result.score)
        self.result_label.configure(text=f"{result.label} · {result.score}/100")
        self.meta_label.configure(text=f"Entropy: {result.entropy_bits} bits · Offline crack-time hint: {result.crack_time_hint}")
        lines = ["Checks"]
        lines.extend(f"{'✓' if ok else '•'} {name}" for name, ok in result.checks.items())
        lines.append("\nFeedback")
        lines.extend(f"- {item}" for item in result.feedback)
        self._set_text("\n".join(lines))
        if password:
            self.history.append({
                "checked_at": result.generated_at,
                "length": len(password),
                "label": result.label,
                "score": result.score,
                "entropy_bits": result.entropy_bits,
                "feedback": result.feedback,
            })

    def generate_password(self) -> None:
        password = self.service.generate(memorable=self.memorable.get())
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, password)
        self.check_password()
        self.copy_password(show_message=False)
        messagebox.showinfo("Generated", "A strong password was generated and copied to clipboard.")

    def toggle_visibility(self) -> None:
        self.password_visible.set(not self.password_visible.get())
        self.password_entry.configure(show="" if self.password_visible.get() else "•")

    def copy_password(self, *, show_message: bool = True) -> None:
        password = self.password_entry.get()
        if not password:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(password)
        if show_message:
            messagebox.showinfo("Copied", "Password copied to clipboard.")

    def export_results(self) -> None:
        if not self.history:
            messagebox.showerror("No report", "Check or generate a password first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
        if not path:
            return
        Path(path).write_text(json.dumps(self.history, indent=2), encoding="utf-8")
        messagebox.showinfo("Exported", "Safe report exported without raw passwords.")

    def clear(self) -> None:
        self.password_entry.delete(0, tk.END)
        self.check_password()

    def _set_text(self, value: str) -> None:
        self.checks_text.configure(state="normal")
        self.checks_text.delete("1.0", tk.END)
        self.checks_text.insert(tk.END, value)
        self.checks_text.configure(state="disabled")


def run_gui() -> int:
    if tk is None:
        print("GUI mode needs Tkinter. Use CLI mode instead: python password_strength_checker.py --cli", file=sys.stderr)
        return 2
    root = tk.Tk()
    PasswordStrengthGUI(root)
    root.mainloop()
    return 0
