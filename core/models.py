"""Модуль доменных моделей предметной области железнодорожной станции."""

from datetime import datetime
from typing import List


class User:
    """Базовый класс пользователя информационной системы."""

    def __init__(self, id: int, full_name: str):
        """Инициализирует базовые данные пользователя."""
        self.id: int = id
        self.full_name: str = full_name

    def log_in(self) -> bool:
        """Выполняет вход пользователя в систему."""
        print("Пользователь {} вошел в систему.".format(self.full_name))
        return True


class Train:
    """Класс, описывающий железнодорожный состав (поезд)."""

    def __init__(self, id: int, number: str):
        """Инициализирует поезд с идентификатором и номером."""
        self.id: int = id
        self.number: str = number

    def get_info(self) -> str:
        """Возвращает справочную строку с номером и ID поезда."""
        return "Поезд №{} (ID: {})".format(self.number, self.id)


class Flight:
    """Класс рейса, связывающий поезд, время отправления, направление и платформу."""

    def __init__(self, id: int, date_time: str, platform: int, train: Train, destination: str = "Москва", price: float = 2500.0, status: str = "По расписанию"):
        """Инициализирует рейс с привязкой к поезду и платформе."""
        self.id: int = id
        self.date_time: str = date_time
        self.platform: int = platform
        self.train: Train = train
        self.destination: str = destination
        self.price: float = price
        self.status: str = status

    def update_status(self, new_status: str = "Отправлен") -> str:
        """Обновляет текущий статус рейса."""
        self.status = new_status
        msg = "Статус рейса {} обновлен: {}.".format(self.id, self.status)
        print(msg)
        return msg


class BankGateway:
    """Класс платёжного банковского шлюза для проведения транзакций."""

    def __init__(self, url: str):
        """Инициализирует банковский шлюз с указанным URL."""
        self.url: str = url

    def deduct_funds(self, amount: float = 0.0) -> bool:
        """Выполняет списание денежных средств за билет."""
        if amount < 0:
            return False
        print("Запрос на списание средств через шлюз {}...".format(self.url))
        return True


class NotificationService:
    """Сервис отправки уведомлений пассажирам по SMS и Email."""

    def send_email(self, text: str = "Email-уведомление отправлено.") -> str:
        """Отправляет уведомление по электронной почте."""
        print(text)
        return text

    def send_sms(self, text: str = "SMS-уведомление отправлено.") -> str:
        """Отправляет SMS-уведомление пассажиру."""
        print(text)
        return text


class TicketOrder:
    """Класс заказа билета на конкретный рейс."""

    def __init__(self, id: int, status: str, price: float, flight: Flight, gateway: BankGateway, passenger_name: str = "Иванов И.И.", tickets_count: int = 1):
        """Инициализирует заказ билета."""
        self.id: int = id
        self.status: str = status
        self.price: float = price
        self.flight: Flight = flight
        self.gateway: BankGateway = gateway
        self.passenger_name: str = passenger_name
        self.tickets_count: int = tickets_count

    def pay(self) -> bool:
        """Оплачивает заказ через банковский шлюз и отправляет SMS."""
        if self.gateway.deduct_funds(self.price):
            self.status = "Оплачен"
            notification = NotificationService()
            notification.send_sms()
            return True
        return False

    def refund(self) -> str:
        """Оформляет возврат билета и аннулирует заказ."""
        self.status = "Возвращен"
        msg = "Заказ {} аннулирован, оформлен возврат.".format(self.id)
        print(msg)
        return msg


class Passenger(User):
    """Класс пассажира, наследующий свойства базового пользователя."""

    def __init__(self, id: int, full_name: str):
        """Инициализирует пассажира со списком его заказов."""
        super().__init__(id, full_name)
        self.orders: List[TicketOrder] = []

    def search_flight(self, flights: List[Flight], train_number: str = "", platform: str = "") -> List[Flight]:
        """Выполняет поиск рейсов по номеру поезда и/или номеру платформы."""
        print("Пассажир {} ищет подходящие рейсы...".format(self.full_name))
        result = []
        for fl in flights:
            match_train = train_number.lower() in fl.train.number.lower() if train_number else True
            match_plat = str(platform).strip() == str(fl.platform) if str(platform).strip() else True
            if match_train and match_plat:
                result.append(fl)
        return result


class Seller(User):
    """Класс кассира (продавца), работающего на кассе станции."""

    def __init__(self, id: int, cash_register_number: int, full_name: str = "Смирнова А.В."):
        """Инициализирует продавца с номером кассы."""
        super().__init__(id, full_name)
        self.cash_register_number: int = cash_register_number
        self.processed_orders: List[TicketOrder] = []

    def log_in(self) -> bool:
        """Выполняет вход кассира в систему."""
        print("Продавец {} вошел в систему кассы №{}.".format(self.id, self.cash_register_number))
        return True
