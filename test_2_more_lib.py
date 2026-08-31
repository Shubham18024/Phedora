import gymnasium as gym
import numpy as np
from gymnasium import spaces
from stable_baselines3 import PPO
from ursina import *


# =====================================================================
# PART 1: THE PURE MATH ENVIRONMENT (GYMNASIUM)
# =====================================================================
class BirdEnv(gym.Env):
    """A standard Gym environment for Deep Reinforcement Learning."""
    def __init__(self):
        super().__init__()
        # Actions: 0: Up, 1: Down, 2: Left, 3: Right
        self.action_space = spaces.Discrete(4)
        
        # Observation: The X and Y distance to the hole.
        # By giving the AI relative distance instead of exact coordinates, 
        # it learns a generalized rule ("fly towards the gap") rather than memorizing a grid.
        self.observation_space = spaces.Box(low=-20, high=20, shape=(2,), dtype=np.float32)
        self.grid_size = 10
        self.reset()

    def reset(self, seed=None, options=None):
        self.bird_pos = np.array([0, 0])
        # Randomize the hole position every time it resets
        self.hole_pos = np.array([np.random.randint(-8, 8), np.random.randint(-4, 4)])
        return self._get_obs(), {}

    def _get_obs(self):
        # The AI only "sees" the distance to the hole
        return (self.hole_pos - self.bird_pos).astype(np.float32)

    def step(self, action):
        # Move the bird based on the Neural Network's chosen action
        if action == 0: self.bird_pos[1] += 1   # Up
        elif action == 1: self.bird_pos[1] -= 1 # Down
        elif action == 2: self.bird_pos[0] -= 1 # Left
        elif action == 3: self.bird_pos[0] += 1 # Right

        obs = self._get_obs()
        reward = -1.0 # Standard penalty: -1 for every step (encourages speed)
        done = False

        # Collision & Success Logic
        if np.array_equal(self.bird_pos, self.hole_pos):
            reward = 100.0 # JACKPOT!
            done = True
        elif abs(self.bird_pos[0]) > self.grid_size or abs(self.bird_pos[1]) > self.grid_size:
            reward = -50.0 # CRASH! Out of bounds
            done = True

        return obs, reward, done, False, {}


# =====================================================================
# PART 2: TRAINING THE NEURAL NETWORK (STABLE BASELINES 3)
# =====================================================================
print("Initializing Neural Network Environment...")
env = BirdEnv()

# We use PPO (Proximal Policy Optimization)
# MlpPolicy means it uses a standard Multi-Layer Perceptron Neural Network
model = PPO("MlpPolicy", env, verbose=0, learning_rate=0.001)

print("Training the AI in the background... (This takes about 5-10 seconds)")
# Train for 15,000 steps. Because there are no 3D graphics slowing it down, this is nearly instant!
model.learn(total_timesteps=15000) 
print("Training Complete! Launching 3D Animation...")


# =====================================================================
# PART 3: THE 3D ANIMATION (URSINA)
# =====================================================================
app = Ursina()
window.title = 'PHEDORA - Deep RL Neural Network AI'
window.color = color.hex('#0e1116')

DirectionalLight(y=2, z=-3, shadows=True, rotation=(45, -45, 45))
AmbientLight(color=color.rgba(150, 150, 150, 0.4))
camera.position = (0, 0, -45)

Text(text="DEEP RL AI (PPO) IN CONTROL", position=(0, 0.45), origin=(0, 0), color=color.cyan, scale=1.5)
Text(text="The Neural Network is predicting the best path in real-time.", position=(0, -0.45), origin=(0, 0), color=color.white)

# Set up the physical world using the Gym Environment's state
wall = Entity(position=(0, 0, 0))
cubes = []

def build_wall():
    for c in cubes: destroy(c)
    cubes.clear()
    for x in range(-env.grid_size-2, env.grid_size+3):
        for y in range(-env.grid_size+2, env.grid_size-1):
            if x == env.hole_pos[0] and y == env.hole_pos[1]:
                continue
            c = Entity(parent=wall, model='cube', position=(x, y, 0), scale=(0.95, 0.95, 0.4), color=color.hex('#192b3a'))
            cubes.append(c)

obs, _ = env.reset()
build_wall()

bird = Entity(position=(env.bird_pos[0], env.bird_pos[1], -1), scale=0.4, color=color.hex('#00e676'), model='sphere')

# Animation timers
move_timer = 0
is_animating = False

def update():
    global obs, move_timer, is_animating
    
    if is_animating: return

    move_timer += time.dt
    if move_timer < 0.15: # Controls how fast the bird moves on screen so you can watch it think
        return
    move_timer = 0

    # 1. The Neural Network looks at the observation and predicts the best action
    action, _states = model.predict(obs, deterministic=True)
    
    # 2. We step the mathematical environment forward
    obs, reward, done, truncated, info = env.step(action)
    
    # 3. We smoothly animate the bird moving to the new math coordinate
    bird.animate_position((env.bird_pos[0], env.bird_pos[1], -1), duration=0.1)
    
    if done:
        is_animating = True
        if reward > 50:
            bird.color = color.cyan
            bird.animate_position((env.bird_pos[0], env.bird_pos[1], 5), duration=0.5) # Fly through!
        else:
            bird.color = color.red # Crash
            
        invoke(reset_sim, delay=1.0)

def reset_sim():
    global obs, is_animating
    obs, _ = env.reset()
    build_wall()
    bird.position = (env.bird_pos[0], env.bird_pos[1], -1)
    bird.color = color.hex('#00e676')
    is_animating = False

app.run()