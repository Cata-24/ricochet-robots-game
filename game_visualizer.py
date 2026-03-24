import pygame
import sys
from ricochet_robots import RicochetRobots
from game_state import GameState
import tkinter as tk
from tkinter import filedialog
import json

CELL_SIZE = 40
BOARD_SIZE = 16

UI_HEIGHT = 60
WIDTH = CELL_SIZE * BOARD_SIZE
HEIGHT = (CELL_SIZE * BOARD_SIZE) + UI_HEIGHT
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
        self.game = game_logic
        
        self.width = self.game.size * CELL_SIZE
        self.height = (self.game.size * CELL_SIZE) + UI_HEIGHT
        
        pygame.init()
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption(f"Ricochet Robots - {self.game.size}x{self.game.size}")
        self.clock = pygame.time.Clock()
        
        self.current_state = self.game.start_state
        self.selected_robot = None
        self.move_count = 0
        
        self.winning = False
        self.win_time = 0
        self.win_delay = 2000
        
        self.level_queue = []
        
        self.algorithms = ['BFS', 'DFS', "Iterative Deepening", "Uniform Cost", 'Greedy', 'A*', "Weighted A*"]
        self.selected_algo_idx = 0
        
        self.algo_btn_rect = pygame.Rect(self.width - 510, 10, 180, 40)
        self.hint_btn_rect = pygame.Rect(self.width - 320, 10, 70, 40)
        self.solve_btn_rect = pygame.Rect(self.width - 240, 10, 70, 40)
        self.load_btn_rect = pygame.Rect(self.width - 160, 10, 70, 40)
        self.reset_btn_rect = pygame.Rect(self.width - 80, 10, 70, 40)
    
    def trigger_file_dialog(self):
        root = tk.Tk()
        root.withdraw()
        
        filepaths = filedialog.askopenfilenames(
            title="Select Level Files",
            filetypes=[("JSON Files", "*.json")]
        )
        
        if filepaths:
            self.level_queue = list(filepaths)
            self.advance_game()
            
    def advance_game(self):
        if self.level_queue:
            filepath = self.level_queue.pop(0)
            with open(filepath, 'r') as f:
                config = json.load(f)
            self.game = RicochetRobots(config=config)
        else:
            self.game = RicochetRobots(board_size=self.game.size)
            
        self.reset_game()
            
    def draw_board_elements(self):
        for target in self.game.targets:
            t_y, t_x = target['pos']
            t_color = COLOR_MAP[target['color']]
            
            rect = pygame.Rect(t_x * CELL_SIZE, (t_y * CELL_SIZE) + UI_HEIGHT, CELL_SIZE, CELL_SIZE)
            if target['color'] == 'any':
                pygame.draw.rect(self.screen, t_color, rect, 6) 
            else:
                pygame.draw.rect(self.screen, t_color, rect, 4)
        
        for (y1, x1), (y2, x2) in self.game.walls:
            if x1 == x2:
                wall_y = max(y1, y2) * CELL_SIZE
                pygame.draw.line(self.screen, BLACK, (x1*CELL_SIZE, wall_y + UI_HEIGHT), ((x1+1)*CELL_SIZE, wall_y + UI_HEIGHT), 4)
            else:
                wall_x = max(x1, x2) * CELL_SIZE
                pygame.draw.line(self.screen, BLACK, (wall_x, UI_HEIGHT + (y1*CELL_SIZE)), (wall_x, UI_HEIGHT + ((y1+1)*CELL_SIZE)), 4)

    def draw_robots(self):
        for i, (r_y, r_x) in enumerate(self.current_state.robot_positions):
            pixel_x = (r_x * CELL_SIZE) + (CELL_SIZE // 2)
            pixel_y = (r_y * CELL_SIZE) + (CELL_SIZE // 2) + UI_HEIGHT
            
            color_name = self.game.colors[i]
            color_rgb = COLOR_MAP[color_name] 
            pygame.draw.circle(self.screen, color_rgb, (pixel_x, pixel_y), CELL_SIZE // 3)
            
            if self.selected_robot == i:
                pygame.draw.circle(self.screen, BLACK, (pixel_x, pixel_y), CELL_SIZE // 3, 3)

    def draw_highlights(self):
        if self.selected_robot is None:
            return
            
        color_name = self.game.colors[self.selected_robot]
        color_rgb = COLOR_MAP[color_name]
        highlight_surface = pygame.Surface((CELL_SIZE, CELL_SIZE))
        highlight_surface.set_alpha(100)
        highlight_surface.fill(color_rgb)
        
        for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            dest = self.game.get_destination(self.current_state, self.selected_robot, direction)
            if dest != self.current_state.robot_positions[self.selected_robot]:
                self.screen.blit(highlight_surface, (dest[1] * CELL_SIZE, (dest[0] * CELL_SIZE) + UI_HEIGHT))
            
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
                
        if self.winning:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            
            if self.reset_btn_rect.collidepoint(mouse_pos):
                self.reset_game()
                return
            
            if self.load_btn_rect.collidepoint(mouse_pos):
                self.trigger_file_dialog()
                return
            
            if self.algo_btn_rect.collidepoint(mouse_pos):
                self.selected_algo_idx = (self.selected_algo_idx + 1) % len(self.algorithms)
                return

            if self.hint_btn_rect.collidepoint(mouse_pos):
                self.execute_hint()
                return

            if self.solve_btn_rect.collidepoint(mouse_pos):
                self.execute_solve()
                return
            
            if mouse_pos[1] > UI_HEIGHT:
                clicked_col = mouse_pos[0] // CELL_SIZE
                clicked_row = (mouse_pos[1] - UI_HEIGHT) // CELL_SIZE
                
                self.selected_robot = None
                for i, (r_y, r_x) in enumerate(self.current_state.robot_positions):
                    if r_x == clicked_col and r_y == clicked_row:
                        self.selected_robot = i
                        break

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.reset_game()
                
            if self.selected_robot is not None:
                direction = None
                if event.key == pygame.K_UP: 
                    direction = (-1, 0)
                elif event.key == pygame.K_DOWN: 
                    direction = (1, 0)
                elif event.key == pygame.K_LEFT: 
                    direction = (0, -1)
                elif event.key == pygame.K_RIGHT: 
                    direction = (0, 1)

                if direction:
                    new_pos = self.game.get_destination(self.current_state, self.selected_robot, direction)
                    if new_pos != self.current_state.robot_positions[self.selected_robot]:
                        self.move_count += 1
                        new_positions = list(self.current_state.robot_positions)
                        new_positions[self.selected_robot] = new_pos
                        self.current_state = GameState(tuple(new_positions))

    def draw_grid(self):
        self.screen.fill(WHITE)
        for row in range(self.game.size):
            for col in range(self.game.size):
                rect = pygame.Rect(col * CELL_SIZE, (row * CELL_SIZE) + UI_HEIGHT, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, GRAY, rect, 1)
                
    def draw_ui(self):
        pygame.draw.rect(self.screen, (220, 220, 220), (0, 0, self.width, UI_HEIGHT))
        
        ui_font = pygame.font.SysFont('Arial', 24, bold=True)
        move_text = ui_font.render(f"Moves: {self.move_count}", True, BLACK)
        self.screen.blit(move_text, (20, (UI_HEIGHT // 2) - 12))
        
        current_algo = self.algorithms[self.selected_algo_idx]

        buttons = [
            (self.algo_btn_rect, current_algo),
            (self.hint_btn_rect, "HINT"),
            (self.solve_btn_rect, "SOLVE"),
            (self.load_btn_rect, "LOAD"),
            (self.reset_btn_rect, "RESET")
        ]

        for btn_rect, text in buttons:
            is_algo_btn = text in self.algorithms
            
            if btn_rect.collidepoint(pygame.mouse.get_pos()):
                color = (130, 180, 220) if is_algo_btn else (150, 150, 150)
            else:
                color = (170, 210, 250) if is_algo_btn else (180, 180, 180)
                
            pygame.draw.rect(self.screen, color, btn_rect)
            pygame.draw.rect(self.screen, BLACK, btn_rect, 2)
            
            display_text = f"{text} ▶" if is_algo_btn else text
            
            btn_font = pygame.font.SysFont('Arial', 16, bold=True)
            text_surf = btn_font.render(display_text, True, BLACK)
            self.screen.blit(text_surf, text_surf.get_rect(center=btn_rect.center))

    def draw_win_screen(self):
        if self.game.is_goal(self.current_state):
            pygame.font.init()
            font = pygame.font.SysFont(None, 80)
            text = font.render("YOU WIN!", True, YELLOW)
            
            text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            
            bg_rect = text_rect.inflate(40, 40)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            self.screen.blit(text, text_rect)
            
    def reset_game(self):
        self.current_state = self.game.start_state
        self.move_count = 0
        self.selected_robot = None
        self.winning = False
        
    def execute_solve(self):
        current_algo = self.algorithms[self.selected_algo_idx]
        print(f"Executing {current_algo} from current state")

    def execute_hint(self):
        current_algo = self.algorithms[self.selected_algo_idx]
        print(f"Calculating one hint move using {current_algo}")
                
    def run(self):
        running = True
        while running:
            if self.game.is_goal(self.current_state):
                if not self.winning:
                    self.winning = True
                    self.win_time = pygame.time.get_ticks()
                
                if pygame.time.get_ticks() - self.win_time > self.win_delay:
                    self.advance_game()                        
            else:
                self.winning = False
            
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_input(event)

            self.draw_grid()
            self.draw_board_elements()
            self.draw_highlights()
            self.draw_robots()
            self.draw_ui()
            
            if self.winning:
                self.draw_win_screen()
            
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    size = 16
    logic = RicochetRobots(board_size=size)
    
    app = GameVisualizer(logic)
    
    app.run()