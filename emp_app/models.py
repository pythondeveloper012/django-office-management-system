from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Department (models.Model):
    name = models.CharField(max_length=100 , null = False)
    location =models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Role (models.Model):
     name = models.CharField(max_length=100 , null = False)

     def __str__(self):
        return self.name

class Employee (models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    photo = models.ImageField(upload_to="employee_photos/", null=True, blank=True)
    first_name = models.CharField(max_length=100 , null = False)
    last_name = models.CharField(max_length=30)
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    salary = models.IntegerField(default=0)
    bonus = models.IntegerField(default=0)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    phone = models.IntegerField(default=0)
    hire_date = models.DateField()

    def __str__(self):
        return "%s %s %s %s" %(self.first_name, self.last_name, self.phone, self.hire_date)



        # ATTENDANCE MODEL
# =========================

class Attendance(models.Model):

    STATUS_CHOICES = (
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Leave', 'Leave'),
    )

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    def __str__(self):
        return f"{self.employee.first_name} - {self.date}"
    

class Payroll(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    base_salary = models.IntegerField()
    attendance_bonus = models.IntegerField(default=0)
    deduction = models.IntegerField(default=0)
    total_salary = models.IntegerField()
    month = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.first_name} - {self.month}"