# Program in Python to create a Snake Game 

from tkinter import *
from tkinter import colorchooser, messagebox, ttk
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

# Global game state
class GameState:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.score = 0
        self.lives = 3
        self.direction = 'down'
        self.base_speed = SPEED
        self.current_speed = SPEED
        self.is_paused = False
        self.is_game_over = False
        self.is_started = True
        self.active_powerups = {
            POWERUP_SPEED: False,
            POWERUP_SLOW: False,
            POWERUP_INVINCIBLE: False,
            POWERUP_WALL_PASS: False
        }
        self.pending_powerups = {}

game_state = GameState()

# Global variables for game objects
snake = None
food = None
current_powerup = None
after_id = None

# Class to design the snake 
class Snake: 
    def __init__(self, canvas): 
        self.canvas = canvas
        self.body_size = BODY_SIZE 
        self.coordinates = [] 
        self.squares = [] 

        for i in range(0, BODY_SIZE): 
            self.coordinates.append([0, i * SPACE_SIZE]) 

        for x, y in self.coordinates: 
            square = self.canvas.create_rectangle( 
                x, y, x + SPACE_SIZE, y + SPACE_SIZE, 
                    fill=SNAKE_COLOR, tag="snake") 
            self.squares.append(square)

    def reset_position(self):
        self.coordinates = []
        for i in range(len(self.squares)):
            self.canvas.delete(self.squares[i])
        self.squares = []
        
        for i in range(0, BODY_SIZE): 
            self.coordinates.append([0, i * SPACE_SIZE]) 

        for x, y in self.coordinates: 
            square = self.canvas.create_rectangle( 
                x, y, x + SPACE_SIZE, y + SPACE_SIZE, 
                    fill=SNAKE_COLOR, tag="snake") 
            self.squares.append(square)

    def redraw(self):
        for square in self.squares:
            self.canvas.delete(square)
        self.squares = []
        for x, y in self.coordinates:
            square = self.canvas.create_rectangle(
                x, y, x + SPACE_SIZE, y + SPACE_SIZE,
                    fill=SNAKE_COLOR, tag="snake")
            self.squares.append(square)

# Class to design the food 
class Food: 
    def __init__(self, canvas, snake_coords): 
        self.canvas = canvas
        self.coordinates = self.generate_position(snake_coords)
        self.canvas.create_oval(self.coordinates[0], self.coordinates[1], 
                                 self.coordinates[0] + SPACE_SIZE, self.coordinates[1] + SPACE_SIZE, 
                                 fill=FOOD_COLOR, tag="food")

    def generate_position(self, snake_coords):
        while True:
            x = random.randint(0, (WIDTH // SPACE_SIZE) - 1) * SPACE_SIZE
            y = random.randint(0, (HEIGHT // SPACE_SIZE) - 1) * SPACE_SIZE
            
            pos = [x, y]
            collision = False
            for coord in snake_coords:
                if coord[0] == pos[0] and coord[1] == pos[1]:
                    collision = True
                    break
            
            if not collision:
                return pos

# Class to design power-ups
class PowerUp:
    def __init__(self, canvas, power_type, snake_coords, food_coords):
        self.canvas = canvas
        self.power_type = power_type
        self.coordinates = self.generate_position(snake_coords, food_coords)
        
        self.canvas.create_polygon(
            self.coordinates[0] + SPACE_SIZE/2, self.coordinates[1],
            self.coordinates[0] + SPACE_SIZE, self.coordinates[1] + SPACE_SIZE,
            self.coordinates[0], self.coordinates[1] + SPACE_SIZE,
            fill=POWERUP_COLORS[power_type], tag="powerup"
        )

    def generate_position(self, snake_coords, food_coords):
        while True:
            x = random.randint(0, (WIDTH // SPACE_SIZE) - 1) * SPACE_SIZE
            y = random.randint(0, (HEIGHT // SPACE_SIZE) - 1) * SPACE_SIZE
            
            pos = [x, y]
            
            collision = False
            for coord in snake_coords:
                if coord[0] == pos[0] and coord[1] == pos[1]:
                    collision = True
                    break
            
            if not collision and pos != food_coords:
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
    global game_state
    
    game_state.active_powerups[power_type] = True
    update_status_label()
    play_powerup_sound()
    
    duration = POWERUP_DURATION.get(power_type, 5000)
    
    if power_type == POWERUP_SPEED:
        game_state.current_speed = int(game_state.base_speed * 0.5)
    elif power_type == POWERUP_SLOW:
        game_state.current_speed = int(game_state.base_speed * 2)
    
    if power_type in game_state.pending_powerups:
        window.after_cancel(game_state.pending_powerups[power_type])
    
    game_state.pending_powerups[power_type] = window.after(duration, lambda: deactivate_powerup(power_type))

# Function to deactivate power-up
def deactivate_powerup(power_type):
    global game_state
    
    game_state.active_powerups[power_type] = False
    if power_type in game_state.pending_powerups:
        del game_state.pending_powerups[power_type]
    update_status_label()
    
    if power_type == POWERUP_SPEED or power_type == POWERUP_SLOW:
        game_state.current_speed = game_state.base_speed

# Function to update status label
def update_status_label():
    global game_state
    
    hearts = "❤️" * game_state.lives + "🖤" * (3 - game_state.lives)
    status_text = f"生命: {hearts} ({game_state.lives}/3)  |  分数: {game_state.score}"
    
    active = []
    if game_state.active_powerups[POWERUP_SPEED]:
        active.append("⚡加速")
    if game_state.active_powerups[POWERUP_SLOW]:
        active.append("🐌减速")
    if game_state.active_powerups[POWERUP_INVINCIBLE]:
        active.append("🛡️无敌")
    if game_state.active_powerups[POWERUP_WALL_PASS]:
        active.append("🚪穿墙")
    
    if active:
        status_text += "  |  状态: " + " ".join(active)
    
    if game_state.is_paused:
        status_text += "  |  ⏸️ 已暂停"
    
    status_label.config(text=status_text)

# Function to check the next move of snake 
def next_turn(): 
    global snake, food, current_powerup, after_id, game_state
    
    if game_state.is_paused or game_state.is_game_over:
        after_id = window.after(game_state.current_speed, next_turn)
        return

    x, y = snake.coordinates[0] 

    if game_state.direction == "up": 
        y -= SPACE_SIZE 
    elif game_state.direction == "down": 
        y += SPACE_SIZE 
    elif game_state.direction == "left": 
        x -= SPACE_SIZE 
    elif game_state.direction == "right": 
        x += SPACE_SIZE

    if game_state.active_powerups[POWERUP_WALL_PASS]:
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
        game_state.score += 1
        play_eat_sound()
        update_status_label()

        canvas.delete("food") 
        food = Food(canvas, snake.coordinates)
        
        if random.randint(1, 100) <= POWERUP_SPAWN_CHANCE:
            if current_powerup:
                canvas.delete("powerup")
                current_powerup = None
            power_types = [POWERUP_SPEED, POWERUP_SLOW, POWERUP_INVINCIBLE, POWERUP_WALL_PASS]
            selected_type = random.choice(power_types)
            current_powerup = PowerUp(canvas, selected_type, snake.coordinates, food.coordinates)

    else: 
        del snake.coordinates[-1] 
        canvas.delete(snake.squares[-1]) 
        del snake.squares[-1]

    if current_powerup:
        if x == current_powerup.coordinates[0] and y == current_powerup.coordinates[1]:
            activate_powerup(current_powerup.power_type)
            canvas.delete("powerup")
            current_powerup = None

    if check_collisions(snake):
        if handle_collision():
            game_over()
            return

    after_id = window.after(game_state.current_speed, next_turn)

# Function to control direction of snake 
def change_direction(new_direction): 
    global game_state
    
    if game_state.is_paused or game_state.is_game_over:
        return

    if new_direction == 'left': 
        if game_state.direction != 'right': 
            game_state.direction = new_direction 
    elif new_direction == 'right': 
        if game_state.direction != 'left': 
            game_state.direction = new_direction 
    elif new_direction == 'up': 
        if game_state.direction != 'down': 
            game_state.direction = new_direction 
    elif new_direction == 'down': 
        if game_state.direction != 'up': 
            game_state.direction = new_direction

# Function to handle collision with lives
def handle_collision():
    global game_state, snake
    
    if game_state.active_powerups[POWERUP_INVINCIBLE]:
        return False
    
    play_death_sound()
    game_state.lives -= 1
    update_status_label()
    
    if game_state.lives <= 0:
        return True
    
    snake.reset_position()
    game_state.direction = 'down'
    
    return False

# function to check snake's collision and position 
def check_collisions(snake_obj): 
    global game_state

    x, y = snake_obj.coordinates[0] 

    if not game_state.active_powerups[POWERUP_WALL_PASS]:
        if x < 0 or x >= WIDTH: 
            return True
        elif y < 0 or y >= HEIGHT: 
            return True

    if not game_state.active_powerups[POWERUP_INVINCIBLE]:
        for body_part in snake_obj.coordinates[1:]: 
            if x == body_part[0] and y == body_part[1]: 
                return True

    return False

# Function to control everything 
def game_over(): 
    global game_state, after_id
    
    game_state.is_game_over = True
    
    if after_id:
        window.after_cancel(after_id)
        after_id = None
    
    canvas.delete(ALL) 
    canvas.create_text(canvas.winfo_width()/2, 
                    canvas.winfo_height()/2 - 40, 
                    font=('consolas', 50), 
                    text="GAME OVER", fill="red", 
                    tag="gameover")
    canvas.create_text(canvas.winfo_width()/2,
                    canvas.winfo_height()/2 + 20,
                    font=('consolas', 20),
                    text=f"最终分数: {game_state.score}", fill="white",
                    tag="gameover")
    canvas.create_text(canvas.winfo_width()/2,
                    canvas.winfo_height()/2 + 60,
                    font=('consolas', 14),
                    text="点击工具栏「重新开始」或按 F2 键重新开始", fill="gray",
                    tag="gameover")
    
    pause_btn.config(state=DISABLED)

# Function to toggle pause
def toggle_pause():
    global game_state
    
    if game_state.is_game_over:
        return
    
    game_state.is_paused = not game_state.is_paused
    
    if game_state.is_paused:
        pause_btn.config(text="▶ 继续")
        canvas.create_text(canvas.winfo_width()/2,
                          canvas.winfo_height()/2,
                          font=('consolas', 30),
                          text="游戏暂停", fill="yellow",
                          tag="paused")
    else:
        pause_btn.config(text="⏸ 暂停")
        canvas.delete("paused")
    
    update_status_label()

# Function to choose snake color
def choose_snake_color():
    global SNAKE_COLOR, snake
    color = colorchooser.askcolor(title="选择蛇的颜色", initialcolor=SNAKE_COLOR)
    if color[1]:
        SNAKE_COLOR = color[1]
        if snake:
            snake.redraw()
        update_color_buttons()

# Function to choose food color
def choose_food_color():
    global FOOD_COLOR
    color = colorchooser.askcolor(title="选择食物的颜色", initialcolor=FOOD_COLOR)
    if color[1]:
        FOOD_COLOR = color[1]
        canvas.itemconfig("food", fill=FOOD_COLOR)
        update_color_buttons()

# Function to choose background color
def choose_background_color():
    global BACKGROUND_COLOR
    color = colorchooser.askcolor(title="选择背景颜色", initialcolor=BACKGROUND_COLOR)
    if color[1]:
        BACKGROUND_COLOR = color[1]
        canvas.config(bg=BACKGROUND_COLOR)
        update_color_buttons()

# Function to update color button displays
def update_color_buttons():
    snake_color_btn.config(bg=SNAKE_COLOR)
    food_color_btn.config(bg=FOOD_COLOR)
    bg_color_btn.config(bg=BACKGROUND_COLOR)

# Function to reset colors to default
def reset_colors():
    global SNAKE_COLOR, FOOD_COLOR, BACKGROUND_COLOR, snake
    SNAKE_COLOR = DEFAULT_SNAKE
    FOOD_COLOR = DEFAULT_FOOD
    BACKGROUND_COLOR = DEFAULT_BACKGROUND
    if snake:
        snake.redraw()
    canvas.itemconfig("food", fill=FOOD_COLOR)
    canvas.config(bg=BACKGROUND_COLOR)
    update_color_buttons()

# Function to restart the game
def restart_game():
    global snake, food, current_powerup, after_id, game_state
    
    if after_id:
        window.after_cancel(after_id)
        after_id = None
    
    for power_type in list(game_state.pending_powerups.keys()):
        try:
            window.after_cancel(game_state.pending_powerups[power_type])
        except:
            pass
        del game_state.pending_powerups[power_type]
    
    game_state.reset()
    
    canvas.delete(ALL)
    
    snake = Snake(canvas)
    food = Food(canvas, snake.coordinates)
    current_powerup = None
    
    update_status_label()
    pause_btn.config(text="⏸ 暂停", state=NORMAL)
    
    after_id = window.after(game_state.current_speed, next_turn)

# Function to show help
def show_help():
    help_text = """
    贪吃蛇游戏 - 增强版 v2.0
    
    🎮 操作说明:
    • 方向键 (← ↑ → ↓): 控制蛇的移动
    • 空格键或F1: 暂停/继续游戏
    • F2: 重新开始游戏
    • F3: 显示游戏帮助
    
    🍎 游戏规则:
    • 吃食物获得分数，蛇身会变长
    • 每吃一个食物有 15% 概率生成道具
    • 初始 3 条生命，碰撞墙壁或自身扣除 1 条生命
    • 生命耗尽时游戏结束
    
    ⭐ 道具说明:
    • ⚡ 加速 (青色三角形): 移动速度加倍，持续 5 秒
    • 🐌 减速 (洋红三角形): 移动速度减半，持续 5 秒
    • 🛡️ 无敌 (金色三角形): 免疫所有碰撞，持续 3 秒
    • 🚪 穿墙 (浅绿三角形): 可以穿过墙壁从另一边出现，持续 4 秒
    
    🎨 自定义设置:
    • 可通过工具栏按钮自定义蛇、食物、背景颜色
    
    祝您游戏愉快!
    """
    messagebox.showinfo("游戏帮助", help_text)

# Giving title to the gaming window 
window = Tk() 
window.title("贪吃蛇游戏 - 增强版 v2.0")
window.resizable(False, False)

# Create menu bar
menubar = Menu(window)
window.config(menu=menubar)

# Create Game menu
game_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label="游戏(&G)", menu=game_menu)
game_menu.add_command(label="重新开始\tF2", command=restart_game, accelerator="F2")
game_menu.add_command(label="暂停/继续\tF1", command=toggle_pause, accelerator="F1")
game_menu.add_separator()
game_menu.add_command(label="退出\tAlt+F4", command=window.quit)

# Create Settings menu
settings_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label="设置(&S)", menu=settings_menu)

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
menubar.add_cascade(label="帮助(&H)", menu=help_menu)
help_menu.add_command(label="游戏帮助\tF3", command=show_help, accelerator="F3")

# Create toolbar frame
toolbar_frame = Frame(window, bg="#2c3e50", height=40)
toolbar_frame.pack(fill=X, padx=0, pady=0)
toolbar_frame.pack_propagate(False)

# Toolbar style
button_style = {
    'font': ('Microsoft YaHei UI', 9),
    'bg': '#34495e',
    'fg': 'white',
    'activebackground': '#2980b9',
    'activeforeground': 'white',
    'relief': FLAT,
    'padx': 10,
    'pady': 5,
    'cursor': 'hand2'
}

color_button_style = {
    'font': ('Microsoft YaHei UI', 9),
    'relief': RAISED,
    'padx': 5,
    'pady': 2,
    'cursor': 'hand2',
    'width': 6
}

# Toolbar buttons
restart_btn = Button(toolbar_frame, text="🔄 重新开始", command=restart_game, **button_style)
restart_btn.pack(side=LEFT, padx=5, pady=5)

pause_btn = Button(toolbar_frame, text="⏸ 暂停", command=toggle_pause, **button_style)
pause_btn.pack(side=LEFT, padx=5, pady=5)

# Separator
separator = Frame(toolbar_frame, bg="#7f8c8d", width=2)
separator.pack(side=LEFT, padx=10, pady=8, fill=Y)

# Color buttons with labels
Label(toolbar_frame, text="颜色设置:", font=('Microsoft YaHei UI', 9), bg="#2c3e50", fg="white").pack(side=LEFT, padx=5)

snake_color_btn = Button(toolbar_frame, text="蛇", bg=SNAKE_COLOR, command=choose_snake_color, **color_button_style)
snake_color_btn.pack(side=LEFT, padx=3, pady=5)

food_color_btn = Button(toolbar_frame, text="食物", bg=FOOD_COLOR, command=choose_food_color, **color_button_style)
food_color_btn.pack(side=LEFT, padx=3, pady=5)

bg_color_btn = Button(toolbar_frame, text="背景", bg=BACKGROUND_COLOR, command=choose_background_color, **color_button_style)
bg_color_btn.pack(side=LEFT, padx=3, pady=5)

reset_color_btn = Button(toolbar_frame, text="↺ 默认", command=reset_colors, **button_style)
reset_color_btn.pack(side=LEFT, padx=5, pady=5)

# Right side help button
help_btn = Button(toolbar_frame, text="❓ 帮助", command=show_help, **button_style)
help_btn.pack(side=RIGHT, padx=5, pady=5)

# Status bar
status_label = Label(window, text="❤️❤️❤️ 生命: 3  |  分数: 0", 
                    font=('Microsoft YaHei UI', 11), 
                    bg="#34495e", 
                    fg="white",
                    pady=3,
                    relief=SUNKEN,
                    anchor=W)
status_label.pack(fill=X)

# Canvas for game
canvas = Canvas(window, bg=BACKGROUND_COLOR, 
                height=HEIGHT, width=WIDTH, 
                highlightthickness=2, 
                highlightbackground="#34495e") 
canvas.pack(pady=5)

# Center the window
window.update() 

window_width = window.winfo_width() 
window_height = window.winfo_height() 
screen_width = window.winfo_screenwidth() 
screen_height = window.winfo_screenheight() 

x = int((screen_width/2) - (window_width/2)) 
y = int((screen_height/2) - (window_height/2)) 

window.geometry(f"{window_width}x{window_height}+{x}+{y}") 

# Keyboard bindings
window.bind('<Left>', lambda event: change_direction('left')) 
window.bind('<Right>', lambda event: change_direction('right')) 
window.bind('<Up>', lambda event: change_direction('up')) 
window.bind('<Down>', lambda event: change_direction('down'))

# Additional keyboard shortcuts
window.bind('<space>', lambda event: toggle_pause())
window.bind('<F1>', lambda event: toggle_pause())
window.bind('<F2>', lambda event: restart_game())
window.bind('<F3>', lambda event: show_help())

# Initialize game
snake = Snake(canvas)
food = Food(canvas, snake.coordinates)
current_powerup = None

update_status_label()
update_color_buttons()

after_id = window.after(game_state.current_speed, next_turn)

window.mainloop()

# This code is contributed by genius_general (enhanced version v2.0)
