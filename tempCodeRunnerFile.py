import cv2
import pyttsx3
from datetime import datetime
from pose_utils import draw_pose, calculate_angle 
from rep_counter import RepCounter
from feedback import give_feedback
from database import init_db, log_workout
import mediapipe as mp
import time

engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

EXERCISE = input("Choose exercise (squat/pushup): ").lower()

def get_joint_angle(landmarks):
    if EXERCISE == "squat":
        hip = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_HIP.value]
        knee = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_KNEE.value]
        ankle = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_ANKLE.value]
        return calculate_angle(hip, knee, ankle)
    elif EXERCISE == "pushup":
        shoulder = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_SHOULDER.value]
        elbow = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_ELBOW.value]
        wrist = landmarks[mp.solutions.pose.PoseLandmark.RIGHT_WRIST.value]
        return calculate_angle(shoulder, elbow, wrist)
    return 0

def estimate_calories(exercise, reps):
    cals_per_rep = {"squat": 0.32, "pushup": 0.29}
    return round(reps * cals_per_rep.get(exercise, 0), 2)

def main():
    init_db()
    cap = cv2.VideoCapture(0)
    counter = RepCounter(EXERCISE)
    start_time = time.time()

    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(
        static_image_mode=False,
        model_complexity=1,
        enable_segmentation=False,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break


        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = pose.process(image_rgb)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark 

            reps = counter.update(landmarks)
            angle = get_joint_angle(landmarks)
            feedback = give_feedback(angle)

     
            if counter.rep_completed:
                speak("Nice rep")

            if feedback == "Go down more!":
                speak("Go lower")
            elif feedback == "Push up!":
                speak("Push up now")
            elif feedback == "Nice form!":
                speak("Perfect")

            draw_pose(frame, results.pose_landmarks)

            cv2.putText(frame, f"Reps: {reps}", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Form: {feedback}", (10, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

        cv2.putText(frame, "Press Q to quit", (10, 140),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        cv2.imshow('AI Fitness Coach', frame)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

    pose.close()
    cap.release()
    cv2.destroyAllWindows()

    end_time = time.time()
    duration = round((end_time - start_time) / 60, 2)
    calories = estimate_calories(EXERCISE, counter.reps)
    date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_workout(EXERCISE, counter.reps, date, duration, calories)

    print(f"\nWorkout Summary:")
    print(f"Exercise: {EXERCISE}")
    print(f"Reps: {counter.reps}")
    print(f"Duration: {duration} minutes")
    print(f"Estimated Calories Burned: {calories}")

if __name__ == "__main__":
    main()
