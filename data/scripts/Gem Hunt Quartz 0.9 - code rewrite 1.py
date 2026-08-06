# Gem Hunt Quartz 0.9.1 - code rewrite 2/?
VERSION = "0.9.1"
# rewrite of a couple of things in the code
from json import load
import pygame
from sys import exit
from random import randint, choice

# ---- TODO BEFORE RELEASING NEXT VERSION ----
# nothing

if __name__ == "__main__":
    # we load the data of every level here
    print("[DEBUG]: Loading the level data")
    with open("data/scripts/levelData.json", "r") as levelData:
        data = load(levelData)

class Timer():
    """The base class for every timer in this game"""
    def __init__(self, time: float, max_time: float, sfx: list[pygame.mixer.Sound]) -> None:
        self.time = time
        self.max_time = max_time
        self.sfx = sfx

    def add_time(self) -> None:
        self.time += delta_time
        self.time = min(self.time, self.max_time)

    def is_over(self) -> bool:
        return self.time >= self.max_time

    def handle_reset(self) -> None:
        self.time = 0
        choice(self.sfx).play()

    def reset_without_sfx(self) -> None:
        self.time = 0

class VariableClass():
    class Position:
        def __init__(self, x: float, y: float) -> None:
            self.x: float
            self.y: float

            self.x = x
            self.y = y

    class Size:
        def __init__(self, width: int, height: int) -> None:
            self.width: int
            self.height: int

            self.width = width
            self.height = height

    class Velocity:
        def __init__(self, x: float, y: float) -> None:
            self.x: float
            self.y: float
            
            self.x = 0
            self.y = 0

    class Acceleration:
        def __init__(self, x: int, y: int) -> None:
            self.x: int
            self.y: int

            self.x = x
            self.y = y

    class MaxSpeed:
        def __init__(self, moving: float, standing: float, falling: float) -> None:
            self.moving: float
            self.standing: float
            self.falling: float

            self.moving = moving
            self.standing = standing
            self.falling = falling

    class Friction:
        def __init__(self, standing: float, dashing: float) -> None:
            self.standing: float
            self.dashing: float

            self.standing = standing
            self.dashing = dashing

    class DashBoost:
        def __init__(self, x: int, y: int) -> None:
            self.x: int
            self.y: int

            self.x = x
            self.y = y
            self.y = -self.y

    class Jump:
        def __init__(self, jumping: bool, force: int, release_force: int) -> None:
            self.jumping: bool
            self.force: int
            self.release_force: int

            self.jumping = jumping
            self.force = force
            self.release_force = release_force

    class Detection:
        def __init__(self, size: int, subtract: int) -> None:
            self.size: int
            self.subtract: int
            self.middle: float

            self.size = size
            self.subtract = subtract
            self.middle = self.subtract / 2

    class Dash(Timer):
        def __init__(self) -> None:
            self.max_time = 2
            self.time = self.max_time
            self.played_sfx = True
            self.load_sfx = GET_DASH

            super().__init__(self.time, self.max_time, DASH)
            
        def loop(self, allow_dash: bool) -> None | bool:
            self.add_time()

            # dash
            if self.is_over() and allow_dash:
                self.handle_reset()
                self.played_sfx = False
                return True

            # play the sfx
            if not(self.played_sfx) and self.is_over():
                choice(self.load_sfx).play()
                self.played_sfx = True

    class Footsteps(Timer):
        def __init__(self) -> None:
            self.time = 0
            self.max_time = 0.5
            super().__init__(self.time, self.max_time, WALK)

        def loop(self):
            self.add_time()
            if self.is_over():
                self.handle_reset()

class Player():
    def __init__(self) -> None:
        # type definitons
        self.position: VariableClass.Position
        self.size: VariableClass.Size
        self.velocity: VariableClass.Velocity
        self.acceleration: VariableClass.Acceleration
        self.friction: VariableClass.Friction
        self.max_speed: VariableClass.MaxSpeed
        self.jump: VariableClass.Jump
        self.dash: VariableClass.Dash
        self.dash_boost: VariableClass.DashBoost
        self.step: VariableClass.Footsteps
        self.detection: VariableClass.Detection

        self.wall_list: list[pygame.Rect]
        self.allow_lever_pull: bool
        self.dashing: bool

        # variables
        self.position = VariableClass.Position(768, 509)
        # self.position = VariableClass.Position(768, 509)
        self.size = VariableClass.Size(75, 150)
        self.velocity = VariableClass.Velocity(0, 0)
        self.acceleration = VariableClass.Acceleration(1100, 1500)
        self.friction = VariableClass.Friction(0.9, 0.95)
        self.max_speed = VariableClass.MaxSpeed(350, 25, 2500)
        self.jump = VariableClass.Jump(False, 775, 150)
        self.dash = VariableClass.Dash()
        self.dash_boost = VariableClass.DashBoost(1000, 500)
        self.step = VariableClass.Footsteps()
        self.detection = VariableClass.Detection(5, 6)

        self.wall_list = []
        self.allow_lever_pull = True
        self.dashing = False

    def make_wall_list(self) -> None:
        """Makes a list that represents the collidable walls"""
        self.wall_list = []

        for wall in level.wall_list:
            wall_rect = wall.rect

            if not "passable" in wall.extra_data:
                self.wall_list.append(wall_rect)

    def make_future_player(self, direction: str) -> pygame.Rect:
        """Returns the player after 1 frame.
        Possible values for direction: (left, right, up, down)"""

        # get the position and size of future_player
        match direction:
            case "down":
                future_x = self.position.x + self.detection.middle
                future_y = (self.position.y + self.velocity.y * delta_time) + self.size.height - self.detection.size + 1
                future_width = self.size.width - self.detection.subtract
                future_height = self.detection.size

            case "up":
                future_x = self.position.x + self.detection.middle
                future_y = self.position.y + self.velocity.y * delta_time
                future_width = self.size.width - self.detection.subtract
                future_height = self.detection.size

            case "left":
                future_x = self.position.x + (self.velocity.x * delta_time) - (self.detection.size / 2) + 3
                future_y = self.position.y + self.detection.middle
                future_width = self.detection.size
                future_height = self.size.height - self.detection.subtract

            case "right":
                future_x = self.position.x + self.size.width + (self.velocity.x * delta_time) - (self.detection.size / 2) - 2
                future_y = self.position.y + self.detection.middle
                future_width = self.detection.size
                future_height = self.size.height - self.detection.subtract

            case _:
                raise ValueError("Unknown direction. Maybe you made a typo.")

        future_player = pygame.Rect(future_x, future_y, future_width, future_height)

        return future_player

    def is_colliding_with_wall(self, direction: str) -> bool:
        """Returns whether the player is touching a wall in the specified direction."""

        future_player = self.make_future_player(direction)

        will_touch_walls = any(future_player.colliderect(wall) for wall in self.wall_list)
        return will_touch_walls

    def find_colliding_wall(self, rect: pygame.Rect) -> None | pygame.Rect:
        """Returns the wall that the player is colliding with.
        If there are none it returns None"""

        return_wall = None
        
        for wall in self.wall_list:
            if rect.colliderect(wall):
                return_wall = wall

        return return_wall

    def apply_velocity(self, side: int) -> None:
        """Applies velocity every frame"""
        touching_wall_down = self.is_colliding_with_wall("down")
        touching_wall_up = self.is_colliding_with_wall("up")
        touching_wall_left = self.is_colliding_with_wall("left")
        touching_wall_right = self.is_colliding_with_wall("right")


        if not touching_wall_down:
            self.velocity.y += self.acceleration.y * delta_time
            self.velocity.y = min(self.velocity.y, self.max_speed.falling)
            self.position.y += self.velocity.y * delta_time

        else:
            self.handle_in_wall("down")

        if not touching_wall_up:
            pass

        else:
            self.handle_in_wall("up")


        if not touching_wall_left and not touching_wall_right:
            self.velocity.x += (self.acceleration.x * side) * delta_time
            
            # if your speed is more then the max speed and youre not standing
            if abs(self.velocity.x) > self.max_speed.moving and side != 0:
                if self.velocity.x < 0:
                    direction = -1
                else:
                    direction = 1

                if self.dashing:
                    friction = self.friction.dashing
                else:
                    friction = self.friction.standing

                # apply friction on the velocity over the max speed
                excess_velocity = abs(self.velocity.x) - self.max_speed.moving
                excess_velocity *= friction
                self.velocity.x = (self.max_speed.moving + excess_velocity) * direction
    
            # if youre standing
            if side == 0:
                self.velocity.x *= self.friction.standing
                if abs(self.velocity.x) < self.max_speed.standing:
                    self.velocity.x = 0

            self.position.x += self.velocity.x * delta_time


            # play sfx
            if abs(self.velocity.x) > 25 and self.is_colliding_with_wall("down"):
                self.step.loop()
            else:
                self.step.reset_without_sfx()
    
        else:
            if touching_wall_left:
                self.handle_in_wall("left")

            elif touching_wall_right:
                self.handle_in_wall("right")

    def handle_in_wall(self, direction: str) -> None:
        future_player = self.make_future_player(direction)
        wall = self.find_colliding_wall(future_player)

        # this is because wall can be None
        if wall:
            match direction:
                case "left":
                    self.position.x = wall.right
                    self.velocity.x = 0

                case "up":
                    self.position.y = wall.bottom
                    self.velocity.y = 0

                case "right":
                    self.position.x = wall.left - self.size.width
                    self.velocity.x = 0

                case "down":
                    self.position.y = wall.top - self.size.height
                    self.velocity.y = 0
                    self.jump.jumping = False

    def handle_movement(self) -> None:
        left_pressed = game.handle_key_pressed("left")
        right_pressed = game.handle_key_pressed("right")
        jump_pressed = game.handle_key_pressed("up")
        dash_pressed = game.handle_key_pressed("dash")

        touching_ground = self.is_colliding_with_wall("down")
        
        side = 0
        
        # horizontal movement
        if left_pressed:
            side -= 1
        if right_pressed:
            side += 1

        # jumping
        if jump_pressed:
            if touching_ground and not self.jump.jumping:
                self.velocity.y = -self.jump.force
                self.jump.jumping = True
                choice(JUMP).play()

        else: 
            if self.jump.jumping:
                self.jump.jumping = False
                if self.velocity.y < -self.jump.release_force:
                    self.velocity.y = -self.jump.release_force

        # dashing
        if not self.dashing:
            allow_dash = touching_ground and side != 0 and dash_pressed
            dashed = self.dash.loop(allow_dash)

            if dashed:
                self.dashing = True
                self.velocity.x += self.dash_boost.x * side
                self.velocity.y = self.dash_boost.y

        else:
            if touching_ground:
                self.dashing = False

        self.apply_velocity(side)

    def loop(self) -> None:
        self.handle_movement()
        self.level_ends()

    def is_colliding(self, other: pygame.Rect) -> bool:
        """Returns if the player is colliding with the provided pygame.Rect"""
        rect = pygame.Rect(self.position.x, self.position.y, self.size.width, self.size.height)
        
        return rect.colliderect(other)

    def level_ends(self) -> None:
        # left
        if self.position.x < 0:
            game.level[0] -= 1
            self.position.x = window_size[0] - self.size.width - 1

        # right
        if self.position.x > window_size[0] - self.size.width:
            game.level[0] += 1
            self.position.x = 1

        # up
        if self.position.y < 0:
            if game.level[1] + 1 != 34:
                game.level[1] += 1
                self.position.y = window_size[1] - self.size.height - 1

        # down
        if self.position.y > window_size[1] - self.size.height:
            game.level[1] -= 1
            self.position.y = 1

    def draw(self) -> None:
        topleft = (self.position.x, self.position.y)

        window.blit(PLAYER, topleft)

class Level():
    class Wall:
        def __init__(self, rect: list[int], index: int = -1, switch: bool | None = None, extra_data: list[str] = []) -> None:
            """Creates a wall.
            list of extra data: "invisible", "passable", "switch_colored" """
            # type definitions
            self.rect: pygame.Rect
            self.index: int
            self.extra_data: list[str]
            self.subsurface: pygame.Surface

            # variables
            self.rect = pygame.Rect(rect)
            self.index = index
            self.extra_data = extra_data
            self.subsurface = WALL.subsurface(self.rect)
            self.alpha = 45

        def draw(self)-> None:
            if self.index == -1: # <- if its a normal wall
                if not "invisible" in self.extra_data:
                    rect = self.rect

                    level_surface.blit(self.subsurface, (rect[0], rect[1]))

            else:
                rect = self.rect
                index = self.index
                extra_data = self.extra_data

                # make the surfaces for the walls
                tint_surface = pygame.Surface(rect.size, pygame.SRCALPHA)     
                wall_surface = pygame.Surface(rect.size, pygame.SRCALPHA)

                if "switch_colored" in extra_data:
                    color_data = level.index_colors[str(index)]
                    color = (*color_data, self.alpha)

                    tint_surface.fill(color)
                    wall_surface.blit(tint_surface, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
                else:
                    
                    wall_surface.blit(self.subsurface, (0, 0))

                wall_surface.blit(tint_surface, (0, 0))

                level_surface.blit(wall_surface, rect.topleft)

    class Lever:
        class Size:
            def __init__(self) -> None:
                self.width = 50
                self.height = 17

        def __init__(self, position: list[int], index: int) -> None:
            self.position = position
            self.index = index
            self.size = self.Size()
            self.rect = pygame.Rect((*self.position, self.size.width, self.size.height))

            self.allow_lever_pull = True

        def pull(self) -> None:
            index = self.index

            down_pressed = game.handle_key_pressed("down")

            if down_pressed:
                if player.allow_lever_pull:
                    player.allow_lever_pull = False
                    level.flipped[index] = not(level.flipped[index])

                    print(f'[DEBUG]: Lever {index} set to {level.flipped[index]}')

                    choice(LEVER).play()

                    game.update()
            else:
                player.allow_lever_pull = True

        def draw(self) -> None:
            position = self.position
            
            # draw lever sprite
            index = self.index
            index_bool = level.flipped[index]

            # get the color
            color_data = level.index_colors[str(index)]
            color = tuple(color_data)

            # get color
            if len(position) > 0:
                width = self.size.width
                height = self.size.height

                offset_x = (100 - width) / 2

                pygame.draw.rect(level_surface, color, (position[0], position[1], width, height))

                lever_position = (position[0] - offset_x, position[1] - 100 + height)

                if not index_bool:
                    level_surface.blit(LEVER_FALSE, lever_position)
                else:
                    level_surface.blit(LEVER_TRUE, lever_position)

        def recreate_rect(self) -> None:
            self.rect = pygame.Rect((*self.position, self.size.width, self.size.height))

    class Final:
        def __init__(self) -> None:
            self.lever_x: int
            self.lever_x = -100
            self.final_score = 0

        def sequence(self) -> None:
            for lever in level.lever_list:
                if lever.index == 16:
                    lever.position = [-100, 0]
                else:
                    self.lever_x = self.randomize()
                    lever.position = [self.lever_x, lever.position[1]]
                      
                lever.recreate_rect()

            if level.flipped[17]:
                level.flipped[17] = not level.flipped[17]
                self.final_score += 1
                self.randomize()

        def randomize(self) -> int:
            return randint(200, 1720)

        def draw(self) -> None:
            if self.final_score >= 2 and self.final_score <= 5:
                game.draw_text(f'ggs u win this game wow ur so good wow', (window_size[0] // 2, 400))

    def __init__(self) -> None:
        # type definitions
        self.wall_list: list[Level.Wall]
        self.lever_list: list[Level.Lever]
        self.extra_data: list[str]
        self.final = self.Final()
        self.flipped: list[bool]
        
        # variables
        self.wall_list = []
        self.lever_list = []
        self.extra_data = []
        self.flipped = [False] * 19

        with open("data/scripts/indexColors.json", "r") as indexColors:
            self.index_colors = load(indexColors)

    def loop(self) -> None:
        for lever in self.lever_list:
            if player.is_colliding(lever.rect):
                lever.pull()

    def update(self) -> None:
        # loads all the data
        try:
            levelData = data[str(game.level)]
            wallData = levelData["wallData"]
            leverData = levelData["leverData"]
            extraData = levelData["extraData"]

            normalWalls = wallData["walls"]
            switchWalls = wallData["switchWalls"]
        except KeyError:
            raise ValueError("Illegal level") from None

        self.wall_list = []
        self.lever_list = []
        self.extra_data = extraData
        
        # we load the walls that cant change
        for wall in normalWalls:
            self.wall_list.append(self.Wall(wall))
        
        # now we load the walls that can change
        for wall in switchWalls:
            index = wall["index"]
            wall_bool = wall["switch"]
            position = wall["position"]

            enabled = self.flipped[index] == wall_bool

            if enabled:
                self.wall_list.append(self.Wall(position, index, wall_bool, []))

            self.wall_list.append(self.Wall(position, index, wall_bool, ["switch_colored", "passable"]))

        # now we load the levers
        for lever in leverData:
            position = lever["position"]
            index = lever["index"]

            if len(position) == 2: # this is used as a way to know that its a real lever

                x, y = position
                height = self.Lever.Size().height
                
                x += 25
                y = 50 - height + y # this is because the levels were build with the size being (100, 50) but i have to change it for drawing

                position = [x, y]

                self.lever_list.append(self.Lever(position, index))

        # now we load the extra data
        if len(self.extra_data) != 0:
            if "has_ground" in extraData:
                ground = [0, 850, 1920, 169]
                self.wall_list.append(self.Wall(ground, -1, None, ["invisible"]))

            if "final_level" in extraData:
                if self.flipped[16]:
                    self.final.sequence()

        # draw the updated level
        level.draw()

    def draw(self) -> None:
        """Draws the entire level onto level_surface"""

        # draw the background
        match game.level[1]:
            case 1:
                level_surface.blit(BG_Y1, (0, 0))
            case 2:
                level_surface.blit(BG_Y2, (0, 0))
            case 3:
                level_surface.blit(BG_Y3, (0, 0))

        # draw the levers
        for lever in self.lever_list:
            lever.draw()
            
        # draw the walls
        for wall in self.wall_list:
            wall.draw()

        # draw the ground
        if "has_ground" in self.extra_data:
            level_surface.blit(GROUND, (0, 850))                     

class Game():
    def __init__(self) -> None:
        self.level: list
        self.level_last_frame: list

        self.level = [2, 1]
        self.last_level = [0, 0]
        self.font = pygame.font.SysFont(None, 60)
    
    def draw(self) -> None:
        # level_surface is the entire level
        window.blit(level_surface, (0, 0))

        # draw the text
        level.final.draw()
        window.blit(text_surface, (0, 0))
        text_surface.fill((0, 0, 0, 0))

        # draw the player
        player.draw()

        pygame.display.update()

    def handle_key_pressed(self, return_type: str) -> bool:
        """Returns whether any of the keys of the corresponding return_type have been pressed.

        possible return types: up, down, left, right, dashed"""

        keys = pygame.key.get_pressed()

        try:
            key_pressed = any(keys[key] for key in KEYS[return_type])
        except KeyError:
            raise ValueError(f'Unknown direction: {return_type}. Maybe you made a typo')

        return key_pressed

    def update(self):
        level.update()
        player.make_wall_list()

    def draw_text(self, string: str, pos: tuple[float, float], color: tuple[int, int, int] = (255, 255, 255)) -> None:
        "Draws text on the screen"
        text = self.font.render(string, False, color)
        text_surface.blit(text, pos)

# set the type definitions for the variables
file_path: str
window_size: tuple[int, int]
KEYS: dict[str, list[int]]

# variables
file_path = ""
window_size = (1920, 1019)
KEYS = {
    "left": [pygame.K_a, pygame.K_j, pygame.K_LEFT],
    "right": [pygame.K_d, pygame.K_l, pygame.K_RIGHT],
    "up": [pygame.K_w, pygame.K_SPACE, pygame.K_i, pygame.K_UP],
    "down": [pygame.K_s, pygame.K_k, pygame.K_DOWN],
    "dash": [pygame.K_LSHIFT, pygame.K_RSHIFT]
}

# pygame things
pygame.mixer.pre_init(48000, -16, 2, 256)
pygame.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(32)
clock = pygame.time.Clock() 

# surfaces
text_surface = pygame.Surface(window_size, pygame.SRCALPHA)
level_surface = pygame.Surface(window_size)
window = pygame.display.set_mode(window_size)

pygame.display.set_caption(f"Gem Hunt Quartz {VERSION}")

print("[DEBUG]: Loading assets.")

# ---- sprites ----
try:
    file_path = "data/assets/sprites/wall.png"
    WALL = pygame.image.load(file_path, ".png")

    file_path = "data/assets/sprites/background_y1.png"
    BG_Y1 = pygame.image.load(file_path, ".png")
    file_path = "data/assets/sprites/background_y2.png"
    BG_Y2 = pygame.image.load(file_path, ".png")
    file_path = "data/assets/sprites/background_y3.png"
    BG_Y3 = pygame.image.load(file_path, ".png")

    file_path = "data/assets/sprites/ground.png"
    GROUND = pygame.image.load(file_path, ".png")

    file_path = "data/assets/sprites/lever_false.png"
    LEVER_FALSE = pygame.image.load(file_path, ".png")
    file_path = "data/assets/sprites/lever_true.png"
    LEVER_TRUE = pygame.image.load(file_path, ".png")

    file_path = "data/assets/sprites/player.png"
    PLAYER = pygame.image.load("data/assets/sprites/player.png", ".png")
except FileNotFoundError:
    raise FileNotFoundError(f'Missing file_path path: {file_path}, you should redownload the game')

# ---- sound effects ----
try:
    file_path = "data/assets/sfx/jump/jump"
    amount_of_sfx = 6
    JUMP = [
        pygame.mixer.Sound(f'{file_path}{i}.wav') for i in range(1, amount_of_sfx + 1)
    ]

    file_path = "data/assets/sfx/walk/walk"
    amount_of_sfx = 7
    WALK = [
        pygame.mixer.Sound(f'{file_path}{i}.wav') for i in range(1, amount_of_sfx + 1)
    ]

    file_path = "data/assets/sfx/get_dash/get_dash"
    amount_of_sfx = 6
    GET_DASH = [
        pygame.mixer.Sound(f'{file_path}{i}.wav') for i in range(1, amount_of_sfx + 1)
    ]

    file_path = "data/assets/sfx/dash/dash"
    amount_of_sfx = 6
    DASH = [
        pygame.mixer.Sound(f'{file_path}{i}.wav') for i in range(1, amount_of_sfx + 1)
    ]

    file_path = "data/assets/sfx/lever/lever"
    amount_of_sfx = 7
    LEVER = [
        pygame.mixer.Sound(f'{file_path}{i}.wav') for i in range(1, amount_of_sfx + 1)
    ]

    file_path = "data/assets/sfx/bgm.wav"
    bgm = pygame.mixer.music.load(file_path)
except FileNotFoundError:
    raise FileNotFoundError(f'Missing file on path: {file_path}, you should redownload the game')

print("[DEBUG]: Making a player object")
# player = Player(768, 509)
player = Player()
print("[DEBUG]: Making a game object")
game = Game()
print("[DEBUG]: Making a level object")
level = Level()

#print("[DEBUG]: ")
#print("[INFO]: ")
#print("[WARNING]: ")
#print("[ERROR]: ")
#print("[CRITICAL]: ")

pygame.mixer.music.set_volume(0)
pygame.mixer.music.play(-1)

FPS = 120
LAG_FRAME_CAP = 10
delta_time = 0

game.update()
game.draw()
pygame.display.flip()
clock.tick()

print(f'[INFO]: Loading the game in version {VERSION}')

while True:
    # delta time
    delta_time = clock.tick_busy_loop(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            print("[INFO]: Exiting the program")
            exit()

    if delta_time > (1 / FPS) * LAG_FRAME_CAP:
        print("[WARNING]: Was lagging")

    player.loop()

    if game.level != game.last_level:
        game.last_level = game.level.copy()
        game.update()

    level.loop()

    game.draw()