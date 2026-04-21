import os
import cv2
from deepface import DeepFace

DB_PATH = "known_faces"


def load_faces():
    if not os.path.exists(DB_PATH):
        os.makedirs(DB_PATH)


def recognize_face(face_rgb):
    temp_path = "temp.jpg"

    try:
        cv2.imwrite(temp_path, cv2.cvtColor(face_rgb, cv2.COLOR_RGB2BGR))

        result = DeepFace.find(
            img_path=temp_path,
            db_path=DB_PATH,
            enforce_detection=False,
            silent=True
        )

        if os.path.exists(temp_path):
            os.remove(temp_path)

        if result and len(result[0]) > 0:
            path = result[0].iloc[0]["identity"]

            # folder name: 0001_Lon_Tola
            folder = os.path.basename(os.path.dirname(path))

            # split SID and NAME
            parts = folder.split("_", 1)

            if len(parts) == 2:
                sid = parts[0]
                name = parts[1]
                return name, sid

            return folder, folder

    except:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return "Unknown", "Unknown"