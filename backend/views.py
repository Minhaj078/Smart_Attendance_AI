import json

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from .ai.face_ai import decode_base64_image, recognize_faces
from .models import Attendance, AttendanceSession, ClassRoom, Student, Subject


# ── Login ────────────────────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password"),
        )
        if user:
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")

    return render(request, "login.html")


# ── Logout ───────────────────────────────────────────────────────────────────
@login_required(login_url="login")
def logout_view(request):
    logout(request)
    return redirect("login")


# ── Dashboard ─────────────────────────────────────────────────────────────────
@login_required(login_url="login")
def dashboard_view(request):
    today = timezone.now().date()

    total = Student.objects.filter(is_active=True).count()
    present = Attendance.objects.filter(session__date=today, is_present=True).count()
    absent = Attendance.objects.filter(session__date=today, is_present=False).count()

    rate = round((present / total * 100), 1) if total else 0

    return render(request, "dashboard.html", {
        "total_students": total,
        "present_today": present,
        "absent_today": absent,
        "attendance_rate": rate,
    })


# ── Attendance page ──────────────────────────────────────────────────────────
@login_required(login_url="login")
def attendance_view(request):
    if request.method == "POST":
        classroom = get_object_or_404(ClassRoom, id=request.POST.get("classroom"))
        subject = get_object_or_404(Subject, id=request.POST.get("subject"))
        today = timezone.now().date()

        session, _ = AttendanceSession.objects.get_or_create(
            classroom=classroom, subject=subject, date=today
        )

        students = Student.objects.filter(classroom=classroom, is_active=True)
        absentees = []

        for student in students:
            present = request.POST.get(f"present_{student.id}") == "on"
            Attendance.objects.update_or_create(
                session=session, student=student, defaults={"is_present": present}
            )
            if not present:
                absentees.append(student.name)

        return render(request, "result.html", {
            "absentees": absentees,
            "subject": subject.name,
            "classroom": classroom.name,
        })

    return render(request, "attendance.html", {
        "classrooms": ClassRoom.objects.all(),
        "subjects": Subject.objects.all(),
    })


# ── AJAX: Get students by classroom ──────────────────────────────────────────
def get_students(request):
    classroom_id = request.GET.get("classroom_id")
    if not classroom_id:
        return JsonResponse({"students": []})

    students = list(
        Student.objects.filter(classroom_id=classroom_id, is_active=True)
        .values("id", "name", "roll_number")
    )
    return JsonResponse({"students": students})


# ── AI: Camera face-recognition attendance ───────────────────────────────────
@csrf_exempt
def camera_ai_detect(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    image_data = data.get("image")
    classroom_id = data.get("classroom_id")
    subject_id = data.get("subject_id")

    if not all([image_data, classroom_id, subject_id]):
        return JsonResponse({"error": "image, classroom_id and subject_id required"}, status=400)

    # Decode image and run AI
    frame = decode_base64_image(image_data)
    present_students = recognize_faces(frame, classroom_id)

    today = timezone.now().date()
    session, _ = AttendanceSession.objects.get_or_create(
        classroom_id=classroom_id,
        subject_id=subject_id,
        date=today,
    )

    all_students = Student.objects.filter(classroom_id=classroom_id, is_active=True)
    present_ids = {s.id for s in present_students}

    for student in all_students:
        Attendance.objects.update_or_create(
            session=session,
            student=student,
            defaults={"is_present": student.id in present_ids},
        )

    return JsonResponse({
        "present": [s.name for s in present_students],
        "absent": [s.name for s in all_students if s.id not in present_ids],
    })
