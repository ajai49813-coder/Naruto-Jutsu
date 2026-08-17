import math
import random
import cv2
import numpy as np

class ChidoriEffect:
    def __init__(self, base_radius=70):
        self.base_radius = base_radius
        self.lightning_bolts = 25
        self.core_size = 20
        self.glow_layers = 4
        self.last_update = 0
        self.flicker_intensity = 1.0
        self.flicker_speed = 8.0  # Hz - slightly slower for more controlled flicker
        self.lightning_segments = 12  # More segments for smoother lightning
        self.branch_probability = 0.3  # Probability of branching

    def draw(self, frame, center_x, center_y, hand_size, is_open_hand=False):
        """
        Draw the Chidori effect at the given position.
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

        # Increase size if hand is open (fist makes Chidori more intense)
        if is_open_hand:
            radius = int(radius * 1.25)

        # Create an overlay for blending
        overlay = frame.copy()

        # Controlled flicker effect - based on time
        current_time = cv2.getTickCount() / cv2.getTickFrequency()
        time_since_update = current_time - self.last_update
        if time_since_update > 0.08:  # Update flicker every 80ms for smoother animation
            self.flicker_intensity = 0.6 + 0.4 * abs(math.sin(current_time * self.flicker_speed))
            self.last_update = current_time

        # Central energy core - bright white/blue
        core_radius = int(self.core_size * size_factor * (0.7 + 0.3 * self.flicker_intensity))
        cv2.circle(overlay, (center_x, center_y), core_radius, (220, 240, 255), -1)

        # Inner glow around core
        inner_glow_radius = int(core_radius * 1.5)
        cv2.circle(overlay, (center_x, center_y), inner_glow_radius,
                   (180, 210, 255), 2)  # Thin blue-white ring

        # Main energy aura - multiple layers
        for i in range(self.glow_layers):
            aura_radius = radius - (i * 6)
            if aura_radius <= 0:
                continue
            alpha = 0.4 * (1.0 - i / self.glow_layers) * self.flicker_intensity
            # Blue-white aura
            color = (int(180 * alpha), int(210 * alpha), int(255 * alpha))
            thickness = max(1, int(2 * alpha))
            cv2.circle(overlay, (center_x, center_y), aura_radius, color, thickness)

        # Generate controlled lightning bolts
        for bolt_num in range(self.lightning_bolts):
            # Controlled angle distribution - more concentrated toward center
            # Use Gaussian distribution for more natural clustering
            angle = random.gauss(0, 0.8)  # Mean 0, std dev 0.8 radians
            # Keep within reasonable range
            angle = max(-1.5, min(1.5, angle))

            # Distance from center - closer bolts are more frequent
            distance = random.randint(int(radius * 0.2), radius)

            end_x = int(center_x + math.cos(angle) * distance)
            end_y = int(center_y + math.sin(angle) * distance)

            self._draw_controlled_lightning_bolt(overlay, center_x, center_y, end_x, end_y,
                                               self.flicker_intensity, radius)

        # Small, controlled sparks around the core
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            distance = random.randint(3, int(radius * 0.4))
            px = int(center_x + math.cos(angle) * distance)
            py = int(center_y + math.sin(angle) * distance)

            size = random.randint(1, 2)
            # Bright but controlled spark
            brightness = random.randint(200, 255)
            color = (brightness, brightness, 255)  # Blue-white spark
            cv2.circle(overlay, (px, py), size, color, -1)

        # Blend the overlay with the frame - less intense blend for more defined effect
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

    def _draw_controlled_lightning_bolt(self, frame, x1, y1, x2, y2, intensity=1.0, radius=50):
        """
        Draw a single controlled lightning bolt from (x1,y1) to (x2,y2).
        Creates natural-looking lightning with controlled branching.
        """
        points = []
        points.append((x1, y1))

        dx = x2 - x1
        dy = y2 - y1

        length = math.sqrt(dx * dx + dy * dy)

        if length == 0:
            return

        # Perpendicular direction
        px = -dy / length
        py = dx / length

        segments = self.lightning_segments

        # Main bolt path
        for i in range(1, segments + 1):
            t = i / segments

            base_x = x1 + dx * t
            base_y = y1 + dy * t

            # Controlled zigzag - less random, more patterned
            # Use sine wave for natural lightning flow
            zigzag_offset = math.sin(t * 8 + i * 0.5) * 4 * intensity
            # Add some randomness but keep it controlled
            random_offset = random.randint(-2, 2) * intensity
            total_offset = zigzag_offset + random_offset

            nx = int(base_x + px * total_offset)
            ny = int(base_y + py * total_offset)

            points.append((nx, ny))

            # Controlled branching - only occasionally and short branches
            if random.random() < self.branch_probability and i < segments * 0.7:
                # Create a short branch
                branch_length = random.randint(3, 8)
                branch_angle = random.uniform(-0.5, 0.5)  # Limited branch angle

                # Calculate branch direction
                branch_dx = math.cos(math.atan2(dy, dx) + branch_angle)
                branch_dy = math.sin(math.atan2(dy, dx) + branch_angle)

                branch_x = int(nx + branch_dx * branch_length)
                branch_y = int(ny + branch_dy * branch_length)

                # Draw branch
                branch_points = [(nx, ny), (branch_x, branch_y)]
                self._draw_lightning_segment(frame, branch_points, intensity * 0.7)

        points.append((x2, y2))

        # Draw the main lightning bolt
        self._draw_lightning_segment(frame, points, intensity)

    def _draw_lightning_segment(self, frame, points, intensity=1.0):
        """
        Draw a lightning segment with proper glow and core.
        """
        if len(points) < 2:
            return

        points_array = np.array(points, dtype=np.int32)

        # Outer glow - thicker, darker blue
        cv2.polylines(frame, [points_array], False,
                      (int(80 * intensity), int(120 * intensity), int(200 * intensity)), 4)

        # Middle layer - brighter blue
        cv2.polylines(frame, [points_array], False,
                      (int(120 * intensity), int(160 * intensity), int(255 * intensity)), 2)

        # Inner core - brightest
        cv2.polylines(frame, [points_array], False,
                      (220, 240, 255), 1)