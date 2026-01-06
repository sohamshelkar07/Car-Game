import pygame
pygame.init()
import math
from utils import scale_image, blit_rotate_center


FONT = pygame.font.SysFont("arial", 24)
FPS = 60
WIDTH, HEIGHT = 1280, 720

game_over = False
best_lap_time = None
lap_running = True
lap_start_time = pygame.time.get_ticks()
lap_time = 0


GRASS = scale_image(pygame.image.load("imgs/grass.jpg"), 2.5)
TRACK = scale_image(pygame.image.load("imgs/track.png"), 0.9)
TRACK_BORDER = scale_image(pygame.image.load("imgs/track-border.png"), 0.9)
TRACK_BORDER_MASK = pygame.mask.from_surface(TRACK_BORDER)

FINISH = pygame.image.load("imgs/finish.png")
FINISH_MASK = pygame.mask.from_surface(FINISH)
FINISH_POSITION = (130, 250)

RED_CAR = scale_image(pygame.image.load("imgs/red-car.png"), 0.55)
GREY_CAR = scale_image(pygame.image.load("imgs/grey-car.png"), 0.55)
WHITE_CAR = scale_image(pygame.image.load("imgs/white-car.png"), 0.55)


CAR_CONFIGS = {
    "red": {"img": RED_CAR, "max_vel": 2, "rotation": 2},
    "grey": {"img": GREY_CAR, "max_vel": 2.8, "rotation": 2.0},
    "white": {"img": WHITE_CAR, "max_vel": 3.3, "rotation": 3.0}
}


WIN = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Racing Game!")

def draw_controls_text(win):
    x = WIDTH - 260   # right side position
    y = 20

    lines = [
        "Controls:",
        "W - Forward  ",
        "A - Left     ",
        "S - Backward ",
        "D - Right    ",
        "",
        "",
        "",
        "",
        "",
        "",
        "",        "",
        "",
        "",
        "Car Speed:",
        "Red   - Slow",
        "Grey  - Medium",
        "White - Fast"
    ]

    for line in lines:
        text = FONT.render(line, True, (0,0,0), (180, 220, 255)
)
        win.blit(text, (x, y))
        y += 28



def draw_hud(win, lap_time, best_lap_time, game_over):
    y = 10
    if lap_time > 0:
        win.blit(FONT.render(f"Lap Time: {lap_time/1000:.2f}s", True, (0,0,0), (255,255,255)), (10, y))
        y += 30
    if best_lap_time:
        win.blit(FONT.render(f"Best: {best_lap_time/1000:.2f}s", True, (0,200,255), (255,255,255)), (10, y))
    if game_over:
        msg = FONT.render("Press SPACE to Restart", True, (0,0,0), (255,215,0))
        win.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))


class AbstractCar:
    def __init__(self, img, max_vel, rotation):
        self.img = img
        self.max_vel = max_vel
        self.rotation_vel = rotation
        self.vel = 0
        self.angle = 0
        self.acceleration = 0.1
        self.x, self.y = self.START_POS

    def rotate(self, left=False, right=False):
        if left:
            self.angle += self.rotation_vel
        if right:
            self.angle -= self.rotation_vel

    def move(self):
        rad = math.radians(self.angle)
        self.y -= math.cos(rad) * self.vel
        self.x -= math.sin(rad) * self.vel

    def move_forward(self):
        self.vel = min(self.vel + self.acceleration, self.max_vel)
        self.move()

    def move_backward(self):
        self.vel = max(self.vel - self.acceleration, -self.max_vel / 2)
        self.move()

    def reduce_speed(self):
        self.vel = max(self.vel - self.acceleration / 2, 0)
        self.move()

    def draw(self, win):
        blit_rotate_center(win, self.img, (self.x, self.y), self.angle)

    def collide(self, mask, x=0, y=0):
        car_mask = pygame.mask.from_surface(self.img)
        offset = (int(self.x - x), int(self.y - y))
        return mask.overlap(car_mask, offset)

    def bounce(self):
        self.vel = -self.vel / 2
        self.move()

    def reset(self):
        self.x, self.y = self.START_POS
        self.vel = 0
        self.angle = 0

class PlayerCar(AbstractCar):
    START_POS = (180, 200)
    def __init__(self, config):
        super().__init__(config["img"], config["max_vel"], config["rotation"])

# ================== GAME HELPERS ==================
def move_player(car, keys):
    moved = False
    if keys[pygame.K_a]:
        car.rotate(left=True)
    if keys[pygame.K_d]:
        car.rotate(right=True)
    if keys[pygame.K_w]:
        car.move_forward()
        moved = True
    if keys[pygame.K_s]:
        car.move_backward()
        moved = True
    if not moved:
        car.reduce_speed()

def draw(win, images, car):
    for img, pos in images:
        win.blit(img, pos)
    car.draw(win)
    draw_hud(win, lap_time, best_lap_time, game_over)
    draw_controls_text(win)
    pygame.display.update()

# ================== INIT GAME ==================
clock = pygame.time.Clock()
images = [(GRASS,(0,0)), (TRACK,(0,0)), (FINISH,FINISH_POSITION), (TRACK_BORDER,(0,0))]

selected_car = "red"
player_car = PlayerCar(CAR_CONFIGS[selected_car])

run = True

# ================== MAIN LOOP ==================
while run:
    clock.tick(FPS)
    keys = pygame.key.get_pressed()

    if lap_running:
        lap_time = pygame.time.get_ticks() - lap_start_time

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                run = False

            if game_over and event.key == pygame.K_SPACE:
                player_car.reset()
                lap_start_time = pygame.time.get_ticks()
                lap_running = True
                game_over = False

            if event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                old = (player_car.x, player_car.y, player_car.angle)
                selected_car = {pygame.K_1:"red", pygame.K_2:"grey", pygame.K_3:"white"}[event.key]
                player_car = PlayerCar(CAR_CONFIGS[selected_car])
                player_car.x, player_car.y, player_car.angle = old

    if not game_over:
        move_player(player_car, keys)

    if player_car.collide(TRACK_BORDER_MASK):
        player_car.bounce()

    finish_hit = player_car.collide(FINISH_MASK, *FINISH_POSITION)
    if finish_hit and not game_over:
        if finish_hit[1] == 0:
            player_car.bounce()
        else:
            lap_running = False
            game_over = True
            if best_lap_time is None or lap_time < best_lap_time:
                best_lap_time = lap_time

    draw(WIN, images, player_car)

pygame.quit()
