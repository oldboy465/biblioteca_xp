# -*- coding: utf-8 -*-
"""
Ponto de Entrada Principal — Biblioteca XP (Suíte XP Classic)
Desenvolvedor: Philipe Sampaio Lima | Método Consultoria
"""

import ctypes
import sys
import tkinter as tk
from tkinter import messagebox

from src.interface_xp import AplicativoBibliotecaXP


def _habilitar_dpi_aware() -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


def main() -> None:
    _habilitar_dpi_aware()
    root = tk.Tk()
    try:
        AplicativoBibliotecaXP(root)
        root.mainloop()
    except Exception as exc:
        messagebox.showerror("Erro Crítico — Biblioteca XP", f"Falha inesperada:\n{exc}")
        raise


if __name__ == "__main__":
    main()