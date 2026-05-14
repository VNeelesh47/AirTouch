import cv2
import threading
import pyautogui
from src.tracker import HandTracker
from src.mouse_controller import MouseController
from src.ui import AppUI
from src.config import SharedConfig
import time
import math

def camera_thread(config):
    w_cam, h_cam = 640, 480
    cap = cv2.VideoCapture(0)
    cap.set(3, w_cam)
    cap.set(4, h_cam)
    
    tracker = HandTracker(detection_con=0.8)
    w_scr, h_scr = pyautogui.size()
    mouse = MouseController(w_scr, h_scr, w_cam, h_cam, smoothing=config.smoothing)
    
    # Store click states
    clicked_left = False
    clicked_right = False
    clicked_double = False
    
    window_open = False
    
    while True:
        if not config.camera_running:
            if window_open:
                cv2.destroyAllWindows()
                window_open = False
            time.sleep(0.5)
            continue

        # Keep sync with UI changes
        mouse.update_smoothing(config.smoothing)
        
        success, img = cap.read()
        if not success:
            time.sleep(0.1)
            continue
            
        img = cv2.flip(img, 1)
        img = tracker.find_hands(img, draw=config.show_camera_window)
        lm_list = tracker.get_position(img)
        
        if len(lm_list) != 0:
            if config.show_camera_window:
                cv2.rectangle(img, (mouse.frame_reduction, mouse.frame_reduction),
                              (w_cam - mouse.frame_reduction, h_cam - mouse.frame_reduction),
                              (255, 0, 255), 2)
                              
            # Dynamic hand size based on distance from camera
            # Use distance from wrist (0) to middle finger base (9) as a standard ruler
            lm0, lm9 = lm_list[0], lm_list[9]
            hand_size = math.hypot(lm9[1]-lm0[1], lm9[2]-lm0[2])
            if hand_size <= 0:
                hand_size = 1

            # Index Finger (8) for Movement
            try:
                x_ind, y_ind = lm_list[8][1], lm_list[8][2]
                mouse.move_cursor(x_ind, y_ind)
            except IndexError:
                pass
            
            # The UI slider returns a value typically between 20-80. We use it to create a normalized ratio buffer.
            # E.g. setting slider to 40 gives an allowed ratio of 0.4x your hand size.
            normalized_threshold = (config.click_threshold / 100.0) * hand_size

            # Left Click: Thumb (4) and Index (8)
            if config.left_click_enabled and len(lm_list) > 8:
                length, cx, cy = mouse.calculate_distance(lm_list[4], lm_list[8])
                if length < normalized_threshold:
                    if config.show_camera_window:
                        cv2.circle(img, (cx, cy), 15, (0, 255, 0), cv2.FILLED)
                    if not clicked_left:
                        mouse.click()
                        clicked_left = True
                else:
                    clicked_left = False
                    
            # Right Click: Thumb (4) and Middle (12)
            if config.right_click_enabled and len(lm_list) > 12:
                length, cx, cy = mouse.calculate_distance(lm_list[4], lm_list[12])
                if length < normalized_threshold:
                    if config.show_camera_window:
                        cv2.circle(img, (cx, cy), 15, (255, 0, 0), cv2.FILLED)
                    if not clicked_right:
                        mouse.right_click()
                        clicked_right = True
                else:
                    clicked_right = False
                    
            # Double Click: Thumb (4) and Ring (16)
            if config.double_click_enabled and len(lm_list) > 16:
                length, cx, cy = mouse.calculate_distance(lm_list[4], lm_list[16])
                if length < normalized_threshold:
                    if config.show_camera_window:
                        cv2.circle(img, (cx, cy), 15, (0, 0, 255), cv2.FILLED)
                    if not clicked_double:
                        mouse.double_click()
                        clicked_double = True
                else:
                    clicked_double = False

        if config.show_camera_window:
            cv2.imshow("AirTouch - Webcam View", img)
            window_open = True
            cv2.waitKey(1)
        else:
            if window_open:
                cv2.destroyAllWindows()
                window_open = False
                
    cap.release()

def main():
    config = SharedConfig()
    
    # Start AI Engine on a daemon thread so it dies when UI closes
    t = threading.Thread(target=camera_thread, args=(config,), daemon=True)
    t.start()
    
    # Start UI on main thread
    app = AppUI(config)
    app.mainloop()

if __name__ == "__main__":
    main()
