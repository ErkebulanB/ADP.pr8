from abc import ABC, abstractmethod
import logging
import random

logging.basicConfig(level=logging.INFO, format="Логистика: %(message)s")

class IInternalDeliveryService(ABC):
    @abstractmethod
    def deliver_order(self, order_id): ...
    @abstractmethod
    def get_delivery_status(self, order_id): ...
    @abstractmethod
    def calculate_cost(self, weight, distance): ...

class InternalDeliveryService(IInternalDeliveryService):
    def __init__(self):
        self.status = {}
    def deliver_order(self, order_id):
        self.status[order_id] = "Жолда"
        logging.info(f"{order_id} ішкі жеткізу басталды")
        print(f"{order_id}: ішкі қызмет жеткізуді бастады")
    def get_delivery_status(self, order_id):
        s = self.status.get(order_id, "Табылмады")
        print(f"{order_id}: күйі — {s}")
        return s
    def calculate_cost(self, weight, distance):
        c = 500 + weight * 50 + distance * 10
        print(f"Баға: {int(c)} ₸")
        return c

class ExternalLogisticsServiceA:
    def ship_item(self, item_id):
        print(f"{item_id}: A қызметі жіберді")
    def track_shipment(self, shipment_id):
        st = random.choice(["Жолда", "Сорттауда", "Қолда"])
        print(f"{shipment_id}: A күйі — {st}")
        return st
    def cost(self, kg, km):
        return 700 + kg * 40 + km * 8

class ExternalLogisticsServiceB:
    def send_package(self, package_info):
        print(f"{package_info}: B қызметі жіберді")
    def check_package_status(self, tracking_code):
        st = random.choice(["Жолда", "Кешігу", "Қолда"])
        print(f"{tracking_code}: B күйі — {st}")
        return st
    def price(self, w, d):
        return 600 + w * 55 + d * 9

class ExternalLogisticsServiceC:
    def start(self, code, mass):
        print(f"{code}: C қызметі жіберді, масса {mass} кг")
    def status(self, code):
        st = random.choice(["Жолда", "Шекарада", "Қолда"])
        print(f"{code}: C күйі — {st}")
        return st
    def tariff(self, mass, dist, priority=False):
        base = 650 + mass * 45 + dist * 10
        if priority:
            base *= 1.2
        return base

class LogisticsAdapterA(IInternalDeliveryService):
    def __init__(self, svc):
        self.svc = svc
        self.sent = {}
    def deliver_order(self, order_id):
        try:
            self.svc.ship_item(order_id)
            self.sent[order_id] = True
            logging.info(f"{order_id} A арқылы жіберілді")
        except Exception as e:
            logging.info(f"Қате A: {e}")
            print("Қате: A қызметі қолжетімсіз")
    def get_delivery_status(self, order_id):
        if not self.sent.get(order_id):
            print(f"{order_id}: жіберілмеген")
            return "Жіберілмеген"
        return self.svc.track_shipment(order_id)
    def calculate_cost(self, weight, distance):
        c = self.svc.cost(weight, distance)
        print(f"Баға: {int(c)} ₸")
        return c

class LogisticsAdapterB(IInternalDeliveryService):
    def __init__(self, svc):
        self.svc = svc
        self.sent = {}
    def deliver_order(self, order_id):
        try:
            self.svc.send_package(order_id)
            self.sent[order_id] = True
            logging.info(f"{order_id} B арқылы жіберілді")
        except Exception as e:
            logging.info(f"Қате B: {e}")
            print("Қате: B қызметі қолжетімсіз")
    def get_delivery_status(self, order_id):
        if not self.sent.get(order_id):
            print(f"{order_id}: жіберілмеген")
            return "Жіберілмеген"
        return self.svc.check_package_status(order_id)
    def calculate_cost(self, weight, distance):
        c = self.svc.price(weight, distance)
        print(f"Баға: {int(c)} ₸")
        return c

class LogisticsAdapterC(IInternalDeliveryService):
    def __init__(self, svc):
        self.svc = svc
        self.sent = {}
    def deliver_order(self, order_id):
        try:
            mass = random.randint(1, 10)
            self.svc.start(order_id, mass)
            self.sent[order_id] = mass
            logging.info(f"{order_id} C арқылы жіберілді")
        except Exception as e:
            logging.info(f"Қате C: {e}")
            print("Қате: C қызметі қолжетімсіз")
    def get_delivery_status(self, order_id):
        if order_id not in self.sent:
            print(f"{order_id}: жіберілмеген")
            return "Жіберілмеген"
        return self.svc.status(order_id)
    def calculate_cost(self, weight, distance):
        c = self.svc.tariff(weight, distance, priority=False)
        print(f"Баға: {int(c)} ₸")
        return c

class DeliveryServiceFactory:
    @staticmethod
    def create(kind):
        if kind == "internal":
            return InternalDeliveryService()
        if kind == "A":
            return LogisticsAdapterA(ExternalLogisticsServiceA())
        if kind == "B":
            return LogisticsAdapterB(ExternalLogisticsServiceB())
        if kind == "C":
            return LogisticsAdapterC(ExternalLogisticsServiceC())
        return InternalDeliveryService()

def ask_kind():
    print("Қызметті таңдаңыз:")
    print("1) Ішкі")
    print("2) Сыртқы A")
    print("3) Сыртқы B")
    print("4) Сыртқы C")
    x = input("Таңдау: ").strip()
    if x == "1":
        return "internal"
    if x == "2":
        return "A"
    if x == "3":
        return "B"
    if x == "4":
        return "C"
    return "internal"

def ask_weight_distance():
    try:
        w = float(input("Салмақ (кг): ").strip())
    except:
        w = 1.0
    try:
        d = float(input("Қашықтық (км): ").strip())
    except:
        d = 1.0
    return w, d

def main():
    svc = DeliveryServiceFactory.create(ask_kind())
    while True:
        print("\nМәзір:")
        print("1) Жеткізуді бастау")
        print("2) Күйін тексеру")
        print("3) Бағасын есептеу")
        print("4) Қызметті ауыстыру")
        print("0) Шығу")
        x = input("Таңдау: ").strip()
        if x == "1":
            oid = input("Тапсырыс ID: ").strip()
            svc.deliver_order(oid)
        elif x == "2":
            oid = input("Тапсырыс ID: ").strip()
            svc.get_delivery_status(oid)
        elif x == "3":
            w, d = ask_weight_distance()
            svc.calculate_cost(w, d)
        elif x == "4":
            svc = DeliveryServiceFactory.create(ask_kind())
        elif x == "0":
            print("Бағдарлама аяқталды")
            break
        else:
            print("Дұрыс емес енгізу")

if __name__ == "__main__":
    main()
