from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

class Employee(Base):
    __tablename__ = 'employees'
    id = Column(Integer, primary_key=True)
    full_name = Column(String, nullable=False)
    department = Column(String, nullable=False)
    email = Column(String, nullable=False)
    position = Column(String, nullable=False)

class DatabaseRepository:
    def __init__(self, db_url="sqlite:///workday_web.db"):
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def get_all(self):
        with self.Session() as session:
            return session.query(Employee).all()

    def get_by_id(self, emp_id):
        with self.Session() as session:
            return session.query(Employee).filter(Employee.id == emp_id).first()

    def add(self, employee):
        with self.Session() as session:
            session.add(employee)
            session.commit()

    def update(self, emp_id, full_name, department, email, position):
        with self.Session() as session:
            emp = session.query(Employee).filter(Employee.id == emp_id).first()
            if emp:
                emp.full_name = full_name
                emp.department = department
                emp.email = email
                emp.position = position
                session.commit()

    def delete(self, emp_id):
        with self.Session() as session:
            emp = session.query(Employee).filter(Employee.id == emp_id).first()
            if emp:
                session.delete(emp)
                session.commit()

class PayrollService:
    def __init__(self, db_repo: DatabaseRepository):
        self.db_repo = db_repo

    def get_all_employees(self):
        return self.db_repo.get_all()

    def get_employee(self, emp_id):
        return self.db_repo.get_by_id(emp_id)

    def create_employee(self, name, department, email, position):
        new_emp = Employee(full_name=name, department=department, email=email, position=position)
        self.db_repo.add(new_emp)

    def update_employee(self, emp_id, name, department, email, position):
        self.db_repo.update(emp_id, name, department, email, position)

    def delete_employee(self, emp_id):
        self.db_repo.delete(emp_id)