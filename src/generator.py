import csv
import random
import sys

def generate_csv(filepath: str, rows_count: int = 1050):
    departments = ["IT", "HR", "Finance", "Marketing"]
    comp_types = ["BaseSalary", "HourlyWage", "PerformanceBonus"]
    
    with open(filepath, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["FullName", "Department", "CompensationType", "Currency", "Value1", "Value2"])
        
        for i in range(1, rows_count + 1):
            name = f"Employee_{i}"
            dept = random.choice(departments)
            ctype = random.choice(comp_types)
            currency = "USD"
            
            val1 = float(random.randint(10, 5000))
            val2 = float(random.randint(10, 160)) if ctype == "HourlyWage" else round(random.uniform(0.5, 2.0), 2)
            
            writer.writerow([name, dept, ctype, currency, val1, val2])
            
    print(f"Успішно згенеровано {rows_count} рядків у файл {filepath}")

if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) > 1 else "data.csv"
    generate_csv(filename)