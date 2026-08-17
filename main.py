import cv2
import time
from utils.hand_utils import HandDetector
from effects.rasengan import RasenganEffect
from effects.chidori import ChidoriEffect
from effects.black_flame import BlackFlameEffect

# Configuration
MIRROR_CAMERA = True  # Set to False if you don't want to mirror the camera

def main():
    # Initialize webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # Initialize hand detector and effects
    try:
        hand_detector = HandDetector()
        rasengan_effect = RasenganEffect()
        chidori_effect = ChidoriEffect()
        black_flame_effect = BlackFlameEffect()
    except Exception as e:
        print(f"Error initializing components: {e}")
        cap.release()
        return

    print("--------------------------------")
    print(" Naruto Hand Effects Started")
    print("--------------------------------")
    print("RIGHT HAND  -> RASENGAN")
    print("LEFT HAND   -> CHIDORI")
    print("BOTH HANDS  -> BLACK FLAME (interaction effect)")
    print("Press Q to quit")
    print("--------------------------------")

    # For FPS calculation
    prev_time = 0

    while True:
        # Read frame
        success, frame = cap.read()
        if not success:
            print("Warning: Empty frame received")
            continue

        # Mirror the frame if configured
        if MIRROR_CAMERA:
            frame = cv2.flip(frame, 1)

        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if prev_time > 0 else 0
        prev_time = curr_time

        # Detect hands
        try:
            hands_data = hand_detector.detect(frame)
        except Exception as e:
            print(f"Error in hand detection: {e}")
            hands_data = []

        # Process detected hands
        if len(hands_data) == 2:
            # Two hands detected: sort by handedness to ensure left then right
            hands_data_sorted = sorted(hands_data, key=lambda h: h['handedness'])
            left_hand = hands_data_sorted[0]
            right_hand = hands_data_sorted[1]
            # Draw black flame effect (interaction between hands)
            black_flame_effect.draw(frame, left_hand, right_hand)
        else:
            # Zero or one hand: draw individual effects
            for hand_info in hands_data:
                # Extract hand information
                handedness = hand_info['handedness']  # 'Left' or 'Right' from MediaPipe
                palm_center = hand_info['palm_center']
                hand_size = hand_info['hand_size']
                is_open = hand_info['is_open']

                # Get palm coordinates
                palm_x, palm_y = palm_center

                # Apply effects based on handedness
                # Note: Because we mirror the camera, MediaPipe's handedness needs to be interpreted correctly
                # When mirroring is enabled, a left hand in the image corresponds to the user's right hand
                # and vice versa. We'll adjust for this.
                if MIRROR_CAMERA:
                    # When camera is mirrored, we need to swap the handedness for user interpretation
                    user_hand = "Right" if handedness == "Left" else "Left"
                else:
                    user_hand = handedness

                # Apply the appropriate effect
                if user_hand == "Right":
                    # Right hand -> Rasengan
                    rasengan_effect.draw(frame, palm_x, palm_y, hand_size, is_open)
                    # Draw label
                    label = "RASENGAN"
                    label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)[0]
                    cv2.putText(frame, label,
                               (palm_x - label_size[0]//2, palm_y - 80),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 200, 50), 2)

                elif user_hand == "Left":
                    # Left hand -> Chidori
                    chidori_effect.draw(frame, palm_x, palm_y, hand_size, is_open)
                    # Draw label
                    label = "CHIDORI"
                    label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)[0]
                    cv2.putText(frame, label,
                               (palm_x - label_size[0]//2, palm_y - 90),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

        # Display title and instructions
        cv2.putText(frame, "NARUTO HAND EFFECTS", (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        cv2.putText(frame, f"FPS: {int(fps)}", (20, 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        cv2.putText(frame, "Right Hand = Rasengan | Left Hand = Chidori | Both = Black Flame | Q = Quit",
                   (20, frame.shape[0] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Show the frame
        cv2.imshow("Naruto Hand Effects", frame)

        # Check for quit command
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # Cleanup
    hand_detector.release()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()