"""
URL configuration for office_emp_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.index, name = 'index'),

    path('all_emp/', views.all_emp, name='all_emp'),
    path('add_emp/', views.add_emp, name='add_emp'),
    path('remove_emp/', views.remove_emp, name='remove_emp'),
    path('filter_emp/', views.filter_emp, name='filter_emp'),
    # path('edit_emp/<int:emp_id>/', views.edit_emp, name='edit_emp'),

    # ================= EXPORT =================
    path('export/csv/', views.export_employees, name='export_csv'),
    path('export/excel/', views.export_excel, name='export_excel'),
    path('export/text/', views.export_text, name='export_text'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),

    # ================= DASHBOARD =================
    path('dashboard/', views.dashboard, name='dashboard'),

    # ================= PROFILE =================
    path('employee/<int:id>/', views.employee_profile, name='employee_profile'),

    # ✅ EDIT ROUTE (ACTIVATED — PROBLEM FIXED)
    path('employee/edit/<int:id>/', views.edit_employee, name='edit_employee'),
    

    path('departments/', views.departments, name='departments'),
    path('departments/add/', views.add_department, name='add_department'),
    path('departments/edit/<int:id>/', views.edit_department, name='edit_department'),
    path('departments/delete/<int:id>/', views.delete_department, name='delete_department'),

    path('attendance/mark/', views.mark_attendance, name='mark_attendance'),
    path('attendance/view/', views.view_attendance, name='view_attendance'),
    path('attendance/report/', views.attendance_report, name='attendance_report'),

    path('payroll/create/', views.create_payroll, name='create_payroll'),
    path('payroll/view/', views.view_payroll, name='view_payroll'),



    path('payroll/slip/<int:payroll_id>/', views.salary_slip_pdf, name='salary_slip_pdf'),


    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),

]
