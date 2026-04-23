import tkinter as tk
from tkinter import ttk, messagebox
from add_game_dialog import AddGameDialog
from edit_game_dialog import EditGameDialog
from confirm_dialog import ConfirmQuitDialog
from database import Database

class GameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Игротека — Коллекция игр")
        self.root.geometry("1980x1200")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Инициализация базы данных
        self.db = Database()
        
        # Список игр
        self.games = []
        self.game_id_map = {}
        
        # Параметры сортировки
        self.sort_column = "name"
        self.sort_reverse = False
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка данных из БД
        self.load_games_from_db()
        
        # Привязка горячих клавиш
        self.setup_hotkeys()
        
        # Обновляем отображение
        self.refresh_games_list()
        self.update_statusbar()
    
    def create_widgets(self):
        # Верхняя панель с поиском
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(search_frame, text="🔍 Поиск:").pack(side=tk.LEFT, padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *args: self.perform_search())
        
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        
        # Кнопка статистики
        ttk.Button(search_frame, text="📊 Статистика", 
                command=self.show_statistics).pack(side=tk.RIGHT, padx=5)
        
        ttk.Label(search_frame, text="Ctrl+N - новая игра").pack(side=tk.RIGHT, padx=5)
        
        # Панель сортировки
        sort_frame = ttk.LabelFrame(self.root, text="Сортировка", padding=5)
        sort_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(sort_frame, text="Сортировать по:").pack(side=tk.LEFT, padx=5)
        
        # Выпадающий список для выбора поля сортировки
        self.sort_by_var = tk.StringVar(value="Названию")
        sort_options = ["Названию", "Жанру", "Рейтингу", "Мин. игроков", "Макс. игроков", "Статусу"]
        sort_combo = ttk.Combobox(sort_frame, textvariable=self.sort_by_var, values=sort_options, 
                                state="readonly", width=15)
        sort_combo.pack(side=tk.LEFT, padx=5)
        sort_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_sort())
        
        # Направление сортировки
        self.sort_order_var = tk.StringVar(value="По возрастанию")
        order_combo = ttk.Combobox(sort_frame, textvariable=self.sort_order_var, 
                                values=["По возрастанию", "По убыванию"],
                                state="readonly", width=15)
        order_combo.pack(side=tk.LEFT, padx=5)
        order_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_sort())
        
        # Основная панель с кнопками
        buttons_frame = ttk.Frame(self.root)
        buttons_frame.pack(pady=5, padx=10, fill=tk.X)
        
        ttk.Button(buttons_frame, text="➕ Добавить игру (Ctrl+N)",
                command=self.open_add_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="✏️ Редактировать",
                command=self.edit_selected_game).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="❌ Удалить (Del)",
                command=self.delete_selected_game).pack(side=tk.LEFT, padx=5)
        
        # СОЗДАЁМ КОНТЕЙНЕР ДЛЯ ТАБЛИЦЫ И СКРОЛЛБАРА
        table_container = ttk.Frame(self.root)
        table_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Таблица для списка игр
        columns = ('Название', 'Жанр', 'Кол-во игроков', 'Рейтинг', 'Статус', 'Описание')
        self.games_tree = ttk.Treeview(table_container, columns=columns, show='headings', height=20)
        
        self.games_tree.heading('Название', text='Название', command=lambda: self.sort_by_column('name'))
        self.games_tree.heading('Жанр', text='Жанр', command=lambda: self.sort_by_column('genre'))
        self.games_tree.heading('Кол-во игроков', text='Кол-во игроков', command=lambda: self.sort_by_column('players'))
        self.games_tree.heading('Рейтинг', text='Рейтинг', command=lambda: self.sort_by_column('rating'))
        self.games_tree.heading('Статус', text='Статус', command=lambda: self.sort_by_column('completed'))
        self.games_tree.heading('Описание', text='Описание', command=lambda: self.sort_by_column('description'))

        self.games_tree.column('Название', width=200)
        self.games_tree.column('Жанр', width=150)
        self.games_tree.column('Кол-во игроков', width=120)
        self.games_tree.column('Рейтинг', width=80)
        self.games_tree.column('Статус', width=100)
        self.games_tree.column('Описание', width=300)
        
        # Добавляем скроллбар
        scrollbar = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=self.games_tree.yview)
        self.games_tree.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем таблицу и скроллбар в контейнере
        self.games_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Привязка событий для таблицы
        self.games_tree.bind('<Double-Button-1>', lambda e: self.edit_selected_game())
        self.games_tree.bind('<Button-3>', self.show_context_menu)
        self.games_tree.bind('<Delete>', lambda e: self.delete_selected_game())
        
        # Статусная строка (теперь точно внизу)
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var,
                                    relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def sort_by_column(self, column):
        """Сортировка по клику на заголовок"""
        if self.sort_column == column:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_column = column
            self.sort_reverse = False
        
        self.apply_sort()
    
    def apply_sort(self):
        """Применяет сортировку к текущему списку игр"""
        sort_field = self.sort_by_var.get()
        
        # Определяем поле для сортировки
        if sort_field == "Названию":
            key_func = lambda x: x['name'].lower()
        elif sort_field == "Жанру":
            key_func = lambda x: x['genre'].lower()
        elif sort_field == "Рейтингу":
            key_func = lambda x: x['rating']
        elif sort_field == "Мин. игроков":
            key_func = lambda x: int(x['players'].split('-')[0])
        elif sort_field == "Макс. игроков":
            key_func = lambda x: int(x['players'].split('-')[1]) if '-' in x['players'] else int(x['players'])
        elif sort_field == "Статусу":
            key_func = lambda x: x['completed']
        else:
            key_func = lambda x: x['name'].lower()
        
        # Определяем направление
        reverse = self.sort_order_var.get() == "По убыванию"
        
        # Сортируем
        self.games.sort(key=key_func, reverse=reverse)
        
        # Обновляем отображение
        self.refresh_games_list()
        
        # Обновляем индикатор в статусной строке

    
    def setup_hotkeys(self):
        """Настройка горячих клавиш"""
        self.root.bind('<Control-n>', lambda e: self.open_add_dialog())
        self.root.bind('<Control-f>', lambda e: self.focus_search())
        self.root.bind('<Control-d>', lambda e: self.delete_selected_game())
        self.root.bind('<Escape>', lambda e: self.clear_search())
    
    def focus_search(self):
        """Устанавливает фокус на поле поиска"""
        self.search_entry.focus_set()
        self.search_entry.select_range(0, tk.END)
    
    def load_games_from_db(self):
        """Загружает игры из базы данных"""
        try:
            self.games = self.db.load_all_games()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить игры: {e}")
            self.games = []
    
    def refresh_games_list(self):
        """Обновляет список игр в таблице"""
        # Очищаем таблицу
        for row in self.games_tree.get_children():
            self.games_tree.delete(row)
        
        self.game_id_map = {}
        
        # Добавляем игры в таблицу
        for game in self.games:
            # Определяем статус для отображения
            status = "✅ Пройдена" if game['completed'] else "⏳ Не пройдена"
            
            item_id = self.games_tree.insert('', tk.END, values=(
                game['name'],
                game['genre'],
                game['players'],
                game['rating'],
                status,
                (game['description'][:50] + '...') if len(game['description']) > 50 else game['description']
            ))
            self.game_id_map[item_id] = game['id']
    
    def perform_search(self):
        """Выполняет поиск игр по названию (с начала слова)"""
        query = self.search_var.get().strip().lower()
        
        if not query:
            self.load_games_from_db()
        else:
            try:
                # Поиск по первым символам названия
                self.games = [game for game in self.db.load_all_games() 
                            if game['name'].lower().startswith(query)]
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при поиске: {e}")
                return
        
        self.refresh_games_list()
        self.update_statusbar()
        
        if query:
            self.status_var.set(f"🔍 Найдено: {len(self.games)} игр, начинающихся с '{query}'")
    def clear_search(self):
        """Очищает поиск и показывает все игры"""
        self.search_var.set("")
        self.load_games_from_db()
        self.refresh_games_list()
        self.update_statusbar()
    
    def update_statusbar(self):
        """Обновляет статусную строку"""
        total = len(self.games)
        completed = sum(1 for g in self.games if g['completed'])
        self.status_var.set(f"📊 Всего игр: {total} | ✅ Пройдено: {completed} | ⏳ Не пройдено: {total - completed}")
    
    def show_statistics(self):
        """Показывает статистику из БД"""
        stats = self.db.get_statistics()
        
        stats_text = f"""

                СТАТИСТИКА ИГРОТЕКИ


🎮 Всего игр: {stats['total_games']}
✅ Пройдено игр: {stats['completed_games']}
⏳ Не пройдено: {stats['not_completed_games']}
📈 Процент прохождения: {stats['completion_rate']}%

⭐ Средний рейтинг: {stats['avg_rating']}/10
📈 Максимальный рейтинг: {stats['max_rating']}/10
📉 Минимальный рейтинг: {stats['min_rating']}/10

📊 Игры по жанрам:
"""
        if stats['games_by_genre']:
            for genre, count in sorted(stats['games_by_genre'].items()):
                stats_text += f"   • {genre}: {count}\n"
        else:
            stats_text += "   • Нет данных\n"
        
        messagebox.showinfo("Статистика игротеки", stats_text.strip())
    
    def open_add_dialog(self):
        """Открывает диалог добавления игры"""
        dialog = AddGameDialog(self.root, self.on_game_added)
    
    def on_game_added(self, game_data):
        """Коллбэк: добавляет игру в БД и в список"""
        try:
            # Сохраняем в БД
            game_id = self.db.save_game(game_data)
            
            # Добавляем в список
            new_game = {
                'id': game_id,
                'name': game_data['name'],
                'genre': game_data['genre'],
                'players': game_data['players'],
                'rating': game_data['rating'],
                'completed': game_data['completed'],
                'description': game_data['description']
            }
            self.games.append(new_game)
            
            # Обновляем отображение
            self.apply_sort()  # Применяем текущую сортировку
            self.update_statusbar()
            messagebox.showinfo("Успех", f"Игра '{game_data['name']}' добавлена в коллекцию!")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить игру: {e}")
    
    def edit_selected_game(self):
        """Редактирует выбранную игру"""
        selected = self.games_tree.selection()
        if not selected:
            messagebox.showinfo("Игротека", "Выберите игру для редактирования")
            return
        
        item_id = selected[0]
        game_id = self.game_id_map.get(item_id)
        
        if game_id:
            game = next((g for g in self.games if g['id'] == game_id), None)
            if game:
                dialog = EditGameDialog(self.root, self.on_game_edited, game.copy(), game_id)
    
    def on_game_edited(self, game_id, updated_data):
        """Коллбэк редактирования игры"""
        try:
            # Обновляем в БД
            self.db.update_game(game_id, updated_data)
            
            # Обновляем в списке
            for game in self.games:
                if game['id'] == game_id:
                    game.update(updated_data)
                    break
            
            # Обновляем отображение
            self.apply_sort()
            self.update_statusbar()
            messagebox.showinfo("Успех", "Игра успешно обновлена!")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить игру: {e}")
    
    def delete_selected_game(self):
        """Удаляет выбранную игру"""
        selected = self.games_tree.selection()
        if not selected:
            messagebox.showinfo("Игротека", "Выберите игру для удаления")
            return
        
        item_id = selected[0]
        game_id = self.game_id_map.get(item_id)
        game = next((g for g in self.games if g['id'] == game_id), None)
        
        if game and messagebox.askyesno("Удаление", f"Удалить игру '{game['name']}'?"):
            try:
                # Удаляем из БД
                self.db.delete_game(game_id)
                
                # Удаляем из списка
                self.games = [g for g in self.games if g['id'] != game_id]
                
                # Обновляем отображение
                self.refresh_games_list()
                self.update_statusbar()
                messagebox.showinfo("Успех", "Игра удалена")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить игру: {e}")
    
    def show_context_menu(self, event):
        """Показывает контекстное меню для игры"""
        item = self.games_tree.identify_row(event.y)
        if item:
            self.games_tree.selection_set(item)
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="✏️ Редактировать", command=self.edit_selected_game)
            menu.add_command(label="❌ Удалить", command=self.delete_selected_game)
            menu.add_separator()
            #menu.add_command(label="ℹ️ Информация", command=self.show_game_info)
            menu.post(event.x_root, event.y_root)
    
    def show_game_info(self):
        """Показывает информацию о выбранной игре"""
        selected = self.games_tree.selection()
        if not selected:
            return
        
        item_id = selected[0]
        game_id = self.game_id_map.get(item_id)
        game = next((g for g in self.games if g['id'] == game_id), None)
        
        if game:
            status_text = "✅ Пройдена" if game['completed'] else "⏳ Не пройдена"
            
            info_text = f"""
┌─────────────────────────────────────────┐
│         ИНФОРМАЦИЯ ОБ ИГРЕ              │
└─────────────────────────────────────────┘

📌 Название: {game['name']}
🎭 Жанр: {game['genre']}
👥 Игроков: {game['players']}
⭐ Рейтинг: {game['rating']}/10
📊 Статус: {status_text}

📝 Описание:
{game['description'] if game['description'] else 'Нет описания'}

🆔 ID в базе: {game['id']}
            """
            messagebox.showinfo("Информация об игре", info_text.strip())
    
    def on_close(self):
        """Подтверждение выхода"""
        ConfirmQuitDialog(self.root, self.root.quit)