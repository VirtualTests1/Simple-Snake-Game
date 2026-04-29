# Program in Python to create a Snake Game 

from tkinter import *
from tkinter import colorchooser, messagebox
import random
import winsound
import os

# Initialising Dimensions of Game 
WIDTH = 500
HEIGHT = 500
SPEED = 200
SPACE_SIZE = 20
BODY_SIZE = 2

# Default Colors
DEFAULT_SNAKE = "#00FF00"
DEFAULT_FOOD = "#FF0000"
DEFAULT_BACKGROUND = "#000000"

# Current Colors
SNAKE_COLOR = DEFAULT_SNAKE
FOOD_COLOR = DEFAULT_FOOD
BACKGROUND_COLOR = DEFAULT_BACKGROUND

# Power-up types
POWERUP_SPEED = "speed"
POWERUP_SLOW = "slow"
POWERUP_INVINCIBLE = "invincible"
POWERUP_WALL_PASS = "wall_pass"

# Power-up colors
POWERUP_COLORS = {
    POWERUP_SPEED: "#00FFFF",      # Cyan
    POWERUP_SLOW: "#FF00FF",       # Magenta
    POWERUP_INVINCIBLE: "#FFD700", # Gold
    POWERUP_WALL_PASS: "#90EE90"   # Light Green
}

# Power-up durations in milliseconds
POWERUP_DURATION = {
    POWERUP_SPEED: 5000,
    POWERUP_SLOW: 5000,
    POWERUP_INVINCIBLE: 3000,
    POWERUP_WALL_PASS: 4000
}

# Power-up spawn chance (percentage)
POWERUP_SPAWN_CHANCE = 15

# Sound files (using system beeps if wav files not available)
EAT_SOUND = None
DEATH_SOUND = None

# Global variables
score = 0
lives = 3
direction = 'down'
base_speed = SPEED
current_speed = SPEED

# Power-up states
active_powerups = {
    POWERUP_SPEED: False,
    POWERUP_SLOW: False,
    POWERUP_INVINCIBLE: False,
    POWERUP_WALL_PASS: False
}

# Class to design the snake 
class Snake: 

    def __init__(self): 
        self.body_size = BODY_SIZE 
        self.coordinates = [] 
        self.squares = [] 

        for i in range(0, BODY_SIZE): 
            self.coordinates.append([0, 0]) 

        for x, y in self.coordinates: 
            square = canvas.create_rectangle( 
                x, y, x + SPACE_SIZE, y + SPACE_SIZE, 
                    fill=SNAKE_COLOR, tag="snake") 
            self.squares.append(square)

    def redraw(self):
        for square in self.squares:
            canvas.delete(square)
        self.squares = []
        for x, y in self.coordinates:
            square = canvas.create_rectangle(
                x, y, x + SPACE_SIZE, y + SPACE_SIZE,
                    fill=SNAKE_COLOR, tag="snake")
            self.squares.append(square)

# Class to design the food 
class Food: 

    def __init__(self): 
        x = random.randint(0, 
                (WIDTH / SPACE_SIZE)-1) * SPACE_SIZE 
        y = random.randint(0, 
                (HEIGHT / SPACE_SIZE) - 1) * SPACE_SIZE 

        self.coordinates = [x, y] 

        canvas.create_oval(x, y, x + SPACE_SIZE, y +
                        SPACE_SIZE, fill=FOOD_COLOR, tag="food")

# Class to design power-ups
class PowerUp:

    def __init__(self, power_type, snake_coords, food_coords):
        self.power_type = power_type
        self.coordinates = self.generate_position(snake_coords, food_coords)
        
        canvas.create_polygon(
            self.coordinates[0] + SPACE_SIZE/2, self.coordinates[1],
            self.coordinates[0] + SPACE_SIZE, self.coordinates[1] + SPACE_SIZE,
            self.coordinates[0], self.coordinates[1] + SPACE_SIZE,
            fill=POWERUP_COLORS[power_type], tag="powerup"
        )

    def generate_position(self, snake_coords, food_coords):
        while True:
            x = random.randint(0, (WIDTH / SPACE_SIZE)-1) * SPACE_SIZE
            y = random.randint(0, (HEIGHT / SPACE_SIZE) - 1) * SPACE_SIZE
            
            pos = [x, y]
            
            if pos not in snake_coords and pos != food_coords:
                return pos

# Function to play eat sound
def play_eat_sound():
    try:
        if EAT_SOUND and os.path.exists(EAT_SOUND):
            winsound.PlaySound(EAT_SOUND, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            winsound.Beep(1000, 100)
    except:
        pass

# Function to play death sound
def play_death_sound():
    try:
        if DEATH_SOUND and os.path.exists(DEATH_SOUND):
            winsound.PlaySound(DEATH_SOUND, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            winsound.Beep(200, 300)
    except:
        pass

# Function to play power-up sound
def play_powerup_sound():
    try:
        winsound.Beep(1500, 200)
    except:
        pass

# Function to activate power-up
def activate_powerup(power_type):
    global current_speed, active_powerups
    
    active_powerups[power_type] = True
    update_status_label()
    play_powerup_sound()
    
    duration = POWERUP_DURATION.get(power_type, 5000)
    
    if power_type == POWERUP_SPEED:
        current_speed = int(base_speed * 0.5)
    elif power_type == POWERUP_SLOW:
        current_speed = int(base_speed * 2)
    
    window.after(duration, lambda: deactivate_powerup(power_type))

# Function to deactivate power-up
def deactivate_powerup(power_type):
    global current_speed, active_powerups
    
    active_powerups[power_type] = False
    update_status_label()
    
    if power_type == POWERUP_SPEED or power_type == POWERUP_SLOW:
        current_speed = base_speed

# Function to update status label
def update_status_label():
    status_text = f"❤️ 生命: {lives}  |  💰 分数: {score}"
    
    active = []
    if active_powerups[POWERUP_SPEED]:
        active.append("⚡加速")
    if active_powerups[POWERUP_SLOW]:
        active.append("🐌减速")
    if active_powerups[POWERUP_INVINCIBLE]:
        active.append("🛡️无敌")
    if active_powerups[POWERUP_WALL_PASS]:
        active.append("🚪穿墙")
    
    if active:
        status_text += "  |  状态: " + " ".join(active)
    
    label.config(text=status_text)

# Function to check the next move of snake 
def next_turn(snake, food, powerup=None): 

    x, y = snake.coordinates[0] 

    if direction == "up": 
        y -= SPACE_SIZE 
    elif direction == "down": 
        y += SPACE_SIZE 
    elif direction == "left": 
        x -= SPACE_SIZE 
    elif direction == "right": 
        x += SPACE_SIZE

    if active_powerups[POWERUP_WALL_PASS]:
        if x < 0:
            x = WIDTH - SPACE_SIZE
        elif x >= WIDTH:
            x = 0
        elif y < 0:
            y = HEIGHT - SPACE_SIZE
        elif y >= HEIGHT:
            y = 0

    snake.coordinates.insert(0, (x, y)) 

    square = canvas.create_rectangle( 
        x, y, x + SPACE_SIZE, 
                y + SPACE_SIZE, fill=SNAKE_COLOR) 

    snake.squares.insert(0, square) 

    if x == food.coordinates[0] and y == food.coordinates[1]: 

        global score 

        score += 1
        
        play_eat_sound()

        update_status_label()

        canvas.delete("food") 

        food = Food()
        
        if random.randint(1, 100) <= POWERUP_SPAWN_CHANCE:
            if powerup:
                canvas.delete("powerup")
            power_types = [POWERUP_SPEED, POWERUP_SLOW, POWERUP_INVINCIBLE, POWERUP_WALL_PASS]
            selected_type = random.choice(power_types)
            powerup = PowerUp(selected_type, snake.coordinates, food.coordinates)

    else: 

        del snake.coordinates[-1] 

        canvas.delete(snake.squares[-1]) 

        del snake.squares[-1]

    if powerup:
        if x == powerup.coordinates[0] and y == powerup.coordinates[1]:
            activate_powerup(powerup.power_type)
            canvas.delete("powerup")
            powerup = None

    if check_collisions(snake):
        if handle_collision():
            game_over()
            return

    window.after(current_speed, next_turn, snake, food, powerup)

# Function to control direction of snake 
def change_direction(new_direction): 

    global direction 

    if new_direction == 'left': 
        if direction != 'right': 
            direction = new_direction 
    elif new_direction == 'right': 
        if direction != 'left': 
            direction = new_direction 
    elif new_direction == 'up': 
        if direction != 'down': 
            direction = new_direction 
    elif new_direction == 'down': 
        if direction != 'up': 
            direction = new_direction

# Function to handle collision with lives
def handle_collision():
    global lives
    
    if active_powerups[POWERUP_INVINCIBLE]:
        return False
    
    play_death_sound()
    lives -= 1
    update_status_label()
    
    if lives <= 0:
        return True
    
    reset_snake_position()
    return False

# Function to reset snake position after losing a life
def reset_snake_position():
    global direction
    
    direction = 'down'
    
    for i in range(len(snake.coordinates)):
        snake.coordinates[i] = [0, i * SPACE_SIZE]
    
    snake.redraw()

# function to check snake's collision and position 
def check_collisions(snake): 

    x, y = snake.coordinates[0] 

    if not active_powerups[POWERUP_WALL_PASS]:
        if x < 0 or x >= WIDTH: 
            return True
        elif y < 0 or y >= HEIGHT: 
            return True

    if not active_powerups[POWERUP_INVINCIBLE]:
        for body_part in snake.coordinates[1:]: 
            if x == body_part[0] and y == body_part[1]: 
                return True

    return False

# Function to control everything 
def game_over(): 

    canvas.delete(ALL) 
    canvas.create_text(canvas.winfo_width()/2, 
                    canvas.winfo_height()/2, 
                    font=('consolas', 50), 
                    text="GAME OVER", fill="red", 
                    tag="gameover")
    canvas.create_text(canvas.winfo_width()/2,
                    canvas.winfo_height()/2 + 60,
                    font=('consolas', 20),
                    text=f"最终分数: {score}", fill="white",
                    tag="gameover")

# Function to choose snake color
def choose_snake_color():
    global SNAKE_COLOR
    color = colorchooser.askcolor(title="选择蛇的颜色", initialcolor=SNAKE_COLOR)
    if color[1]:
        SNAKE_COLOR = color[1]
        snake.redraw()

# Function to choose food color
def choose_food_color():
    global FOOD_COLOR
    color = colorchooser.askcolor(title="选择食物的颜色", initialcolor=FOOD_COLOR)
    if color[1]:
        FOOD_COLOR = color[1]
        canvas.itemconfig("food", fill=FOOD_COLOR)

# Function to choose background color
def choose_background_color():
    global BACKGROUND_COLOR
    color = colorchooser.askcolor(title="选择背景颜色", initialcolor=BACKGROUND_COLOR)
    if color[1]:
        BACKGROUND_COLOR = color[1]
        canvas.config(bg=BACKGROUND_COLOR)

# Function to reset colors to default
def reset_colors():
    global SNAKE_COLOR, FOOD_COLOR, BACKGROUND_COLOR
    SNAKE_COLOR = DEFAULT_SNAKE
    FOOD_COLOR = DEFAULT_FOOD
    BACKGROUND_COLOR = DEFAULT_BACKGROUND
    snake.redraw()
    canvas.itemconfig("food", fill=FOOD_COLOR)
    canvas.config(bg=BACKGROUND_COLOR)

# Function to restart the game
def restart_game():
    global score, lives, direction, current_speed, active_powerups, snake, food
    
    score = 0
    lives = 3
    direction = 'down'
    current_speed = base_speed
    
    for key in active_powerups:
        active_powerups[key] = False
    
    update_status_label()
    
    canvas.delete(ALL)
    
    snake = Snake()
    food = Food()
    
    next_turn(snake, food)

# Giving title to the gaming window 
window = Tk() 
window.title("贪吃蛇游戏 - 增强版")

# Create menu bar
menubar = Menu(window)
window.config(menu=menubar)

# Create Game menu
game_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label="游戏", menu=game_menu)
game_menu.add_command(label="重新开始", command=restart_game)
game_menu.add_separator()
game_menu.add_command(label="退出", command=window.quit)

# Create Settings menu
settings_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label="设置", menu=settings_menu)

# Color submenu
color_menu = Menu(settings_menu, tearoff=0)
settings_menu.add_cascade(label="颜色设置", menu=color_menu)
color_menu.add_command(label="蛇的颜色", command=choose_snake_color)
color_menu.add_command(label="食物颜色", command=choose_food_color)
color_menu.add_command(label="背景颜色", command=choose_background_color)
color_menu.add_separator()
color_menu.add_command(label="恢复默认颜色", command=reset_colors)

# Create Help menu
help_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label="帮助", menu=help_menu)

def show_help():
    help_text = """
    贪吃蛇游戏 - 增强版
    
    操作说明:
    - 使用方向键控制蛇的移动
    - 吃食物获得分数
    - 收集道具获得特殊能力
    
    道具说明:
    - ⚡ 加速 (青色): 移动速度加倍，持续5秒
    - 🐌 减速 (洋红): 移动速度减半，持续5秒
    - 🛡️ 无敌 (金色): 免疫碰撞，持续3秒
    - 🚪 穿墙 (浅绿): 可以穿过墙壁，持续4秒
    
    生命机制:
    - 初始3条生命
    - 碰撞墙壁或自身会扣除1条生命
    - 生命耗尽时游戏结束
    
    祝您游戏愉快!
    """
    messagebox.showinfo("游戏帮助", help_text)

help_menu.add_command(label="游戏帮助", command=show_help)

# Display of Points and Lives
label = Label(window, text="❤️ 生命: 3  |  💰 分数: 0", 
            font=('consolas', 16)) 
label.pack() 

canvas = Canvas(window, bg=BACKGROUND_COLOR, 
                height=HEIGHT, width=WIDTH) 
canvas.pack() 

window.update() 

window_width = window.winfo_width() 
window_height = window.winfo_height() 
screen_width = window.winfo_screenwidth() 
screen_height = window.winfo_screenheight() 

x = int((screen_width/2) - (window_width/2)) 
y = int((screen_height/2) - (window_height/2)) 

window.geometry(f"{window_width}x{window_height}+{x}+{y}") 

window.bind('<Left>', 
            lambda event: change_direction('left')) 
window.bind('<Right>', 
            lambda event: change_direction('right')) 
window.bind('<Up>', 
            lambda event: change_direction('up')) 
window.bind('<Down>', 
            lambda event: change_direction('down'))

snake = Snake() 
food = Food() 

next_turn(snake, food) 

window.mainloop()

# This code is contributed by genius_general (enhanced version)
