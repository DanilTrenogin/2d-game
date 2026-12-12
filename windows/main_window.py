"""Модуль графического интерфейса информационной системы железнодорожной станции."""

import math
import tkinter as tk
from tkinter import ttk, messagebox
import style
from core.repository import StationRepository


class RailwayAppWindow:
    """Главное окно-навигатор информационной системы железнодорожной станции."""

    def __init__(self, root: tk.Tk, repo: StationRepository):
        """Инициализирует главное окно и отображает стартовое меню."""
        self.root = root
        self.repo = repo
        self.root.title("Информационная система железнодорожной станции")
        self.root.geometry("820x580")
        self.root.configure(bg=style.BG_MAIN)

        self.container = tk.Frame(self.root, bg=style.BG_MAIN)
        self.container.pack(fill="both", expand=True, padx=16, pady=16)

        self.show_main_menu()

    def _clear_container(self) -> None:
        """Очищает текущее содержимое окна перед переходом в другой раздел."""
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_main_menu(self) -> None:
        """Отображает главное меню системы (Рисунок 1 из отчёта)."""
        self._clear_container()
        self.root.configure(bg=style.BG_MAIN)
        self.container.configure(bg=style.BG_MAIN)

        lbl = tk.Label(self.container, text="Выберите действие", font=style.FONT_TITLE, bg=style.BG_MAIN, fg=style.TEXT_COLOR, anchor="w")
        lbl.pack(fill="x", pady=(0, 12))

        menu_items = [
            ("Оформление билета", self.show_create_order),
            ("Просмотр расписания рейсов", self.show_schedule),
            ("Найти рейс", self.show_search_flight),
            ("Обновить статус рейса", self.show_update_flight),
            ("Возврат билета", self.show_refund_order),
            ("Сформировать отчёт", self.show_report_preview),
        ]

        for text, cmd in menu_items:
            btn = tk.Button(
                self.container,
                text=text,
                font=style.FONT_BUTTON,
                bg=style.BTN_BG,
                fg=style.TEXT_COLOR,
                relief="solid",
                bd=1,
                height=2,
                cursor="hand2",
                command=cmd
            )
            btn.pack(fill="x", pady=6)

    def _add_back_button(self) -> None:
        """Добавляет кнопку возврата в главное меню в нижней части экрана."""
        btn_back = tk.Button(
            self.container,
            text="Назад",
            font=style.FONT_BUTTON,
            bg=style.BTN_BG,
            fg=style.TEXT_COLOR,
            relief="solid",
            bd=1,
            height=2,
            cursor="hand2",
            command=self.show_main_menu
        )
        btn_back.pack(side="bottom", fill="x", pady=(10, 0))

    def show_create_order(self) -> None:
        """Экран оформления и оплаты нового билета."""
        self._clear_container()
        tk.Label(self.container, text="Оформление билета", font=style.FONT_TITLE, bg=style.BG_MAIN).pack(anchor="w", pady=(0, 15))

        form = tk.Frame(self.container, bg=style.BG_MAIN)
        form.pack(fill="x", pady=10)

        tk.Label(form, text="Выберите рейс:", font=style.FONT_LABEL, bg=style.BG_MAIN).grid(row=0, column=0, sticky="w", pady=8)
        flight_choices = ["ID {} — Поезд {} ({}) — {} руб.".format(f.id, f.train.number, f.destination, f.price) for f in self.repo.flights]
        cb_flight = ttk.Combobox(form, values=flight_choices, state="readonly", width=45, font=style.FONT_LABEL)
        if flight_choices:
            cb_flight.current(0)
        cb_flight.grid(row=0, column=1, padx=10, pady=8, sticky="w")

        tk.Label(form, text="ФИО пассажира:", font=style.FONT_LABEL, bg=style.BG_MAIN).grid(row=1, column=0, sticky="w", pady=8)
        ent_name = tk.Entry(form, width=48, font=style.FONT_LABEL)
        ent_name.insert(0, "Иванов И.И.")
        ent_name.grid(row=1, column=1, padx=10, pady=8, sticky="w")

        tk.Label(form, text="Количество билетов:", font=style.FONT_LABEL, bg=style.BG_MAIN).grid(row=2, column=0, sticky="w", pady=8)
        ent_count = tk.Entry(form, width=15, font=style.FONT_LABEL)
        ent_count.insert(0, "1")
        ent_count.grid(row=2, column=1, padx=10, pady=8, sticky="w")

        def submit():
            if not self.repo.flights:
                messagebox.showerror("Ошибка", "Нет доступных рейсов.")
                return
            try:
                idx = cb_flight.current()
                flight_id = self.repo.flights[idx].id
                count = int(ent_count.get())
                order = self.repo.create_order(flight_id, ent_name.get(), count)
                messagebox.showinfo("Успех", "Заказ №{} успешно оплачен! SMS-уведомление отправлено.".format(order.id))
                self.show_main_menu()
            except Exception as exc:
                messagebox.showerror("Ошибка оформления", str(exc))

        btn_save = tk.Button(self.container, text="Оплатить и сохранить", font=style.FONT_BUTTON, bg=style.BTN_BG, relief="solid", bd=1, height=2, command=submit)
        btn_save.pack(fill="x", pady=15)

        self._add_back_button()

    def show_schedule(self) -> None:
        """Окно просмотра полного расписания рейсов."""
        self._clear_container()
        tk.Label(self.container, text="Расписание рейсов станции", font=style.FONT_TITLE, bg=style.BG_MAIN).pack(anchor="w", pady=(0, 10))

        cols = ("id", "train", "dest", "platform", "price", "dt", "status")
        tree = ttk.Treeview(self.container, columns=cols, show="headings", height=14)
        headings = {
            "id": "ID",
            "train": "Поезд",
            "dest": "Направление",
            "platform": "Платформа",
            "price": "Цена",
            "dt": "Дата и время",
            "status": "Статус"
        }
        widths = {"id": 55, "train": 80, "dest": 140, "platform": 85, "price": 85, "dt": 145, "status": 130}
        for c in cols:
            tree.heading(c, text=headings[c])
            tree.column(c, width=widths[c], anchor="center")

        for fl in self.repo.flights:
            tree.insert("", "end", values=(fl.id, fl.train.number, fl.destination, fl.platform, fl.price, fl.date_time, fl.status))

        tree.pack(fill="both", expand=True)
        self._add_back_button()

    def show_search_flight(self) -> None:
        """Окно поиска рейсов по номеру поезда и платформе (Рисунок 2 из отчёта)."""
        self._clear_container()

        top_bar = tk.Frame(self.container, bg=style.BG_MAIN)
        top_bar.pack(fill="x", pady=(0, 10))

        tk.Label(top_bar, text="Поезд", font=style.FONT_LABEL, bg=style.BG_MAIN).pack(side="left", padx=(0, 6))
        ent_train = tk.Entry(top_bar, width=22, font=style.FONT_LABEL)
        ent_train.pack(side="left", padx=(0, 16))

        tk.Label(top_bar, text="Платформа", font=style.FONT_LABEL, bg=style.BG_MAIN).pack(side="left", padx=(0, 6))
        ent_plat = tk.Entry(top_bar, width=22, font=style.FONT_LABEL)
        ent_plat.pack(side="left", padx=(0, 16))

        cols = ("num", "id", "train", "dest", "platform", "price", "dt")
        tree = ttk.Treeview(self.container, columns=cols, show="headings", height=13)
        headers = {"num": "№", "id": "ID", "train": "Поезд", "dest": "Маршрут", "platform": "Платформа", "price": "Цена", "dt": "Дата и время"}
        widths = {"num": 40, "id": 60, "train": 85, "dest": 170, "platform": 90, "price": 90, "dt": 150}
        for c in cols:
            tree.heading(c, text=headers[c])
            tree.column(c, width=widths[c], anchor="center")

        def do_search():
            for row in tree.get_children():
                tree.delete(row)
            found = self.repo.filter_flights(ent_train.get(), ent_plat.get())
            for idx, fl in enumerate(found, start=1):
                tree.insert("", "end", values=(idx, fl.id, fl.train.number, "Пермь — {}".format(fl.destination), fl.platform, fl.price, fl.date_time))

        btn_search = tk.Button(top_bar, text="Искать", font=style.FONT_LABEL, bg=style.BTN_BG, relief="solid", bd=1, width=12, command=do_search)
        btn_search.pack(side="right")

        tree.pack(fill="both", expand=True)
        do_search()
        self._add_back_button()

    def show_update_flight(self) -> None:
        """Окно обновления статуса и платформы рейса."""
        self._clear_container()
        tk.Label(self.container, text="Обновить статус рейса", font=style.FONT_TITLE, bg=style.BG_MAIN).pack(anchor="w", pady=(0, 15))

        form = tk.Frame(self.container, bg=style.BG_MAIN)
        form.pack(fill="x", pady=10)

        tk.Label(form, text="ID рейса:", font=style.FONT_LABEL, bg=style.BG_MAIN).grid(row=0, column=0, sticky="w", pady=8)
        ids = [str(f.id) for f in self.repo.flights]
        cb_id = ttk.Combobox(form, values=ids, state="readonly", width=25, font=style.FONT_LABEL)
        cb_id.grid(row=0, column=1, padx=10, pady=8, sticky="w")

        tk.Label(form, text="Новый статус:", font=style.FONT_LABEL, bg=style.BG_MAIN).grid(row=1, column=0, sticky="w", pady=8)
        cb_status = ttk.Combobox(form, values=["По расписанию", "Посадка открыта", "Отправлен", "Задерживается"], width=25, font=style.FONT_LABEL)
        cb_status.current(0)
        cb_status.grid(row=1, column=1, padx=10, pady=8, sticky="w")

        tk.Label(form, text="Платформа:", font=style.FONT_LABEL, bg=style.BG_MAIN).grid(row=2, column=0, sticky="w", pady=8)
        ent_plat = tk.Entry(form, width=28, font=style.FONT_LABEL)
        ent_plat.grid(row=2, column=1, padx=10, pady=8, sticky="w")

        def on_select(_event=None):
            if cb_id.get():
                fid = int(cb_id.get())
                fl = next((x for x in self.repo.flights if x.id == fid), None)
                if fl:
                    cb_status.set(fl.status)
                    ent_plat.delete(0, tk.END)
                    ent_plat.insert(0, str(fl.platform))

        cb_id.bind("<<ComboboxSelected>>", on_select)
        if ids:
            cb_id.current(0)
            on_select()

        def save_update():
            if not cb_id.get():
                return
            try:
                self.repo.update_flight_status(int(cb_id.get()), cb_status.get(), int(ent_plat.get()))
                messagebox.showinfo("Обновлено", "Данные рейса успешно обновлены.")
                self.show_main_menu()
            except Exception as exc:
                messagebox.showerror("Ошибка", str(exc))

        tk.Button(self.container, text="Обновить", font=style.FONT_BUTTON, bg=style.BTN_BG, relief="solid", bd=1, height=2, command=save_update).pack(fill="x", pady=15)
        self._add_back_button()

    def show_refund_order(self) -> None:
        """Окно возврата билета по ID заказа."""
        self._clear_container()
        tk.Label(self.container, text="Возврат билета", font=style.FONT_TITLE, bg=style.BG_MAIN).pack(anchor="w", pady=(0, 15))

        paid_orders = [o for o in self.repo.orders if o.status == "Оплачен"]
        choices = ["Заказ №{} — {} (Поезд {})".format(o.id, o.passenger_name, o.flight.train.number) for o in paid_orders]

        tk.Label(self.container, text="Выберите заказ для возврата:", font=style.FONT_LABEL, bg=style.BG_MAIN).pack(anchor="w", pady=6)
        cb_ord = ttk.Combobox(self.container, values=choices, state="readonly", width=55, font=style.FONT_LABEL)
        if choices:
            cb_ord.current(0)
        cb_ord.pack(anchor="w", pady=6)

        def do_refund():
            if not paid_orders:
                messagebox.showwarning("Внимание", "Нет оплаченных заказов для возврата.")
                return
            if messagebox.askyesno("Подтверждение", "Вы действительно хотите оформить возврат билета?"):
                order_obj = paid_orders[cb_ord.current()]
                self.repo.refund_order(order_obj.id)
                messagebox.showinfo("Возврат выполнен", "Заказ №{} аннулирован.".format(order_obj.id))
                self.show_main_menu()

        tk.Button(self.container, text="Оформить возврат", font=style.FONT_BUTTON, bg=style.BTN_BG, relief="solid", bd=1, height=2, command=do_refund).pack(fill="x", pady=15)
        self._add_back_button()

    def show_report_preview(self) -> None:
        """Окно предпросмотра отчёта с таблицей и круговой диаграммой (Рисунок 3 из отчёта)."""
        self._clear_container()
        tk.Label(self.container, text="Предпросмотр отчёта", font=("Segoe UI", 13, "bold"), bg=style.BG_MAIN).pack(anchor="w", pady=(0, 8))

        cols = ("num", "id", "train", "dest", "count", "price", "sum", "status")
        tree = ttk.Treeview(self.container, columns=cols, show="headings", height=6)
        headers = {"num": "№", "id": "ID", "train": "Поезд", "dest": "Направление", "count": "Билетов", "price": "Цена", "sum": "Выручка", "status": "Статус"}
        widths = {"num": 35, "id": 60, "train": 70, "dest": 130, "count": 75, "price": 80, "sum": 95, "status": 95}
        for c in cols:
            tree.heading(c, text=headers[c])
            tree.column(c, width=widths[c], anchor="center")

        active_orders = [o for o in self.repo.orders if o.status == "Оплачен"]
        for idx, o in enumerate(active_orders, start=1):
            tree.insert("", "end", values=(idx, o.id, o.flight.train.number, o.flight.destination, o.tickets_count, o.price, o.tickets_count * o.price, o.status))

        tree.pack(fill="x", pady=(0, 8))

        # Pie chart on tkinter Canvas
        canvas = tk.Canvas(self.container, width=460, height=210, bg="#ffffff", highlightthickness=0)
        canvas.pack(pady=4)

        total = sum(o.tickets_count for o in active_orders)
        colors = ["#8dd3c7", "#ffffb3", "#bebada", "#fb8072", "#80b1d3"]
        if total > 0:
            start_angle = 90.0
            cx, cy, r = 230, 105, 78
            for idx, o in enumerate(active_orders):
                extent = (o.tickets_count / total) * 360.0
                col = colors[idx % len(colors)]
                canvas.create_arc(cx - r, cy - r, cx + r, cy + r, start=start_angle, extent=extent, fill=col, outline="#ffffff")
                mid_rad = math.radians(start_angle + extent / 2.0)
                lx = cx + (r + 38) * math.cos(mid_rad)
                ly = cy - (r + 22) * math.sin(mid_rad)
                pct = (o.tickets_count / total) * 100.0
                canvas.create_text(lx, ly, text="{} ({:.1f}%)".format(o.flight.destination, pct), font=("Segoe UI", 8))
                start_angle += extent

        def save_excel():
            path = self.repo.export_to_excel("report.xlsx")
            messagebox.showinfo("Отчёт сохранён", "Отчёт успешно экспортирован в файл {}!".format(path))

        btn_save = tk.Button(self.container, text="Сохранить отчет", font=style.FONT_BUTTON, bg=style.BTN_BG, relief="solid", bd=1, height=2, command=save_excel)
        btn_save.pack(fill="x", pady=(6, 4))

        self._add_back_button()
