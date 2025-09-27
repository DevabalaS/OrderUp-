import pygame
import random
import sys

# Initialize pygame and mixer for sound
pygame.init()
pygame.mixer.init()

# Load sounds (make sure coin_flip.wav exists in the same folder)
try:
    coin_sound = pygame.mixer.Sound("coin_flip.wav")
except:
    coin_sound = None  # No sound if file not found

# Screen setup
WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Memory Coin Race (1 to 10)")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
DARKGOLD = (218, 165, 32)
RED = (200, 0, 0)
BLUE = (0, 100, 200)
GREEN = (0, 200, 0)

# Fonts
font = pygame.font.SysFont(None, 40)
big_font = pygame.font.SysFont(None, 60)

# Coins setup
coins = list(range(1, 11))
random.shuffle(coins)
coin_positions = [(80 + i * 80, HEIGHT // 2) for i in range(10)]
revealed = [False] * 10

# Game state
next_required = 1
turn = 0  # 0 = Player1, 1 = Player2
winner = None
turn_active = True

clock = pygame.time.Clock()


def draw_coin(x, y, radius, text=None, revealed=False):
    pygame.draw.circle(screen, GOLD if revealed else BLACK, (x, y), radius)
    pygame.draw.circle(screen, DARKGOLD, (x, y), radius, 3)
    if text is not None:
        txt = font.render(str(text), True, BLACK if revealed else WHITE)
        screen.blit(txt, (x - txt.get_width() // 2, y - txt.get_height() // 2))


def flip_animation(x, y, radius, number, correct):
    """Flip animation: shrink -> show -> expand"""
    if coin_sound:
        coin_sound.play()
    for scale in range(100, 0, -20):
        screen.fill(WHITE)
        draw_all_coins()
        pygame.draw.ellipse(screen, GOLD if correct else RED,
                            (x - radius * scale / 100, y - radius, 2 * radius * scale / 100, 2 * radius))
        pygame.display.flip()
        clock.tick(30)

    for scale in range(0, 101, 20):
        screen.fill(WHITE)
        draw_all_coins()
        pygame.draw.ellipse(screen, GOLD if correct else RED,
                            (x - radius * scale / 100, y - radius, 2 * radius * scale / 100, 2 * radius))
        if scale > 50:
            txt = font.render(str(number), True, BLACK)
            screen.blit(txt, (x - txt.get_width() // 2, y - txt.get_height() // 2))
        pygame.display.flip()
        clock.tick(30)


def draw_all_coins():
    for i, (x, y) in enumerate(coin_positions):
        draw_coin(x, y, 30, coins[i] if revealed[i] else "?", revealed[i])


# Game loop
running = True
while running:
    screen.fill(WHITE)
    draw_all_coins()

    # Status
    if winner:
        win_text = big_font.render(f"{winner} Wins! 🎉", True, GREEN)
        screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, 50))
    else:
        turn_text = font.render(f"Player {turn + 1}'s Turn", True, BLUE)
        screen.blit(turn_text, (WIDTH // 2 - turn_text.get_width() // 2, 50))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and winner is None and turn_active:
            pos = pygame.mouse.get_pos()
            for i, (x, y) in enumerate(coin_positions):
                distance = ((pos[0] - x) ** 2 + (pos[1] - y) ** 2) ** 0.5
                if distance <= 30 and not revealed[i]:
                    chosen_value = coins[i]
                    correct = (chosen_value == next_required)

                    flip_animation(x, y, 30, chosen_value, correct)
                    revealed[i] = True

                    if correct:
                        next_required += 1
                        if next_required > 10:
                            winner = f"Player {turn + 1}"
                    else:
                        turn_active = False
                    break

    pygame.display.flip()
    clock.tick(30)

    # If turn ended, flip back all coins and reset next_required
    if not turn_active and winner is None:
        pygame.time.delay(1000)
        revealed = [False] * 10
        next_required = 1
        turn = 1 - turn
        turn_active = True
