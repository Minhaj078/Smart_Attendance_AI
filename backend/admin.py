from django.contrib import admin

from .models import Attendance, AttendanceSession, ClassRoom, Faculty, Student, Subject


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ("name", "username", "department", "is_active")
    list_filter = ("department", "is_active")
    search_fields = ("username", "name")


@admin.register(ClassRoom)
class ClassRoomAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "year")
    list_filter = ("department", "year")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("roll_number", "name", "classroom", "parent_contact", "is_active")
    list_filter = ("classroom", "is_active")
    search_fields = ("roll_number", "name")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "classroom", "faculty")
    list_filter = ("classroom",)


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ("classroom", "subject", "date")
    list_filter = ("classroom", "date")
    date_hierarchy = "date"


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "session", "is_present", "marked_at")
    list_filter = ("is_present", "session__date")
