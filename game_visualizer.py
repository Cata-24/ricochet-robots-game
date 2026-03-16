import pygame
import sys
from ricochet_robots import RicochetRobots

CELL_SIZE = 40
BOARD_SIZE = 16
WIDTH = CELL_SIZE * BOARD_SIZE
HEIGHT = CELL_SIZE * BOARD_SIZE
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 200, 0)
ORANGE = (255, 191, 0)
YELLOW = (220, 220, 0)
ANY_COLOR = (100, 100, 100)

COLOR_MAP = {
    'red': RED, 'blue': BLUE, 'green': GREEN, 'orange' : ORANGE , 'yellow': YELLOW, 'any': ANY_COLOR
}

class GameVisualizer:
    def __init__(self, game_logic):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Ricochet Robots")
        self.clock = pygame.time.Clock()
        
        self.game = game_logic
        self.selected_robot = None

    def draw_board_elements(self):
        for target in self.game.targets:
            t_y, t_x = target['pos']
            t_color = COLOR_MAP[target['color']]
            
            rect = pygame.Rect(t_x * CELL_SIZE, t_y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if target['color'] == 'any':
                pygame.draw.rect(self.screen, t_color, rect, 6) 
            else:
                pygame.draw.rect(self.screen, t_color, rect, 4)
        
        for (y1, x1), (y2, x2) in self.game.walls:
            if x1 == x2:
                wall_y = max(y1, y2) * CELL_SIZE
                pygame.draw.line(self.screen, BLACK, (x1*CELL_SIZE, wall_y), ((x1+1)*CELL_SIZE, wall_y), 4)
            else:
                wall_x = max(x1, x2) * CELL_SIZE
                pygame.draw.line(self.screen, BLACK, (wall_x, y1*CELL_SIZE), (wall_x, (y1+1)*CELL_SIZE), 4)

    def draw_robots(self):
        for color_name, (r_y, r_x) in self.game.robots.items():
            pixel_x = (r_x * CELL_SIZE) + (CELL_SIZE // 2)
            pixel_y = (r_y * CELL_SIZE) + (CELL_SIZE // 2)
            
            color_rgb = COLOR_MAP[color_name] 
            pygame.draw.circle(self.screen, color_rgb, (pixel_x, pixel_y), CELL_SIZE // 3)
            
            if self.selected_robot == color_name:
                pygame.draw.circle(self.screen, BLACK, (pixel_x, pixel_y), CELL_SIZE // 3, 3)

    def draw_highlights(self):
        if not self.selected_robot:
            return
            
        color_rgb = COLOR_MAP[self.selected_robot]
        highlight_surface = pygame.Surface((CELL_SIZE, CELL_SIZE))
        highlight_surface.set_alpha(100)
        highlight_surface.fill(color_rgb)
        
        destinations = self.game.get_all_destinations(self.selected_robot)
        for dest_y, dest_x in destinations:
            self.screen.blit(highlight_surface, (dest_x * CELL_SIZE, dest_y * CELL_SIZE))
            
    def handle_input(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            clicked_col, clicked_row = mouse_x // CELL_SIZE, mouse_y // CELL_SIZE
            
            for color, (r_y, r_x) in self.game.robots.items():
                if r_x == clicked_col and r_y == clicked_row:
                    self.selected_robot = color
                    break
        elif event.type == pygame.KEYDOWN and self.selected_robot:
            if event.key == pygame.K_UP:
                self.game.move_robot(self.selected_robot, (-1, 0))
            elif event.key == pygame.K_DOWN:
                self.game.move_robot(self.selected_robot, (1, 0))
            elif event.key == pygame.K_LEFT:
                self.game.move_robot(self.selected_robot, (0, -1))
            elif event.key == pygame.K_RIGHT:
                self.game.move_robot(self.selected_robot, (0, 1))

    def draw_grid(self):
        self.screen.fill(WHITE)
        for x in range(0, WIDTH, CELL_SIZE):
            for y in range(0, HEIGHT, CELL_SIZE):
                rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, GRAY, rect, 1)

    def draw_win_screen(self):
        if self.game.check_win():
            pygame.font.init()
            font = pygame.font.SysFont(None, 80)
            text = font.render("YOU WIN!", True, (0, 255, 0))
            
            text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            
            bg_rect = text_rect.inflate(40, 40)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            self.screen.blit(text, text_rect)

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_input(event)

            self.draw_grid()
            self.draw_board_elements()
            self.draw_highlights()
            self.draw_robots()
            self.draw_win_screen()
            
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    logic = RicochetRobots()
    
    app = GameVisualizer(logic)
    
    app.run()