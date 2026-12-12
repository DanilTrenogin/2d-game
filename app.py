"""Модуль сборки зависимостей и запуска графического приложения."""

import tkinter as tk
from core.repository import StationRepository
from windows.main_window import RailwayAppWindow


def run_application() -> None:
    """Создает репозиторий данных, главное окно и запускает цикл обработки событий."""
    repo = StationRepository(file_path="data/database.json")
    root = tk.Tk()
    RailwayAppWindow(root, repo)
    root.mainloop()
