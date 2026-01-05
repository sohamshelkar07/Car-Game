import pygame
pygame.init()
import time
import math
from utils import scale_image,blit_rotate_center

FONT = pygame.font.SysFont("arial", 24)
game_over = False
best_lap_time = None

def draw_hud(win, lap_time, best_lap_time, game_over):
    y = 10

    if lap_time > 0:
        text = FONT.render(f"Lap Time: {lap_time/1000:.2f}s", True, (0,0,0),(255,255,255))
        win.blit(text, (10, y))
        y += 30

    if best_lap_time is not None:
        best = FONT.render(f"Best Time: {best_lap_time/1000:.2f}s", True, (0,200,255),(255,255,255))
        win.blit(best, (10, y))

    if game_over:
        msg = FONT.render("Press SPACE to Restart", True, (0,0,0),(255, 215, 0))
        win.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))


lap_start_time = pygame.time.get_ticks()
lap_time = 0
lap_running = True


GRASS = scale_image(pygame.image.load("imgs/grass.jpg"),2.5)
TRACK = scale_image(pygame.image.load("imgs/track.png"),0.9)

TRACK_BORDER = scale_image(pygame.image.load("imgs/track-border.png"),0.9)
TRACK_BORDER_MASK = pygame.mask.from_surface(TRACK_BORDER)

FINISH = pygame.image.load("imgs/finish.png")
FINISH_MASK = pygame.mask.from_surface(FINISH)
FINISH_POSITION = (130,250)

RED_CAR = scale_image(pygame.image.load("imgs/red-car.png"),0.04)
GREEN_CAR = scale_image(pygame.image.load("imgs/green-car.png"),0.55)


WIDTH, HEIGHT = 1280, 720
# WIDTH,HEIGHT = TRACK.get_width(),TRACK.get_height()

WIN  = pygame.display.set_mode((WIDTH,HEIGHT),pygame.RESIZABLE)
pygame.display.set_caption("Racing Game!")

FPS = 60

class AbstractCar:
    IMG = RED_CAR

    def __init__(self,max_vel,rotation_vel):
        self.img = self.IMG
        self.max_vel = max_vel
        self.max = 0
        self.vel = 0
        self.rotation_vel = rotation_vel
        self.angle = 0
        self.x,self.y = self.START_POS
        self.acceleration = 0.1

    def rotate(self,left = False, right = False):
        if left:
            self.angle += self.rotation_vel
        elif right:
            self.angle -= self.rotation_vel

    def draw(self,win):
        blit_rotate_center(win,self.img,(self.x ,self.y),self.angle)

    def move_forward(self):
        self.vel = min(self.vel + self.acceleration,self.max_vel)
        self.move()

    def move_backward(self):
        self.vel = max(self.vel - self.acceleration,-self.max_vel/2)
        self.move()

    def move(self):
        radians = math.radians(self.angle)
        vertical = math.cos(radians)*self.vel
        horizontal = math.sin(radians)*self.vel

        self.y -= vertical
        self.x -= horizontal
    
    def collide(self,mask,x=0,y=0):
        car_mask = pygame.mask.from_surface(self.img)
        offset = (int(self.x - x),int(self.y - y))
        poi = mask.overlap(car_mask,offset) #point of intersection
        return poi

    def reset(self):
        self.x,self.y = self.START_POS
        self.angle = 0
        self.vel = 0

class PlayerCar(AbstractCar):
    IMG = RED_CAR
    START_POS = (180,200)

    def reduce_speed(self):
        self.vel = max(self.vel - self.acceleration/2,0)
        self.move()

    def bounce(self):
        self.vel = -self.vel/2
        self.move()


def draw(win,images,player_car,lap_time,best_lap_time,game_over):
    for img,pos in images:
        win.blit(img,pos)

    player_car.draw(win)
    draw_hud(win, lap_time,best_lap_time,game_over)
    pygame.display.update() 

def move_player(player_car,keys):
    
    moved = False

    

    if keys[pygame.K_a]:
        player_car.rotate(left=True)

    if keys[pygame.K_d]:
        player_car.rotate(right=True)

    if keys[pygame.K_w]:
        moved = True
        player_car.move_forward()

    if keys[pygame.K_s]:
        moved = True
        player_car.move_backward()

    if not moved:
        player_car.reduce_speed()

def draw_timer(win, lap_time):
    seconds = lap_time / 1000
    timer_text = FONT.render(f"Lap Time: {seconds:.2f}s", True, (255, 255, 255))
    win.blit(timer_text, (10, 10))


run = True
clock = pygame.time.Clock()
images = [(GRASS,(0,0)),(TRACK,(0,0)),(FINISH,FINISH_POSITION),(TRACK_BORDER,(0,0))]

player_car = PlayerCar(3,2)

while run:
    clock.tick(FPS)

    keys = pygame.key.get_pressed()

    if lap_running:
        lap_time = pygame.time.get_ticks() - lap_start_time
   

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
            break
        
        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                player_car.reset()
                lap_start_time = pygame.time.get_ticks()
                lap_time = 0
                lap_running = True
                game_over = False
        
        if keys[pygame.K_ESCAPE]:
            run = False
            break
    if not game_over:
        move_player(player_car,keys)

    if player_car.collide(TRACK_BORDER_MASK) != None:
        player_car.bounce()

    finish_poi_collide = player_car.collide(FINISH_MASK,*FINISH_POSITION)
    if finish_poi_collide and not game_over:
        if finish_poi_collide[1]==0:
            player_car.bounce()
        
        else:
            lap_running = False
            game_over = True

            print("GAME OVER — waiting for SPACE")

            if best_lap_time is None or lap_time < best_lap_time:
                best_lap_time = lap_time

            print(f"Lap Completed in {lap_time / 1000:.2f} seconds")

            

    draw(WIN,images,player_car,lap_time,best_lap_time,game_over)

pygame.quit()