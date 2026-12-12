
from flask import Flask, render_template, Response, jsonify
import cv2
import dlib
import time
import threading
import numpy as np
from imutils import face_utils
from scipy.spatial import distance
from collections import deque
import playsound

app = Flask(__name__)

# ================= FACE MODEL =================
detector = dlib.get_frontal_face_detector()

predictor = dlib.shape_predictor("D:/OLD DOWNLOADS FROM C/driver_drowsiness/models/shape_predictor_68_face_landmarks.dat")

# ================= AUDIO =================
ALERT_SOUND = r"D:\OLD DOWNLOADS FROM C\driver_drowsiness\static\alert.wav.mp3"

# ================= THRESHOLDS =================
EYE_AR_THRESH = 0.22
MAR_THRESH = 0.85
DROWSY_SCORE_LIMIT = 25
PERCLOS_THRESH = 0.40

# ================= GLOBAL VARIABLES =================
score = 0
DROWSY = False
ALERT_ON = True
DETECTION_ON = True
LAST_ALERT = 0
ALERT_COOLDOWN = 5

CURRENT_EAR = 0
CURRENT_MAR = 0
CURRENT_GAZE = "Forward"
CURRENT_PERCLOS = 0

closed_eye_window = deque()

# ================= CAMERA =================
cap = cv2.VideoCapture(0)

# ================= FUNCTIONS =================

def eye_aspect_ratio(eye):
    A = distance.euclidean(eye[1],eye[5])
    B = distance.euclidean(eye[2],eye[4])
    C = distance.euclidean(eye[0],eye[3])
    return (A+B)/(2.0*C)

def mouth_aspect_ratio(mouth):
    A = distance.euclidean(mouth[2],mouth[10])
    B = distance.euclidean(mouth[4],mouth[8])
    C = distance.euclidean(mouth[0],mouth[6])
    return (A+B)/(2.0*C)

def estimate_gaze(eye,shape):

    eye_center=np.mean(eye,axis=0).astype(int)
    nose=shape[33]

    dx=eye_center[0]-nose[0]

    if dx>25:
        return "Left"
    elif dx<-25:
        return "Right"

    return "Forward"

def play_alert():

    global LAST_ALERT

    if not ALERT_ON:
        return

    if time.time()-LAST_ALERT>ALERT_COOLDOWN:

        LAST_ALERT=time.time()

        threading.Thread(
            target=playsound.playsound,
            args=(ALERT_SOUND,),
            daemon=True
        ).start()

def update_window(win,flag):

    now=time.time()

    win.append((now,flag))

    while win and win[0][0] < now-60:
        win.popleft()

def perclos(win):

    return sum(1 for _,f in win if f)/len(win) if win else 0


# ================= VIDEO STREAM =================

def generate_frames():

    global score
    global DROWSY
    global CURRENT_EAR
    global CURRENT_MAR
    global CURRENT_GAZE
    global CURRENT_PERCLOS

    while True:

        success,frame=cap.read()

        if not success:
            continue

        gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)

        faces=detector(gray)

        if DETECTION_ON:

            for face in faces:

                shape=face_utils.shape_to_np(predictor(gray,face))

                left_eye=shape[42:48]
                right_eye=shape[36:42]
                mouth=shape[48:68]

                ear=(eye_aspect_ratio(left_eye)+eye_aspect_ratio(right_eye))/2
                mar=mouth_aspect_ratio(mouth)

                gaze=estimate_gaze(left_eye,shape)

                CURRENT_EAR=ear
                CURRENT_MAR=mar
                CURRENT_GAZE=gaze

                if ear<EYE_AR_THRESH:
                    score+=1
                else:
                    score=max(score-2,0)

                update_window(closed_eye_window,ear<EYE_AR_THRESH)

                CURRENT_PERCLOS=perclos(closed_eye_window)

                if score>DROWSY_SCORE_LIMIT or mar>MAR_THRESH or CURRENT_PERCLOS>PERCLOS_THRESH:

                    DROWSY=True
                    play_alert()

                    cv2.putText(frame,"DROWSINESS ALERT!",
                                (200,70),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1,(0,0,255),3)
                else:
                    DROWSY=False

                cv2.polylines(frame,[left_eye],True,(255,255,0),1)
                cv2.polylines(frame,[right_eye],True,(255,255,0),1)
                cv2.polylines(frame,[mouth],True,(0,255,255),1)

                break

        cv2.putText(frame,f"EAR: {CURRENT_EAR:.2f}",(20,70),
        cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)

        cv2.putText(frame,f"MAR: {CURRENT_MAR:.2f}",(20,100),
        cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)

        ret,buffer=cv2.imencode('.jpg',frame)

        frame=buffer.tobytes()

        yield(b'--frame\r\n'
        b'Content-Type: image/jpeg\r\n\r\n'+frame+b'\r\n')

# ================= ROUTES =================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():

    return Response(generate_frames(),
    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/status')
def status():

    return jsonify({

        "ear":round(CURRENT_EAR,3),
        "mar":round(CURRENT_MAR,3),
        "drowsy":DROWSY

    })

@app.route('/toggle_alarm')
def toggle_alarm():

    global ALERT_ON

    ALERT_ON=not ALERT_ON

    return jsonify({"alarm":ALERT_ON})

@app.route('/toggle_detection')
def toggle_detection():

    global DETECTION_ON

    DETECTION_ON=not DETECTION_ON

    return jsonify({"detection":DETECTION_ON})


# ================= RUN =================

if __name__=="__main__":

    app.run(debug=True,threaded=True)