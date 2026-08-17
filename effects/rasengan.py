import math
import time
import cv2
import numpy as np

class RasenganEffect:
    def __init__(self, base_radius=60):
        self.base_radius = base_radius
        self.rotation_speed = 4.0  # radians per second
        self.spiral_lines_count = 3
        self.particle_count = 100
        self.last_time = time.time()
        self.inner_rotation_speed = 2.0  # Inner spiral rotation speed

    def draw(self, frame, center_x, center_y, hand_size, is_open_hand=False):
        """
        Draw the Rasengan effect at the given position.
        :param frame: The OpenCV frame to draw on
        :param center_x: X coordinate of the center (palm)
        :param center_y: Y coordinate of the center (palm)
        :param hand_size: Size of the hand (used to scale the effect)
        :param is_open_hand: Whether the hand is open (affects size and intensity)
        """
        # Scale the effect based on hand size
        # hand_size is in pixels, typical values might be 50-150
        size_factor = max(0.5, min(2.0, hand_size / 100.0))
        radius = int(self.base_radius * size_factor)

        # Increase size if hand is open (fist makes Rasengan larger)
        if is_open_hand:
            radius = int(radius * 1.3)

        # Create an overlay for blending
        overlay = frame.copy()

        # Outer energy aura - multiple concentric layers
        for i in range(5):
            aura_radius = radius + (i * 8)
            alpha = 0.3 * (1.0 - i / 5.0)  # Fade out
            # Blue energy aura
            color = (int(100 * alpha), int(150 * alpha), int(255 * alpha))
            thickness = max(1, int(2 * alpha))
            cv2.circle(overlay, (center_x, center_y), aura_radius, color, thickness)

        # Main Rasengan sphere - layered spheres for depth
        # Outer sphere (darker blue)
        cv2.circle(overlay, (center_x, center_y), radius, (20, 60, 200), -1)

        # Middle sphere (brighter blue)
        middle_radius = int(radius * 0.85)
        cv2.circle(overlay, (center_x, center_y), middle_radius, (40, 100, 255), -1)

        # Inner sphere (brightest)
        inner_radius = int(radius * 0.6)
        cv2.circle(overlay, (center_x, center_y), inner_radius, (120, 180, 255), -1)

        # Core highlight (white/blue-white)
        core_radius = int(radius * 0.3)
        cv2.circle(overlay, (center_x, center_y), core_radius, (200, 230, 255), -1)

        # Rotating spiral patterns - multiple layers
        current_time = time.time()
        time_offset = current_time * self.rotation_speed
        inner_time_offset = current_time * self.inner_rotation_speed

        # Draw multiple spiral layers
        for layer in range(3):
            layer_offset = layer * 0.5
            spiral_radius_factor = 0.6 + (layer * 0.1)  # Different radii for each layer

            points = []
            num_points = 80
            for i in range(num_points):
                # Spiral pattern: radius oscillates, angle progresses
                t = i / num_points
                radius_var = radius * spiral_radius_factor * (0.8 + 0.2 * math.sin(t * 8 + time_offset))
                angle = t * 4 * math.pi + time_offset + layer_offset

                px = int(center_x + math.cos(angle) * radius_var)
                py = int(center_y + math.sin(angle) * radius_var)
                points.append([px, py])

            points = np.array(points, dtype=np.int32)
            # Spiral lines with glow effect
            cv2.polylines(overlay, [points], False, (180, 220, 255), 2)
            # Inner glow for spiral
            cv2.polylines(overlay, [points], False, (100, 150, 255), 1)

        # Rotating particles - smaller, faster moving
        for i in range(self.particle_count):
            # Distribute particles in a denser spiral
            angle = (i * 0.2) + time_offset * 1.5
            # Distance varies to create particle swarm
            distance_factor = (i / self.particle_count)
            distance = radius * 0.7 * (0.5 + 0.5 * math.sin(i * 0.1 + time_offset))

            px = int(center_x + math.cos(angle) * distance)
            py = int(center_y + math.sin(angle) * distance)

            # Particle size varies
            particle_size = max(1, int(2 * (0.5 + 0.5 * math.sin(i * 0.2 + time_offset))))
            # Bright particles
            brightness = int(150 + 100 * (0.5 + 0.5 * math.sin(i * 0.3 + time_offset)))
            color = (brightness, brightness + 50, 255)  # Blue-white particles

            cv2.circle(overlay, (px, py), particle_size, color, -1)

        # Energy trails - fading particles along spiral paths
        for i in range(15):
            trail_angle = (i * 0.4) + time_offset * 0.8
            trail_distance = radius * 0.9
            trail_length = 15

            for j in range(trail_length):
                t = j / trail_length
                px = int(center_x + math.cos(trail_angle) * trail_distance * (1 - t * 0.3))
                py = int(center_y + math.sin(trail_angle) * trail_distance * (1 - t * 0.3))

                # Fade out along trail
                alpha = 1.0 - t
                size = max(1, int(2 * alpha))
                brightness = int(100 * alpha)
                color = (brightness, brightness + 50, 255)

                cv2.circle(overlay, (px, py), size, color, -1)

        # Central spiral/naruto symbol effect - small rotating pattern in center
        center_points = []
        center_num = 20
        center_time = current_time * 3.0
        for i in range(center_num):
            angle = (i * 0.3) + center_time
            dist = radius * 0.15 * (0.7 + 0.3 * math.sin(i * 0.2 + center_time))
            px = int(center_x + math.cos(angle) * dist)
            py = int(center_y + math.sin(angle) * dist)
            center_points.append([px, py])

        if len(center_points) >= 2:
            center_points = np.array(center_points, dtype=np.int32)
            cv2.polylines(overlay, [center_points], False, (255, 255, 255), 1)

        # Apply Gaussian blur for glow effect, then blend
        # Create a blurred version for glow
        blur_overlay = overlay.copy()
        cv2.GaussianBlur(blur_overlay, (15, 15), 0, blur_overlay)

        # Add the glow back to original overlay
        cv2.addWeighted(overlay, 0.7, blur_overlay, 0.3, 0, overlay)

        # Final blend with frame
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)