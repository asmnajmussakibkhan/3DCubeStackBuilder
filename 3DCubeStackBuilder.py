# CSE423 Section 23
# Group 4
# 21101248_ASM Najmus Sakib Khan
# 23201399_Md. Jawad Chowdhury
# 3D Cube Stack Builder

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
BASE_CUBE_SIZE = 55
STARTING_CUBE_SIZE = 50
SWING_AMPLITUDE = 60
GRID_CELL_SIZE = 50
MAX_CUBES_PER_LEVEL = 20
MAX_MISSES = 4
SWING_SPEEDS = {1: 0.5, 2: 0.7, 3: 0.9}
CUBE_SIZE_DECREMENT = 1.5
POINTS_PER_LEVEL = {1: 1, 2: 2, 3: 3}
DEFAULT_CAMERA_DISTANCE = 400
DEFAULT_CAMERA_HEIGHT = 150
CAMERA_LOOK_HEIGHT = 50
MIN_CAMERA_DISTANCE = 150
MAX_CAMERA_DISTANCE = 800
DROP_DISTANCE = 100
FALL_SPEED = 600

class GameState:
    def __init__(self):
        self.tower_cubes = []
        self.falling_cube = None
        self.falling_cube_color = (1, 1, 1)
        self.missed_cube = None
        self.current_level = 1
        self.score = 0
        self.misses = 0
        self.combo = 0
        self.height = 1
        self.cubes_dropped = 0
        self.game_over = False
        self.game_won = False
        self.paused = False
        self.camera_angle = 45
        self.camera_height = DEFAULT_CAMERA_HEIGHT
        self.camera_distance = DEFAULT_CAMERA_DISTANCE
        self.grid_color_time = 0
        self.grid_color_state = 'neutral'
        self.swing_time = 0
        self.swing_direction = random.choice(['x', 'y'])
        self.blink_time = 0
        self.blink_visible = True
        self.time_last = time.time()
    def reset(self):
        self.__init__()
        self.setup_initial_level()
    def setup_initial_level(self):
        self.tower_cubes = []
        base_x, base_y, base_z = 0, 0, 0
        base_size = BASE_CUBE_SIZE
        self.tower_cubes.append({
            'x': base_x, 'y': base_y, 'z': base_z,
            'size': base_size,
            'r': 0.5, 'g': 0.5, 'b': 0.5
        })
        self.spawn_falling_cube()
    def spawn_falling_cube(self):
        if self.height >= MAX_CUBES_PER_LEVEL + 1:
            if self.current_level < 3:
                self.next_level()
            else:
                self.game_won = True
            return
        self.swing_direction = random.choice(['x', 'y'])
        self.swing_time = 0
        self.falling_cube_color = (random.random(), random.random(), random.random())
        cube_size = STARTING_CUBE_SIZE - (self.cubes_dropped * CUBE_SIZE_DECREMENT)
        cube_size = max(cube_size, 5)
        top_cube = self.tower_cubes[-1]
        spawn_z = top_cube['z'] + top_cube['size'] + DROP_DISTANCE
        self.falling_cube = {
            'x': 0, 'y': 0, 'z': spawn_z,
            'size': cube_size,
            'r': self.falling_cube_color[0],
            'g': self.falling_cube_color[1],
            'b': self.falling_cube_color[2],
            'target_z': top_cube['z'] + top_cube['size'],
            'is_dropping': False
        }
        self.missed_cube = None
    def get_swing_speed(self):
        return SWING_SPEEDS[self.current_level]
    def next_level(self):
        self.current_level += 1
        self.height = 1
        self.cubes_dropped = 0
        self.setup_initial_level()
        self.combo = 0
    def update(self, delta_time):
        if self.game_over or self.game_won or self.paused:
            return
        if self.grid_color_state != 'neutral':
            self.grid_color_time -= delta_time
            if self.grid_color_time <= 0:
                self.grid_color_state = 'neutral'
                self.grid_color_time = 0
        if not (self.falling_cube and self.falling_cube['is_dropping']):
            swing_speed = self.get_swing_speed()
            self.swing_time += delta_time * swing_speed
            self.swing_time = self.swing_time % 1.0
        if self.missed_cube:
            self.blink_time -= delta_time
            if self.blink_time <= 0:
                self.missed_cube = None
                self.blink_time = 0
            else:
                blink_frequency = 15
                blink_cycle = (self.blink_time * blink_frequency) % 2
                self.blink_visible = blink_cycle < 0.8
        if self.falling_cube:
            if not self.falling_cube['is_dropping']:
                swing_pos = math.sin(self.swing_time * 2 * math.pi) * SWING_AMPLITUDE
                if self.swing_direction == 'x':
                    self.falling_cube['x'] = swing_pos
                    self.falling_cube['y'] = 0
                else:
                    self.falling_cube['x'] = 0
                    self.falling_cube['y'] = swing_pos
            if self.falling_cube['is_dropping']:
                target_z = self.falling_cube['target_z']
                current_z = self.falling_cube['z']
                if current_z > target_z:
                    new_z = current_z - FALL_SPEED * delta_time
                    self.falling_cube['z'] = max(new_z, target_z)
                else:
                    self.check_landing()
    def drop_cube(self):
        if not self.falling_cube or self.game_over or self.game_won:
            return
        self.falling_cube['is_dropping'] = True
    def check_landing(self):
        if not self.falling_cube or not self.falling_cube['is_dropping']:
            return
        top_cube = self.tower_cubes[-1]
        falling_cube = self.falling_cube
        top_half_size = top_cube['size'] / 2
        collision_x = (top_cube['x'] - top_half_size <= falling_cube['x'] <= 
                        top_cube['x'] + top_half_size)
        collision_y = (top_cube['y'] - top_half_size <= falling_cube['y'] <= 
                        top_cube['y'] + top_half_size)
        if collision_x and collision_y:
            self.on_successful_drop()
        else:
            self.on_missed_drop()
    def on_successful_drop(self):
        falling_cube = self.falling_cube
        top_cube = self.tower_cubes[-1]
        new_z = top_cube['z'] + top_cube['size']
        self.tower_cubes.append({
            'x': falling_cube['x'],
            'y': falling_cube['y'],
            'z': new_z,
            'size': falling_cube['size'],
            'r': falling_cube['r'],
            'g': falling_cube['g'],
            'b': falling_cube['b']
        })
        self.height += 1
        self.cubes_dropped += 1
        self.score += POINTS_PER_LEVEL[self.current_level]
        self.combo += 1
        self.grid_color_state = 'success'
        self.grid_color_time = 0.5
        self.spawn_falling_cube()
    def on_missed_drop(self):
        self.misses += 1
        self.combo = 0
        self.missed_cube = self.falling_cube.copy()
        self.blink_time = 1.5
        self.blink_visible = True
        self.grid_color_state = 'miss'
        self.grid_color_time = 1.5
        if self.misses >= MAX_MISSES:
            self.game_over = True
        else:
            self.spawn_falling_cube()
    def update_camera_height(self):
        tower_height = sum(cube['size'] for cube in self.tower_cubes)
        self.camera_height = tower_height + DEFAULT_CAMERA_HEIGHT
    def zoom_in(self):
        self.camera_distance = max(self.camera_distance - 50, MIN_CAMERA_DISTANCE)
    def zoom_out(self):
        self.camera_distance = min(self.camera_distance + 50, MAX_CAMERA_DISTANCE)

def draw_cube(x, y, z, size, r, g, b, scale=1.0):
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(scale, scale, scale)
    glColor3f(r, g, b)
    half_size = size / 2
    glBegin(GL_QUADS)
    glColor3f(r, g, b)
    glVertex3f(-half_size, -half_size, half_size)
    glVertex3f(half_size, -half_size, half_size)
    glVertex3f(half_size, half_size, half_size)
    glVertex3f(-half_size, half_size, half_size)
    glColor3f(r * 0.8, g * 0.8, b * 0.8)
    glVertex3f(-half_size, -half_size, -half_size)
    glVertex3f(-half_size, half_size, -half_size)
    glVertex3f(half_size, half_size, -half_size)
    glVertex3f(half_size, -half_size, -half_size)
    glColor3f(r * 0.9, g * 0.9, b * 0.9)
    glVertex3f(-half_size, half_size, -half_size)
    glVertex3f(-half_size, half_size, half_size)
    glVertex3f(half_size, half_size, half_size)
    glVertex3f(half_size, half_size, -half_size)
    glColor3f(r * 0.7, g * 0.7, b * 0.7)
    glVertex3f(-half_size, -half_size, -half_size)
    glVertex3f(half_size, -half_size, -half_size)
    glVertex3f(half_size, -half_size, half_size)
    glVertex3f(-half_size, -half_size, half_size)
    glColor3f(r * 0.85, g * 0.85, b * 0.85)
    glVertex3f(half_size, -half_size, -half_size)
    glVertex3f(half_size, half_size, -half_size)
    glVertex3f(half_size, half_size, half_size)
    glVertex3f(half_size, -half_size, half_size)
    glColor3f(r * 0.75, g * 0.75, b * 0.75)
    glVertex3f(-half_size, -half_size, -half_size)
    glVertex3f(-half_size, -half_size, half_size)
    glVertex3f(-half_size, half_size, half_size)
    glVertex3f(-half_size, half_size, -half_size)
    glEnd()
    glPopMatrix()

def draw_tower(game_state):
    for cube in game_state.tower_cubes:
        draw_cube(cube['x'], cube['y'], cube['z'], cube['size'],
                    cube['r'], cube['g'], cube['b'])

def draw_falling_cube(game_state):
    if not game_state.falling_cube:
        return
    cube = game_state.falling_cube
    r, g, b = cube['r'], cube['g'], cube['b']
    r = min(1.0, r * 1.3)
    g = min(1.0, g * 1.3)
    b = min(1.0, b * 1.3)
    draw_cube(cube['x'], cube['y'], cube['z'], cube['size'], r, g, b)

def draw_missed_cube(game_state):
    if not game_state.missed_cube:
        return
    if not game_state.blink_visible:
        return
    cube = game_state.missed_cube
    blink_progress = game_state.blink_time / 1.5
    pulse_scale = 1.0 + 0.15 * math.sin(blink_progress * math.pi * 6)
    fade_factor = blink_progress
    intensity = (0.7 + 0.3 * math.sin(blink_progress * math.pi * 8)) * fade_factor
    r = min(1.0, 1.0 * fade_factor)
    g = max(0.0, 0.1 * intensity)
    b = max(0.0, 0.1 * intensity)
    draw_cube(cube['x'], cube['y'], cube['z'], cube['size'], r, g, b, scale=pulse_scale)

def draw_ground_plane(game_state):
    if game_state.grid_color_state == 'success':
        glColor3f(0.2, 0.8, 0.2)
    elif game_state.grid_color_state == 'miss':
        glColor3f(0.9, 0.2, 0.2)
    else:
        glColor3f(0.3, 0.3, 0.3)
    grid_range = 500
    grid_step = GRID_CELL_SIZE
    z_pos = -BASE_CUBE_SIZE / 2 - 5
    glLineWidth(1)
    glBegin(GL_LINES)
    for i in range(-grid_range, grid_range + 1, grid_step):
        glVertex3f(-grid_range, i, z_pos)
        glVertex3f(grid_range, i, z_pos)
        glVertex3f(i, -grid_range, z_pos)
        glVertex3f(i, grid_range, z_pos)
    glEnd()

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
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

def draw_hud(game_state):
    y_pos = WINDOW_HEIGHT - 30
    draw_text(20, y_pos, f"Level: {game_state.current_level}/3")
    draw_text(200, y_pos, f"Height: {game_state.height}")
    draw_text(400, y_pos, f"Score: {game_state.score}")
    draw_text(600, y_pos, f"Misses: {game_state.misses}/4")
    draw_text(800, y_pos, f"Combo: {game_state.combo}")
    if game_state.game_over:
        draw_text(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2,
                    "GAME OVER - Press R to Restart")
    if game_state.game_won:
        draw_text(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2,
                    "YOU WON! - Press R to Restart")

def setup_camera(game_state):
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, WINDOW_WIDTH / WINDOW_HEIGHT, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    angle_rad = math.radians(game_state.camera_angle)
    camera_x = game_state.camera_distance * math.cos(angle_rad)
    camera_y = game_state.camera_distance * math.sin(angle_rad)
    camera_z = game_state.camera_height
    gluLookAt(camera_x, camera_y, camera_z,
                0, 0, CAMERA_LOOK_HEIGHT,
                0, 0, 1)

global_game_state = None
def idle():
    global global_game_state
    current_time = time.time()
    if not hasattr(idle, 'last_time'):
        idle.last_time = current_time
    delta_time = current_time - idle.last_time
    idle.last_time = current_time
    global_game_state.update(delta_time)
    glutPostRedisplay()

def showScreen():
    global global_game_state
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    setup_camera(global_game_state)
    draw_ground_plane(global_game_state)
    draw_tower(global_game_state)
    draw_missed_cube(global_game_state)
    draw_falling_cube(global_game_state)
    draw_hud(global_game_state)
    glutSwapBuffers()

def keyboardListener(key, x, y):
    global global_game_state
    if key == b' ':
        global_game_state.drop_cube()
    elif key == b'r' or key == b'R':
        global_game_state.reset()
        global_game_state.setup_initial_level()
    elif key == b'v' or key == b'V':
        global_game_state.camera_angle = 45
        global_game_state.camera_height = DEFAULT_CAMERA_HEIGHT
        global_game_state.camera_distance = DEFAULT_CAMERA_DISTANCE
    elif key == b'z' or key == b'Z':
        global_game_state.zoom_in()
    elif key == b'x' or key == b'X':
        global_game_state.zoom_out()

def specialKeyListener(key, x, y):
    global global_game_state
    camera_turn_speed = 5
    camera_height_speed = 20
    if key == GLUT_KEY_LEFT:
        global_game_state.camera_angle -= camera_turn_speed
    elif key == GLUT_KEY_RIGHT:
        global_game_state.camera_angle += camera_turn_speed
    elif key == GLUT_KEY_UP:
        global_game_state.camera_height += camera_height_speed
    elif key == GLUT_KEY_DOWN:
        global_game_state.camera_height -= camera_height_speed

def mouseListener(button, state, x, y):
    pass

def main():
    global global_game_state
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"3D Cube Stack Builder")
    global_game_state = GameState()
    global_game_state.setup_initial_level()
    glClearColor(0.1, 0.1, 0.1, 1.0)
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()

# SPACE: Drop the falling cube
# Arrow LEFT/RIGHT: Rotate camera around tower
# Arrow UP/DOWN: Move camera up/down
# Z/X: Zoom in/out
# V: Reset camera to default view
# R: Restart game