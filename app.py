import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector
import random
import time
import os

# === Setup ===
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

detector = HandDetector(maxHands=1)
moves = ["rock", "paper", "scissors"]

# Load and resize icons
path = "assets"
def load_img(name, size=(150, 150)):
    img = cv2.imread(os.path.join(path, name), cv2.IMREAD_UNCHANGED)
    if img is None:
        print(f"⚠️ Missing: {name}")
        return None
    return cv2.resize(img, size)

imgRock = load_img("rock.png")
imgPaper = load_img("paper.png")
imgScissors = load_img("scissors.png")

# === Game Variables ===
state = "waiting"
start_time = 0
user_move, ai_move = None, None
score_user, score_ai = 0, 0
round_num = 1
max_rounds = 3
result_time = 0


def get_winner(user, ai):
    if user == ai:
        return "draw"
    elif (user == "rock" and ai == "scissors") or \
         (user == "paper" and ai == "rock") or \
         (user == "scissors" and ai == "paper"):
        return "user"
    else:
        return "ai"


while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    hands, frame = detector.findHands(frame)
    frame_display = frame.copy()

    # --- After 3 rounds ---
    if round_num > max_rounds:
        cv2.putText(frame_display, "Game Over!", (190, 120),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 255, 255), 4)

        final_text = f"Final Score: You {score_user} - {score_ai} AI"
        cv2.putText(frame_display, final_text, (130, 220),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)

        if score_user > score_ai:
            result_text = "You Win! :D"
            color = (0, 255, 0)
        elif score_user < score_ai:
            result_text = "AI Wins! :("
            color = (0, 0, 255)
        else:
            result_text = "It's a Draw! :| "
            color = (255, 255, 0)

        cv2.putText(frame_display, result_text, (220, 300),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)
        cv2.putText(frame_display, "Press R to restart or ESC to quit", (90, 380),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

    # --- Waiting before each round ---
    elif state == "waiting":
        cv2.putText(frame_display, f"Round {round_num}/{max_rounds}", (230, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 3)
        cv2.putText(frame_display, "Press 'P' to play!", (180, 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3)

    # --- Countdown (3...2...1...) ---
    elif state == "countdown":
        elapsed = int(time.time() - start_time)
        if elapsed < 3:
            cv2.putText(frame_display, str(3 - elapsed), (300, 250),
                        cv2.FONT_HERSHEY_SIMPLEX, 4, (0, 255, 255), 6)
        else:
            if hands:
                hand = hands[0]
                fingers = detector.fingersUp(hand)

                # Detect move
                if fingers == [0, 0, 0, 0, 0]:
                    user_move = "rock"
                elif fingers == [1, 1, 1, 1, 1]:
                    user_move = "paper"
                elif fingers == [0, 1, 1, 0, 0]:
                    user_move = "scissors"
                else:
                    user_move = "unknown"
            else:
                user_move = "unknown"  # keep old move if not detected

            ai_move = random.choice(moves)
            winner = get_winner(user_move, ai_move)

            if winner == "user":
                score_user += 1
            elif winner == "ai":
                score_ai += 1

            result_time = time.time()
            state = "result"

    # --- Show the result of this round ---
    elif state == "result":
        # Ensure moves exist before overlay
        if user_move is None or ai_move is None:
            cv2.putText(frame_display, "WAIT...", (250, 240),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
        else:
            # Show icons
            if user_move == "rock" and imgRock is not None:
                frame_display = cvzone.overlayPNG(frame_display, imgRock, (420, 150))
            elif user_move == "paper" and imgPaper is not None:
                frame_display = cvzone.overlayPNG(frame_display, imgPaper, (420, 150))
            elif user_move == "scissors" and imgScissors is not None:
                frame_display = cvzone.overlayPNG(frame_display, imgScissors, (420, 150))

            if ai_move == "rock" and imgRock is not None:
                frame_display = cvzone.overlayPNG(frame_display, imgRock, (70, 150))
            elif ai_move == "paper" and imgPaper is not None:
                frame_display = cvzone.overlayPNG(frame_display, imgPaper, (70, 150))
            elif ai_move == "scissors" and imgScissors is not None:
                frame_display = cvzone.overlayPNG(frame_display, imgScissors, (70, 150))

            # Text
            cv2.putText(frame_display, f"You: {user_move}", (400, 400),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 3)
            cv2.putText(frame_display, f"AI: {ai_move}", (80, 400),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 3)
            cv2.putText(frame_display, f"Score You {score_user} - {score_ai} AI",
                        (130, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 3)

        # Move to next round after 2.5s
        if time.time() - result_time > 2.5:
            round_num += 1
            state = "waiting"

    # --- Display ---
    cv2.imshow("Rock Paper Scissors – 3 Chances", frame_display)
    key = cv2.waitKey(1)

    # --- Controls ---
    if key == ord('p') and round_num <= max_rounds:
        state = "countdown"
        start_time = time.time()
    elif key == ord('r'):  # Restart after 3 rounds
        score_user = score_ai = 0
        round_num = 1
        state = "waiting"
    elif key == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
