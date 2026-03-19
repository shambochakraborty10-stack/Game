import cv2
import mediapipe as mp
import math

class HandFinder:
    def __init__(self):
        # 1. Initialize the MediaPipe Hand tracker
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False, 
            max_num_hands=1, 
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        # Tool to draw the red dots and lines on your hand
        self.mp_draw = mp.solutions.drawing_utils

    def get_hand_data(self, frame):
        # 2. Convert the image color (OpenCV uses BGR, MediaPipe needs RGB)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        index_x = None
        is_pinching = False

        if results.multi_hand_landmarks:
            # We only care about the first hand we see
            hand_lms = results.multi_hand_landmarks[0]
            
            # Draw the dots on the camera feed so we can see what's happening
            self.mp_draw.draw_landmarks(frame, hand_lms, self.mp_hands.HAND_CONNECTIONS)
            
            # 3. Get the tip of the Index Finger (Landmark 8)
            # .x is a decimal from 0 to 1 (0 = left, 1 = right)
            index_tip = hand_lms.landmark[8]
            index_x = index_tip.x
            
            # 4. PINCH DETECTION
            # Get the tip of the Thumb (Landmark 4)
            thumb_tip = hand_lms.landmark[4]
            
            # Calculate how far apart the thumb and index finger are
            # We use the Distance Formula (Pythagorean theorem)
            distance = math.sqrt(
                (thumb_tip.x - index_tip.x)**2 + 
                (thumb_tip.y - index_tip.y)**2
            )
            
            # If the distance is very small, it's a pinch!
            if distance < 0.05:
                is_pinching = True
        
        return index_x, is_pinching