import os
import cv2
import time
import winsound
from models import db, DrowsinessEvent

def save_screenshot(frame, driver_id, upload_folder):
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    filename = f"{driver_id}_{timestamp}.png"
    filepath = os.path.join(upload_folder, filename)
    cv2.imwrite(filepath, frame)
    return filepath, timestamp

def start_drowsiness_detection(app, driver_id, upload_folder, exit_callback):
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

    cap = cv2.VideoCapture(0)
    eyes_open = True
    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            roi_gray = gray[y:y+h, x:x+w]
            roi_color = frame[y:y+h, x:x+w]
            eyes = eye_cascade.detectMultiScale(roi_gray)
            
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)
            eyes_open = len(eyes) > 0
            if eyes_open:
                start_time = time.time()

            status = "Closed" if not eyes_open else "Open"
            cv2.putText(frame, status, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        if not eyes_open and time.time() - start_time >= 3:
            winsound.Beep(1000, 1000)
            screenshot_path, timestamp = save_screenshot(frame, driver_id, upload_folder)
            event = DrowsinessEvent(driver_id=driver_id, screenshot_path=screenshot_path)
            with app.app_context():
                db.session.add(event)
                db.session.commit()

        cv2.imshow('Result', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    exit_callback()
