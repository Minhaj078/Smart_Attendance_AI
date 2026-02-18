"""
AI Face Recognition Engine
Uses face_recognition library to detect and identify students.
"""

import base64
import os

import cv2
import face_recognition
import numpy as np
from django.conf import settings


def decode_base64_image(data: str):
    """Convert a base64 data URL into an OpenCV BGR image."""
    _, encoded = data.split(",", 1)
    img_bytes = base64.b64decode(encoded)
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    return cv2.imdecode(img_array, cv2.IMREAD_COLOR)


def _get_encoding(student):
    """Return the face encoding for a student's registered face image, or None."""
    if not student.face_image:
        return None

    image_path = os.path.join(settings.MEDIA_ROOT, student.face_image.name)
    if not os.path.exists(image_path):
        return None

    image = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(image)
    return encodings[0] if encodings else None


def recognize_faces(classroom_image, classroom_id: int) -> set:
    """
    Given a classroom snapshot and classroom_id, return the set of
    Student objects whose faces were recognized in the image.
    """
    from backend.models import Student  # local import to avoid circular

    rgb_img = cv2.cvtColor(classroom_image, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_img)
    face_encodings = face_recognition.face_encodings(rgb_img, face_locations)

    # Load known students for this classroom
    students = Student.objects.filter(
        classroom_id=classroom_id,
        face_image__isnull=False,
        is_active=True,
    )

    known_encodings, known_students = [], []
    for s in students:
        enc = _get_encoding(s)
        if enc is not None:
            known_encodings.append(enc)
            known_students.append(s)

    present = set()
    for face_enc in face_encodings:
        matches = face_recognition.compare_faces(known_encodings, face_enc, tolerance=0.45)
        for i, matched in enumerate(matches):
            if matched:
                present.add(known_students[i])

    return present
