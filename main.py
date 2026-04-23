#!/usr/bin/env python3
import tkinter as tk
from game_app import GameApp
import os


if __name__ == "__main__":
    root = tk.Tk()
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(current_dir, "icon.gif")
        
        icon = tk.PhotoImage(file=icon_path)
        root.iconphoto(True, icon)
        print(f"Иконка загружена из: {icon_path}")
    except Exception as e:
        print(f"Не удалось загрузить иконку: {e}")    
    app = GameApp(root)
    root.mainloop()