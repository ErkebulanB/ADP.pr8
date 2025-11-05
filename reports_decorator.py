from abc import ABC, abstractmethod
from datetime import datetime
import csv
import os

class IReport(ABC):
    @abstractmethod
    def generate(self): ...
    @abstractmethod
    def data(self): ...

class SalesReport(IReport):
    def __init__(self):
        self.rows = [
            {"date": "2025-10-01", "order_id": "S-001", "amount": 12000.0, "customer": "Aruzhan"},
            {"date": "2025-10-03", "order_id": "S-002", "amount": 8000.0, "customer": "Dias"},
            {"date": "2025-10-10", "order_id": "S-003", "amount": 24500.0, "customer": "Aruzhan"},
            {"date": "2025-10-12", "order_id": "S-004", "amount": 15000.0, "customer": "Timur"},
            {"date": "2025-10-15", "order_id": "S-005", "amount": 6000.0, "customer": "Dana"},
        ]
    def data(self):
        return list(self.rows)
    def generate(self):
        lines = ["Күн,Тапсырыс,Сома,Клиент"]
        for r in self.rows:
            lines.append(f"{r['date']},{r['order_id']},{int(r['amount']) if float(r['amount']).is_integer() else r['amount']},{r['customer']}")
        return "\n".join(lines)

class UserReport(IReport):
    def __init__(self):
        self.rows = [
            {"date": "2025-10-01", "user_id": "U-101", "name": "Aruzhan", "orders": 2},
            {"date": "2025-10-05", "user_id": "U-102", "name": "Dias", "orders": 1},
            {"date": "2025-10-08", "user_id": "U-103", "name": "Timur", "orders": 3},
            {"date": "2025-10-09", "user_id": "U-104", "name": "Dana", "orders": 1},
            {"date": "2025-10-12", "user_id": "U-105", "name": "Miras", "orders": 4},
        ]
    def data(self):
        return list(self.rows)
    def generate(self):
        lines = ["Күн,Пайдаланушы,Аты,Тапсырыс саны"]
        for r in self.rows:
            lines.append(f"{r['date']},{r['user_id']},{r['name']},{r['orders']}")
        return "\n".join(lines)

class ReportDecorator(IReport):
    def __init__(self, report):
        self.report = report
    def data(self):
        return self.report.data()
    def generate(self):
        return self.report.generate()

class DateFilterDecorator(ReportDecorator):
    def __init__(self, report, start_date, end_date):
        super().__init__(report)
        self.start = datetime.strptime(start_date, "%Y-%m-%d")
        self.end = datetime.strptime(end_date, "%Y-%m-%d")
    def data(self):
        rows = self.report.data()
        res = []
        for r in rows:
            d = datetime.strptime(r.get("date", "1900-01-01"), "%Y-%m-%d")
            if self.start <= d <= self.end:
                res.append(r)
        return res
    def generate(self):
        base = self.report
        if isinstance(base, ReportDecorator):
            base = base
        rows = self.data()
        if rows and "order_id" in rows[0]:
            lines = ["Күн,Тапсырыс,Сома,Клиент"]
            for r in rows:
                amt = int(r['amount']) if float(r['amount']).is_integer() else r['amount']
                lines.append(f"{r['date']},{r['order_id']},{amt},{r['customer']}")
            return "\n".join(lines)
        else:
            lines = ["Күн,Пайдаланушы,Аты,Тапсырыс саны"]
            for r in rows:
                lines.append(f"{r['date']},{r['user_id']},{r['name']},{r['orders']}")
            return "\n".join(lines)

class SortingDecorator(ReportDecorator):
    def __init__(self, report, key_name, reverse=False):
        super().__init__(report)
        self.key_name = key_name
        self.reverse = reverse
    def data(self):
        rows = self.report.data()
        try:
            return sorted(rows, key=lambda x: x.get(self.key_name, ""), reverse=self.reverse)
        except:
            return rows
    def generate(self):
        rows = self.data()
        if rows and "order_id" in rows[0]:
            lines = ["Күн,Тапсырыс,Сома,Клиент"]
            for r in rows:
                amt = int(r['amount']) if float(r['amount']).is_integer() else r['amount']
                lines.append(f"{r['date']},{r['order_id']},{amt},{r['customer']}")
            return "\n".join(lines)
        else:
            lines = ["Күн,Пайдаланушы,Аты,Тапсырыс саны"]
            for r in rows:
                lines.append(f"{r['date']},{r['user_id']},{r['name']},{r['orders']}")
            return "\n".join(lines)

class CsvExportDecorator(ReportDecorator):
    def __init__(self, report, filename="report.csv"):
        super().__init__(report)
        self.filename = filename
    def generate(self):
        rows = self.report.data()
        if not rows:
            with open(self.filename, "w", newline="", encoding="utf-8") as f:
                pass
            return f"CSV файл сақталды: {os.path.abspath(self.filename)}"
        headers = list(rows[0].keys())
        with open(self.filename, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=headers)
            w.writeheader()
            for r in rows:
                w.writerow(r)
        return f"CSV файл сақталды: {os.path.abspath(self.filename)}"

class PdfExportDecorator(ReportDecorator):
    def __init__(self, report, filename="report.pdf"):
        super().__init__(report)
        self.filename = filename
    def generate(self):
        content = self.report.generate()
        with open(self.filename, "w", encoding="utf-8") as f:
            f.write("Псевдо-PDF\n")
            f.write(content)
        return f"PDF файл сақталды: {os.path.abspath(self.filename)}"

class AmountFilterDecorator(ReportDecorator):
    def __init__(self, report, min_amount=None, max_amount=None):
        super().__init__(report)
        self.min_amount = min_amount
        self.max_amount = max_amount
    def data(self):
        rows = self.report.data()
        res = []
        for r in rows:
            a = r.get("amount")
            if a is None:
                continue
            ok1 = True if self.min_amount is None else a >= self.min_amount
            ok2 = True if self.max_amount is None else a <= self.max_amount
            if ok1 and ok2:
                res.append(r)
        return res
    def generate(self):
        rows = self.data()
        lines = ["Күн,Тапсырыс,Сома,Клиент"]
        for r in rows:
            amt = int(r['amount']) if float(r['amount']).is_integer() else r['amount']
            lines.append(f"{r['date']},{r['order_id']},{amt},{r['customer']}")
        return "\n".join(lines)

class UserFilterDecorator(ReportDecorator):
    def __init__(self, report, name_contains):
        super().__init__(report)
        self.name_contains = name_contains.lower()
    def data(self):
        rows = self.report.data()
        res = []
        for r in rows:
            name = r.get("name") or r.get("customer") or ""
            if self.name_contains in name.lower():
                res.append(r)
        return res
    def generate(self):
        rows = self.data()
        if rows and "order_id" in rows[0]:
            lines = ["Күн,Тапсырыс,Сома,Клиент"]
            for r in rows:
                amt = int(r['amount']) if float(r['amount']).is_integer() else r['amount']
                lines.append(f"{r['date']},{r['order_id']},{amt},{r['customer']}")
            return "\n".join(lines)
        else:
            lines = ["Күн,Пайдаланушы,Аты,Тапсырыс саны"]
            for r in rows:
                lines.append(f"{r['date']},{r['user_id']},{r['name']},{r['orders']}")
            return "\n".join(lines)

def choose_report():
    print("Есеп түрін таңдаңыз:")
    print("1) Сатылым есебі")
    print("2) Пайдаланушы есебі")
    x = input("Таңдау: ").strip()
    if x == "1":
        return SalesReport()
    else:
        return UserReport()

def ask_date_range():
    s = input("Басталу күні (YYYY-MM-DD): ").strip()
    e = input("Аяқталу күні (YYYY-MM-DD): ").strip()
    try:
        datetime.strptime(s, "%Y-%m-%d")
        datetime.strptime(e, "%Y-%m-%d")
        return s, e
    except:
        print("Күн пішімі қате, сүзгі қолданылмайды")
        return None, None

def ask_sort():
    print("Сұрыптау кілті:")
    print("1) date")
    print("2) amount немесе orders")
    print("3) name немесе customer")
    x = input("Таңдау: ").strip()
    if x == "1":
        key = "date"
    elif x == "2":
        key = "amount"
    else:
        key = "name"
    rev = input("Кему бойынша ма? (иә/жоқ): ").strip().lower()
    return key, (rev in ["иә","иа","yes","y","ә"])

def ask_amount_filter():
    s1 = input("Мин сома (бос қалдыруға болады): ").strip()
    s2 = input("Макс сома (бос қалдыруға болады): ").strip()
    m1 = None
    m2 = None
    if s1:
        try:
            m1 = float(s1)
        except:
            print("Мин сома қате")
    if s2:
        try:
            m2 = float(s2)
        except:
            print("Макс сома қате")
    return m1, m2

def main():
    r = choose_report()
    while True:
        print("\nМәзір:")
        print("1) Күн бойынша сүзу")
        print("2) Сұрыптау")
        print("3) Сома бойынша сүзу (сатылым)")
        print("4) Аты бойынша сүзу")
        print("5) CSV экспорт")
        print("6) PDF экспорт")
        print("7) Есепті көрсету")
        print("0) Шығу")
        x = input("Таңдау: ").strip()
        if x == "1":
            s, e = ask_date_range()
            if s and e:
                r = DateFilterDecorator(r, s, e)
                print("Сүзгі қолданылды")
        elif x == "2":
            k, rev = ask_sort()
            r = SortingDecorator(r, k, rev)
            print("Сұрыптау қолданылды")
        elif x == "3":
            mn, mx = ask_amount_filter()
            r = AmountFilterDecorator(r, mn, mx)
            print("Сома сүзгісі қолданылды")
        elif x == "4":
            q = input("Аты ішінде болуы керек мәтін: ").strip()
            r = UserFilterDecorator(r, q)
            print("Аты бойынша сүзгі қолданылды")
        elif x == "5":
            name = input("CSV файл атауы (report.csv): ").strip() or "report.csv"
            r = CsvExportDecorator(r, name)
            print(r.generate())
        elif x == "6":
            name = input("PDF файл атауы (report.pdf): ").strip() or "report.pdf"
            r = PdfExportDecorator(r, name)
            print(r.generate())
        elif x == "7":
            print("\n" + r.generate())
        elif x == "0":
            print("Бағдарлама аяқталды")
            break
        else:
            print("Дұрыс емес енгізу")

if __name__ == "__main__":
    main()
