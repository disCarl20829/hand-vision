import cv2

class CameraManager:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.cap = None

    def get_camera(self):
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                print("❌ Camera failed to open.")
                self.cap = None
        return self.cap

    def release_camera(self):
        if self.cap and self.cap.isOpened():
            self.cap.release()
            self.cap = None
            print("✅ Camera released.")

# Create a global instance of the CameraManager
camera_manager = CameraManager()
