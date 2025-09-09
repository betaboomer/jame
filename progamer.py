from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

# Game state constants
GAME_STATE_MAZE = 0
GAME_STATE_ARENA = 1
GAME_STATE_PAUSE = 2
GAME_STATE_OVER = 3

# Cam var
camera_pos = [0, -600, 200]  
fovY = 90  
GRID_LENGTH = 500  
rand_var = 423  

# Player and camera variables
camera_angle = 0  
player_pos = [0, -480, 0]  
player_health = 1  
player_score = 0
player_body_color = [0.2, 0.6, 1.0]  
body_color_options = [[0.2, 0.6, 1.0], [0.2, 1.0, 0.2], [1.0, 1.0, 0.2], [1.0, 0.2, 1.0], [0.0, 0.8, 0.8],
                      [0.8, 0.4, 0.0]]
current_color_index = 0
is_attacking = False
attack_start_time = 0
sword_reach = 60  
god_mode = False  
has_crown = False  
celebration_start_time = None  
celebration_duration = 30  
rain_particles = []  
last_thunder_time = 0  
thunder_flash_time = 0  
thunder_flash_duration = 0.3  

# Colors
SKIN_COLOR = [0.9, 0.7, 0.5]
BLACK_COLOR = [0.1, 0.1, 0.1]
PINK_SWORD_COLOR = [1.0, 0.4, 0.7]
RED_BODY_COLOR = [0.8, 0.1, 0.1]
BLOOD_COLOR = [0.6, 0.0, 0.0]

# Game state
game_state = GAME_STATE_MAZE
game_start_time = time.time()
maze_entry_time = time.time()
arena_start_time = None
paused = False

# Dimensions
MAZE_SIZE = 500
ARENA_SIZE = 400
WALL_HEIGHT = 100
WALL_THICKNESS = 10  

PLAYER_RADIUS = 15
BOSS_RADIUS   = 30

# Maze layout (1 = wall, 0 = path, 2 = arena entrance)
maze_layout = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 0, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
]


# Health Packs and Powerups
class HealthPack:
    def __init__(self, x, y):
        self.pos = [x, y, 15]
        self.active = True
        self.rotation = 0
        self.health_amount = 20

    def update(self):
        self.rotation += 1 

    def draw(self):
        if not self.active:
            return

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], self.pos[2])
        glRotatef(self.rotation, 0, 0, 1)

        # green
        glColor3f(0.0, 0.8, 0.0)

        # Horizontal bar
        glPushMatrix()
        glScalef(20, 6, 6)
        glutSolidCube(1)
        glPopMatrix()

        # Vertical bar
        glPushMatrix()
        glScalef(6, 20, 6)
        glutSolidCube(1)
        glPopMatrix()

        glPopMatrix()

    def collect(self):
        if self.active:
            self.active = False
            return self.health_amount
        return 0

class PowerUp:
    def __init__(self, x, y):
        self.pos = [x, y, 15]
        self.active = True
        self.rotation = 0
        self.sword_reach_boost = 40  

    def update(self):
        self.rotation += 1  

    def draw(self):
        if not self.active:
            return

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], self.pos[2])
        glRotatef(self.rotation, 0, 0, 1)

        glColor3f(1.0, 0.4, 0.7)
        glPushMatrix()
        glScalef(20, 6, 6)
        glutSolidCube(1)
        glPopMatrix()
        glPushMatrix()
        glScalef(6, 20, 6)
        glutSolidCube(1)
        glPopMatrix()

        glPopMatrix()

    def collect(self):
        if self.active:
            self.active = False
            return self.sword_reach_boost
        return 0


health_packs = []
powerups = []


# Blood stains
class BloodStain:
    def __init__(self, x, y):
        self.pos = [x, y, 1]
        self.creation_time = time.time()
        self.size = random.uniform(15, 25)

    def draw(self):
        current_time = time.time()
        age = current_time - self.creation_time
        if age > 5:  # Blood disappears after 5 seconds
            return False

        # Fade blood over time
        alpha = max(0, 1 - age / 5)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(BLOOD_COLOR[0], BLOOD_COLOR[1], BLOOD_COLOR[2], alpha)

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], self.pos[2])

        # Draw blood splatter 
        for i in range(3):
            glPushMatrix()
            offset_x = random.uniform(-5, 5)
            offset_y = random.uniform(-5, 5)
            glTranslatef(offset_x, offset_y, 0)
            glutSolidSphere(self.size * (0.3 + i * 0.1), 8, 8)
            glPopMatrix()

        glPopMatrix()
        glDisable(GL_BLEND)
        return True


blood_stains = []


# Rain particle system
class RainParticle:
    def __init__(self):
        self.pos = [random.uniform(-ARENA_SIZE - 100, ARENA_SIZE + 100),
                    random.uniform(-ARENA_SIZE - 100, ARENA_SIZE + 100),
                    random.uniform(200, 400)]
        self.velocity = [random.uniform(-2, 2), random.uniform(-2, 2), -random.uniform(8, 15)]
        self.active = True
        self.creation_time = time.time()

    def update(self):
        if not self.active:
            return

        # Move rain particle
        self.pos[0] += self.velocity[0]
        self.pos[1] += self.velocity[1]
        self.pos[2] += self.velocity[2]

        # Remove if hit ground or too old
        if self.pos[2] <= 0 or time.time() - self.creation_time > 5:
            self.active = False

    def draw(self):
        if not self.active:
            return

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], self.pos[2])

        # Draw rain
        glColor3f(0.7, 0.9, 1.0)  # Light bluewhite
        glBegin(GL_LINES)
        glVertex3f(0, 0, 0)
        glVertex3f(0, 0, -8)  # Vertical line
        glEnd()

        glPopMatrix()


# Bullets
class Bullet:
    def __init__(self, x, y, target_x, target_y):
        self.pos = [x, y, 30] 
        self.target_pos = [target_x, target_y]
        self.speed = 0.05 
        self.active = True
        self.creation_time = time.time()

        # Calculate direction
        dx = target_x - x
        dy = target_y - y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist > 0:
            self.velocity = [dx / dist * self.speed, dy / dist * self.speed]
        else:
            self.velocity = [0, 0]

    def update(self):
        if not self.active:
            return

        # Move bullet
        self.pos[0] += self.velocity[0]
        self.pos[1] += self.velocity[1]

        current_time = time.time()
        if (current_time - self.creation_time > 8 or
                abs(self.pos[0]) > ARENA_SIZE + 200 or
                abs(self.pos[1]) > ARENA_SIZE + 200):
            self.active = False

    def draw(self):
        if not self.active:
            return

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], self.pos[2])

        glColor3f(1.0, 0.2, 0.0)  # Bright orangered bullets
        glutSolidSphere(5, 12, 12) 

        glPopMatrix()

    def check_player_collision(self):
        if not self.active:
            return False

        dx = self.pos[0] - player_pos[0]
        dy = self.pos[1] - player_pos[1]
        dist = math.sqrt(dx * dx + dy * dy)

        if dist < 25: 
            self.active = False
            return True
        return False


bullets = []


# Boss Enemy
class BossEnemy:
    def __init__(self, x, y):
        self.pos = [x, y, 0]
        self.angle = 0
        self.speed = 8  
        self.max_health = 100 
        self.health = self.max_health
        self.alive = True
        self.last_move_time = time.time()
        self.hit_by_attack = False
        self.last_ultimate_time = 0
        self.ultimate_cooldown = 8  
        self.size_scale = 1.5  
        self.is_boss = True

    def update(self):
        if not self.alive:
            return

        current_time = time.time()

        # move toward player
        if current_time - self.last_move_time > 0.1:
            dx = player_pos[0] - self.pos[0]
            dy = player_pos[1] - self.pos[1]
            dist = math.sqrt(dx * dx + dy * dy)

            if dist > 0:
                # Move toward player
                self.pos[0] += (dx / dist) * self.speed * 0.1
                self.pos[1] += (dy / dist) * self.speed * 0.1
                self.angle = math.degrees(math.atan2(dy, dx))

            self.last_move_time = current_time

        # Ultimate attack when health is 10% or lower
        health_percentage = self.health / self.max_health
        if health_percentage <= 0.1 and current_time - self.last_ultimate_time > self.ultimate_cooldown:
            self.ultimate_attack()
            self.last_ultimate_time = current_time

    def ultimate_attack(self):
        # Shoot 20 bullets in a 100-degree arc (5 degrees apart)
        start_angle = self.angle - 50  
        for i in range(20):
            bullet_angle = start_angle + (i * 5) 
            bullet_angle_rad = math.radians(bullet_angle)

            # Calculate target position for bullet
            target_x = self.pos[0] + 500 * math.cos(bullet_angle_rad)
            target_y = self.pos[1] + 500 * math.sin(bullet_angle_rad)

            bullets.append(Bullet(self.pos[0], self.pos[1], target_x, target_y))

    def draw_character(self):
        if not self.alive:
            return

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], 0)
        glRotatef(self.angle, 0, 0, 1)
        glScalef(self.size_scale, self.size_scale, self.size_scale) 

        # Boss legs
        glColor3f(*SKIN_COLOR) #skin color
        glPushMatrix()
        glTranslatef(-8, 0, 15)
        glScalef(1, 1, 2)
        glutSolidCube(8)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(8, 0, 15)
        glScalef(1, 1, 2)
        glutSolidCube(8)
        glPopMatrix()

        # Boss body
        glColor3f(0.3, 0.0, 0.0)  # Dark red
        glPushMatrix()
        glTranslatef(0, 0, 35)
        glScalef(1, 1, 1.5)
        glutSolidCube(20)
        glPopMatrix()

        # Boss arms
        glColor3f(*SKIN_COLOR) #skin color
        glPushMatrix()
        glTranslatef(-15, 0, 35)
        glScalef(0.5, 0.5, 1.2)
        glutSolidCube(15)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(15, 0, 35)
        glScalef(0.5, 0.5, 1.2)
        glutSolidCube(15)
        glPopMatrix()

        # Boss head 
        glColor3f(*SKIN_COLOR) # skin color
        glPushMatrix()
        glTranslatef(0, 0, 55)
        glutSolidCube(12)
        glPopMatrix()

        # Boss crown
        glColor3f(1.0, 0.8, 0.0)  # Gold color
        glPushMatrix()
        glTranslatef(0, 0, 62)  # Above the head

        # Crown base (ring)
        glPushMatrix()
        glScalef(0.8, 0.8, 0.3)
        glutSolidTorus(2, 8, 8, 16)
        glPopMatrix()

        # Crown spikes
        for i in range(8):
            angle = i * 45  # 8 spikes around the crown
            spike_x = 6 * math.cos(math.radians(angle))
            spike_y = 6 * math.sin(math.radians(angle))

            glPushMatrix()
            glTranslatef(spike_x, spike_y, 3)
            glScalef(0.8, 0.8, 1.5)
            glutSolidCone(2, 6, 6, 6)
            glPopMatrix()

        # Central crown jewel (red)
        glColor3f(1.0, 0.2, 0.2)  # Red jewel
        glPushMatrix()
        glTranslatef(0, 0, 6)
        glutSolidSphere(3, 8, 8)
        glPopMatrix()

        glPopMatrix()  # End crown

        # Boss weapon
        glColor3f(1.0, 0.8, 0.0)  # Gold sword
        glPushMatrix()
        glTranslatef(25, 0, 40)
        glScalef(0.5, 0.5, 4)
        glutSolidCube(15)
        glPopMatrix()

        # Sword handle
        glColor3f(0.4, 0.2, 0.1)  # Brown handle
        glPushMatrix()
        glTranslatef(25, 0, 20)
        glScalef(0.6, 0.6, 1.2)  # Bigger handle
        glutSolidCube(12)
        glPopMatrix()

        glPopMatrix()

        # Draw health bar above boss
        self.draw_health_bar()

    def draw_health_bar(self):
        bar_width = 60
        bar_height = 8
        health_percentage = self.health / self.max_health

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], 120)

        # Background 
        glColor3f(1.0, 0.0, 0.0) # red
        glPushMatrix()
        glScalef(bar_width, bar_height, 2)
        glutSolidCube(1)
        glPopMatrix()

        # Health
        glColor3f(0.0, 1.0, 0.0) # green
        glPushMatrix()
        glTranslatef(-(bar_width * (1 - health_percentage)) / 2, 0, 1)
        glScalef(bar_width * health_percentage, bar_height, 2)
        glutSolidCube(1)
        glPopMatrix()

        glPopMatrix()


boss_enemy = None
boss_spawned = False


# Enemies
class Enemy:
    def __init__(self, x, y, enemy_type="mobile"):
        self.pos = [x, y, 0]
        self.angle = random.uniform(0, 360)
        self.speed = 15
        self.health = 1
        self.alive = True
        self.last_move_time = time.time()
        self.hit_by_attack = False
        self.enemy_type = enemy_type  
        self.last_shot_time = time.time()
        self.shoot_cooldown = 1.0  
        self.first_shot = True  

    def update(self):
        if not self.alive:
            return

        current_time = time.time()

        if self.enemy_type == "mobile":
            # move toward player
            if current_time - self.last_move_time > 0.1:  # Update every 0.1 seconds
                dx = player_pos[0] - self.pos[0]
                dy = player_pos[1] - self.pos[1]
                dist = math.sqrt(dx * dx + dy * dy)

                if dist > 0:
                    # Move toward player but slower
                    self.pos[0] += (dx / dist) * self.speed * 0.1
                    self.pos[1] += (dy / dist) * self.speed * 0.1
                    self.angle = math.degrees(math.atan2(dy, dx))

                self.last_move_time = current_time

        elif self.enemy_type == "stationary":
            # aim at player and shoot
            dx = player_pos[0] - self.pos[0]
            dy = player_pos[1] - self.pos[1]
            dist = math.sqrt(dx * dx + dy * dy)

            if dist > 0:
                self.angle = math.degrees(math.atan2(dy, dx))

            # Shoot at player
            if current_time - self.last_shot_time > self.shoot_cooldown:
                bullets.append(Bullet(self.pos[0], self.pos[1], player_pos[0], player_pos[1]))
                self.last_shot_time = current_time

                # After first shot, use longer cooldown
                if self.first_shot:
                    self.first_shot = False
                    self.shoot_cooldown = random.uniform(5, 8)  
                else:
                    self.shoot_cooldown = random.uniform(5, 8) 

    def draw_character(self):
        if not self.alive:
            return

        glPushMatrix()
        glTranslatef(self.pos[0], self.pos[1], 0)
        glRotatef(self.angle, 0, 0, 1)

        # Enemy legs 
        glColor3f(*SKIN_COLOR)
        glPushMatrix()
        glTranslatef(-8, 0, 15)
        glScalef(1, 1, 2)
        glutSolidCube(8)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(8, 0, 15)
        glScalef(1, 1, 2)
        glutSolidCube(8)
        glPopMatrix()

        if self.enemy_type == "stationary":
            glColor3f(0.5, 0.1, 0.8)  # Purple 
        else:
            glColor3f(*RED_BODY_COLOR)  # Red 

        glPushMatrix()
        glTranslatef(0, 0, 35)
        glScalef(1, 1, 1.5)
        glutSolidCube(20)
        glPopMatrix()

        # Enemy arms
        glColor3f(*SKIN_COLOR)
        glPushMatrix()
        glTranslatef(-15, 0, 35)
        glScalef(0.5, 0.5, 1.2)
        glutSolidCube(15)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(15, 0, 35)
        glScalef(0.5, 0.5, 1.2)
        glutSolidCube(15)
        glPopMatrix()

        # Enemy head 
        glColor3f(*SKIN_COLOR)
        glPushMatrix()
        glTranslatef(0, 0, 55)
        glutSolidCube(12)
        glPopMatrix()

        # Weapons
        if self.enemy_type == "stationary":
            # Gun (dark gray)
            glColor3f(0.3, 0.3, 0.3)
            glPushMatrix()
            glTranslatef(25, 0, 40)
            glScalef(0.5, 0.5, 2)
            glutSolidCube(12)
            glPopMatrix()
        else:
            # Sword (pink)
            glColor3f(*PINK_SWORD_COLOR)
            glPushMatrix()
            glTranslatef(25, 0, 40)
            glScalef(0.3, 0.3, 3)
            glutSolidCube(15)
            glPopMatrix()

            # Sword handle
            glColor3f(0.4, 0.2, 0.1)  # Brown handle
            glPushMatrix()
            glTranslatef(25, 0, 25)
            glScalef(0.4, 0.4, 0.8)
            glutSolidCube(12)
            glPopMatrix()

        glPopMatrix()


enemies = []
last_enemy_spawn = time.time()

# Clue arrows for maze
clue_arrows = []
show_clues = False
last_movement_time = time.time()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    """Template function for drawing text"""
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_shapes():
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 0)
    glRotatef(camera_angle, 0, 0, 1)

    # Celebration glow effect
    celebration_glow = 1.0
    if has_crown and celebration_start_time:
        celebration_time = time.time() - celebration_start_time
        if celebration_time < celebration_duration:
            # Pulsing glow effect
            celebration_glow = 1.0 + 0.5 * math.sin(celebration_time * 8)  # Fast pulse

            # Draw glowing aura around player
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4f(1.0, 0.8, 0.0, 0.3 * celebration_glow)  # Golden glow
            glutSolidSphere(40, 16, 16)  # Large glowing sphere
            glDisable(GL_BLEND)

    # Player legs
    glColor3f(SKIN_COLOR[0] * celebration_glow, SKIN_COLOR[1] * celebration_glow, SKIN_COLOR[2] * celebration_glow)
    glPushMatrix()
    glTranslatef(-8, 0, 15)
    glScalef(1, 1, 2)
    glutSolidCube(8)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(8, 0, 15)
    glScalef(1, 1, 2)
    glutSolidCube(8)
    glPopMatrix()

    # Player body 
    glColor3f(player_body_color[0] * celebration_glow, player_body_color[1] * celebration_glow,
              player_body_color[2] * celebration_glow)
    glPushMatrix()
    glTranslatef(0, 0, 35)
    glScalef(1, 1, 1.5)
    glutSolidCube(20)
    glPopMatrix()

    # Player arms
    glColor3f(SKIN_COLOR[0] * celebration_glow, SKIN_COLOR[1] * celebration_glow, SKIN_COLOR[2] * celebration_glow)
    glPushMatrix()
    glTranslatef(0, 15, 35) 
    glScalef(0.5, 0.5, 1.2)
    glutSolidCube(15)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, -15, 35) 
    glScalef(0.5, 0.5, 1.2)
    glutSolidCube(15)
    glPopMatrix()

    # Player head
    glColor3f(BLACK_COLOR[0] * celebration_glow, BLACK_COLOR[1] * celebration_glow, BLACK_COLOR[2] * celebration_glow)
    glPushMatrix()
    glTranslatef(0, 0, 55)
    glutSolidCube(12)
    glPopMatrix()

    # Player crown
    if has_crown:
        glColor3f(1.0 * celebration_glow, 0.8 * celebration_glow, 0.0)  # Gold crown, glowing if celebrating
        glPushMatrix()
        glTranslatef(0, 0, 62)  # Above the head

        # Crown base
        glPushMatrix()
        glScalef(0.7, 0.7, 0.25)
        glutSolidTorus(2, 7, 8, 16)
        glPopMatrix()

        # Crown spikes
        for i in range(6):
            angle = i * 60 
            spike_x = 5 * math.cos(math.radians(angle))
            spike_y = 5 * math.sin(math.radians(angle))

            glPushMatrix()
            glTranslatef(spike_x, spike_y, 2)
            glScalef(0.6, 0.6, 1.2)
            glutSolidCone(1.5, 5, 6, 6)
            glPopMatrix()

        # Central crown jewel
        glColor3f(0.2 * celebration_glow, 0.6 * celebration_glow, 1.0 * celebration_glow)
        glPushMatrix()
        glTranslatef(0, 0, 5)
        glutSolidSphere(2.5, 8, 8)
        glPopMatrix()

        glPopMatrix() 

    # Player sword
    sword_angle = 0
    sword_offset_y = 0
    if is_attacking:
        attack_progress = (time.time() - attack_start_time) / 0.3 
        if attack_progress < 1:
            sword_angle = math.sin(attack_progress * math.pi) * 45 
            sword_offset_y = math.sin(attack_progress * math.pi) * 10

    glColor3f(PINK_SWORD_COLOR[0] * celebration_glow, PINK_SWORD_COLOR[1] * celebration_glow,
              PINK_SWORD_COLOR[2] * celebration_glow)
    glPushMatrix()
    glTranslatef(10, 15 + sword_offset_y, 40) 
    glRotatef(sword_angle, 1, 0, 0)
    glScalef(0.3, 0.3, 3)
    glutSolidCube(15)
    glPopMatrix()

    # Sword handle 
    glColor3f(0.4 * celebration_glow, 0.2 * celebration_glow, 0.1 * celebration_glow)  # Brown handle
    glPushMatrix()
    glTranslatef(10, 15 + (sword_offset_y * 0.5), 25) 
    glRotatef(sword_angle * 0.5, 1, 0, 0)
    glScalef(0.4, 0.4, 0.8)
    glutSolidCube(12)
    glPopMatrix()

    glPopMatrix()


def get_maze_cell(x, y):
    grid_x = int((x + MAZE_SIZE) // 50)
    grid_y = int((y + MAZE_SIZE) // 50)

    if 0 <= grid_x < len(maze_layout[0]) and 0 <= grid_y < len(maze_layout):
        return maze_layout[grid_y][grid_x]
    return 1 


def is_valid_position(x, y):
    # Only check maze walls if we're in the maze state
    if game_state == GAME_STATE_MAZE:
        cell = get_maze_cell(x, y)

        if cell == 1:
            return False

        # Additional collision check with wall boundaries
        grid_x = (x + MAZE_SIZE) / 50
        grid_y = (y + MAZE_SIZE) / 50

        # Check if we're too close to walls in adjacent cells
        player_radius = 15  # Player collision radius

        # Check all adjacent cells
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                check_x = int(grid_x) + dx
                check_y = int(grid_y) + dy

                if (0 <= check_x < len(maze_layout[0]) and
                        0 <= check_y < len(maze_layout) and
                        maze_layout[check_y][check_x] == 1):

                    # Calculate distance to this wall cell
                    wall_center_x = (check_x * 50) - MAZE_SIZE + 25
                    wall_center_y = (check_y * 50) - MAZE_SIZE + 25

                    dist_x = abs(x - wall_center_x)
                    dist_y = abs(y - wall_center_y)

                    # If we're too close to this wall, position is invalid
                    if dist_x < (25 + player_radius) and dist_y < (25 + player_radius):
                        return False

    elif game_state == GAME_STATE_ARENA:
        # In arena, only check collision with arena walls
        player_radius = 15
        if (abs(x) > ARENA_SIZE - player_radius or
                abs(y) > ARENA_SIZE - player_radius):
            return False

    return True


def draw_maze():
    glColor3f(0.3, 0.3, 0.3)  # Dark grey maze walls
    for r, row in enumerate(maze_layout):
        for c, cell in enumerate(row):
            if cell == 1:
                x = c * 50 - MAZE_SIZE + 25
                y = r * 50 - MAZE_SIZE + 25
                glPushMatrix()
                glTranslatef(x, y, WALL_HEIGHT / 2)
                glScalef(50, 50, WALL_HEIGHT)  # Full cell coverage
                glutSolidCube(1)
                glPopMatrix()


def draw_arena_walls():
    glColor3f(0.4, 0.4, 0.4)
    walls = [(-ARENA_SIZE, 0, WALL_HEIGHT / 2, 20, ARENA_SIZE * 2, WALL_HEIGHT),
             (ARENA_SIZE, 0, WALL_HEIGHT / 2, 20, ARENA_SIZE * 2, WALL_HEIGHT),
             (0, -ARENA_SIZE, WALL_HEIGHT / 2, ARENA_SIZE * 2, 20, WALL_HEIGHT),
             (0, ARENA_SIZE, WALL_HEIGHT / 2, ARENA_SIZE * 2, 20, WALL_HEIGHT)]
    for x, y, z, sx, sy, sz in walls:
        glPushMatrix()
        glTranslatef(x, y, z)
        glScalef(sx, sy, sz)
        glutSolidCube(1)
        glPopMatrix()


def draw_clue_arrows():
    if not show_clues:
        return
    target_x, target_y = 0, 50  # approximate entrance
    glColor3f(1, 1, 0)
    dx = target_x - player_pos[0]
    dy = target_y - player_pos[1]
    angle = math.degrees(math.atan2(dy, dx))
    glPushMatrix()
    glTranslatef(player_pos[0], player_pos[1], 60)
    glRotatef(angle, 0, 0, 1)
    glBegin(GL_TRIANGLES)
    glVertex3f(25, 0, 0)
    glVertex3f(-15, 12, 0)
    glVertex3f(-15, -12, 0)
    glEnd()
    glPopMatrix()


def attempt_move(dx, dy):
    global player_pos, last_movement_time

    if dx == 0 and dy == 0:
        return

    # Try X movement first
    if dx != 0:
        new_x = player_pos[0] + dx
        if is_valid_position(new_x, player_pos[1]):
            player_pos[0] = new_x
        else:
            # Try smaller step if collision detected
            smaller_dx = dx * 0.5
            new_x = player_pos[0] + smaller_dx
            if is_valid_position(new_x, player_pos[1]):
                player_pos[0] = new_x

    # Try Y movement
    if dy != 0:
        new_y = player_pos[1] + dy
        if is_valid_position(player_pos[0], new_y):
            player_pos[1] = new_y
        else:
            # Try smaller step if collision detected
            smaller_dy = dy * 0.5
            new_y = player_pos[1] + smaller_dy
            if is_valid_position(player_pos[0], new_y):
                player_pos[1] = new_y

    last_movement_time = time.time()


def spawn_maze_items():
    global health_packs, powerups

    # Clear existing items
    health_packs = []
    powerups = []

    health_locations = [
        (-425, -375),  # Bottom left path
        (375, -325),  # Right side path
        (-175, -125),  # Center left path
        (275, 125),  # Top right path
        (-225, 175),  # Top left path
        (125, -225),  # Bottom center path
        (-75, -275),  # Bottom left center
        (225, -75)  # Right center path
    ]

    powerup_locations = [
        (-325, -225),  # Left side path
        (125, -375),  # Bottom right path
        (-25, 75),  # Center path
        (325, 25)  # Right center path
    ]

    for x, y in health_locations:
        if get_maze_cell(x, y) != 1:  # Not a wall
            health_packs.append(HealthPack(x, y))

    for x, y in powerup_locations:
        if get_maze_cell(x, y) != 1:  # Not a wall
            powerups.append(PowerUp(x, y))


def check_item_collection():
    global player_health, sword_reach

    # Check health pack collection
    for health_pack in health_packs:
        if health_pack.active:
            dx = health_pack.pos[0] - player_pos[0]
            dy = health_pack.pos[1] - player_pos[1]
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 30:  # Collection range
                health_gained = health_pack.collect()
                if health_gained > 0:
                    player_health = min(100, player_health + health_gained)

    # Check powerup collection
    for powerup in powerups:
        if powerup.active:
            dx = powerup.pos[0] - player_pos[0]
            dy = powerup.pos[1] - player_pos[1]
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 30:  # Collection range
                reach_boost = powerup.collect()
                if reach_boost > 0:
                    sword_reach += reach_boost


def spawn_enemy():
    global boss_enemy, boss_spawned, enemies, rain_particles

    # Spawn boss after 10 points 
    if player_score >= 10 and not boss_spawned and boss_enemy is None:
        boss_enemy = BossEnemy(0, 0)  # Spawn boss at center
        boss_spawned = True
        # Clear all other enemies when boss spawns
        enemies.clear()
        # Start rain effect for boss battle
        rain_particles = []
        for i in range(200):  # Create 200 rain particles
            rain_particles.append(RainParticle())
        return

    # Don't spawn regular enemies if boss is active OR if boss has been defeated
    if boss_enemy and boss_enemy.alive:
        return
    
    # Don't spawn enemies if boss has been spawned and defeated
    if boss_spawned and (boss_enemy is None or not boss_enemy.alive):
        return

    if game_state == GAME_STATE_ARENA and len(enemies) < 5:
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(120, ARENA_SIZE - 60)
        x = distance * math.cos(angle)
        y = distance * math.sin(angle)

        # gambling 
        enemy_type = "stationary" if random.random() < 0.5 else "mobile"
        enemies.append(Enemy(x, y, enemy_type))


def attack_enemies():
    global player_score, player_health, blood_stains, boss_enemy, has_crown, celebration_start_time
    hit_any = False

    # Attack regular enemies
    for enemy in enemies[:]:
        if not enemy.alive:
            continue
        dx = enemy.pos[0] - player_pos[0]
        dy = enemy.pos[1] - player_pos[1]
        dist = math.hypot(dx, dy)
        if dist < sword_reach:  # Use current sword reach
            facing = camera_angle % 360
            angle_to = (math.degrees(math.atan2(dy, dx))) % 360
            diff = abs(facing - angle_to)
            if diff > 180:
                diff = 360 - diff
            if diff < 90:  # within attack cone
                enemy.alive = False
                enemies.remove(enemy)
                player_score += 1
                blood_stains.append(BloodStain(enemy.pos[0], enemy.pos[1]))
                if player_score % 5 == 0:
                    player_health = min(100, player_health + 20)
                hit_any = True

    # Attack boss enemy
    if boss_enemy and boss_enemy.alive:
        dx = boss_enemy.pos[0] - player_pos[0]
        dy = boss_enemy.pos[1] - player_pos[1]
        dist = math.hypot(dx, dy)
        if dist < sword_reach:  # Use current sword reach
            facing = camera_angle % 360
            angle_to = (math.degrees(math.atan2(dy, dx))) % 360
            diff = abs(facing - angle_to)
            if diff > 180:
                diff = 360 - diff
            if diff < 90:  # within attack cone
                boss_enemy.health -= 5  # Boss takes 5 damage per hit
                blood_stains.append(BloodStain(boss_enemy.pos[0], boss_enemy.pos[1]))
                if boss_enemy.health <= 0:
                    boss_enemy.alive = False
                    player_score += 10  # Big score bonus for defeating boss
                    player_health = min(100, player_health + 50)  # Big health bonus
                    # Award crown and start celebration
                    has_crown = True
                    celebration_start_time = time.time()
                    # Stop rain when boss is defeated
                    rain_particles.clear()
                hit_any = True

    return hit_any


def update_enemies():
    global player_health, game_state, bullets, boss_enemy

    # Update bullets
    for bullet in bullets[:]:
        bullet.update()
        if bullet.check_player_collision():
            if not god_mode:  
                player_health = max(0, player_health - 10)  
                if player_health <= 0:
                    game_state = GAME_STATE_OVER
        if not bullet.active:
            bullets.remove(bullet)

    # Update enemies
    for enemy in enemies:
        if enemy.alive:
            enemy.update()
            dx = enemy.pos[0] - player_pos[0]
            dy = enemy.pos[1] - player_pos[1]
            if dx * dx + dy * dy < 30 * 30:  # proximity damage zone
                if enemy.enemy_type == "mobile":
                    if not god_mode:  # Only take damage if not in god mode
                        player_health = max(0, player_health - 0.1) 
                        if player_health <= 0:
                            game_state = GAME_STATE_OVER

    # Update boss enemy
    if boss_enemy and boss_enemy.alive:
        boss_enemy.update()
        # Boss melee damage
        dx = boss_enemy.pos[0] - player_pos[0]
        dy = boss_enemy.pos[1] - player_pos[1]
        if dx * dx + dy * dy < 45 * 45: 
            if not god_mode:  
                player_health = max(0, player_health - 0.2)  # Boss does more damage
                if player_health <= 0:
                    game_state = GAME_STATE_OVER


def update_blood_stains():
    global blood_stains
    pruned = []
    for stain in blood_stains:
        if stain.draw():
            pruned.append(stain)
    blood_stains = pruned


def check_arena_entry():
    global game_state, arena_start_time
    if game_state == GAME_STATE_MAZE:
        if get_maze_cell(player_pos[0], player_pos[1]) == 2:
            game_state = GAME_STATE_ARENA
            arena_start_time = time.time()


def ensure_player_not_in_wall(force=False):
    if game_state != GAME_STATE_MAZE:
        return
    if not force and is_valid_position(player_pos[0], player_pos[1]):
        return

    # Determine current grid indices
    grid_x = int((player_pos[0] + MAZE_SIZE) // 50)
    grid_y = int((player_pos[1] + MAZE_SIZE) // 50)
    best_pos = None

    # Spiral search for nearest valid position
    for radius in range(0, 12):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                gx = grid_x + dx
                gy = grid_y + dy
                if (0 <= gx < len(maze_layout[0]) and 0 <= gy < len(maze_layout) and
                        maze_layout[gy][gx] != 1):  # walkable or entrance
                    # Compute center of that cell
                    world_x = gx * 50 - MAZE_SIZE + 25
                    world_y = gy * 50 - MAZE_SIZE + 25
                    best_pos = (world_x, world_y)
                    break
            if best_pos:
                break
        if best_pos:
            break

    if best_pos:
        player_pos[0], player_pos[1] = best_pos
        # Also adjust camera to follow
        camera_pos[0] = player_pos[0] - 100 * math.cos(math.radians(camera_angle))
        camera_pos[1] = player_pos[1] - 100 * math.sin(math.radians(camera_angle))


def resolve_player_boss_separation():
    global player_pos, boss_enemy, camera_pos, camera_angle

    if not (boss_enemy and boss_enemy.alive):
        return

    dx = player_pos[0] - boss_enemy.pos[0]
    dy = player_pos[1] - boss_enemy.pos[1]
    dist = math.hypot(dx, dy)
    min_dist = PLAYER_RADIUS + BOSS_RADIUS

    if dist == 0:
        # Avoid divide-by-zero; nudge in a random direction
        angle = random.random() * 2 * math.pi
        dx, dy = math.cos(angle), math.sin(angle)
        dist = 0.1

    if dist < min_dist:
        overlap = min_dist - dist
        nx, ny = dx / dist, dy / dist
        new_x = player_pos[0] + nx * overlap
        new_y = player_pos[1] + ny * overlap
        if is_valid_position(new_x, new_y):
            player_pos[0], player_pos[1] = new_x, new_y
            # Keep camera behind the player after auto-separation
            rad = math.radians(camera_angle)
            camera_pos[0] = player_pos[0] - 100 * math.cos(rad)
            camera_pos[1] = player_pos[1] - 100 * math.sin(rad)


def wrap_angle(a):
    return (a + 360) % 360


def keyboardListener(key, x, y):
    global camera_angle, player_pos, game_state, paused, current_color_index, player_body_color, enemies, player_score, last_movement_time, camera_pos, player_health

    if paused and key != b'p':
        return

    moved = False
    move_speed = 20

    if key == b'u':  # manual unstuck hotkey
        ensure_player_not_in_wall(force=True)
        return

    # Forward
    if key == b'w':
        rad = math.radians(camera_angle)
        dx = move_speed * math.cos(rad)
        dy = move_speed * math.sin(rad)
        attempt_move(dx, dy)
        moved = True

    # Backward
    if key == b's':
        rad = math.radians(camera_angle)
        dx = -move_speed * math.cos(rad)
        dy = -move_speed * math.sin(rad)
        attempt_move(dx, dy)
        moved = True

    # Strafe right with D
    if key == b'd':
        rad = math.radians(camera_angle)
        strafe_speed = 15
        dx = strafe_speed * math.sin(rad)
        dy = -strafe_speed * math.cos(rad)
        attempt_move(dx, dy)
        moved = True

    # Strafe left with A
    if key == b'a':
        rad = math.radians(camera_angle)
        strafe_speed = 15
        dx = -strafe_speed * math.sin(rad)
        dy =  strafe_speed * math.cos(rad)
        attempt_move(dx, dy)
        moved = True

    # Cheat codes
    if key == b'c':
        global god_mode
        god_mode = not god_mode  # Toggle god mode
    

    # Reset
    if key == b'r':
        global boss_enemy, boss_spawned, bullets
        player_health = 1
        player_score = 0
        sword_reach = 60  # Reset sword reach
        game_state = GAME_STATE_MAZE
        player_pos[0] = 0
        player_pos[1] = -480
        enemies.clear()
        blood_stains.clear()
        bullets.clear()  # Clear bullets
        boss_enemy = None  # Reset boss
        boss_spawned = False  # Reset boss spawn flag
        camera_angle = 0
        spawn_maze_items()  # Respawn items
        ensure_player_not_in_wall(force=True)
        moved = True

    if key == b'p':
        paused = not paused

    if key == b'o' and player_score >= 5:
        current_color_index = (current_color_index + 1) % len(body_color_options)
        player_body_color = body_color_options[current_color_index]

    # Update camera follow if moved or turned
    if moved:
        camera_pos[0] = player_pos[0] - 100 * math.cos(math.radians(camera_angle))
        camera_pos[1] = player_pos[1] - 100 * math.sin(math.radians(camera_angle))
        last_movement_time = time.time()

    check_arena_entry()
    ensure_player_not_in_wall()


def specialKeyListener(key, x, y):
    global camera_pos, player_pos, last_movement_time, camera_angle

    if paused:
        return

    moved = False

    # Camera height
    if key == GLUT_KEY_UP:
        if camera_pos[2] < 400:
            camera_pos[2] += 10
    if key == GLUT_KEY_DOWN:
        if camera_pos[2] > 50:
            camera_pos[2] -= 10

    if key == GLUT_KEY_LEFT:
        camera_angle = wrap_angle(camera_angle + 5)  # Left arrow now turns right
        moved = True
    if key == GLUT_KEY_RIGHT:
        camera_angle = wrap_angle(camera_angle - 5)  # Right arrow now turns left
        moved = True

    if moved:
        rad = math.radians(camera_angle)
        camera_pos[0] = player_pos[0] - 100 * math.cos(rad)
        camera_pos[1] = player_pos[1] - 100 * math.sin(rad)
        last_movement_time = time.time()



def mouseListener(button, state, x, y):
    global is_attacking, attack_start_time

    if paused:
        return

    # Left mouse button fires a bullet - placeholder for template compliance
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        pass

    # Right mouse button for sword attack
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if game_state == GAME_STATE_ARENA and not is_attacking:
            is_attacking = True
            attack_start_time = time.time()
            attack_enemies()


def setupCamera():
    glMatrixMode(GL_PROJECTION)  
    glLoadIdentity()  
    gluPerspective(fovY, 1.25, 0.1, 1500)  
    glMatrixMode(GL_MODELVIEW) 
    glLoadIdentity() 

    # Third person camera looking at player
    gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],  
              player_pos[0], player_pos[1], player_pos[2] + 30,  
              0, 0, 1)  


def idle():

    global show_clues, last_enemy_spawn, player_health, is_attacking, game_state, rain_particles, last_thunder_time

    if paused:
        glutPostRedisplay()
        return

    ensure_player_not_in_wall()
    current_time = time.time()

    # Check if celebration period has ended and end the game
    if has_crown and celebration_start_time:
        celebration_time = current_time - celebration_start_time
        if celebration_time >= celebration_duration:
            game_state = GAME_STATE_OVER 

    # Reset attack animation
    if is_attacking and current_time - attack_start_time > 0.3:
        is_attacking = False

    # Show clues if stuck in maze for 5 seconds
    if game_state == GAME_STATE_MAZE:
        if current_time - last_movement_time > 500:
            show_clues = True
        else:
            show_clues = False

        # Update maze items
        for health_pack in health_packs:
            health_pack.update()
        for powerup in powerups:
            powerup.update()

        # Check for item collection
        check_item_collection()

    # Spawn enemies in arena
    if game_state == GAME_STATE_ARENA:
        if current_time - last_enemy_spawn > 3 and len(enemies) < 5:  # Spawn every 3 seconds
            spawn_enemy()
            last_enemy_spawn = current_time

        update_enemies()

        # Update rain particles during boss fight
        if boss_enemy and boss_enemy.alive:
            # Update existing rain particles
            for rain in rain_particles[:]:
                rain.update()
                if not rain.active:
                    rain_particles.remove(rain)

            # Add new rain particles continuously
            for i in range(3):  # Add 3 new particles each frame
                rain_particles.append(RainParticle())

            # Limit rain particles to prevent performance issues
            if len(rain_particles) > 300:
                rain_particles = rain_particles[-300:]

            # Thunder sound effect (simulated with print every 3-8 seconds)
            if current_time - last_thunder_time > random.uniform(3, 8):
                last_thunder_time = current_time
                # Start thunder flash effect
                global thunder_flash_time
                thunder_flash_time = current_time

    resolve_player_boss_separation()

    # Ensure the screen updates with the latest changes
    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()  # Reset modelview matrix
    glViewport(0, 0, 1000, 800)  

    setupCamera() 

    # Enable depth testing
    glEnable(GL_DEPTH_TEST)

    # Thunder flash effect during boss fight
    thunder_flash_alpha = 0.0
    if boss_enemy and boss_enemy.alive and thunder_flash_time > 0:
        flash_age = time.time() - thunder_flash_time
        if flash_age < thunder_flash_duration:
            # Create a bright white flash that fades quickly
            thunder_flash_alpha = max(0, 1.0 - (flash_age / thunder_flash_duration)) * 0.4

    if game_state == GAME_STATE_OVER:
        if has_crown:
            draw_text(350, 400, "VICTORY! You defeated the boss!")
            draw_text(380, 360, f"Final Score: {player_score}")
            draw_text(300, 320, "You are the champion of the arena!")
            draw_text(350, 280, "Press 'R' to play again")
        else:
            draw_text(400, 400, "GAME OVER")
            draw_text(350, 360, f"Final Score: {player_score}")
            draw_text(320, 320, "You were defeated in battle!")
            draw_text(350, 280, "Press 'R' to try again")
        glutSwapBuffers()
        return

    # Draw ground using template grid structure
    glBegin(GL_QUADS)

    if game_state == GAME_STATE_MAZE:
        # Light grey floor for maze
        glColor3f(0.7, 0.7, 0.7)  # Light grey ground in maze
    elif game_state == GAME_STATE_ARENA:
        # Green floor for arena, but glowing during boss fight
        if boss_enemy and boss_enemy.alive:
            # Glowing floor during boss fight
            glow_intensity = 0.3 + 0.2 * math.sin(time.time() * 2)  # Pulsing glow
            glColor3f(0.3 + glow_intensity, 0.5 + glow_intensity, 0.3 + glow_intensity)
        else:
            glColor3f(0.3, 0.5, 0.3)  # Normal green ground
    else:
        glColor3f(0.3, 0.5, 0.3)  # Default green ground

    glVertex3f(-GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(0, GRID_LENGTH, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(-GRID_LENGTH, 0, 0)

    glVertex3f(GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(0, -GRID_LENGTH, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(GRID_LENGTH, 0, 0)

    if game_state == GAME_STATE_MAZE:
        # Slightly darker light grey for contrast in maze
        glColor3f(0.6, 0.6, 0.6)  # Darker light grey ground in maze
    elif game_state == GAME_STATE_ARENA:
        if boss_enemy and boss_enemy.alive:
            # Darker glowing floor during boss fight
            glow_intensity = 0.2 + 0.15 * math.sin(time.time() * 2)  # Pulsing glow
            glColor3f(0.2 + glow_intensity, 0.4 + glow_intensity, 0.2 + glow_intensity)
        else:
            glColor3f(0.2, 0.4, 0.2)  # Darker green
    else:
        glColor3f(0.2, 0.4, 0.2)  # Default darker green

    glVertex3f(-GRID_LENGTH, -GRID_LENGTH, 0)
    glVertex3f(-GRID_LENGTH, 0, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, -GRID_LENGTH, 0)

    if game_state == GAME_STATE_MAZE:
        # Light grey floor for maze
        glColor3f(0.7, 0.7, 0.7)  # Light grey ground in maze
    elif game_state == GAME_STATE_ARENA:
        if boss_enemy and boss_enemy.alive:
            # Glowing floor during boss fight
            glow_intensity = 0.3 + 0.2 * math.sin(time.time() * 2)  # Pulsing glow
            glColor3f(0.3 + glow_intensity, 0.5 + glow_intensity, 0.3 + glow_intensity)
        else:
            glColor3f(0.3, 0.5, 0.3)  # Normal green ground
    else:
        glColor3f(0.3, 0.5, 0.3)  # Default green ground

    glVertex3f(GRID_LENGTH, GRID_LENGTH, 0)
    glVertex3f(GRID_LENGTH, 0, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, GRID_LENGTH, 0)
    glEnd()

    # Draw blood stains
    update_blood_stains()
    for stain in blood_stains:
        stain.draw()

    if game_state == GAME_STATE_MAZE:
        draw_maze()
        draw_clue_arrows()

        # Draw maze items
        for health_pack in health_packs:
            health_pack.draw()
        for powerup in powerups:
            powerup.draw()

        # Calculate and display play time
        current_time = time.time()
        play_time = current_time - game_start_time
        minutes = int(play_time // 60)
        seconds = int(play_time % 60)

        draw_text(10, 770, "Navigate the maze to reach the arena!")
        draw_text(10, 740, "W/S: Move, A/D: Strafe, Arrows: Turn")
        draw_text(10, 710, f"Play Time: {minutes:02d}:{seconds:02d}")
        draw_text(10, 680, f"Health: {int(player_health)} | Sword Reach: {int(sword_reach)}")
        if god_mode:
            draw_text(10, 650, "GOD MODE: Invincible (Press 'C' to toggle)")
        elif show_clues:
            draw_text(10, 650, "Follow the yellow arrow to the arena!")

    elif game_state == GAME_STATE_ARENA:
        draw_arena_walls()

        # Draw rain particles during boss fight
        if boss_enemy and boss_enemy.alive:
            for rain in rain_particles:
                rain.draw()

        # Draw all bullets
        for bullet in bullets:
            bullet.draw()

        # Draw boss enemy if exists
        if boss_enemy and boss_enemy.alive:
            boss_enemy.draw_character()

        # Draw all enemies
        for enemy in enemies:
            enemy.draw_character()

        # Calculate and display play time
        current_time = time.time()
        play_time = current_time - game_start_time
        minutes = int(play_time // 60)
        seconds = int(play_time % 60)

        draw_text(10, 770, f"ARENA MODE - Score: {player_score}")
        draw_text(10, 740, f"Health: {int(player_health)}")
        draw_text(10, 710, f"Play Time: {minutes:02d}:{seconds:02d}")
        draw_text(10, 680, "Right-click to attack with sword!")

        # God mode indicator
        if god_mode:
            draw_text(10, 590, "GOD MODE: Invincible (Press 'C' to toggle)")

        # Victory celebration message
        if has_crown and celebration_start_time:
            celebration_time = time.time() - celebration_start_time
            if celebration_time < celebration_duration:
                remaining_time = int(celebration_duration - celebration_time)
                draw_text(10, 560, f"VICTORY! You defeated the boss! Celebration: {remaining_time}s")

        # Boss status display
        if boss_enemy and boss_enemy.alive:
            draw_text(10, 650, f"BOSS: {boss_enemy.health}/{boss_enemy.max_health} HP")
        elif player_score >= 10 and not boss_spawned:
            draw_text(10, 650, "Boss will spawn at 10 points!")

        if player_score >= 5:
            draw_text(10, 620, "Press 'O' to change body color!")

    # Always draw player character and shapes
    draw_shapes()

    if paused:
        draw_text(400, 400, "PAUSED")
        draw_text(350, 360, "Press P to continue")

    # Draw thunder flash overlay if active
    if thunder_flash_alpha > 0:
        # Save current matrix mode
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, 1000, 0, 800)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        # Enable blending for flash effect
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_DEPTH_TEST)  # Draw on top of everything

        # Draw bright white flash covering entire screen
        glColor4f(1.0, 1.0, 1.0, thunder_flash_alpha)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(1000, 0)
        glVertex2f(1000, 800)
        glVertex2f(0, 800)
        glEnd()

        # Restore settings
        glEnable(GL_DEPTH_TEST)
        glDisable(GL_BLEND)

        # Restore matrices
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    # Swap buffers for smooth rendering (double buffering)
    glutSwapBuffers()


# Main function to set up OpenGL window and loop
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)  # Double buffering, RGB color, depth test
    glutInitWindowSize(1000, 800)  # Window size
    glutInitWindowPosition(100, 100)  # Window position
    wind = glutCreateWindow(b"3D Maze Arena Game")  # Create the window

    # Initialize GL settings
    glEnable(GL_DEPTH_TEST)
    glClearColor(0.1, 0.1, 0.3, 1.0)  # Dark blue background
    spawn_maze_items()  # Initialize items
    ensure_player_not_in_wall(force=True)
    # Register callback functions
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()  # Enter the GLUT main loop


if __name__ == "__main__":
    main()
