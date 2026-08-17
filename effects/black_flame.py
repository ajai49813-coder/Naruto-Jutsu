import math
import random
import cv2
import numpy as np

class BlackFlameEffect:
    def __init__(self):
        # Base parameters
        self.base_size = 60  # base radius of the effect
        self.time_offset = 0
        self.particles = []  # list of smoke/ember particles
        self.max_particles = 40
        self.smoke_rise_speed = 0.4  # pixels per frame
        self.smoke_life = 50  # frames

        # Color definitions (BGR format)
        self.color_black = (0, 0, 0)          # pure black
        self.color_dark_purple = (15, 0, 15)   # very dark purple
        self.color_dark_red = (0, 0, 15)       # very dark red
        self.color_ember = (20, 20, 60)        # dark red-orange for embers
        self.color_smoke = (10, 10, 10)        # dark gray smoke

    def draw(self, frame, left_hand, right_hand):
        """
        Draw the black flame effect between two hands.
        :param frame: The OpenCV frame to draw on
        :param left_hand: dict with keys 'palm_center' (tuple) and 'hand_size' (float) for left hand
        :param right_hand: dict with keys 'palm_center' (tuple) and 'hand_size' (float) for right hand
        """
        # Calculate midpoint between hands
        lx, ly = left_hand['palm_center']
        rx, ry = right_hand['palm_center']
        mid_x = int((lx + rx) / 2)
        mid_y = int((ly + ry) / 2)

        # Calculate distance between hands
        dx = rx - lx
        dy = ry - ly
        distance = math.sqrt(dx*dx + dy*dy)

        # Effect size inversely related to distance (closer hands = bigger effect)
        # Clamp distance to avoid extreme values
        distance = max(20, min(distance, 200))
        # size_factor: 1.5 at distance=20 (close), 0.5 at distance=200 (far)
        size_factor = 1.5 - (distance - 20) * (1.0 / 180)  # linear interpolation
        size_factor = max(0.5, min(size_factor, 1.5))  # clamp

        effect_size = int(self.base_size * size_factor)
        intensity = size_factor  # use same factor for intensity

        # Update time for animation
        self.time_offset += 0.07

        # Update particles
        self._update_particles(mid_x, mid_y, intensity)

        # Create overlay for blending (we'll darken the area with the flame)
        overlay = frame.copy()

        # Draw multiple flame layers for depth (back to front)
        self._draw_flame_layers(overlay, mid_x, mid_y, effect_size, intensity)

        # Draw smoke particles (rising from the flame)
        self._draw_smoke_particles(overlay)

        # Draw subtle center energy (embers and core glow)
        self._draw_center_energy(overlay, mid_x, mid_y, effect_size, intensity)

        # Blend overlay with frame - we want to darken the area where the flame is
        # We'll use a multiply-like blend: darken the frame by the overlay
        # Simple approach: overlay is the flame (dark colors), we want to darken the frame where overlay is dark
        # We can do: frame = frame * (1 - overlay_alpha) + overlay * overlay_alpha, but we don't have alpha per pixel.
        # Instead, we'll do a weighted blend where the overlay has the flame colors and we blend with a low opacity.
        # Since the flame is dark, this will darken the frame.
        cv2.addWeighted(overlay, 0.25, frame, 0.75, 0, frame)

    def _update_particles(self, mid_x, mid_y, intensity):
        """Update smoke and ember particles."""
        # Add new smoke particles occasionally
        if random.random() < 0.4 * intensity:
            self.particles.append({
                'type': 'smoke',
                'x': mid_x + random.randint(-15, 15),
                'y': mid_y + random.randint(-10, 10),
                'life': self.smoke_life,
                'max_life': self.smoke_life,
                'size': random.randint(2, 6),
                'rise_speed': self.smoke_rise_speed * random.uniform(0.5, 1.5),
                'drift': random.uniform(-0.3, 0.3),
                'fade_start': self.smoke_life * 0.6
            })

        # Add occasional ember particles in the center
        if random.random() < 0.2 * intensity:
            self.particles.append({
                'type': 'ember',
                'x': mid_x + random.randint(-8, 8),
                'y': mid_y + random.randint(-8, 8),
                'life': random.randint(15, 30),
                'max_life': 30,
                'size': random.randint(1, 3),
                'fade_start': 10  # start fading after 10 frames
            })

        # Update existing particles
        for p in self.particles[:]:
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
                continue

            if p['type'] == 'smoke':
                # Smoke rises and drifts
                p['y'] -= p['rise_speed']
                p['x'] += p['drift']
                # Calculate alpha (fade out towards end of life)
                if p['life'] < p['fade_start']:
                    alpha = p['life'] / p['fade_start']
                else:
                    alpha = 1.0
                p['alpha'] = alpha * 0.4  # smoke is semi-transparent

            elif p['type'] == 'ember':
                # Embers fade out and may drift slightly
                p['y'] -= random.uniform(0.1, 0.3)  # slow rise or fall
                p['x'] += random.uniform(-0.2, 0.2)
                if p['life'] < p['fade_start']:
                    alpha = p['life'] / p['fade_start']
                else:
                    alpha = 1.0
                p['alpha'] = alpha * 0.6

    def _draw_smoke_particles(self, overlay):
        """Draw smoke particles."""
        for p in self.particles:
            if p['type'] == 'smoke':
                alpha = p.get('alpha', 0.4)
                # Smoke color: dark gray
                base_color = self.color_smoke
                r, g, b = [int(c * alpha) for c in base_color]
                size = int(p['size'] * (p['life'] / p['max_life']) * 0.6 + 1)
                if size > 0:
                    cv2.circle(overlay, (int(p['x']), int(p['y'])), size, (b, g, r), -1)

    def _draw_center_energy(self, overlay, mid_x, mid_y, effect_size, intensity):
        """Draw subtle energy in the center (embers and core glow)."""
        # Draw a few ember particles
        num_embers = int(4 * intensity)
        for _ in range(num_embers):
            angle = random.uniform(0, 2 * math.pi)
            radius = random.randint(0, int(effect_size * 0.25))
            px = int(mid_x + math.cos(angle) * radius)
            py = int(mid_y + math.sin(angle) * radius)
            size = random.randint(1, 2)
            # Ember color: dark red-orange
            color = self.color_ember
            cv2.circle(overlay, (px, py), size, color, -1)

            # Subtle bloom: draw a slightly larger, darker circle around it for glow
            if size >= 1:
                bloom_size = size + 1
                bloom_color = (10, 10, 30)  # very dark red for bloom
                cv2.circle(overlay, (px, py), bloom_size, bloom_color, 1)

        # Draw a soft core glow (multiple transparent circles)
        core_radius = int(effect_size * 0.15 * intensity)
        if core_radius > 0:
            for i in range(3):
                radius = core_radius - i * 3
                if radius <= 0:
                    break
                alpha = 0.2 * (1.0 - i / 3.0) * intensity
                color = (int(10 * alpha), int(10 * alpha), int(20 * alpha))  # very dark red-blue
                thickness = max(1, int(2 * alpha))
                cv2.circle(overlay, (mid_x, mid_y), radius, color, thickness)

    def _draw_flame_layers(self, overlay, mid_x, mid_y, effect_size, intensity):
        """Draw multiple layers of flames for depth (back to front)."""
        # We'll draw 3 layers, each with different offset, scale, and color
        for layer in range(3):
            layer_offset = layer * 0.6
            layer_scale = 0.6 + layer * 0.2  # outer layers larger
            layer_intensity = intensity * (0.9 - layer * 0.2)  # outer layers slightly less intense

            flame_size = int(effect_size * layer_scale)
            if flame_size < 8:
                continue

            # Draw a single flame layer
            self._draw_single_flame(overlay, mid_x, mid_y, flame_size, layer_intensity,
                                  self.time_offset + layer_offset, layer)

    def _draw_single_flame(self, overlay, cx, cy, size, intensity, time_offset, layer):
        """
        Draw a single irregular flame shape with curling tips.
        Uses parametric equations to create organic, curling flames.
        """
        # Number of points to define the flame contour
        num_points = 100  # more points for smoother shape

        points = []

        for i in range(num_points):
            # Angle around the center
            angle = (i / num_points) * 2 * math.pi

            # Base radius varies with angle to create irregular shape
            # Use multiple sine waves at different frequencies for organic fluctuations
            radius_var = 0.4
            radius_var += 0.2 * math.sin(angle * 3 + time_offset * 1.5)
            radius_var += 0.15 * math.sin(angle * 7 + time_offset * 2.2)
            radius_var += 0.1 * math.sin(angle * 13 + time_offset * 0.8)
            radius_var += 0.1 * math.sin(angle * 19 + time_offset * 3.0)

            # Make the flame taller upward (in image coordinates, upward is negative y)
            # We want the flame to point upward from the center (between the hands)
            # So we bias the radius to be larger in the upward direction (angle = -pi/2 or 3*pi/2)
            # Let 0 angle be to the right, pi/2 be down, pi be left, 3*pi/2 be up.
            # We want to bias toward 3*pi/2 (upward).
            upward_bias = math.cos(angle - 3*math.pi/2)  # cos(0)=1 when angle=3*pi/2 (up)
            # upward_bias ranges from -1 to 1, we want to use it to increase radius when upward
            # We'll transform it to [0,1] range: (upward_bias + 1) / 2
            upward_factor = (upward_bias + 1) / 2  # 1 when upward, 0 when downward

            # Combine: base size, irregular variation, and upward bias
            radius = size * (0.3 + 0.4 * radius_var) * (0.6 + 0.4 * upward_factor)

            # Add curling at the tips: modify radius based on height and time
            # The tips (where upward_factor is high) get more curl
            # We'll add a curl that is a sine wave along the angle, modulated by upward_factor
            curl_amount = upward_factor * 0.3 * size
            curl_angle = angle * 2 + time_offset * 2
            curl = math.sin(curl_angle) * curl_amount
            radius += curl

            # Ensure radius is positive
            radius = max(0, radius)

            # Calculate point
            px = int(cx + math.cos(angle) * radius)
            py = int(cy + math.sin(angle) * radius)
            points.append([px, py])

        if len(points) < 3:
            return

        points = np.array(points, dtype=np.int32)

        # Determine color based on layer (outer layers darker and cooler, inner layers slightly warmer)
        if layer == 0:  # outer layer (backmost)
            color = self.color_black
            edge_color = self.color_dark_purple
        elif layer == 1:  # middle layer
            color = (0, 0, 12)  # nearly black with hint of blue
            edge_color = (0, 0, 25)  # dark red-blue
        else:  # inner layer (frontmost)
            color = (0, 0, 20)  # dark red-black
            edge_color = (10, 0, 35)  # dark purple-red

        # Draw the flame shape
        # Fill with base color
        cv2.fillPoly(overlay, [points], color)

        # Draw edges with a slightly different color for subtle energy
        # We'll draw the same polygon with a thinner line of edge_color
        cv2.polylines(overlay, [points], True, edge_color, 1)

        # Optional: add a subtle inner glow by drawing a slightly shrunken version with a lighter color
        # We'll skip for performance and simplicity, but we can add if needed.

        # We do not add a global glow here; we'll rely on the blending and the multiple layers for depth.