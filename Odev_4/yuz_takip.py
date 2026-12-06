import cv2
import time
from collections import deque

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
cap = cv2.VideoCapture(0)

merkez_noktalari = deque(maxlen=60)
baslangic_zamani = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    if len(faces) > 0:
        x, y, fw, fh = max(faces, key=lambda rect: rect[2] * rect[3])
        cx, cy = x + fw // 2, y + fh // 2

        merkez_noktalari.append((cx, cy))

        if baslangic_zamani is None:
            baslangic_zamani = time.time()
        gecen_sure = time.time() - baslangic_zamani

        cv2.rectangle(frame, (x, y), (x + fw, y + fh), (0, 255, 0), 2)
        cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

        cv2.putText(frame, f"Merkez: ({cx}, {cy})", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        cv2.putText(frame, f"Sure: {gecen_sure:.1f} sn", (w - 190, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    else:
        baslangic_zamani = None
        merkez_noktalari.clear()
        cv2.putText(frame, "Sure: 0.0 sn", (w - 190, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    for i in range(1, len(merkez_noktalari)):
        cv2.line(frame, merkez_noktalari[i - 1], merkez_noktalari[i], (0, 0, 255), 2)

    cv2.imshow("Yuz Takip ve Sayac", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()