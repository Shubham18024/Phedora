from ursina import *
import random

app = Ursina()
window.title = 'PHEDORA - Reinforcement Learning AI'
window.color = color.hex('#0e1116')

# ---------------------------------------------------------
# 1. ENVIRONMENT SETUP
# ---------------------------------------------------------
DirectionalLight(y=2, z=-3, shadows=True, rotation=(45, -45, 45))
AmbientLight(color=color.rgba(150, 150, 150, 0.4))

# UI
ui_episode = Text(text="Episode: 0", position=(-0.85, 0.45), color=color.cyan, scale=1.5)
ui_epsilon = Text(text="Brain (Epsilon): 1.00 (100% Random)", position=(-0.85, 0.38), color=color.yellow, scale=1.2)
ui_reward = Text(text="Last Reward: 0", position=(-0.85, 0.33), color=color.white, scale=1.2)
Text(text="Watch the AI learn through Trial & Error!", position=(0, -0.45), origin=(0, 0), color=color.white, scale=1.5)

camera.position = (0, 0, -45)

# ---------------------------------------------------------
# 2. GENERATE THE WALL & HOLE
# ---------------------------------------------------------
grid_x_limit = 10
grid_y_limit = 6

# Pick a random hole location for this training session
hole_x = random.randint(-8, 8)
hole_y = random.randint(-4, 4)

wall = Entity(position=(0, 0, 0))
for x in range(-grid_x_limit-2, grid_x_limit+3):
    for y in range(-grid_y_limit-2, grid_y_limit+3):
        if x == hole_x and y == hole_y:
            continue # The hole!
        # Draw wall blocks
        Entity(parent=wall, model='cube', position=(x, y, 0), scale=(0.95, 0.95, 0.4), color=color.hex('#192b3a'))

# ---------------------------------------------------------
# 3. THE BIRD
# ---------------------------------------------------------
bird_start = (0, 0) # Start exactly in the center
bird = Entity(position=(bird_start[0], bird_start[1], -1), scale=0.4, color=color.hex('#00e676'), model='sphere')

# ---------------------------------------------------------
# 4. THE AI BRAIN (Q-LEARNING SETUP)
# ---------------------------------------------------------
# Q-Table: Stores the "score" of every possible action in every possible coordinate
Q_table = {}
print("=============================================================================")
print("Q-Table Initialized. Ready to learn!")
print(f"Hole is at: ({hole_x}, {hole_y})") # For debugging purposes
print("=============================================================================")
actions = [(0, 1), (0, -1), (-1, 0), (1, 0)] # Up, Down, Left, Right

# AI Hyperparameters
alpha = 0.1       # Learning Rate: How fast it updates its brain
gamma = 0.9       # Discount Factor: How much it cares about long-term vs short-term rewards
epsilon = 1.0     # Exploration Rate: Starts at 100% random movement
epsilon_min = 0.05
epsilon_decay = 0.98 

# Training Variables
episode = 1
total_reward = 0
state = bird_start
is_animating = False

def get_q(s, a):
    return Q_table.get((s, a), 0.0)

def choose_action(s):
    # Epsilon-Greedy Strategy: Sometimes act random to explore, otherwise use the brain
    if random.uniform(0, 1) < epsilon:
        return random.choice(actions) # Random flailing
    else:
        # Exploit the brain: Pick the action with the highest Q-value score
        best_action = max(actions, key=lambda a: get_q(s, a))
        return best_action

# Timer to control how fast the simulation runs
move_timer = 0
move_delay = 0.02 # Fast speed so we can watch it train quickly

def update():
    global state, episode, total_reward, epsilon, is_animating, move_timer
    
    if is_animating:
        return # Pause AI thinking while success/crash animation plays

    move_timer += time.dt
    if move_timer < move_delay:
        return
    move_timer = 0

    # 1. AI SENSES & DECIDES
    action = choose_action(state)
    new_state = (state[0] + action[0], state[1] + action[1])
    
    reward = 0
    done = False
    
    # 2. ENVIRONMENT REACTS (Rewards / Punishments)
    if new_state == (hole_x, hole_y):
        reward = 100 # JACKPOT! Found the hole
        done = True
        bird.color = color.cyan
        bird.animate_position((new_state[0], new_state[1], 5), duration=0.5) # Fly through!
        
    elif abs(new_state[0]) > grid_x_limit or abs(new_state[1]) > grid_y_limit:
        reward = -50 # CRASH! Out of bounds
        done = True
        bird.color = color.red # Flash red for pain
        
    else:
        reward = -1 # Standard step penalty (encourages finding the shortest path)
        bird.position = (new_state[0], new_state[1], -1)

    # 3. THE BRAIN LEARNS (Q-Learning Math Equation)
    # It updates the score of the move it just made based on what happened
    max_future_q = max([get_q(new_state, a) for a in actions])
    current_q = get_q(state, action)
    
    # The actual Bellman Equation that drives modern AI:
    Q_table[(state, action)] = current_q + alpha * (reward + gamma * max_future_q - current_q)

    # 4. PREPARE FOR NEXT STEP
    state = new_state
    total_reward += reward

    if done:
        is_animating = True
        invoke(reset_episode, delay=0.5) # Wait half a second, then reset

def reset_episode():
    global state, episode, total_reward, epsilon, is_animating
    
    # Update UI
    ui_episode.text = f"Episode: {episode}"
    ui_epsilon.text = f"Brain (Epsilon): {epsilon:.2f} ({int(epsilon*100)}% Random)"
    ui_reward.text = f"Last Reward: {total_reward}"
    
    # Reset Environment
    state = bird_start
    bird.position = (bird_start[0], bird_start[1], -1)
    bird.color = color.hex('#00e676')
    
    # Decay Epsilon (Slowly become less random and more intelligent)
    epsilon = max(epsilon_min, epsilon * epsilon_decay)
    
    episode += 1
    total_reward = 0
    is_animating = False
    print("=============================================================================")
    print(Q_table) # For debugging purposes

app.run()