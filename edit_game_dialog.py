import tkinter as tk
from tkinter import ttk, messagebox

class EditGameDialog(tk.Toplevel):
    def __init__(self, parent, callback, game_data, game_id):
        super().__init__(parent)
        self.callback = callback
        self.game_data = game_data
        self.game_id = game_id
        self.title("Редактирование игры")
        self.geometry("500x400")
        self.resizable(False, False)
        self.grab_set()
        
        self.create_widgets()
        self.fill_existing_data()
        
        self.bind('<Return>', lambda e: self.save_game())
        self.bind('<Escape>', lambda e: self.destroy())
    
    def create_widgets(self):
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Настройка колонок для выравнивания
        main_frame.columnconfigure(0, weight=0)
        main_frame.columnconfigure(1, weight=1)
        
        # Поле: Название
        ttk.Label(main_frame, text="Название игры:*").grid(row=0, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        self.name_entry = ttk.Entry(main_frame, width=35)
        self.name_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # Жанр
        ttk.Label(main_frame, text="Жанр:*").grid(row=1, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        self.genre_entry = ttk.Entry(main_frame, width=35)
        self.genre_entry.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Кол-во игроков
        ttk.Label(main_frame, text="Игроков (мин-макс):").grid(row=2, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        
        players_frame = ttk.Frame(main_frame)
        players_frame.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        self.min_players = ttk.Spinbox(players_frame, from_=1, to=20, width=5)
        self.min_players.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Label(players_frame, text="—").pack(side=tk.LEFT, padx=5)
        
        self.max_players = ttk.Spinbox(players_frame, from_=1, to=20, width=5)
        self.max_players.pack(side=tk.LEFT, padx=(5, 0))
        
        # Рейтинг
        ttk.Label(main_frame, text="Рейтинг (0–10):*").grid(row=3, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        self.rating_entry = ttk.Entry(main_frame, width=35)
        self.rating_entry.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # Статус "Пройдена"
        ttk.Label(main_frame, text="Статус:").grid(row=4, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        self.completed_var = tk.BooleanVar()
        ttk.Checkbutton(main_frame, text="Игра пройдена", 
                       variable=self.completed_var).grid(row=4, column=1, sticky=tk.W, pady=5)
        
        # Описание
        ttk.Label(main_frame, text="Описание (необязательно):").grid(row=5, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        
        desc_frame = ttk.Frame(main_frame)
        desc_frame.grid(row=5, column=1, pady=5, sticky=tk.W)
        
        self.description_text = tk.Text(desc_frame, width=35, height=5, wrap=tk.WORD)
        self.description_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        desc_scrollbar = ttk.Scrollbar(desc_frame, orient=tk.VERTICAL, command=self.description_text.yview)
        desc_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.description_text.configure(yscrollcommand=desc_scrollbar.set)
        
        # Кнопки
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Сохранить", command=self.save_game).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=10)
    
    def fill_existing_data(self):
        self.name_entry.insert(0, self.game_data['name'])
        self.genre_entry.insert(0, self.game_data['genre'])
        self.rating_entry.insert(0, str(self.game_data['rating']))
        self.completed_var.set(self.game_data.get('completed', False))
        
        if self.game_data.get('description'):
            self.description_text.insert("1.0", self.game_data['description'])
        
        players_str = self.game_data['players']
        if '-' in players_str:
            min_p, max_p = players_str.split('-')
            self.min_players.delete(0, tk.END)
            self.min_players.insert(0, min_p)
            self.max_players.delete(0, tk.END)
            self.max_players.insert(0, max_p)
    
    def save_game(self):
        name = self.name_entry.get().strip()
        genre = self.genre_entry.get().strip()
        rating_str = self.rating_entry.get().strip()
        
        if not name:
            messagebox.showerror("Ошибка", "Название игры обязательно")
            return
        if not genre:
            messagebox.showerror("Ошибка", "Укажите жанр")
            return
        
        try:
            min_p = int(self.min_players.get())
            max_p = int(self.max_players.get())
            if min_p > max_p:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректное количество игроков")
            return
        
        try:
            rating = float(rating_str)
            if not (0 <= rating <= 10):
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 0 до 10")
            return
        
        players_str = f"{min_p}-{max_p}"
        description = self.description_text.get("1.0", tk.END).strip()
        
        updated_game_data = {
            'name': name,
            'genre': genre,
            'players': players_str,
            'rating': rating,
            'completed': self.completed_var.get(),
            'description': description
        }
        
        self.callback(self.game_id, updated_game_data)
        self.destroy()