from ursina import *
import math
import random

app = Ursina()
window.title = 'PHEDORA - Collision AI & Telemetry'
window.color = color.hex('#0e1116')

# ---------------------------------------------------------
# 1. LIGHTING & SCENE SETUP
# ---------------------------------------------------------
DirectionalLight(y=2, z=-3, shadows=True, rotation=(45, -45, 45))
AmbientLight(color=color.rgba(150, 150, 150, 0.4))

# UI Instructions & Telemetry
Text(text="Right-Click + Drag: Smooth Orbit | Scroll: Smooth Zoom", position=(-0.85, 0.45), color=color.hex('#4dd0e1'), scale=1.1)
Text(text="[H] Generate New Hole | [SPACE] Launch Bird", position=(-0.85, 0.38), color=color.hex('#ffeb3b'), scale=1.1)

status_text = Text(text="STATUS: WAITING ON SIDE A (Press Space / H)", position=(0, -0.45), origin=(0, 0), color=color.white, scale=1.5)

# Live Coordinates UI
coord_text = Text(text="BIRD XYZ\nX: 0.00\nY: 0.00\nZ: 0.00", position=(0.65, 0.45), color=color.hex('#00e676'), scale=1.2)

# ---------------------------------------------------------
# 2. PROPER ZOOM & SMOOTH CAMERA
# ---------------------------------------------------------
camera_pivot = Entity(position=(0, 0, 0))
camera.parent = camera_pivot
camera.position = (0, 0, -50) 

cam_target_rot_x = 15
cam_target_rot_y = -30
cam_target_zoom = -50 

# ---------------------------------------------------------
# 3. THE BOX (ROOM)
# ---------------------------------------------------------
room_color = color.hex('#151921')
Entity(model='cube', scale=(50, 1, 80), position=(0, -15, 0), color=room_color) 
Entity(model='cube', scale=(50, 1, 80), position=(0, 15, 0), color=room_color)  
Entity(model='cube', scale=(1, 30, 80), position=(-25, 0, 0), color=room_color) 
Entity(model='cube', scale=(1, 30, 80), position=(25, 0, 0), color=room_color)  

# ---------------------------------------------------------
# 4. RANDOM HOLE GENERATOR & WALL
# ---------------------------------------------------------
wall = Entity(position=(0, 0, 0))
cubes = {}
hole_cells = set()
hole_x, hole_y = 0, 0

for x in range(-24, 25):
    for y in range(-14, 15):
        c_front = Entity(parent=wall, model='cube', position=(x, y, -0.2), scale=(0.95, 0.95, 0.4), color=color.hex('#192b3a'))
        c_back = Entity(parent=wall, model='cube', position=(x, y, 0.2), scale=(0.95, 0.95, 0.4), color=color.hex('#361c24'))
        cubes[(x, y)] = (c_front, c_back)

def generate_random_hole():
    global hole_cells, hole_x, hole_y
    hole_cells.clear()
    
    current = (random.randint(-12, 12), random.randint(-6, 6))
    hole_cells.add(current)
    
    for _ in range(25):
        dx, dy = random.choice([(0,1), (0,-1), (1,0), (-1,0), (1,1), (-1,-1)])
        current = (current[0] + dx, current[1] + dy)
        hole_cells.add(current)
        
    hole_x = sum(c[0] for c in hole_cells) / len(hole_cells)
    hole_y = sum(c[1] for c in hole_cells) / len(hole_cells)
    
    for (x, y), (c_front, c_back) in cubes.items():
        if (x, y) in hole_cells:
            c_front.enabled, c_back.enabled = False, False
        else:
            c_front.enabled, c_back.enabled = True, True

generate_random_hole()

def check_clearance(hx, hy):
    """Checks if the hole is wide enough for the bird's wingspan (3 blocks wide)."""
    cx, cy = round(hx), round(hy)
    # The bird needs the center block and the blocks immediately left and right to be empty
    required_space = {(cx, cy), (cx-1, cy), (cx+1, cy)}
    return required_space.issubset(hole_cells)

# ---------------------------------------------------------
# 5. THE BIRD
# ---------------------------------------------------------
bird_start_A = Vec3(0, 5, -35)
bird_start_B = Vec3(0, 5, 35)

bird = Entity(position=bird_start_A, scale=0.35)

bird_base_color = color.hex('#00e676')
body = Entity(parent=bird, model='cube', scale=(1, 0.8, 2.5), color=bird_base_color)
beak = Entity(parent=bird, model='cone', scale=(0.8, 0.8, 1.5), position=(0, 0, 1.5), rotation_x=90, color=color.orange)
wing_L = Entity(parent=bird, model='cube', scale=(2.5, 0.1, 1), position=(-1.5, 0.2, 0), color=color.hex('#69f0ae'))
wing_R = Entity(parent=bird, model='cube', scale=(2.5, 0.1, 1), position=(1.5, 0.2, 0), color=color.hex('#69f0ae'))

rotation_target = Entity(model=None)

# ---------------------------------------------------------
# 6. AI WAYPOINT SYSTEM & STATE MACHINE
# ---------------------------------------------------------
state = 'waiting_A' 
speed = 20
will_crash = False

def input(key):
    global state, cam_target_zoom, will_crash
    
    if key == 'h' and state in ['waiting_A', 'waiting_B']:
        generate_random_hole()
        status_text.text = f"STATUS: WAITING ON SIDE {'A' if state=='waiting_A' else 'B'} (Press Space to Launch)"
        status_text.color = color.white
        body.color = bird_base_color # Reset color in case it was red
        
    if key == 'space':
        if state == 'waiting_A':
            will_crash = not check_clearance(hole_x, hole_y)
            state = 'align_A'
            status_text.text = "STATUS: FLYING TO SIDE B"
            status_text.color = bird_base_color
            
        elif state == 'waiting_B':
            will_crash = not check_clearance(hole_x, hole_y)
            state = 'align_B'
            status_text.text = "STATUS: FLYING TO SIDE A"
            status_text.color = bird_base_color
            
    if key == 'scroll up': cam_target_zoom += 8
    if key == 'scroll down': cam_target_zoom -= 8
    
    if key == 'escape': application.quit()

def update():
    global state, cam_target_rot_x, cam_target_rot_y, cam_target_zoom
    
    # -----------------------------------------------------
    # LIVE TELEMETRY UPDATE
    # -----------------------------------------------------
    coord_text.text = f"BIRD XYZ\nX: {bird.x:.2f}\nY: {bird.y:.2f}\nZ: {bird.z:.2f}"

    # -----------------------------------------------------
    # CAMERA LOGIC
    # -----------------------------------------------------
    if held_keys['right mouse']:
        cam_target_rot_y += mouse.velocity[0] * 200
        cam_target_rot_x -= mouse.velocity[1] * 200
        cam_target_rot_x = clamp(cam_target_rot_x, -85, 85) 
        
    cam_target_zoom = clamp(cam_target_zoom, -150, -5)
    
    camera_pivot.rotation_y = lerp(camera_pivot.rotation_y, cam_target_rot_y, 8 * time.dt)
    camera_pivot.rotation_x = lerp(camera_pivot.rotation_x, cam_target_rot_x, 8 * time.dt)
    camera.z = lerp(camera.z, cam_target_zoom, 8 * time.dt)

    # -----------------------------------------------------
    # BIRD AI LOGIC
    # -----------------------------------------------------
    target_pos = bird.position
    
    # --- Waiting States ---
    if state == 'waiting_A':
        bird.position = lerp(bird.position, bird_start_A + Vec3(0, math.sin(time.time()*2)*0.5, 0), 3 * time.dt)
        bird.rotation = lerp(bird.rotation, (0, 0, 0), 3 * time.dt)
        return
        
    elif state == 'waiting_B':
        bird.position = lerp(bird.position, bird_start_B + Vec3(0, math.sin(time.time()*2)*0.5, 0), 3 * time.dt)
        bird.rotation = lerp(bird.rotation, (0, 180, 0), 3 * time.dt) # Face the wall
        return
        
    # --- Flying from A to B ---
    elif state == 'align_A':
        target_pos = Vec3(hole_x, hole_y, -5)
        if bird.z > -6: state = 'cross_A'
            
    elif state == 'cross_A':
        if will_crash and bird.z > -1.5: # Too close to the wall!
            state = 'retreat_A'
            body.color = color.red
            status_text.text = "OUCH! Hole too small! (Press H to change)"
            status_text.color = color.red
        else:
            target_pos = Vec3(hole_x, hole_y, 5) 
            if bird.z > 4: state = 'fly_B'
            
    elif state == 'fly_B':
        target_pos = bird_start_B 
        if bird.z > 33: 
            state = 'waiting_B'
            status_text.text = "STATUS: WAITING ON SIDE B (Press Space / H)"
            status_text.color = color.white
            
    # --- Retreating to A (Crash) ---
    elif state == 'retreat_A':
        target_pos = bird_start_A
        if bird.z < -33:
            state = 'waiting_A'
            
    # --- Flying from B to A ---
    elif state == 'align_B':
        target_pos = Vec3(hole_x, hole_y, 5)
        if bird.z < 6: state = 'cross_B'
            
    elif state == 'cross_B':
        if will_crash and bird.z < 1.5: # Too close to the wall!
            state = 'retreat_B'
            body.color = color.red
            status_text.text = "OUCH! Hole too small! (Press H to change)"
            status_text.color = color.red
        else:
            target_pos = Vec3(hole_x, hole_y, -5)
            if bird.z < -4: state = 'fly_A'
            
    elif state == 'fly_A':
        target_pos = bird_start_A 
        if bird.z < -33: 
            state = 'waiting_A'
            status_text.text = "STATUS: WAITING ON SIDE A (Press Space / H)"
            status_text.color = color.white
            
    # --- Retreating to B (Crash) ---
    elif state == 'retreat_B':
        target_pos = bird_start_B
        if bird.z > 33:
            state = 'waiting_B'

    # --- Movement Mechanics ---
    direction = (target_pos - bird.position).normalized()
    bird.position += direction * speed * time.dt
    
    wing_L.rotation_z = math.sin(time.time() * 35) * 35
    wing_R.rotation_z = math.sin(time.time() * 35) * -35

    rotation_target.position = bird.position
    rotation_target.look_at(target_pos)
    
    turn_amount = (target_pos.x - bird.x)
    z_dir = 1 if (state in ['align_A', 'cross_A', 'fly_B', 'retreat_A']) else -1
    target_roll = turn_amount * -4 * z_dir

    bird.rotation = lerp(bird.rotation, rotation_target.rotation, 6 * time.dt)
    bird.rotation_z = lerp(bird.rotation_z, target_roll, 6 * time.dt)

app.run()