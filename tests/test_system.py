"""Автотесты для проверки бизнес-логики, моделей и репозитория ИС ЖД станции."""

import os
import pytest
from core.models import User, Train, Flight, TicketOrder, BankGateway, NotificationService, Passenger, Seller
from core.repository import StationRepository


def test_user_and_inheritance():
    """Проверяет базовый класс User и наследование Passenger и Seller."""
    u = User(1, "Тестов Т.Т.")
    assert u.log_in() is True

    p = Passenger(2, "Иванов И.И.")
    assert p.id == 2
    assert p.full_name == "Иванов И.И."
    assert p.orders == []

    s = Seller(3, cash_register_number=4, full_name="Анна")
    assert s.cash_register_number == 4
    assert s.log_in() is True


def test_train_and_flight():
    """Проверяет создание поезда, рейса и обновление статуса."""
    tr = Train(id=1, number="045А")
    assert "045А" in tr.get_info()

    fl = Flight(id=101, date_time="2025-09-11 14:30", platform=3, train=tr, destination="Москва", price=2500.0)
    assert fl.platform == 3
    msg = fl.update_status("Отправлен")
    assert "Отправлен" in msg
    assert fl.status == "Отправлен"


def test_payment_and_refund():
    """Проверяет оплату заказа, работу шлюза, уведомления и возврат."""
    tr = Train(1, "045А")
    fl = Flight(101, "2025-09-11 14:30", 3, tr)
    gw = BankGateway("https://api.bank.ru/pay")
    assert gw.deduct_funds(-10) is False

    ns = NotificationService()
    assert "Email" in ns.send_email()
    assert "SMS" in ns.send_sms()

    order = TicketOrder(id=9001, status="Новый", price=2500.0, flight=fl, gateway=gw)
    assert order.pay() is True
    assert order.status == "Оплачен"

    order.refund()
    assert order.status == "Возвращен"


def test_passenger_search():
    """Проверяет фильтрацию рейсов пассажиром."""
    tr1 = Train(1, "045А")
    tr2 = Train(2, "012Е")
    flights = [
        Flight(101, "2025-09-11 14:30", 3, tr1),
        Flight(102, "2025-09-11 16:15", 1, tr2)
    ]
    p = Passenger(501, "Иванов И.И.")
    res1 = p.search_flight(flights, train_number="045")
    assert len(res1) == 1
    assert res1[0].id == 101

    res2 = p.search_flight(flights, platform="1")
    assert len(res2) == 1
    assert res2[0].id == 102


def test_repository_crud_and_excel(tmp_path):
    """Проверяет сохранение в JSON, оформление/возврат заказов и экспорт в Excel."""
    db_file = tmp_path / "test_db.json"
    excel_file = tmp_path / "test_report.xlsx"

    repo = StationRepository(file_path=str(db_file))
    assert len(repo.flights) == 5
    assert len(repo.orders) == 5

    # Оформление заказа
    new_order = repo.create_order(flight_id=101, passenger_name="Сидоров А.А.", tickets_count=2)
    assert new_order.status == "Оплачен"
    assert len(repo.orders) == 6

    # Фильтрация
    filtered = repo.filter_flights(train_query="045А", platform_query="3")
    assert len(filtered) == 1

    # Обновление рейса
    assert repo.update_flight_status(101, "Посадка открыта", 5) is True
    assert repo.update_flight_status(9999, "Отправлен", 1) is False

    # Возврат заказа
    assert repo.refund_order(new_order.id) is True
    assert repo.refund_order(99999) is False

    # Экспорт в Excel
    out_xlsx = repo.export_to_excel(str(excel_file))
    assert os.path.exists(out_xlsx)

    # Ошибки валидации при оформлении заказа
    with pytest.raises(ValueError):
        repo.create_order(flight_id=9999, passenger_name="Тест", tickets_count=1)
    with pytest.raises(ValueError):
        repo.create_order(flight_id=101, passenger_name="", tickets_count=1)
    with pytest.raises(ValueError):
        repo.create_order(flight_id=101, passenger_name="Тест", tickets_count=0)
