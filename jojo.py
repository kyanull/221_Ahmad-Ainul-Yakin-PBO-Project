import pygame
import random
import sys

pygame.init()

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 500
FPS = 60

# Warna
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

class GameObject:

    def __init__(self, x, y, size, color):
        self.x = x
        self.y = y
        self.size = size
        self.color = color
        self.rect = pygame.Rect(x, y, size, size)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)

    def update_rect(self):
        self.rect.x = self.x
        self.rect.y = self.y

    def get_rect(self):
        return self.rect


class Player(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 40, BLUE)
        self.speed = 5
        self.score = 0

    def move_left(self):
        if self.x > 0:
            self.x -= self.speed
            self.update_rect()

    def move_right(self):
        if self.x < SCREEN_WIDTH - self.size:
            self.x += self.speed
            self.update_rect()

    def move_up(self):
        if self.y > 0:
            self.y -= self.speed
            self.update_rect()

    def move_down(self):
        if self.y < SCREEN_HEIGHT - self.size:
            self.y += self.speed
            self.update_rect()

    def add_score(self, points):
        self.score += points

    def get_score(self):
        return self.score


class Enemy(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 40, RED)
        self.speed_x = random.choice([-3, -2, 2, 3])
        self.speed_y = random.choice([-3, -2, 2, 3])

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y

        if self.x <= 0 or self.x >= SCREEN_WIDTH - self.size:
            self.speed_x = -self.speed_x
        if self.y <= 0 or self.y >= SCREEN_HEIGHT - self.size:
            self.speed_y = -self.speed_y

        self.update_rect()


class Coin(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 25, YELLOW)
        self.value = 10

    def get_value(self):
        return self.value


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Coin Dash - Simple PBO Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.running = True
        self.game_over = False

        self.player = Player(SCREEN_WIDTH // 2 - 20, SCREEN_HEIGHT - 60)
        self.enemies = []
        self.coins = []

        for _ in range(3):
            x = random.randint(0, SCREEN_WIDTH - 40)
            y = random.randint(0, SCREEN_HEIGHT - 40)
            self.enemies.append(Enemy(x, y))

        for _ in range(5):
            x = random.randint(0, SCREEN_WIDTH - 25)
            y = random.randint(0, SCREEN_HEIGHT - 25)
            self.coins.append(Coin(x, y))

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.player.move_left()
        if keys[pygame.K_RIGHT]:
            self.player.move_right()
        if keys[pygame.K_UP]:
            self.player.move_up()
        if keys[pygame.K_DOWN]:
            self.player.move_down()

    def update(self):
        if self.game_over:
            return

        for enemy in self.enemies:
            enemy.update()

        for enemy in self.enemies:
            if self.player.get_rect().colliderect(enemy.get_rect()):
                self.game_over = True
                return

        for coin in self.coins[:]:
            if self.player.get_rect().colliderect(coin.get_rect()):
                self.player.add_score(coin.get_value())
                self.coins.remove(coin)
                new_x = random.randint(0, SCREEN_WIDTH - 25)
                new_y = random.randint(0, SCREEN_HEIGHT - 25)
                self.coins.append(Coin(new_x, new_y))

    def draw(self):
        self.screen.fill(BLACK)

        for x in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 50):
            pygame.draw.line(self.screen, GRAY, (0, y), (SCREEN_WIDTH, y), 1)

        self.player.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        for coin in self.coins:
            coin.draw(self.screen)

        score_text = self.font.render(f"Score: {self.player.get_score()}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

        coin_text = self.font.render(f"Coins: {len(self.coins)}", True, YELLOW)
        self.screen.blit(coin_text, (10, 50))

        control_text = self.font.render("Arrow Keys to Move", True, GRAY)
        self.screen.blit(control_text, (SCREEN_WIDTH - 220, 10))

        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))

            game_over_text = self.font.render("GAME OVER!", True, RED)
            score_text = self.font.render(f"Final Score: {self.player.get_score()}", True, WHITE)
            restart_text = self.font.render("Press R to Restart or Q to Quit", True, GREEN)

            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))

            self.screen.blit(game_over_text, game_over_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(restart_text, restart_rect)

        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.restart()
                    if event.key == pygame.K_q:
                        self.running = False

    def restart(self):
        self.player = Player(SCREEN_WIDTH // 2 - 20, SCREEN_HEIGHT - 60)
        self.enemies = []
        self.coins = []

        for _ in range(3):
            x = random.randint(0, SCREEN_WIDTH - 40)
            y = random.randint(0, SCREEN_HEIGHT - 40)
            self.enemies.append(Enemy(x, y))

        for _ in range(5):
            x = random.randint(0, SCREEN_WIDTH - 25)
            y = random.randint(0, SCREEN_HEIGHT - 25)
            self.coins.append(Coin(x, y))

        self.game_over = False

    def run(self):
        while self.running:
            self.handle_events()
            self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()