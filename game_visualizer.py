import pygame
import sys
from ricochet_robots import RicochetRobots
from game_state import GameState
import tkinter as tk
from tkinter import filedialog
import json
from algorithms import solve_bfs, solve_dfs, solve_iterative_deepening, solve_greedy, solve_uniform_cost, solve_astar, solve_weighted_astar
import threading
import math

TARGET_BOARD_SIZE = 640 

BOARD_SIZE = 16 

UI_HEIGHT = 60
FPS = 60

MS_TIME_BETWEEN_AUTO_MOVES = 1000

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

"""
    Provides the graphical interface for the Ricochet Robots game using Pygame.
    Contains all info regarding the UI, sizes, interactions with said UI and respective calls to the logic
"""
class GameVisualizer:

    """
        Initializes the game visualizer with the given game logic object. 
        Uses defined global values above for its parameters.
    """
    def __init__(self, game_logic):
        self.game = game_logic
                
        self.cell_size = TARGET_BOARD_SIZE // self.game.size 
        
        self.width = self.game.size * self.cell_size 
        self.height = self.width + UI_HEIGHT
        
        pygame.init()
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption(f"Ricochet Robots - {self.game.size}x{self.game.size}")
        self.clock = pygame.time.Clock()
        
        self.current_state = self.game.start_state
        self.selected_robot = None
        self.move_count = 0
        self.hint_queue = []
        
        self.winning = False
        self.win_time = 0
        self.win_delay = 2000
        
        self.level_queue = []
        
        self.algorithms = ['BFS', 'DFS', "Iterative Deepening", "Uniform Cost", 'Greedy', 'A*', "Weighted A*"]
        self.selected_algo_idx = 0
        
        self.algo_btn_rect = pygame.Rect(self.width - 525, 10, 190, 40)
        self.hint_btn_rect = pygame.Rect(self.width - 332, 10, 80, 40)
        self.solve_btn_rect = pygame.Rect(self.width - 250, 10, 80, 40)
        self.load_btn_rect = pygame.Rect(self.width - 168, 10, 80, 40)
        self.reset_btn_rect = pygame.Rect(self.width - 86, 10, 80, 40)
        
        self.solution_queue = []
        self.last_auto_move_time = 0
        self.is_solving = False
    
    """
        Retrieves the JSON files containing the levels in the levels/ folder and saves them
        in the level queue.
    """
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
    
    """
        Starts the game following the current levels present in the level queue.
        If there is none, a new level is generated given a game size.
    """
    def advance_game(self):
        if self.level_queue:
            filepath = self.level_queue.pop(0)
            with open(filepath, 'r') as f:
                config = json.load(f)
            self.game = RicochetRobots(config=config)
        else:
            self.game = RicochetRobots(board_size=self.game.size)
            
        self.reset_game()
    
    """
        Draws the walls and targets on the board, using the information from the game logic.
    """
    def draw_board_elements(self):
        for target in self.game.targets:
            t_y, t_x = target['pos']
            t_color = COLOR_MAP[target['color']]
            
            rect = pygame.Rect(t_x * self.cell_size, (t_y * self.cell_size) + UI_HEIGHT, self.cell_size, self.cell_size)
            if target['color'] == 'any':
                pygame.draw.rect(self.screen, t_color, rect, 6) 
            else:
                pygame.draw.rect(self.screen, t_color, rect, 4)
        
        for (y1, x1), (y2, x2) in self.game.walls:
            if x1 == x2:
                wall_y = max(y1, y2) * self.cell_size
                pygame.draw.line(self.screen, BLACK, (x1*self.cell_size, wall_y + UI_HEIGHT), ((x1+1)*self.cell_size, wall_y + UI_HEIGHT), 4)
            else:
                wall_x = max(x1, x2) * self.cell_size
                pygame.draw.line(self.screen, BLACK, (wall_x, UI_HEIGHT + (y1*self.cell_size)), (wall_x, UI_HEIGHT + ((y1+1)*self.cell_size)), 4)

    """
        Draws the robots on the board, using the information from the game logic.
        Also highlights the selected robot with a black border.
    """
    def draw_robots(self):
        for i, (r_y, r_x) in enumerate(self.current_state.robot_positions):
            pixel_x = (r_x * self.cell_size) + (self.cell_size // 2)
            pixel_y = (r_y * self.cell_size) + (self.cell_size // 2) + UI_HEIGHT
            
            color_name = self.game.colors[i]
            color_rgb = COLOR_MAP[color_name] 
            pygame.draw.circle(self.screen, color_rgb, (pixel_x, pixel_y), self.cell_size // 3)
            
            if self.selected_robot == i:
                pygame.draw.circle(self.screen, BLACK, (pixel_x, pixel_y), self.cell_size // 3, 3)

    """
        Highlights the possible moves for the currently selected robot, using semi-transparent rectangles.
    """
    def draw_highlights(self):
        if self.selected_robot is None:
            return
            
        color_name = self.game.colors[self.selected_robot]
        color_rgb = COLOR_MAP[color_name]
        highlight_surface = pygame.Surface((self.cell_size, self.cell_size))
        highlight_surface.set_alpha(100)
        highlight_surface.fill(color_rgb)
        
        for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            dest = self.game.get_destination(self.current_state, self.selected_robot, direction)
            if dest != self.current_state.robot_positions[self.selected_robot]:
                self.screen.blit(highlight_surface, (dest[1] * self.cell_size, (dest[0] * self.cell_size) + UI_HEIGHT))
    
    """
        Handles all user input, including mouse clicks and keyboard presses.
        Mouse clicks are used for selecting robots, clicking buttons and triggering actions.
        Keyboard presses are used for moving the selected robot and resetting the game.
    """
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
                
        if self.winning or self.solution_queue or self.is_solving:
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
                clicked_col = mouse_pos[0] // self.cell_size
                clicked_row = (mouse_pos[1] - UI_HEIGHT) // self.cell_size
                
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
                        self.hint_queue = []

    """
        Draws the grid lines on the board, creating the visual separation between cells.
    """
    def draw_grid(self):
        self.screen.fill(WHITE)
        for row in range(self.game.size):
            for col in range(self.game.size):
                rect = pygame.Rect(col * self.cell_size, (row * self.cell_size) + UI_HEIGHT, self.cell_size, self.cell_size)
                pygame.draw.rect(self.screen, GRAY, rect, 1)

    """
        Draws the UI components at the top of the screen.
        This includes the counter, buttons, and the algorithm selection dropdown.
    """        
    def draw_ui(self):
        pygame.draw.rect(self.screen, (220, 220, 220), (0, 0, self.width, UI_HEIGHT))
        
        ui_font = pygame.font.SysFont('Arial', 24, bold=True)
        move_text = ui_font.render(f"Moves: {self.move_count}", True, BLACK)
        self.screen.blit(move_text, (5, (UI_HEIGHT // 2) - 12))
        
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
            
            display_text = f"{text} ▼" if is_algo_btn else text
            if text == "SOLVE" and self.is_solving:
                display_text = "SOLVING..."
                
            color = (130, 180, 220) if is_algo_btn else (150, 150, 150)
            if not btn_rect.collidepoint(pygame.mouse.get_pos()):
                color = (170, 210, 250) if is_algo_btn else (180, 180, 180)
                
            if text == "SOLVE" and self.is_solving:
                color = (100, 100, 100) 
                
            pygame.draw.rect(self.screen, color, btn_rect)
            pygame.draw.rect(self.screen, BLACK, btn_rect, 2)
            
            btn_font = pygame.font.SysFont('Arial', 16, bold=True)
            text_surf = btn_font.render(display_text, True, BLACK)
            self.screen.blit(text_surf, text_surf.get_rect(center=btn_rect.center))
            
        
    """
        Draws the "YOU WIN!" screen to represent the completion of the game.
        This is triggered when the player reaches a goal state.
    """
    def draw_win_screen(self):
        if self.game.is_goal(self.current_state):
            pygame.font.init()
            font = pygame.font.SysFont(None, 80)
            text = font.render("YOU WIN!", True, YELLOW)
            
            text_rect = text.get_rect(center=(self.width // 2, self.height // 2))
            
            bg_rect = text_rect.inflate(40, 40)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            self.screen.blit(text, text_rect)
    
    """
        Draws the "loading" screen semi transparent over the main display.
        This is triggered when there are background computations on course.
    """
    def draw_loading_overlay(self):
        if not self.is_solving:
            return

        overlay = pygame.Surface((self.width, self.height - UI_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, UI_HEIGHT))

        center_x = self.width // 2
        center_y = UI_HEIGHT + ((self.height - UI_HEIGHT) // 2)

        time_ticks = pygame.time.get_ticks()
        spin_angle = (time_ticks / 3) % 360
        
        arc_rect = pygame.Rect(0, 0, 60, 60)
        arc_rect.center = (center_x, center_y - 20)
        
        pygame.draw.circle(self.screen, (50, 50, 50), arc_rect.center, 30, 6)
        pygame.draw.arc(self.screen, (100, 200, 255), arc_rect, math.radians(spin_angle), math.radians(spin_angle + 270), 6)

        
        font = pygame.font.SysFont('Arial', 28, bold=True)
        text_surf = font.render(f"Solving with {self.algorithms[self.selected_algo_idx]}...", True, WHITE)
        text_rect = text_surf.get_rect(center=(center_x, center_y + 40))
        self.screen.blit(text_surf, text_rect)
    
    """
        Resets the game to its initial state, clearing all progress and selections.
        This is triggered when the player clicks the "RESET" button or presses the "R" key.
    """
    def reset_game(self):
        self.current_state = self.game.start_state
        self.move_count = 0
        self.selected_robot = None
        self.winning = False
        self.hint_queue = []
    
    """
        Takes the selected algorithm and runs the problem for it.
        A second thread is used to avoid blocking the loading overlay and to keep the UI responsive.
    """
    def execute_solve(self):
        if self.is_solving or self.solution_queue or self.winning: 
            return
            
        self.is_solving = True
        
        solve_thread = threading.Thread(target=self._run_solver_thread, daemon=True)
        solve_thread.start()

    """
        Executed by the "solver" thread in separate from the main game display to solve the
        current level using the selected algorithm.
        Once a solution is found, it is stored in the solution queue
    """
    def _run_solver_thread(self):
        current_algo = self.algorithms[self.selected_algo_idx]
        print(f"Running {current_algo} in background")
        
        path = []
        
        if current_algo == "BFS":
            path, _ = solve_bfs(self.game, self.current_state)
        
        elif current_algo == "DFS":
            path, _ = solve_dfs(self.game, self.current_state)
        
        elif current_algo == "Iterative Deepening":
            path, _ = solve_iterative_deepening(self.game, self.current_state)
                
        elif current_algo == "Greedy":
            path, _ = solve_greedy(self.game, self.current_state)
        elif current_algo == "Uniform Cost":
            path, _ = solve_uniform_cost(self.game, self.current_state)
        elif current_algo == "A*":
            path, _ = solve_astar(self.game, self.current_state)
        elif current_algo == "Weighted A*":
            path, _ = solve_weighted_astar(self.game, self.current_state)
        else:
            print(f"{current_algo} is not implemented yet!")
            
        if path and len(path) > 0:
            print(f"Path found! Animating {len(path)} moves.")
            self.solution_queue = path
        else:
            print("The algorithm wasn't able to solve the level")
            
        self.is_solving = False 

    """
        Computes a single hint move for the current state of the game
    """
    def execute_hint(self):
        if self.is_solving or self.solution_queue:
            return

        if self.hint_queue:
            self.solution_queue = [self.hint_queue.pop(0)]
            self.last_auto_move_time = pygame.time.get_ticks()
            return

        self.is_solving = True
        hint_thread = threading.Thread(target=self._run_hint_thread, daemon=True)
        hint_thread.start()

    """
        Similar to the solver thread but for only retrieving the first move.
    """
    def _run_hint_thread(self):
        current_algo = self.algorithms[self.selected_algo_idx]
                
        path = None
        
        if current_algo == "BFS":
            path, _ = solve_bfs(self.game, self.current_state)
        elif current_algo == "DFS":
            path, _ = solve_dfs(self.game, self.current_state)
        elif current_algo == "Greedy":
            path, _ = solve_greedy(self.game, self.current_state)
        elif current_algo == "Iterative Deepening":
            path, _ = solve_iterative_deepening(self.game, self.current_state)
        elif current_algo == "Uniform Cost":
            path, _ = solve_uniform_cost(self.game, self.current_state)
        elif current_algo == "A*":
            path, _ = solve_astar(self.game, self.current_state)
        elif current_algo == "Weighted A*":
            path, _ = solve_weighted_astar(self.game, self.current_state)
        else:
            print(f"{current_algo} is not implemented yet!")

        if path and len(path) > 0:
            self.hint_queue = path
            self.solution_queue = [self.hint_queue.pop(0)]
            self.last_auto_move_time = pygame.time.get_ticks()
        
        self.is_solving = False

    """
        Core loop for the game visualizer and event handling.
        Runs until the user closes the window effectively quitting the game.
    """      
    def run(self):
        running = True
        while running:
            current_time = pygame.time.get_ticks()
            if self.solution_queue and (current_time - self.last_auto_move_time > MS_TIME_BETWEEN_AUTO_MOVES):
                robot_idx, direction = self.solution_queue.pop(0)
                
                new_pos = self.game.get_destination(self.current_state, robot_idx, direction)
                new_positions = list(self.current_state.robot_positions)
                new_positions[robot_idx] = new_pos
                
                self.current_state = GameState(tuple(new_positions))
                self.move_count += 1
                
                self.last_auto_move_time = current_time
                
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
            
            self.draw_loading_overlay()
            
            if self.winning:
                self.draw_win_screen()
            
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


"""
    Entry point for the game visualizer. Initializes the game logic and starts the visualizer.
"""
if __name__ == "__main__":
    size = BOARD_SIZE
    logic = RicochetRobots(board_size=size)
    
    app = GameVisualizer(logic)
    
    app.run()