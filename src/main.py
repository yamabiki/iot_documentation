import csv
from abc import ABC, abstractmethod
from typing import List, Dict

from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

class Employee(Base):
    __tablename__ = 'employees'
    id = Column(Integer, primary_key=True)
    full_name = Column(String)
    department = Column(String)
    compensations = relationship("Compensation", back_populates="employee", cascade="all, delete-orphan")

class Compensation(Base):
    __tablename__ = 'compensations'
    id = Column(Integer, primary_key=True)
    type = Column(String(50))
    currency = Column(String)
    employee_id = Column(Integer, ForeignKey('employees.id'))
    
    employee = relationship("Employee", back_populates="compensations")

    __mapper_args__ = {
        'polymorphic_identity': 'compensation',
        'polymorphic_on': type
    }

class BaseSalary(Compensation):
    __mapper_args__ = {'polymorphic_identity': 'BaseSalary'}
    monthly_rate = Column(Float)

class HourlyWage(Compensation):
    __mapper_args__ = {'polymorphic_identity': 'HourlyWage'}
    hourly_rate = Column(Float)
    hours_worked = Column(Float)

class PerformanceBonus(Compensation):
    __mapper_args__ = {'polymorphic_identity': 'PerformanceBonus'}
    base_amount = Column(Float)
    multiplier = Column(Float)

class CsvRowDto:
    def __init__(self, name, dept, ctype, currency, v1, v2):
        self.full_name = name
        self.department = dept
        self.type = ctype
        self.currency = currency
        self.val1 = float(v1)
        self.val2 = float(v2)

class ICsvRepository(ABC):
    @abstractmethod
    def read_data(self, filepath: str) -> List[CsvRowDto]: pass

class IDatabaseRepository(ABC):
    @abstractmethod
    def save_employees(self, employees: List[Employee]): pass

class IPayrollService(ABC):
    @abstractmethod
    def process_csv_to_db(self, filepath: str): pass

class IMainController(ABC):
    """Презентаційний рівень (лише інтерфейс за умовою)"""
    @abstractmethod
    def start_import(self): pass

class CsvRepository(ICsvRepository):
    def read_data(self, filepath: str) -> List[CsvRowDto]:
        data = []
        with open(filepath, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)
            for row in reader:
                data.append(CsvRowDto(*row))
        return data

class DatabaseRepository(IDatabaseRepository):
    def __init__(self, db_url="sqlite:///workday.db"):
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def save_employees(self, employees: List[Employee]):
        session = self.Session()
        try:
            session.add_all(employees)
            session.commit()
            print(f"Успішно збережено {len(employees)} унікальних працівників у БД.")
        except Exception as e:
            session.rollback()
            print(f"Помилка бази даних: {e}")
        finally:
            session.close()

class PayrollService(IPayrollService):
    def __init__(self, csv_repo: ICsvRepository, db_repo: IDatabaseRepository):
        self.csv_repo = csv_repo
        self.db_repo = db_repo

    def process_csv_to_db(self, filepath: str):
        raw_data = self.csv_repo.read_data(filepath)
        
        employees_dict: Dict[str, Employee] = {}

        for row in raw_data:
            if row.full_name not in employees_dict:
                employees_dict[row.full_name] = Employee(full_name=row.full_name, department=row.department)
            
            emp = employees_dict[row.full_name]
            
            if row.type == "BaseSalary":
                comp = BaseSalary(currency=row.currency, monthly_rate=row.val1)
            elif row.type == "HourlyWage":
                comp = HourlyWage(currency=row.currency, hourly_rate=row.val1, hours_worked=row.val2)
            elif row.type == "PerformanceBonus":
                comp = PerformanceBonus(currency=row.currency, base_amount=row.val1, multiplier=row.val2)
            else:
                continue
                
            emp.compensations.append(comp)

        self.db_repo.save_employees(list(employees_dict.values()))


if __name__ == "__main__":
    filepath = "data.csv"

    csv_repository = CsvRepository()
    db_repository = DatabaseRepository("sqlite:///workday.db")
    
    payroll_service = PayrollService(csv_repo=csv_repository, db_repo=db_repository)
   
    print("Починаємо обробку даних...")
    payroll_service.process_csv_to_db(filepath)