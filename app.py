"""запуск графического приложения."""

import tkinter as tk
from core.repository import StationRepository
from windows.main_window import RailwayAppWindow


def run_application() -> None:
   
    repo = StationRepository(file_path="data/database.json")
    root = tk.Tk()
    RailwayAppWindow(root, repo)
    root.mainloop()
