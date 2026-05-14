import pyautogui
import numpy as np
import math
import collections

class MouseController:
    def __init__(self, screen_w, screen_h, frame_w, frame_h, smoothing=9):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.frame_w = frame_w
        self.frame_h = frame_h
        
        # Reduced from 200 back to 150. A balanced sweet spot so it's sensitive but not hyper-reactive.
        self.frame_reduction = 150 
        self.smoothing = smoothing
        
        # Built-in Hardware Low-Pass Filter: holds the last 4 frames to crush microscopic sensor spikes
        self.history_x = collections.deque(maxlen=4)
        self.history_y = collections.deque(maxlen=4)
        
        self.prev_loc_x = 0
        self.prev_loc_y = 0
        self.curr_loc_x = 0
        self.curr_loc_y = 0
        
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0  # CRUCIAL
        
    def update_smoothing(self, smoothing):
        if smoothing < 1:
            smoothing = 1
        self.smoothing = smoothing

    def move_cursor(self, ind_x, ind_y):
        # 1. Hardware low-pass filter: Average the raw camera data immediately to destroy sensor noise
        self.history_x.append(ind_x)
        self.history_y.append(ind_y)
        avg_ind_x = sum(self.history_x) / len(self.history_x)
        avg_ind_y = sum(self.history_y) / len(self.history_y)

        # 2. Prevent tracking issues if hand moves far outside the frame box
        bounded_x = max(self.frame_reduction, min(avg_ind_x, self.frame_w - self.frame_reduction))
        bounded_y = max(self.frame_reduction, min(avg_ind_y, self.frame_h - self.frame_reduction))

        # 3. Map indices proportionally to the vastly reduced frame and full screen
        x3 = np.interp(bounded_x, (self.frame_reduction, self.frame_w - self.frame_reduction), (0, self.screen_w))
        y3 = np.interp(bounded_y, (self.frame_reduction, self.frame_h - self.frame_reduction), (0, self.screen_h))
        
        # 4. Exponential moving average filter for fluid gliding
        self.curr_loc_x = self.prev_loc_x + (x3 - self.prev_loc_x) / self.smoothing
        self.curr_loc_y = self.prev_loc_y + (y3 - self.prev_loc_y) / self.smoothing
        
        # 5. Move without locking out commands
        pyautogui.moveTo(self.curr_loc_x, self.curr_loc_y)
        self.prev_loc_x, self.prev_loc_y = self.curr_loc_x, self.curr_loc_y
        
    def calculate_distance(self, p1, p2):
        x1, y1 = p1[1], p1[2]
        x2, y2 = p2[1], p2[2]
        length = math.hypot(x2 - x1, y2 - y1)
        return length, (x1+x2)//2, (y1+y2)//2

    def click(self):
        pyautogui.click()
        
    def right_click(self):
        pyautogui.rightClick()
        
    def double_click(self):
        pyautogui.doubleClick()
