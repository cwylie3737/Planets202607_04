# I added mouse-wheel zoom (and mouse-wheel button support) that scales the view without affecting physics. Scroll zooms centered on the mouse cursor so the point under the cursor stays fixed. Click-to-spawn now places asteroids at the correct world coordinates when zoomed.
# I added Earth and Saturn following the exact same pattern as Mars and Jupiter. The key is using the correct AU-to-pixel scaling and orbital mechanics.


import pygame
import random
import math

# Initialize Pygame
pygame.init()
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Earth-Moon, Mars, and Asteroid(s) 07_04")
clock = pygame.time.Clock()

# Physics Constant 
G = 0.24

class CelestialBody:
    def __init__(self, x, y, vx, vy, mass, radius, color, name="Asteroid", is_sun=False):
        self.pos = pygame.Vector2(x, y)
        self.vel = pygame.Vector2(vx, vy)
        self.mass = mass
        self.radius = radius
        self.color = color
        self.name = name
        self.is_sun = is_sun
        self.trail = [] # Store past positions for visual orbit lines

    def update_position(self, dt):
        # The Sun remains structurally locked in the center
        if not self.is_sun:
            self.pos += self.vel * dt
            
            # Record trail position
            self.trail.append(pygame.Vector2(self.pos.x, self.pos.y))
            if len(self.trail) > 120: # Limit trail length
                self.trail.pop(0)

    def draw(self, surface, cam_target, zoom, screen_center):
        # Draw orbit trail lines for major planets
        if len(self.trail) > 1 and self.name != "Asteroid":
            # Transform world trail points to screen space
            points = [((p - cam_target) * zoom + screen_center) for p in self.trail]
            int_points = [(int(p.x), int(p.y)) for p in points]
            line_width = max(1, int(2 * zoom))
            pygame.draw.lines(surface, (self.color[0]//4, self.color[1]//4, self.color[2]//4), False, int_points, line_width)
            
        # Draw the body itself (radius scales with zoom but stays at least 1 px)
        screen_pos = (self.pos - cam_target) * zoom + screen_center
        scaled_radius = max(2, int(self.radius * zoom))
        pygame.draw.circle(surface, self.color, (int(screen_pos.x), int(screen_pos.y)), scaled_radius)

def calculate_gravity(bodies, dt):
    for i, body_a in enumerate(bodies):
        if body_a.is_sun:
            continue # The Sun doesn't need its velocity updated by other objects
            
        total_force = pygame.Vector2(0, 0)
        for j, body_b in enumerate(bodies):
            if i == j:
                continue
            
            direction = body_b.pos - body_a.pos
            distance = direction.length()
            
            if distance < 5:
                continue 
                
            # Newton's Gravity Formula: F = G * (m1 * m2) / r^2
            force_magnitude = G * (body_a.mass * body_b.mass) / (distance ** 2)
            total_force += direction.normalize() * force_magnitude
            
        # Update Velocity
        acceleration = total_force / body_a.mass
        body_a.vel += acceleration * dt

# Center Coordinates (initial world center)
cx, cy = WIDTH // 2, HEIGHT // 2

# Camera / Zoom
cam_target = pygame.Vector2(cx, cy)           # world coordinate at screen center initially
screen_center = pygame.Vector2(WIDTH/2, HEIGHT/2)
zoom = 1.0
MIN_ZOOM = 0.2
MAX_ZOOM = 3.0
ZOOM_FACTOR = 1.1  # multiplicative per wheel tick

# Populate Simulation
bodies = []

# 1. The Fixed Sun (Massive enough to control Jupiter at 380px out)
sun_mass = 1200000
bodies.append(CelestialBody(cx, cy, 0, 0, sun_mass, 30, (255, 215, 0), name="Sun", is_sun=True))

# Helper to calculate perfect circular velocity vector: v = sqrt(G * M_sun / radius)
def get_circular_velocity(radius, angle):
    speed = math.sqrt((G * sun_mass) / radius)
    # Velocity is perpendicular to the position angle
    vx = -speed * math.sin(angle)
    vy = speed * math.cos(angle)
    return vx, vy

# 2. Earth (1.00 AU Scaled -> 105 pixels)
earth_radius = 105
earth_angle = random.uniform(0, 2 * math.pi)
ex = cx + earth_radius * math.cos(earth_angle)
ey = cy + earth_radius * math.sin(earth_angle)
evx, evy = get_circular_velocity(earth_radius, earth_angle)
bodies.append(CelestialBody(ex, ey, evx, evy, 5, 7, (100, 150, 255), name="Earth"))

# 3. Mars (1.52 AU Scaled -> 160 pixels)
mars_radius = 160
mars_angle = random.uniform(0, 2 * math.pi)
mx = cx + mars_radius * math.cos(mars_angle)
my = cy + mars_radius * math.sin(mars_angle)
mvx, mvy = get_circular_velocity(mars_radius, mars_angle)
bodies.append(CelestialBody(mx, my, mvx, mvy, 10, 8, (220, 80, 50), name="Mars"))

# 4. Jupiter (5.20 AU Scaled -> 380 pixels)
jup_radius = 380
jup_angle = random.uniform(0, 2 * math.pi)
jx = cx + jup_radius * math.cos(jup_angle)
jy = cy + jup_radius * math.sin(jup_angle)
jvx, jvy = get_circular_velocity(jup_radius, jup_angle)
bodies.append(CelestialBody(jx, jy, jvx, jvy, 100, 16, (215, 195, 165), name="Jupiter"))

# 5. Saturn (9.54 AU Scaled -> 630 pixels)
sat_radius = 630
sat_angle = random.uniform(0, 2 * math.pi)
sx = cx + sat_radius * math.cos(sat_angle)
sy = cy + sat_radius * math.sin(sat_angle)
svx, svy = get_circular_velocity(sat_radius, sat_angle)
bodies.append(CelestialBody(sx, sy, svx, svy, 95, 14, (218, 165, 32), name="Saturn"))

# 6. The Asteroid Belt (Sits beautifully between 210 and 320 pixels out)
num_asteroids = 45 # Three dozen + change
for _ in range(num_asteroids):
    ast_radius = random.uniform(210, 320) # Floating between Mars and Jupiter
    ast_angle = random.uniform(0, 2 * math.pi)
    
    ax = cx + ast_radius * math.cos(ast_angle)
    ay = cy + ast_radius * math.sin(ast_angle)
    avx, avy = get_circular_velocity(ast_radius, ast_angle)
    
    # Give asteroids slight orbital eccentricities for dynamic game visuals
    avx *= random.uniform(0.96, 1.04)
    avy *= random.uniform(0.96, 1.04)
    
    grey_shade = random.randint(120, 180)
    bodies.append(CelestialBody(ax, ay, avx, avy, 0.01, 2, (grey_shade, grey_shade, grey_shade)))

# Game Loop Setup
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Mouse wheel events (modern pygame)
        elif event.type == pygame.MOUSEWHEEL:
            old_zoom = zoom
            zoom *= (ZOOM_FACTOR ** event.y)
            zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom))

            # Keep world point under mouse cursor stable while zooming
            mouse_screen = pygame.Vector2(pygame.mouse.get_pos())
            mouse_world_before = (mouse_screen - screen_center) / old_zoom + cam_target
            mouse_world_after = (mouse_screen - screen_center) / zoom + cam_target
            cam_target += (mouse_world_before - mouse_world_after)

        # Interactivity: Left click anywhere to deploy a rogue custom asteroid!
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # Support older pygame scroll with button 4/5
            if event.button == 4:  # scroll up
                old_zoom = zoom
                zoom *= ZOOM_FACTOR
                zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom))
                mouse_screen = pygame.Vector2(pygame.mouse.get_pos())
                mouse_world_before = (mouse_screen - screen_center) / old_zoom + cam_target
                mouse_world_after = (mouse_screen - screen_center) / zoom + cam_target
                cam_target += (mouse_world_before - mouse_world_after)
                continue
            elif event.button == 5:  # scroll down
                old_zoom = zoom
                zoom /= ZOOM_FACTOR
                zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom))
                mouse_screen = pygame.Vector2(pygame.mouse.get_pos())
                mouse_world_before = (mouse_screen - screen_center) / old_zoom + cam_target
                mouse_world_after = (mouse_screen - screen_center) / zoom + cam_target
                cam_target += (mouse_world_before - mouse_world_after)
                continue
            elif event.button == 1:
                mouse_screen = pygame.Vector2(pygame.mouse.get_pos())
                # Convert screen coordinate to world coordinate considering zoom and camera
                world_mouse = (mouse_screen - screen_center) / zoom + cam_target

                # Calculate tangential velocity automatically so your clicked asteroid spawns orbiting!
                dx = world_mouse.x - bodies[0].pos.x
                dy = world_mouse.y - bodies[0].pos.y
                dist = math.sqrt(dx*dx + dy*dy)
                if dist > 10:
                    angle = math.atan2(dy, dx)
                    vx, vy = get_circular_velocity(dist, angle)
                    bodies.append(CelestialBody(world_mouse.x, world_mouse.y, vx, vy, 0.01, 3, (100, 240, 255)))

    # Frame step
    dt = 0.4 # Lower dt keeps the tight physics calculations highly accurate

    # Physics and Position Updates
    calculate_gravity(bodies, dt)
    for body in bodies:
        body.update_position(dt)

    # Rendering
    screen.fill((12, 10, 18))  # Infinite void backdrop

    # Draw a subtle orbital ring guide for the boundaries of the main belt (transform from world to screen)
    sun = bodies[0]
    ring_center = (sun.pos - cam_target) * zoom + screen_center
    pygame.draw.circle(screen, (25, 25, 35), (int(ring_center.x), int(ring_center.y)), max(1, int(210 * zoom)), 1)
    pygame.draw.circle(screen, (25, 25, 35), (int(ring_center.x), int(ring_center.y)), max(1, int(320 * zoom)), 1)

    # Draw all entities
    for body in bodies:
        body.draw(screen, cam_target, zoom, screen_center)
        
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
