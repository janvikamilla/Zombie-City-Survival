import tkinter as tk
import random
import math

from settings import *
from player import Player
from zombie import Zombie
from bullets import Bullet


# ================= INITIALIZATION =================

root = tk.Tk()
root.title("ZOMBIE CITY: THE LAST SURVIVOR")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.resizable(False, False)

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg="#151515",
    highlightthickness=0
)
canvas.pack()

player = Player()

zombies = []
bullets = []

keys = set()

ammo = MAX_AMMO
score = 0
kills = 0

state = "menu"


# ================= BACKGROUND =================

def draw_background():

    canvas.create_rectangle(
        0, 0, WIDTH, HEIGHT,
        fill="#171717",
        outline=""
    )

    # Road
    canvas.create_rectangle(
        0, 220, WIDTH, 390,
        fill="#292929",
        outline=""
    )

    # Road markings
    for x in range(0, WIDTH, 100):
        canvas.create_rectangle(
            x, 302, x + 45, 308,
            fill="#777777",
            outline=""
        )

    # Buildings
    buildings = [
        (20, 20, 170, 190),
        (210, 20, 360, 190),
        (550, 20, 700, 190),
        (740, 20, 880, 190),
        (20, 420, 170, 580),
        (210, 420, 360, 580),
        (550, 420, 700, 580),
        (740, 420, 880, 580)
    ]

    for x1, y1, x2, y2 in buildings:

        canvas.create_rectangle(
            x1, y1, x2, y2,
            fill="#303030",
            outline="#555555",
            width=3
        )

        for wx in range(x1 + 20, x2 - 10, 45):
            for wy in range(y1 + 25, y2 - 10, 45):

                canvas.create_rectangle(
                    wx, wy, wx + 18, wy + 20,
                    fill="#151515",
                    outline="#666666"
                )

    # Blood moon
    canvas.create_oval(
        690, 35, 790, 135,
        fill="#8b1010",
        outline="#c52b2b",
        width=3
    )


# ================= PLAYER =================

def draw_player():

    canvas.create_oval(
        player.x - 14,
        player.y - 14,
        player.x + 14,
        player.y + 14,
        fill="#168cff",
        outline="white",
        width=2
    )

    canvas.create_oval(
        player.x - 5,
        player.y - 5,
        player.x + 5,
        player.y + 5,
        fill="white"
    )


# ================= ZOMBIES =================

def spawn_zombies():

    global zombies

    zombies = []

    positions = [
        (100, 300),
        (800, 300),
        (450, 100),
        (450, 500),
        (750, 500)
    ]

    for x, y in positions:
        zombies.append(Zombie(x, y))


def draw_zombies():

    for zombie in zombies:

        canvas.create_oval(
            zombie.x - 15,
            zombie.y - 15,
            zombie.x + 15,
            zombie.y + 15,
            fill="#558b2f",
            outline="#a5d66a",
            width=2
        )

        canvas.create_oval(
            zombie.x - 7,
            zombie.y - 5,
            zombie.x - 2,
            zombie.y,
            fill="red"
        )

        canvas.create_oval(
            zombie.x + 3,
            zombie.y - 5,
            zombie.x + 8,
            zombie.y,
            fill="red"
        )


# ================= SHOOTING =================

def shoot():

    global ammo

    if ammo <= 0 or not zombies:
        return

    ammo -= 1

    nearest = min(
        zombies,
        key=lambda z: math.hypot(
            z.x - player.x,
            z.y - player.y
        )
    )

    bullets.append(
        Bullet(
            player.x,
            player.y,
            nearest.x,
            nearest.y
        )
    )


def reload():

    global ammo

    ammo = MAX_AMMO


# ================= GAME UPDATE =================

def update_game():

    global kills, score

    if state != "playing":
        return

    # Player movement
    dx = 0
    dy = 0

    if "w" in keys or "up" in keys:
        dy -= 1

    if "s" in keys or "down" in keys:
        dy += 1

    if "a" in keys or "left" in keys:
        dx -= 1

    if "d" in keys or "right" in keys:
        dx += 1

    # Normalize diagonal movement
    if dx != 0 and dy != 0:
        dx *= 0.707
        dy *= 0.707

    player.move(dx, dy)

    player.x = max(15, min(WIDTH - 15, player.x))
    player.y = max(15, min(HEIGHT - 15, player.y))

    # Zombie movement
    for zombie in zombies:

        zombie.chase(player.x, player.y)

        distance = math.hypot(
            player.x - zombie.x,
            player.y - zombie.y
        )

        if distance < 25:
            player.take_damage(0.3)

    # Bullet movement
    for bullet in bullets[:]:

        bullet.move()

        if not (
            0 < bullet.x < WIDTH
            and 0 < bullet.y < HEIGHT
        ):
            bullets.remove(bullet)
            continue

        # Zombie collision
        for zombie in zombies[:]:

            distance = math.hypot(
                bullet.x - zombie.x,
                bullet.y - zombie.y
            )

            if distance < 20:

                if bullet in bullets:
                    bullets.remove(bullet)

                if zombie in zombies:
                    zombies.remove(zombie)

                    kills += 1
                    score += 100

                break

    # Game over
    if player.health <= 0:
        show_game_over()
        return

    # Level complete
    if kills >= ZOMBIE_COUNT:
        show_level_complete()
        return

    draw_game()

    root.after(30, update_game)


# ================= DRAW GAME =================

def draw_game():

    canvas.delete("all")

    draw_background()
    draw_player()
    draw_zombies()

    # Bullets
    for bullet in bullets:

        canvas.create_oval(
            bullet.x - 4,
            bullet.y - 4,
            bullet.x + 4,
            bullet.y + 4,
            fill="yellow",
            outline="orange"
        )

    # HUD
    canvas.create_rectangle(
        10, 10, 290, 100,
        fill="#080808",
        outline="#777777",
        width=2
    )

    canvas.create_text(
        25, 25,
        text=f"HEALTH: {int(player.health)}",
        fill="#ff4444",
        font=("Arial", 13, "bold"),
        anchor="w"
    )

    canvas.create_text(
        25, 50,
        text=f"AMMO: {ammo}/{MAX_AMMO}",
        fill="white",
        font=("Arial", 13, "bold"),
        anchor="w"
    )

    canvas.create_text(
        25, 75,
        text=f"SCORE: {score}   KILLS: {kills}/{ZOMBIE_COUNT}",
        fill="#ffcc33",
        font=("Arial", 12, "bold"),
        anchor="w"
    )

    canvas.create_text(
        WIDTH // 2, 25,
        text="LEVEL 1: THE ABANDONED STREETS",
        fill="#ff4444",
        font=("Arial", 17, "bold")
    )


# ================= BUTTON =================

def button(text, x1, y1, x2, y2, command):

    canvas.create_rectangle(
        x1, y1, x2, y2,
        fill="#550b0b",
        outline="#ff3333",
        width=2,
        tags="button"
    )

    canvas.create_text(
        (x1 + x2) // 2,
        (y1 + y2) // 2,
        text=text,
        fill="white",
        font=("Arial", 15, "bold"),
        tags="button"
    )

    canvas.tag_bind(
        "button",
        "<Button-1>",
        lambda event: command()
    )


# ================= MAIN MENU =================

def show_menu():

    global state

    state = "menu"

    canvas.delete("all")

    canvas.create_rectangle(
        0, 0, WIDTH, HEIGHT,
        fill="#101010",
        outline=""
    )

    canvas.create_oval(
        620, 40, 830, 250,
        fill="#8b1010",
        outline="#d52b2b",
        width=4
    )

    canvas.create_text(
        WIDTH // 2, 130,
        text="ZOMBIE CITY",
        fill="#d71919",
        font=("Arial", 48, "bold")
    )

    canvas.create_text(
        WIDTH // 2, 190,
        text="THE LAST SURVIVOR",
        fill="white",
        font=("Arial", 23, "bold")
    )

    canvas.create_text(
        WIDTH // 2, 250,
        text="THE WORLD HAS FALLEN...",
        fill="#999999",
        font=("Arial", 15, "italic")
    )

    button(
        "PLAY LEVEL 1",
        330, 320, 570, 370,
        start_game
    )

    button(
        "QUIT",
        330, 410, 570, 460,
        root.destroy
    )


# ================= START GAME =================

def start_game():

    global state, player
    global ammo, score, kills
    global bullets, keys

    state = "playing"

    player = Player()

    ammo = MAX_AMMO
    score = 0
    kills = 0

    bullets = []
    keys = set()

    spawn_zombies()

    canvas.focus_set()

    draw_game()

    update_game()


# ================= GAME OVER =================

def show_game_over():

    global state

    state = "gameover"

    canvas.delete("all")

    canvas.create_rectangle(
        0, 0, WIDTH, HEIGHT,
        fill="#100000",
        outline=""
    )

    canvas.create_text(
        WIDTH // 2, 180,
        text="YOU DIED",
        fill="red",
        font=("Arial", 55, "bold")
    )

    canvas.create_text(
        WIDTH // 2, 260,
        text=f"FINAL SCORE: {score}",
        fill="white",
        font=("Arial", 22, "bold")
    )

    button(
        "RETRY",
        330, 340, 570, 390,
        start_game
    )

    button(
        "MAIN MENU",
        330, 420, 570, 470,
        show_menu
    )


# ================= LEVEL COMPLETE =================

def show_level_complete():

    global state

    state = "complete"

    canvas.delete("all")

    canvas.create_rectangle(
        0, 0, WIDTH, HEIGHT,
        fill="#061006",
        outline=""
    )

    canvas.create_text(
        WIDTH // 2, 160,
        text="LEVEL 1 COMPLETE!",
        fill="#66ff66",
        font=("Arial", 42, "bold")
    )

    canvas.create_text(
        WIDTH // 2, 240,
        text="YOU SURVIVED THE ABANDONED STREETS",
        fill="white",
        font=("Arial", 17, "bold")
    )

    canvas.create_text(
        WIDTH // 2, 300,
        text=f"SCORE: {score}",
        fill="#ffcc33",
        font=("Arial", 22, "bold")
    )

    button(
        "MAIN MENU",
        330, 420, 570, 480,
        show_menu
    )


# ================= KEYBOARD =================

def key_down(event):

    key = event.keysym.lower()

    if state == "playing":

        keys.add(key)

        if key == "space":
            shoot()

        elif key == "r":
            reload()

        elif key == "escape":
            show_menu()


def key_up(event):

    key = event.keysym.lower()

    keys.discard(key)


root.bind("<KeyPress>", key_down)
root.bind("<KeyRelease>", key_up)


# ================= START =================

show_menu()

root.mainloop()
