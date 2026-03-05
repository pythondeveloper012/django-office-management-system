# =========================
# IMPORTS (CLEAN & PROFESSIONAL)
# =========================

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Sum, Count
from datetime import datetime
from django.contrib.auth.models import User
import csv
import openpyxl

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.platypus.tables import TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus.tables import TableStyle
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import json
from .models import Department, Role, Employee, Attendance, Payroll


# =========================
# INDEX PAGE
# =========================

def index(request):
    return render(request, 'index.html')


# =========================
# VIEW ALL EMPLOYEES
# =========================
@login_required
def all_emp(request):
    emps = Employee.objects.all()
    return render(request, 'view_all_emp.html', {'emps': emps})


# =========================
# ADD EMPLOYEE
# =========================
# @login_required
def add_emp(request):
    if request.method == 'POST':

        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        salary = request.POST.get('salary')
        bonus = request.POST.get('bonus')
        phone = request.POST.get('phone')
        dept_id = request.POST.get('dept')
        role_id = request.POST.get('role')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Check required fields
        if not all([first_name, last_name, salary, bonus, phone, dept_id, role_id, password, confirm_password]):
            return HttpResponse("All fields are required.")

        # Check password match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('add_emp')

        dept = get_object_or_404(Department, id=dept_id)
        role = get_object_or_404(Role, id=role_id)

        # Create username automatically
        username = first_name.lower() + phone

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('add_emp')

        # Create Django User
        user = User.objects.create_user(
            username=username,
            password=password
        )

        # Create Employee linked with User
        Employee.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            salary=int(salary),
            bonus=int(bonus),
            phone=phone,
            dept=dept,
            role=role,
            hire_date=datetime.now()
        )

        messages.success(request, "Employee created successfully!")
        return redirect('all_emp')

    departments = Department.objects.all()
    roles = Role.objects.all()

    return render(request, 'add_emp.html', {
        'departments': departments,
        'roles': roles
    })


# =========================
# REMOVE EMPLOYEE
# =========================
@login_required
def remove_emp(request):
    if request.method == 'POST':
        emp_id = request.POST.get('emp_id')
        employee = get_object_or_404(Employee, id=emp_id)
        employee.delete()
        return redirect('all_emp')

    employees = Employee.objects.all()
    return render(request, 'remove_emp.html', {
        'employees': employees
    })


# =========================
# FILTER EMPLOYEE
# =========================
@login_required
def filter_emp(request):
    departments = Department.objects.all()
    roles = Role.objects.all()

    dept_id = request.GET.get('dept')
    role_id = request.GET.get('role')

    emps = Employee.objects.all()

    if dept_id and dept_id.isdigit():
        emps = emps.filter(dept_id=int(dept_id))

    if role_id and role_id.isdigit():
        emps = emps.filter(role_id=int(role_id))

    return render(request, 'filter_emp.html', {
        'emps': emps,
        'departments': departments,
        'roles': roles,
    })


# =========================
# EXPORT FUNCTIONS
# =========================
@login_required
def export_employees(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="employees.csv"'

    writer = csv.writer(response)

    writer.writerow([
        'ID','First Name','Last Name','Salary',
        'Bonus','Phone','Department','Role','Hire Date'
    ])

    for emp in Employee.objects.all():
        writer.writerow([
            emp.id,
            emp.first_name,
            emp.last_name,
            emp.salary,
            emp.bonus,
            emp.phone,
            emp.dept.name,
            emp.role.name,
            emp.hire_date
        ])

    return response


def export_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Employees"

    ws.append(['ID','Name','Salary','Department'])

    for emp in Employee.objects.all():
        ws.append([
            emp.id,
            f"{emp.first_name} {emp.last_name}",
            emp.salary,
            emp.dept.name
        ])

    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="employees.xlsx"'

    wb.save(response)

    return response


def export_text(request):
    response = HttpResponse(content_type='text/plain')
    response['Content-Disposition'] = 'attachment; filename="employees.txt"'

    for emp in Employee.objects.all():
        response.write(
            f"{emp.id} {emp.first_name} {emp.salary}\n"
        )

    return response


def export_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="employees.pdf"'

    employees = Employee.objects.all()

    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("Employee Report", styles["Title"]))
    elements.append(Spacer(1, 20))

    data = [["ID","Name","Salary","Department","Role"]]

    for emp in employees:
        data.append([
            emp.id,
            f"{emp.first_name} {emp.last_name}",
            emp.salary,
            emp.dept.name,
            emp.role.name
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.grey),
        ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
        ('GRID',(0,0),(-1,-1),1,colors.black),
        ('BACKGROUND',(0,1),(-1,-1),colors.beige),
    ]))

    elements.append(table)
    doc.build(elements)

    return response


# =========================
# DASHBOARD
# =========================

def dashboard(request):

    total_employees = Employee.objects.count()
    total_departments = Department.objects.count()
    total_roles = Role.objects.count()

    total_salary = Employee.objects.aggregate(
        Sum('salary')
    )['salary__sum'] or 0

    recent_employees = Employee.objects.order_by('-id')[:5]

    departments = Department.objects.annotate(
        emp_count=Count('employee')
    )

    dept_labels = []
    dept_data = []

    for dept in departments:
        dept_labels.append(dept.name)
        dept_data.append(dept.emp_count)

    return render(request, 'dashboard.html', {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'total_roles': total_roles,
        'total_salary': total_salary,
        'recent_employees': recent_employees,
        'dept_labels': dept_labels,
        'dept_data': dept_data,
    })


# =========================
# EMPLOYEE PROFILE
# =========================
@login_required
def employee_profile(request, id):
    employee = get_object_or_404(Employee, id=id)

    return render(request, 'employee_profile.html', {
        'employee': employee
    })


# =========================
# EDIT EMPLOYEE
# =========================
@login_required
def edit_employee(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == "POST":

        employee.first_name = request.POST.get("first_name")
        employee.last_name = request.POST.get("last_name")
        employee.salary = request.POST.get("salary")
        employee.bonus = request.POST.get("bonus")
        employee.phone = request.POST.get("phone")
        employee.hire_date = request.POST.get("hire_date")

        dept_id = request.POST.get("dept")
        role_id = request.POST.get("role")

        if dept_id:
            employee.dept = get_object_or_404(Department, id=dept_id)

        if role_id:
            employee.role = get_object_or_404(Role, id=role_id)

        if request.FILES.get("photo"):
            employee.photo = request.FILES.get("photo")

        employee.save()

        return redirect("employee_profile", id=employee.id)

    departments = Department.objects.all()
    roles = Role.objects.all()

    return render(request, "edit_employee.html", {
        "employee": employee,
        "departments": departments,
        "roles": roles
    })



    # =========================
# DEPARTMENT LIST
# =========================

def departments(request):
    departments = Department.objects.all()
    return render(request, "departments.html", {
        "departments": departments
    })


# =========================
# ADD DEPARTMENT
# =========================

def add_department(request):

    if request.method == "POST":
        name = request.POST.get("name")
        Department.objects.create(name=name)
        return redirect("departments")

    return render(request, "add_department.html")


    # =========================
# EDIT DEPARTMENT
# =========================

def edit_department(request, id):
    department = get_object_or_404(Department, id=id)

    if request.method == "POST":
        department.name = request.POST.get("name")
        department.save()
        return redirect("departments")

    return render(request, "edit_department.html", {
        "department": department
    })


# DELETE DEPARTMENT
# =========================

def delete_department(request, id):
    department = get_object_or_404(Department, id=id)
    department.delete()
    return redirect("departments")




    # MARK ATTENDANCE
# =========================
@login_required
def mark_attendance(request):

    employees = Employee.objects.all()

    if request.method == "POST":

        emp_id = request.POST.get("employee")
        date = request.POST.get("date")
        status = request.POST.get("status")

        employee = get_object_or_404(Employee, id=emp_id)

        Attendance.objects.create(
            employee=employee,
            date=date,
            status=status
        )

        return redirect("view_attendance")

    return render(request, "mark_attendance.html", {
        "employees": employees
    })


# =========================
# VIEW ATTENDANCE
# =========================
@login_required
def view_attendance(request):

    attendances = Attendance.objects.all().order_by("-date")

    return render(request, "view_attendance.html", {
        "attendances": attendances
    })


# =========================
# ATTENDANCE REPORT
# =========================

def attendance_report(request):

    total_present = Attendance.objects.filter(status="Present").count()
    total_absent = Attendance.objects.filter(status="Absent").count()
    total_leave = Attendance.objects.filter(status="Leave").count()

    return render(request, "attendance_report.html", {
        "total_present": total_present,
        "total_absent": total_absent,
        "total_leave": total_leave
    })

@login_required
def create_payroll(request):
    employees = Employee.objects.all()

    if request.method == "POST":
        emp_id = request.POST.get("employee")
        month = request.POST.get("month")
        deduction = int(request.POST.get("deduction") or 0)

        employee = get_object_or_404(Employee, id=emp_id)

        base_salary = employee.salary
        bonus = employee.bonus

        total_salary = base_salary + bonus - deduction

        Payroll.objects.create(
            employee=employee,
            base_salary=base_salary,
            attendance_bonus=bonus,
            deduction=deduction,
            total_salary=total_salary,
            month=month
        )

        return redirect("view_payroll")

    return render(request, "create_payroll.html", {
        "employees": employees
    })


    # VIEW PAYROLL
# =========================
@login_required
def view_payroll(request):
    payrolls = Payroll.objects.all()

    return render(request, "view_payroll.html", {
        "payrolls": payrolls
    })





# ==============================
# SALARY SLIP PDF
# ==============================

def salary_slip_pdf(request, payroll_id):

    payroll = get_object_or_404(Payroll, id=payroll_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="salary_slip_{payroll.id}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>COMPANY SALARY SLIP</b>", styles["Title"]))
    elements.append(Spacer(1, 20))

    data = [
        ["Employee", f"{payroll.employee.first_name} {payroll.employee.last_name}"],
        ["Month", payroll.month],
        ["Base Salary", payroll.base_salary],
        ["Bonus", payroll.attendance_bonus],
        ["Deduction", payroll.deduction],
        ["Total Salary", payroll.total_salary],
    ]

    table = Table(data, colWidths=[200, 200])

    table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.grey),
        ('GRID',(0,0),(-1,-1),1,colors.black),
        ('BACKGROUND',(0,0),(0,-1),colors.lightgrey),
        ('PADDING',(0,0),(-1,-1),10),
    ]))

    elements.append(table)

    elements.append(Spacer(1, 30))
    elements.append(Paragraph("Authorized Signature: ____________", styles["Normal"]))

    doc.build(elements)

    return response


# =========================
# LOGIN
# =========================

def user_login(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid Username or Password")

    return render(request, "login.html")









# LOGIN VIEW
def user_login(request):

    # Agar already login hai → dashboard
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid Username or Password")

    return render(request, "login.html")


# DASHBOARD VIEW (Protected)
@login_required(login_url="login")
def dashboard(request):

    total_employees = Employee.objects.count()
    total_departments = Department.objects.count()
    total_roles = Role.objects.count()
    total_salary = Employee.objects.aggregate(Sum("salary"))["salary__sum"] or 0

    # Department Chart
    departments = Department.objects.all()
    dept_labels = []
    dept_data = []

    for dept in departments:
        dept_labels.append(dept.name)
        dept_data.append(Employee.objects.filter(dept=dept).count())

    # Role Chart
    roles = Role.objects.all()
    role_labels = []
    role_data = []

    for role in roles:
        role_labels.append(role.name)
        role_data.append(Employee.objects.filter(role=role).count())

    context = {
        "total_employees": total_employees,
        "total_departments": total_departments,
        "total_roles": total_roles,
        "total_salary": total_salary,
        "dept_labels": json.dumps(dept_labels),
        "dept_data": json.dumps(dept_data),
        "role_labels": json.dumps(role_labels),
        "role_data": json.dumps(role_data),
    }

    return render(request, "dashboard.html", context)


# LOGOUT VIEW
@login_required(login_url="login")
def user_logout(request):
    logout(request)
    return redirect("login")






