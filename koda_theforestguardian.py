import pgzrun
import pygame
from pygame import Rect

# --- Configurações da Janela ---
WIDTH = 800
HEIGHT = 600
TITLE = "Koda, The Forest Guardian"
SCALE = 1.5 

# --- Estados do Jogo ---
MENU, PLAYING, GAME_OVER, WON = 0, 1, 2, 3
state = MENU
sound_on = True

# --- Utilitários de Escala ---
def get_scaled_img(image_name):
    img = images.load(image_name)
    new_size = (int(img.get_width() * SCALE), int(img.get_height() * SCALE))
    return pygame.transform.scale(img, new_size)

def setup_actor(actor, image_name):
    actor._surf = get_scaled_img(image_name)
    actor._update_pos()

# --- Classes ---
class AnimatedSprite:
    def __init__(self, frames, pos):
        self.frames = frames
        self.frame_index = 0
        self.actor = Actor(frames[0], pos)
        self.update_appearance()
        self.animation_speed = 0.15
        self.timer = 0

    def update_appearance(self):
        setup_actor(self.actor, self.frames[self.frame_index])

    def update_animation(self, dt):
        self.timer += dt
        if self.timer >= self.animation_speed:
            self.timer = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.update_appearance()

    def draw(self):
        self.actor.draw()

class Player(AnimatedSprite):
    def __init__(self, pos):
        super().__init__(['koda_parado'], pos)
        self.velocity_y = 0
        self.speed = 5
        self.jump_strength = -18
        self.is_jumping = False
        self.score = 0

    def update(self, dt, platforms):
        moving = False
        if keyboard.left:
            self.actor.x -= self.speed
            moving = True
        if keyboard.right:
            self.actor.x += self.speed
            moving = True

        self.velocity_y += 0.8
        self.actor.y += self.velocity_y

        # Colisão com plataformas
        for plat in platforms:
            if self.actor.colliderect(plat) and self.velocity_y > 0:
                if self.actor.bottom <= plat.top + 20:
                    self.actor.bottom = plat.top
                    self.velocity_y = 0
                    self.is_jumping = False

        if keyboard.up and not self.is_jumping:
            self.velocity_y = self.jump_strength
            self.is_jumping = True

        # Troca de Sprites
        new_frames = ['koda_parado']
        if self.is_jumping:
            new_frames = ['koda_pula1', 'koda_pula2']
        elif moving:
            new_frames = ['koda_anda1', 'koda_anda2', 'koda_anda3', 'koda_anda4']
        
        if new_frames != self.frames:
            self.frames = new_frames
            self.frame_index = 0
            
        self.update_animation(dt)

class Enemy(AnimatedSprite):
    def __init__(self, pos, dist):
        super().__init__(['enemy'], pos)
        self.start_x = pos[0]
        self.dist = dist
        self.dir = 1

    def update(self, dt):
        self.actor.x += 2 * self.dir
        if abs(self.actor.x - self.start_x) > self.dist:
            self.dir *= -1
        self.update_animation(dt)

# --- Definição de Objetos e Botões ---
platform_rects = [
    Rect(0, 550, 800, 50),   # Chão
    Rect(200, 400, 150, 40), # Plataforma 1
    Rect(500, 300, 150, 40)  # Plataforma 2
]

# Botões do Menu
btn_start = Rect(300, 200, 200, 50)
btn_sound = Rect(300, 300, 200, 50)
btn_exit = Rect(300, 400, 200, 50)

# Botão da tela de Game Over
btn_retry = Rect(300, 420, 200, 50)

# --- Lógica de Reset ---
def reset_game():
    global koda, apples, enemies, trophy
    koda = Player((100, 450))
    
    apples = []
    for pos in [(250, 340), (350, 340), (550, 240), (650, 240)]:
        a = Actor('apple', pos)
        setup_actor(a, 'apple')
        apples.append(a)

    trophy = Actor('trofeu', (730, 485))
    setup_actor(trophy, 'trofeu')

    enemies = [Enemy((400, 510), 120)]

# Inicialização inicial
reset_game()

# --- Funções de Desenho ---
def draw_terrain():
    img = get_scaled_img('terrain')
    t_w, t_h = img.get_width(), img.get_height()
    for plat in platform_rects:
        for x in range(plat.left, plat.right, t_w):
            for y in range(plat.top, plat.bottom, t_h):
                screen.blit(img, (x, y))

def draw():
    screen.clear()
    # Fundo fixo para todos os estados
    bg_img = get_scaled_img('background-sky')
    for x in range(0, WIDTH, bg_img.get_width()):
        for y in range(0, HEIGHT, bg_img.get_height()):
            screen.blit(bg_img, (x, y))

    if state == MENU:
        screen.draw.filled_rect(btn_start, "darkgreen")
        screen.draw.text("COMEÇAR JOGO", center=btn_start.center, shadow=(1,1))
        screen.draw.filled_rect(btn_sound, "darkblue")
        screen.draw.text(f"SOM: {'ON' if sound_on else 'OFF'}", center=btn_sound.center)
        screen.draw.filled_rect(btn_exit, "darkred")
        screen.draw.text("SAIR", center=btn_exit.center)

    elif state == PLAYING:
        draw_terrain()
        for a in apples: a.draw()
        trophy.draw()
        for e in enemies: e.draw()
        koda.draw()
        screen.draw.text(f"Maçãs: {koda.score}", (20, 20), color="white", fontsize=40, shadow=(1,1))

    elif state == WON:
        screen.draw.text("VITÓRIA!", center=(WIDTH//2, HEIGHT//2 - 60), fontsize=80, color="gold", shadow=(2,2))
        screen.draw.text(f"Koda coletou {koda.score} maçãs!", center=(WIDTH//2, HEIGHT//2), fontsize=40)
        screen.draw.text("Clique para voltar ao Menu", center=(WIDTH//2, HEIGHT//2 + 60), fontsize=30, color="white")

    elif state == GAME_OVER:
        screen.draw.text("GAME OVER", center=(WIDTH//2, HEIGHT//2 - 60), fontsize=80, color="red", shadow=(2,2))
        screen.draw.text("Koda foi pego!", center=(WIDTH//2, HEIGHT//2), fontsize=40)
        screen.draw.filled_rect(btn_retry, "darkred")
        screen.draw.text("TENTAR DE NOVO", center=btn_retry.center)

# --- Atualização de Lógica ---
def update(dt):
    global state
    if state == PLAYING:
        koda.update(dt, platform_rects)
        
        # Lógica de Inimigos
        for e in enemies[:]:
            e.update(dt)
            if koda.actor.colliderect(e.actor):
                # Se pular em cima (metade superior)
                if koda.velocity_y > 0 and koda.actor.bottom < e.actor.centery + 10:
                    enemies.remove(e)
                    koda.velocity_y = -10
                else:
                    state = GAME_OVER

        # Coleta de Maçãs
        for a in apples[:]:
            if koda.actor.colliderect(a):
                apples.remove(a)
                koda.score += 1

        # Vitória
        if koda.actor.colliderect(trophy):
            state = WON

# --- Input do Mouse ---
def on_mouse_down(pos):
    global state, sound_on
    if state == MENU:
        if btn_start.collidepoint(pos): 
            reset_game()
            state = PLAYING
        elif btn_sound.collidepoint(pos): 
            sound_on = not sound_on
        elif btn_exit.collidepoint(pos): 
            exit()
    
    elif state == WON:
        state = MENU

    elif state == GAME_OVER:
        if btn_retry.collidepoint(pos):
            reset_game()
            state = PLAYING

pgzrun.go()