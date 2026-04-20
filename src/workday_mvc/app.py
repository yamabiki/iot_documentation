from flask import Flask, render_template, request, redirect, url_for
from models import DatabaseRepository, PayrollService

app = Flask(__name__)

db_repo = DatabaseRepository()
payroll_service = PayrollService(db_repo)

@app.route('/')
def index():
    employees_data = payroll_service.get_all_employees()
    return render_template('index.html', employees=employees_data)

@app.route('/add', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        name = request.form['full_name']
        department = request.form['department']
        email = request.form['email']
        position = request.form['position']
        
        payroll_service.create_employee(name, department, email, position)
        return redirect(url_for('index'))
    
    return render_template('form.html', employee=None)

@app.route('/edit/<int:emp_id>', methods=['GET', 'POST'])
def edit_employee(emp_id):
    if request.method == 'POST':
        name = request.form['full_name']
        department = request.form['department']
        email = request.form['email']
        position = request.form['position']
        
        payroll_service.update_employee(emp_id, name, department, email, position)
        return redirect(url_for('index'))
    
    emp = payroll_service.get_employee(emp_id)
    return render_template('form.html', employee=emp)

@app.route('/delete/<int:emp_id>')
def delete_employee(emp_id):
    payroll_service.delete_employee(emp_id)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)