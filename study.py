import tkinter as tk


def on_button_click():
    tk.Label(root, text="Кнопка нажата").pack()

    

root = tk.Tk()
root.title("study app") # название приложения
root.geometry("600x600") # задать размеры окна
label = tk.Label(root, text="Hello world") # создать надпись
label.pack() # разместить надпись. С помощью метода pack() можно разместить не только надпись, но и другие объекты

button = tk.Button(root, text = "Push me",command=on_button_click)
button.pack(pady=10)




root.mainloop()
