import pygame
from json import load
from enum import Enum, auto
from sys import exit
from random import randint, choice
from types import SimpleNamespace as NS

from version_data import NAME, VERSION_STR

# ---- TODO BEFORE RELEASING NEXT VERSION ----
# BUG: switch wall draws with solid instad of transparent

if __name__ == "__main__":
    # we load the data of every level here
    print("[DEBUG]: Loading the level data")
    with open("data/scripts/levelData.json", "r") as levelData:
        data = load(levelData)

    with open("data/scripts/indexColors.json", "r") as indexColors:
        index_colors = load(indexColors)

class Moving(Enum):
    LEFT = -1
    STANDING = 0
    RIGHT = 1

class Direction(Enum):
    LEFT = auto()
    RIGHT = auto()
    UP = auto()
    DOWN = auto()

class ReturnType(Enum):
    LEFT = auto()
    RIGHT = auto()
    UP = auto()
    DOWN = auto()
    DASH = auto()

class WallType(Enum):
    invisible = auto()
    passable = auto()

# --------------------------- #

class Wall:
    """Wall which isnt controlled by a switch."""
    def __init__(self, rect: list[int], tags: list[WallType] = []) -> None:
        self.rect: pygame.Rect
        self.tags: list[WallType]
        self.subsurface: pygame.Surface

        self.rect = pygame.Rect(rect)
        self.tags = tags
        self.subsurface = WALL.subsurface(self.rect)

class SwitchWall:
    def __init__(self, rect: list[int], switch_wall_data: tuple[int, bool], tags: list[WallType] = []) -> None:
        self.rect: pygame.Rect
        self.color: pygame.Color
        self.enabled: bool
        self.tags: list[WallType]
        self.subsurface: pygame.Surface

        self.rect = pygame.Rect(rect)
        self.subsurface = WALL.subsurface(self.rect)

        index = switch_wall_data[0]
        switch = switch_wall_data[1]

        self.enabled = level.flipped[index] == switch

        self.tags = tags

        if self.enabled:
            self.tags = [WallType.passable, WallType.invisible]

        rgb_data = level.index_colors[str(index)]

        if self.enabled:
            enabled_alpha = 75
            alpha = enabled_alpha
        else:
            disabled_alpha = 65
            alpha = disabled_alpha

        self.color = pygame.Color((*rgb_data, alpha))

class Lever:
    size = NS(width = 50, height = 17)

    def __init__(self, position: list[int], index: int) -> None:
        # i think it would be better to turn this into a rect from here and not
        # another function but for now it will do
        self.position = position
        self.index = index
        rgb_data = level.index_colors[str(index)]
        self.color = pygame.Color(*rgb_data)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect((*self.position, self.size.width, self.size.height))

# --------------------------- #

class WallList:
    def __init__(self) -> None:
        self.normal_wall_list: list[Wall]
        self.switch_wall_list: list[SwitchWall]

        self.normal_wall_list = []
        self.switch_wall_list = []

    @property
    def wall_list(self) -> list[SwitchWall | Wall]:
        return self.normal_wall_list + self.switch_wall_list

    @property
    def collidable_walls(self) -> list:
        """Makes a list that represents the collidable walls"""
        wall_list = []

        for wall in self.wall_list:
            
            wall_rect = wall.rect

            if not WallType.passable in wall.tags:
                wall_list.append(wall_rect)

        return wall_list

    def append(self, wall: Wall | SwitchWall) -> None:
        if isinstance(wall, Wall):
            self.normal_wall_list.append(wall)
        if isinstance(wall, SwitchWall):
            self.switch_wall_list.append(wall)

    def clear(self) -> None:
        self.normal_wall_list.clear()
        self.switch_wall_list.clear()

    def draw(self)-> None:
        # clear the draw layers
        # layer 0 is for the switch walss
        wall_z_layer_0 = pygame.Surface(window_size, pygame.SRCALPHA)
        # layer 1 is for the normal walls
        wall_z_layer_1 = pygame.Surface(window_size, pygame.SRCALPHA)

        for wall in self.normal_wall_list:
            if not(WallType.invisible) in wall.tags:
                rect = wall.rect

                wall_z_layer_1.blit(wall.subsurface, (rect.topleft))

        for wall in self.switch_wall_list:
            rect = wall.rect
            color = wall.color
            enabled = wall.enabled

            # clear the surfaces for the walls
            tint_surface = pygame.Surface(rect.size, pygame.SRCALPHA)
            wall_surface = pygame.Surface(rect.size, pygame.SRCALPHA)

            tint_surface.fill(color)

            if not(enabled):
                subsurface = wall.subsurface
                wall_surface.blit(subsurface, (0, 0))

            wall_surface.blit(tint_surface, (0, 0))

            wall_z_layer_0.blit(wall_surface, (rect.topleft))

        level_surface.blit(wall_z_layer_0, (0, 0))
        level_surface.blit(wall_z_layer_1, (0, 0))

class LeverList:
    def __init__(self) -> None:
        self.lever_list: list[Lever]
        self.lever_list = []
        self.allow_pull = True

    def append(self, lever: Lever):
        self.lever_list.append(lever)

    def clear(self):
        self.lever_list.clear()

    def pull(self, lever: Lever) -> None:
        index = lever.index

        down_pressed = game.is_key_pressed(ReturnType.DOWN)

        if down_pressed:
            if self.allow_pull:
                self.allow_pull = False
                level.flipped[index] = not(level.flipped[index])

                print(f'[DEBUG]: Lever {index} set to {level.flipped[index]}')

                choice(LEVER).play()

                level.update()
        else:
            self.allow_pull = True

    def draw(self) -> None:
        for lever in self.lever_list:
            position = lever.position
            
            # draw lever sprite
            index = lever.index
            index_bool = level.flipped[index]

            # get the color
            color_data = level.index_colors[str(index)]
            color = tuple(color_data)

            # get color
            if len(position) > 0:
                width = lever.size.width
                height = lever.size.height

                offset_x = (100 - width) / 2

                pygame.draw.rect(level_surface, color, (position[0], position[1], width, height))

                lever_position = (position[0] - offset_x, position[1] - 100 + height)

                if not index_bool:
                    level_surface.blit(LEVER_FALSE, lever_position)
                else:
                    level_surface.blit(LEVER_TRUE, lever_position)

    def loop(self):
        for lever in self.lever_list:
            if player.rect.colliderect(lever.rect):
                self.pull(lever)

class Final:
    def __init__(self) -> None:
        self.lever_x: int
        self.lever_x = -100
        self.final_score = 0

    def sequence(self) -> None:
        for lever in level.levers.lever_list:
            if lever.index == 16:
                lever.position = [-100, 0]
            else:
                self.lever_x = self.randomize()
                lever.position = [self.lever_x, lever.position[1]]

        if level.flipped[17]:
            level.flipped[17] = not level.flipped[17]
            self.final_score += 1
            self.randomize()

    def randomize(self) -> int:
        return randint(200, 1720)

    def draw(self) -> None:
        if 2 < self.final_score < 5:
            game.draw_text(f'ggs u win this game wow ur so good wow', (window_size[0] // 2, 400))

# ------------ #

class Timer():
    """The base class for every class that uses a timer"""
    def __init__(self, time: float, max_time: float, sfx: list[pygame.mixer.Sound]) -> None:
        self.time = time
        self.max_time = max_time
        self.sfx = sfx

    def add_time(self) -> None:
        self.time += delta_time
        self.time = min(self.time, self.max_time)

    def is_over(self) -> bool:
        return self.time >= self.max_time

    def handle_reset(self, play_sfx: bool = True) -> None:
        self.time = 0
        if play_sfx:
            choice(self.sfx).play()

class Dash(Timer):
    def __init__(self) -> None:
        self.max_time = 1.2
        self.time = self.max_time
        self.can_dash = False
        self.load_sfx = GET_DASH

        super().__init__(self.time, self.max_time, DASH)
        
    def loop(self, allow_dash: bool) -> None | bool:
        self.add_time()

        # dash
        if self.is_over() and allow_dash:
            self.handle_reset()
            self.can_dash = True
            return True

        # play the sfx for getting the dash
        if self.can_dash and self.is_over():
            choice(self.load_sfx).play()
            self.can_dash = False

        return False

class Footsteps(Timer):
    def __init__(self) -> None:
        self.time = 0
        self.max_time = 0.35
        super().__init__(self.time, self.max_time, WALK)

    def loop(self):
        self.add_time()
        if self.is_over():
            self.handle_reset()

# -------------- #

class Player():
    position = NS(x=768, y=509) #NS(x=768, y=509)
    size = NS(width = 75, height=150)
    velocity = NS(x=0, y=0)
    acceleration = NS(x=1100, y=1500)
    friction = NS(standing=0.9, dashing=0.95)
    max_speed = NS(moving=350, standing=25, falling=2500)
    jump = NS(jumping=False, force=775, release_force=150)
    dash_boost = NS(x=1000, y=-500)
    detection = NS(size=10, subtract=6)

    @property
    def rect(self):
        return pygame.Rect(self.position.x, self.position.y, self.size.width, self.size.height)

    def __init__(self) -> None:
        self.dashing: bool

        # variables
        self.dash = Dash()
        self.step = Footsteps()
        self.dashing = False

    def make_future_player(self, direction: Direction) -> pygame.Rect:
        """Returns the player after 1 frame."""

        middle = self.detection.subtract / 2
        match direction:
            case Direction.DOWN:
                future_x = self.position.x + middle
                future_y = (self.position.y + self.velocity.y * delta_time) + self.size.height - self.detection.size + 1
                future_width = self.size.width - self.detection.subtract
                future_height = self.detection.size

            case Direction.UP:
                future_x = self.position.x + middle
                future_y = self.position.y + self.velocity.y * delta_time
                future_width = self.size.width - self.detection.subtract
                future_height = self.detection.size

            case Direction.LEFT:
                future_x = self.position.x + (self.velocity.x * delta_time) - (self.detection.size / 2) + 3
                future_y = self.position.y + middle
                future_width = self.detection.size
                future_height = self.size.height - self.detection.subtract

            case Direction.RIGHT:
                future_x = self.position.x + self.size.width + (self.velocity.x * delta_time) - (self.detection.size / 2) - 2
                future_y = self.position.y + middle
                future_width = self.detection.size
                future_height = self.size.height - self.detection.subtract

        future_player = pygame.Rect(future_x, future_y, future_width, future_height)

        return future_player

    def is_colliding_with_wall(self, direction: Direction) -> bool:
        """Returns whether the player is touching a wall in the specified direction."""

        future_player = self.make_future_player(direction)

        will_touch_walls = any(future_player.colliderect(wall) for wall in level.walls.collidable_walls)
        return will_touch_walls

    def find_colliding_wall(self, rect: pygame.Rect) -> None | pygame.Rect:
        """Returns the wall that the player is colliding with.
        If there are none it returns None"""

        return_wall = None
        
        for wall in level.walls.collidable_walls:
            if rect.colliderect(wall):
                return_wall = wall

        return return_wall

    def handle_movement(self) -> None:
        left_pressed = game.is_key_pressed(ReturnType.LEFT)
        right_pressed = game.is_key_pressed(ReturnType.RIGHT)
        jump_pressed = game.is_key_pressed(ReturnType.UP)
        dash_pressed = game.is_key_pressed(ReturnType.DASH)

        touching_ground = self.is_colliding_with_wall(Direction.DOWN)
        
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
            # check if you can dash and dash if so
            allow_dash = touching_ground and side != 0 and dash_pressed
            dashed = self.dash.loop(allow_dash)
    
            if dashed:
                self.dashing = True
                self.velocity.x += self.dash_boost.x * side
                self.velocity.y = self.dash_boost.y

        else:
            # stop dashing when you touch the ground
            if touching_ground:
                self.dashing = False

        side = Moving(side)

        self.apply_velocity(side)

    def apply_velocity(self, side: Moving) -> None:
        """Applies velocity every frame"""

        if not self.is_colliding_with_wall(Direction.DOWN):
            self.velocity.y += self.acceleration.y * delta_time
            self.velocity.y = min(self.velocity.y, self.max_speed.falling)
            self.position.y += self.velocity.y * delta_time

        else:
            self.handle_in_wall(Direction.DOWN)

        if not self.is_colliding_with_wall(Direction.UP):
            pass

        else:
            self.handle_in_wall(Direction.UP)
        
        # if your speed is more then the max speed and youre not standing
        if side != Moving.STANDING:
            if abs(self.velocity.x) > self.max_speed.moving:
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

        else:
            self.velocity.x *= self.friction.standing

            if abs(self.velocity.x) < self.max_speed.standing:
                self.velocity.x = 0
            

        self.velocity.x += (self.acceleration.x * side.value) * delta_time
        self.position.x += self.velocity.x * delta_time

        # play sfx
        if abs(self.velocity.x) > self.max_speed.standing and self.is_colliding_with_wall(Direction.DOWN):
            self.step.loop()
        else:
            self.step.handle_reset(False)

        # fix movement
        if self.velocity.x < 0:
            if not self.is_colliding_with_wall(Direction.LEFT):
                pass

            else:
                self.handle_in_wall(Direction.LEFT)

        if self.velocity.x > 0:
            if not self.is_colliding_with_wall(Direction.RIGHT):
                pass

            else:
                self.handle_in_wall(Direction.RIGHT)

    def handle_in_wall(self, direction: Direction) -> None:
        future_player = self.make_future_player(direction)
        wall = self.find_colliding_wall(future_player)

        # this is because wall can be None
        if wall:
            match direction:
                case Direction.LEFT:
                    self.position.x = wall.right
                    self.velocity.x = 0

                case Direction.UP:
                    self.position.y = wall.bottom
                    self.velocity.y = 0

                case Direction.RIGHT:
                    self.position.x = wall.left - self.size.width
                    self.velocity.x = 0

                case Direction.DOWN:
                    self.position.y = wall.top - self.size.height
                    self.velocity.y = 0
                    self.jump.jumping = False

    def loop(self) -> None:
        self.handle_movement()

    def draw(self) -> None:
        # will be updated whenever i actually add a player sprite
        window.blit(PLAYER, self.rect.topleft)

class Level():
    def __init__(self) -> None:
        # type definitions
        self.walls: WallList
        self.levers: LeverList
        self.tags: list[str]
        self.final = Final()
        self.flipped: list[bool]
        
        # variables
        self.walls = WallList()
        self.levers = LeverList()
        self.tags = []
        self.flipped = [False] * 19

        self.index_colors = index_colors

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
            raise ValueError("[CRITICAL]: Illegal level") from None

        self.walls.clear()
        self.levers.clear()
        self.tags = extraData
        
        # we load the walls that cant change
        for wall in normalWalls:
            # we turn the wall into a wall object
            wall = Wall(wall)

            self.walls.append(wall)
        
        # now we load the walls that can change
        for wall in switchWalls:
            index = wall["index"]
            wall_bool = wall["switch"]
            position = wall["position"]

            wall = SwitchWall(position, (index, wall_bool))
            self.walls.append(wall)

        # now we load the levers
        for lever in leverData:
            position = lever["position"]
            index = lever["index"]

            if len(position) == 2: # this is used as a way to know that its a real lever

                x, y = position
                height = Lever.size.height
                
                x += 25
                y = 50 - height + y # this is because the levels were build with the size being (100, 50) but i have to change it for drawing

                position = [x, y]

                lever = Lever(position, index)

                self.levers.lever_list.append(lever)

        # now we load the extra data
        if len(self.tags) != 0:
            if "has_ground" in extraData:
                ground = [0, 850, 1920, 169]
                self.walls.append(Wall(ground, tags = [WallType.invisible]))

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
        self.levers.draw()
            
        # draw the walls
        self.walls.draw()

        # draw the ground
        if "has_ground" in self.tags:
            level_surface.blit(GROUND, (0, 850))                     

    def loop(self):
        self.levers.loop()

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

    def update_level(self) -> None:
        """Detects if the player is at the end of the level and changes the level if so"""
        # left
        if player.position.x < 0:
            game.level[0] -= 1
            player.position.x = window_size[0] - player.size.width - 1

        # right
        if player.position.x > window_size[0] - player.size.width:
            game.level[0] += 1
            player.position.x = 1

        # up
        if player.position.y < 0:
            if game.level[1] + 1 != 34:
                game.level[1] += 1
                player.position.y = window_size[1] - player.size.height - 1

        # down
        if player.position.y > window_size[1] - player.size.height:
            game.level[1] -= 1
            player.position.y = 1

    def is_key_pressed(self, return_type: ReturnType) -> bool:
        """Returns whether any of the keys of the corresponding return_type have been pressed."""

        keys = pygame.key.get_pressed()

        key_pressed = any(keys[key] for key in KEYS[return_type.name.lower()])

        return key_pressed

    def update(self) -> None:
        level.update()

    def draw_text(self, string: str, pos: tuple[float, float], color: tuple[int, int, int] = (255, 255, 255)) -> None:
        "Draws text on the screen"
        pygame.font.SysFont(None, 60)
        text = self.font.render(string, False, color)
        text_surface.blit(text, pos)

# ------------- #

KEYS: dict[str, tuple[int, ...]]
KEYS = {
    "left": (pygame.K_a, pygame.K_j, pygame.K_LEFT),
    "right": (pygame.K_d, pygame.K_l, pygame.K_RIGHT),
    "up": (pygame.K_w, pygame.K_SPACE, pygame.K_i, pygame.K_UP),
    "down": (pygame.K_s, pygame.K_k, pygame.K_DOWN),
    "dash": (pygame.K_LSHIFT, pygame.K_RSHIFT)
}

# pygame things
pygame.mixer.pre_init(48000, -16, 2, 256)
pygame.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(32)
clock = pygame.time.Clock() 

# surfaces
window_size = (1920, 1019)
text_surface = pygame.Surface(window_size, pygame.SRCALPHA)
level_surface = pygame.Surface(window_size)
window = pygame.display.set_mode(window_size)

pygame.display.set_caption(NAME)

print("[DEBUG]: Loading assets.")

# ---- sprites ---
file_path = ""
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
    raise FileNotFoundError(f'[CRITICAL]: Missing file at path: {file_path}, you should redownload the game')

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
    raise FileNotFoundError(f'[CRITICAL]: Missing file at path: {file_path}, you should redownload the game')

player = Player()
game = Game()
level = Level()

# in case i forget
#print("[DEBUG]: ")
#print("[INFO]: ")
#print("[WARNING]: ")
#print("[ERROR]: ")
#print("[CRITICAL]: ")

pygame.mixer.music.set_volume(0)
pygame.mixer.music.play(-1)

FPS = 120
LAG_FRAME_CAP = 10
frame_count = 0

print(f'[INFO]: Loading the game in version {VERSION_STR}')

while True:
    # delta time
    delta_time = clock.tick_busy_loop(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            print("[INFO]: Exiting the program")
            exit()

    frame_count += 1

    if (delta_time > (1 / FPS) * LAG_FRAME_CAP) and frame_count > 20:
        print("[WARNING]: Was lagging")
        delta_time = (1 / FPS) * LAG_FRAME_CAP

    player.loop()

    game.update_level()

    if game.level != game.last_level:
        game.last_level = game.level.copy()
        game.update()

    level.loop()

    game.draw()