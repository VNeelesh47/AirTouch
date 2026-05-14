import customtkinter as ctk

class AppUI(ctk.CTk):
    def __init__(self, config):
        super().__init__()
        self.config = config
        
        self.title("AirTouch Settings")
        self.geometry("400x520")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.title_label = ctk.CTkLabel(self, text="AirTouch Configuration", font=ctk.CTkFont(size=20, weight="bold"))
        self.title_label.pack(pady=(20, 10))
        
        # Camera Toggle
        self.cam_var = ctk.BooleanVar(value=self.config.camera_running)
        self.cam_switch = ctk.CTkSwitch(self, text="Enable Camera Tracking", command=self.toggle_cam, variable=self.cam_var)
        self.cam_switch.pack(pady=10, padx=20, anchor="w")
        
        self.show_cam_var = ctk.BooleanVar(value=self.config.show_camera_window)
        self.show_cam_switch = ctk.CTkSwitch(self, text="Show Camera Window (For Testing)", command=self.toggle_show_cam, variable=self.show_cam_var)
        self.show_cam_switch.pack(pady=10, padx=20, anchor="w")
        
        # Gestures Frame
        self.gesture_frame = ctk.CTkFrame(self)
        self.gesture_frame.pack(pady=10, padx=20, fill="x")
        
        self.gesture_label = ctk.CTkLabel(self.gesture_frame, text="Gestures (Pinch to activate)", font=ctk.CTkFont(weight="bold"))
        self.gesture_label.pack(pady=10)
        
        self.left_var = ctk.BooleanVar(value=self.config.left_click_enabled)
        self.left_cb = ctk.CTkCheckBox(self.gesture_frame, text="Left Click (Thumb + Index)", command=self.update_gestures, variable=self.left_var)
        self.left_cb.pack(pady=5, padx=10, anchor="w")
        
        self.right_var = ctk.BooleanVar(value=self.config.right_click_enabled)
        self.right_cb = ctk.CTkCheckBox(self.gesture_frame, text="Right Click (Thumb + Middle)", command=self.update_gestures, variable=self.right_var)
        self.right_cb.pack(pady=5, padx=10, anchor="w")
        
        self.double_var = ctk.BooleanVar(value=self.config.double_click_enabled)
        self.double_cb = ctk.CTkCheckBox(self.gesture_frame, text="Double Click (Thumb + Ring)", command=self.update_gestures, variable=self.double_var)
        self.double_cb.pack(pady=5, padx=10, anchor="w")
        
        # Tuning Frame
        self.tune_frame = ctk.CTkFrame(self)
        self.tune_frame.pack(pady=10, padx=20, fill="x")
        
        self.tune_label = ctk.CTkLabel(self.tune_frame, text="Tuning", font=ctk.CTkFont(weight="bold"))
        self.tune_label.pack(pady=10)
        
        self.smooth_label = ctk.CTkLabel(self.tune_frame, text=f"Cursor Smoothing: {self.config.smoothing}")
        self.smooth_label.pack(anchor="w", padx=10)
        self.smooth_slider = ctk.CTkSlider(self.tune_frame, from_=1, to=20, command=self.update_smooth)
        self.smooth_slider.set(self.config.smoothing)
        self.smooth_slider.pack(pady=(0, 10), padx=10, fill="x")
        
        self.thresh_label = ctk.CTkLabel(self.tune_frame, text=f"Click Threshold: {self.config.click_threshold}")
        self.thresh_label.pack(anchor="w", padx=10)
        self.thresh_slider = ctk.CTkSlider(self.tune_frame, from_=20, to=80, command=self.update_thresh)
        self.thresh_slider.set(self.config.click_threshold)
        self.thresh_slider.pack(pady=(0, 10), padx=10, fill="x")
        
    def toggle_cam(self):
        self.config.camera_running = self.cam_var.get()
        
    def toggle_show_cam(self):
        self.config.show_camera_window = self.show_cam_var.get()
        
    def update_gestures(self):
        self.config.left_click_enabled = self.left_var.get()
        self.config.right_click_enabled = self.right_var.get()
        self.config.double_click_enabled = self.double_var.get()
        
    def update_smooth(self, value):
        val = int(value)
        self.config.smoothing = val
        self.smooth_label.configure(text=f"Cursor Smoothing: {val}")
        
    def update_thresh(self, value):
        val = int(value)
        self.config.click_threshold = val
        self.thresh_label.configure(text=f"Click Threshold: {val}")
