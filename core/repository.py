"""Модуль хранения данных в JSON и формирования аналитических отчётов в Excel."""

import json
import os
from typing import List, Dict, Any
from openpyxl import Workbook
from openpyxl.chart import PieChart, Reference
from core.models import Train, Flight, TicketOrder, BankGateway


class StationRepository:
    """Репозиторий для управления данными рейсов и заказов в JSON-файле."""

    def __init__(self, file_path: str = "data/database.json"):
        """Инициализирует репозиторий и при необходимости создает начальную БД."""
        self.file_path: str = file_path
        self.gateway = BankGateway(url="https://api.bank.ru/pay")
        self.flights: List[Flight] = []
        self.orders: List[TicketOrder] = []
        self._ensure_data_exists()
        self.load()

    def _ensure_data_exists(self) -> None:
        """Создает демонстрационную базу данных, если файл отсутствует."""
        folder = os.path.dirname(self.file_path)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
        if not os.path.exists(self.file_path):
            initial_data = {
                "flights": [
                    {"id": 101, "train_id": 1, "train_number": "045А", "destination": "Москва", "platform": 3, "price": 2500.0, "date_time": "2025-09-11 14:30", "status": "По расписанию"},
                    {"id": 102, "train_id": 2, "train_number": "012Е", "destination": "Екатеринбург", "platform": 1, "price": 1450.0, "date_time": "2025-09-11 16:15", "status": "По расписанию"},
                    {"id": 103, "train_id": 3, "train_number": "071Я", "destination": "Казань", "platform": 2, "price": 1900.0, "date_time": "2025-09-11 18:00", "status": "По расписанию"},
                    {"id": 104, "train_id": 4, "train_number": "092И", "destination": "Новосибирск", "platform": 4, "price": 4200.0, "date_time": "2025-09-11 20:45", "status": "По расписанию"},
                    {"id": 105, "train_id": 5, "train_number": "115М", "destination": "Киров", "platform": 2, "price": 1200.0, "date_time": "2025-09-11 22:10", "status": "По расписанию"}
                ],
                "orders": [
                    {"id": 9001, "flight_id": 101, "passenger_name": "Иванов И.И.", "tickets_count": 120, "price": 2500.0, "status": "Оплачен", "date": "2025-09-11"},
                    {"id": 9002, "flight_id": 102, "passenger_name": "Петров П.П.", "tickets_count": 210, "price": 1450.0, "status": "Оплачен", "date": "2025-09-11"},
                    {"id": 9003, "flight_id": 103, "passenger_name": "Сидоров С.С.", "tickets_count": 85, "price": 1900.0, "status": "Оплачен", "date": "2025-09-11"},
                    {"id": 9004, "flight_id": 104, "passenger_name": "Кузнецов А.В.", "tickets_count": 65, "price": 4200.0, "status": "Оплачен", "date": "2025-09-11"},
                    {"id": 9005, "flight_id": 105, "passenger_name": "Смирнова Е.Н.", "tickets_count": 40, "price": 1200.0, "status": "Оплачен", "date": "2025-09-11"}
                ]
            }
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(initial_data, f, ensure_ascii=False, indent=4)

    def load(self) -> None:
        """Загружает рейсы и заказы из JSON-файла."""
        with open(self.file_path, "r", encoding="utf-8") as f:
            raw = json.load(f)

        self.flights = []
        flight_map: Dict[int, Flight] = {}
        for item in raw.get("flights", []):
            tr = Train(id=item["train_id"], number=item["train_number"])
            fl = Flight(
                id=item["id"],
                date_time=item["date_time"],
                platform=item["platform"],
                train=tr,
                destination=item.get("destination", "Москва"),
                price=float(item.get("price", 2500.0)),
                status=item.get("status", "По расписанию")
            )
            self.flights.append(fl)
            flight_map[fl.id] = fl

        self.orders = []
        for o_item in raw.get("orders", []):
            fl = flight_map.get(o_item["flight_id"])
            if fl is None and self.flights:
                fl = self.flights[0]
            if fl is not None:
                order = TicketOrder(
                    id=o_item["id"],
                    status=o_item["status"],
                    price=float(o_item["price"]),
                    flight=fl,
                    gateway=self.gateway,
                    passenger_name=o_item.get("passenger_name", "Пассажир"),
                    tickets_count=int(o_item.get("tickets_count", 1))
                )
                self.orders.append(order)

    def save(self) -> None:
        """Сохраняет текущее состояние рейсов и заказов в JSON-файл."""
        data: Dict[str, Any] = {
            "flights": [
                {
                    "id": fl.id,
                    "train_id": fl.train.id,
                    "train_number": fl.train.number,
                    "destination": fl.destination,
                    "platform": fl.platform,
                    "price": fl.price,
                    "date_time": fl.date_time,
                    "status": fl.status
                }
                for fl in self.flights
            ],
            "orders": [
                {
                    "id": ord_obj.id,
                    "flight_id": ord_obj.flight.id,
                    "passenger_name": ord_obj.passenger_name,
                    "tickets_count": ord_obj.tickets_count,
                    "price": ord_obj.price,
                    "status": ord_obj.status,
                    "date": ord_obj.flight.date_time[:10]
                }
                for ord_obj in self.orders
            ]
        }
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def create_order(self, flight_id: int, passenger_name: str, tickets_count: int = 1) -> TicketOrder:
        """Оформляет и оплачивает новый заказ билета."""
        target_flight = next((fl for fl in self.flights if fl.id == flight_id), None)
        if target_flight is None:
            raise ValueError("Рейс с указанным ID не найден.")
        if not passenger_name.strip():
            raise ValueError("ФИО пассажира не может быть пустым.")
        if tickets_count <= 0:
            raise ValueError("Количество билетов должно быть больше нуля.")

        new_id = max([o.id for o in self.orders], default=9000) + 1
        order = TicketOrder(
            id=new_id,
            status="Новый",
            price=target_flight.price,
            flight=target_flight,
            gateway=self.gateway,
            passenger_name=passenger_name.strip(),
            tickets_count=tickets_count
        )
        order.pay()
        self.orders.append(order)
        self.save()
        return order

    def refund_order(self, order_id: int) -> bool:
        """Выполняет возврат билета по идентификатору заказа."""
        for order in self.orders:
            if order.id == order_id:
                order.refund()
                self.save()
                return True
        return False

    def update_flight_status(self, flight_id: int, new_status: str, new_platform: int) -> bool:
        """Обновляет статус и платформу существующего рейса."""
        for fl in self.flights:
            if fl.id == flight_id:
                fl.update_status(new_status)
                fl.platform = int(new_platform)
                self.save()
                return True
        return False

    def filter_flights(self, train_query: str = "", platform_query: str = "") -> List[Flight]:
        """Фильтрует список рейсов по номеру поезда и платформе."""
        res = []
        for fl in self.flights:
            ok_train = train_query.strip().lower() in fl.train.number.lower() if train_query.strip() else True
            ok_plat = str(platform_query).strip() == str(fl.platform) if str(platform_query).strip() else True
            if ok_train and ok_plat:
                res.append(fl)
        return res

    def export_to_excel(self, output_path: str = "report.xlsx") -> str:
        """Экспортирует данные о продажах в Excel с итоговой строкой и круговой диаграммой."""
        wb = Workbook()
        ws = wb.active
        ws.title = "Отчёт по продажам"

        headers = ["ID", "Поезд", "Направление", "Билетов", "Цена", "Выручка", "Дата"]
        ws.append(headers)

        active_orders = [o for o in self.orders if o.status == "Оплачен"]
        total_tickets = 0
        total_revenue = 0.0

        for o in active_orders:
            rev = o.tickets_count * o.price
            total_tickets += o.tickets_count
            total_revenue += rev
            ws.append([
                o.id,
                o.flight.train.number,
                o.flight.destination,
                o.tickets_count,
                o.price,
                rev,
                o.flight.date_time[:10]
            ])

        last_data_row = len(active_orders) + 1
        ws.append([])
        ws.append(["Итого", "", "", total_tickets, "", total_revenue, ""])

        if len(active_orders) > 0:
            pie = PieChart()
            pie.title = "Распределение билетов по направлениям (шт.)"
            labels = Reference(ws, min_col=3, min_row=2, max_row=last_data_row)
            data = Reference(ws, min_col=4, min_row=1, max_row=last_data_row)
            pie.add_data(data, titles_from_data=True)
            pie.set_categories(labels)
            pie.width = 16
            pie.height = 10
            ws.add_chart(pie, "I2")

        wb.save(output_path)
        return output_path
