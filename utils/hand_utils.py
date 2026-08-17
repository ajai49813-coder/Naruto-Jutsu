import os
import urllib.request
import mediapipe as mp
import numpy as np
import cv2

# Model path
MODEL_PATH = 'models/hand_landmarker.task'
MODEL_URL = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'

def download_model_if_not_exists():
    """Download the hand landmarker model if it doesn't exist."""
    if not os.path.exists(MODEL_PATH):
        print(f"Downloading model to {MODEL_PATH}...")
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("Download complete.")

def initialize_hand_landmarker():
    """Initialize and return the HandLandmarker object."""
    download_model_if_not_exists()
    base_options = mp.tasks.BaseOptions(model_asset_path=MODEL_PATH)
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=base_options,
        running_mode=mp.tasks.vision.RunningMode.LIVE_STREAM,
        num_hands=2,
        min_hand_detection_confidence=0.6,
        min_hand_presence_confidence=0.6,
        min_tracking_confidence=0.6,
        result_callback=None  # We'll use synchronous processing for simplicity
    )
    # For live stream, we need to set a callback, but we can also use the synchronous method by setting running_mode to IMAGE
    # Let's switch to IMAGE mode for simplicity in a loop, but note that LIVE_STREAM is for video.
    # We'll change running_mode to IMAGE and process each frame as a static image.
    options.running_mode = mp.tasks.vision.RunningMode.IMAGE
    return mp.tasks.vision.HandLandmarker.create_from_options(options)

def detect_hands(landmarker, frame):
    """
    Detect hands in the frame.
    Returns a list of tuples (hand_landmarks, handedness) for each detected hand.
    hand_landmarks: a list of 21 landmarks (x, y, z) normalized to [0,1].
    handedness: 'Left' or 'Right' (note: this is the handedness of the hand in the image, which may be mirrored).
    """
    # Convert the frame to RGB as required by MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    # Detect hands
    detection_result = landmarker.detect(mp_image)

    hands_data = []
    if detection_result.hand_landmarks:
        for hand_landmarks, handedness in zip(detection_result.hand_landmarks, detection_result.handedness):
            # handedness is a list of categories, we take the first one
            hand_label = handedness[0].category_name
            hands_data.append((hand_landmarks, hand_label))

    return hands_data

def get_palm_center(hand_landmarks, width, height):
    """
    Calculate the palm center from the hand landmarks.
    Uses the wrist, index MCP, middle MCP, ring MCP, and pinky MCP.
    """
    # Indices for the landmarks we need
    indices = [0, 5, 9, 13, 17]  # wrist, index MCP, middle MCP, ring MCP, pinky MCP
    points = [hand_landmarks[i] for i in indices]

    # Calculate the average
    palm_x = sum(point.x for point in points) / len(points)
    palm_y = sum(point.y for point in points) / len(points)

    # Convert to pixel coordinates
    palm_x = int(palm_x * width)
    palm_y = int(palm_y * height)

    return palm_x, palm_y

def get_hand_size(hand_landmarks, width, height):
    """
    Estimate the hand size based on the distance between wrist and middle finger MCP.
    Returns a scalar that can be used to scale the effect.
    """
    wrist = hand_landmarks[0]
    middle_mcp = hand_landmarks[9]

    # Convert to pixel coordinates
    wrist_x = wrist.x * width
    wrist_y = wrist.y * height
    middle_mcp_x = middle_mcp.x * width
    middle_mcp_y = middle_mcp.y * height

    # Euclidean distance
    size = np.sqrt((middle_mcp_x - wrist_x)**2 + (middle_mcp_y - wrist_y)**2)
    return size

def smooth_position(prev_pos, curr_pos, smoothing_factor=0.7):
    """
    Smooth the current position using the previous position.
    smoothing_factor: between 0 and 1. Higher means more weight to current position.
    Returns the smoothed position.
    """
    if prev_pos is None:
        return curr_pos
    sx = prev_pos[0] + smoothing_factor * (curr_pos[0] - prev_pos[0])
    sy = prev_pos[1] + smoothing_factor * (curr_pos[1] - prev_pos[1])
    return (int(sx), int(sy))

def is_open_hand(hand_landmarks):
    """
    Determine if the hand is open by comparing the distance of fingertips to the MCP.
    We'll check the index, middle, ring, and pinky fingers.
    Returns True if the hand is open (fingers extended), False if fist (fingers curled).
    """
    # Tip indices: 4 (thumb), 8 (index), 12 (middle), 16 (ring), 20 (pinky)
    # MCP indices: 2 (thumb), 5 (index), 9 (middle), 13 (ring), 17 (pinky)
    # We'll ignore the thumb for simplicity and focus on the four fingers.
    tip_indices = [8, 12, 16, 20]
    mcp_indices = [5, 9, 13, 17]

    # For each finger, check if the tip is above the MCP (for y coordinate)
    # but note: in the image, y increases downward, so "above" means smaller y.
    # However, we want to see if the finger is extended. We'll check the distance from the tip to the MCP
    # and compare to a threshold (but we don't have a fixed threshold). Alternatively, we can check
    # if the tip is further from the wrist than the MCP? Not exactly.
    # Another method: check the angle of the finger. We'll do a simple check: if the tip is above the MCP
    # (in the negative y direction) for at least 3 fingers, consider it open.
    # But note: the hand might be rotated. We'll use a more robust method: compare the distance of the tip
    # to the wrist and the MCP to the wrist. If the tip is further from the wrist than the MCP, the finger is extended.
    wrist = hand_landmarks[0]
    extended_count = 0
    for tip_idx, mcp_idx in zip(tip_indices, mcp_indices):
        tip = hand_landmarks[tip_idx]
        mcp = hand_landmarks[mcp_idx]
        # Distance from wrist to tip
        dist_tip = np.sqrt((tip.x - wrist.x)**2 + (tip.y - wrist.y)**2)
        # Distance from wrist to MCP
        dist_mcp = np.sqrt((mcp.x - wrist.x)**2 + (mcp.y - wrist.y)**2)
        if dist_tip > dist_mcp:
            extended_count += 1

    # If at least 3 fingers are extended, consider the hand open
    return extended_count >= 3

# We'll create a class to hold the state for smoothing and landmarker to avoid global variables.
class HandDetector:
    def __init__(self):
        self.landmarker = initialize_hand_landmarker()
        self.prev_positions = {}  # Dictionary to store previous positions for each hand index (we don't have a stable ID, so we'll use the order of detection)
        # Note: without a stable ID, smoothing might be jumpy when the number of hands changes.
        # We'll assume the order of hands is consistent per frame (left then right, or vice versa) but it's not guaranteed.
        # For simplicity, we'll smooth each hand independently by storing the last position for each hand we saw.
        # We'll use a simple approach: store the last position for each detected hand in the order they are detected.
        # This is not perfect but acceptable for demonstration.

    def detect(self, frame):
        height, width = frame.shape[:2]
        hands_data = detect_hands(self.landmarker, frame)

        # We'll smooth the positions for each hand
        smoothed_hands = []
        for i, (hand_landmarks, handedness) in enumerate(hands_data):
            palm_center = get_palm_center(hand_landmarks, width, height)
            hand_size = get_hand_size(hand_landmarks, width, height)
            is_open = is_open_hand(hand_landmarks)

            # Smooth the palm center
            if i < len(self.prev_positions):
                smoothed_center = smooth_position(self.prev_positions[i], palm_center)
            else:
                smoothed_center = palm_center
            self.prev_positions[i] = smoothed_center

            smoothed_hands.append({
                'landmarks': hand_landmarks,
                'handedness': handedness,
                'palm_center': smoothed_center,
                'hand_size': hand_size,
                'is_open': is_open
            })

        # If we have fewer hands than before, clear the extra positions
        # We'll keep the positions for the hands we have, but if we had more before, we don't remove them.
        # This might cause issues if the number of hands fluctuates. We'll reset the positions if the number of hands changes.
        # For simplicity, we'll reset the positions every time the number of hands changes.
        # We'll store the last number of hands and compare.
        if not hasattr(self, 'last_num_hands'):
            self.last_num_hands = 0
        if len(hands_data) != self.last_num_hands:
            self.prev_positions = {}
        self.last_num_hands = len(hands_data)

        return smoothed_hands

    def release(self):
        self.landmarker.close()