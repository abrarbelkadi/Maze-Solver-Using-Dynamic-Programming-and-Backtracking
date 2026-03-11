import pygame
import sys
import random
import time

# Initialize Pygame
pygame.init()

# Constants
GRID_SIZE = 10  # Smaller grid for better visualization
CELL_SIZE = 60
WIDTH = GRID_SIZE * CELL_SIZE
HEIGHT = GRID_SIZE * CELL_SIZE + 150
BUTTON_HEIGHT = 40

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 120, 255)
YELLOW = (255, 255, 0)
GRAY = (200, 200, 200)
LIGHT_BLUE = (173, 216, 230)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
LIGHT_GREEN = (144, 238, 144)
DARK_GREEN = (0, 100, 0)


class MazeSolver:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.grid = [[1 for _ in range(grid_size)] for _ in range(grid_size)]
        self.visited = [[False for _ in range(grid_size)] for _ in range(grid_size)]
        self.solving = False
        self.solved = False
        self.no_path = False
        self.step_delay = 0.1

        # For visualization
        self.current_path = []
        self.all_visited = []
        self.shortest_path = []

        # Start with a simple maze
        self.create_simple_maze()

        # Create buttons
        self.buttons = {
            "start": pygame.Rect(10, HEIGHT - 90, 120, BUTTON_HEIGHT),
            "stop": pygame.Rect(140, HEIGHT - 90, 120, BUTTON_HEIGHT),
            "random": pygame.Rect(270, HEIGHT - 90, 120, BUTTON_HEIGHT),
            "clear": pygame.Rect(400, HEIGHT - 90, 120, BUTTON_HEIGHT)
        }

        # Control variables
        self.stop_requested = False

    def create_simple_maze(self):
        """Create a simple maze with a clear path"""
        # Clear the grid
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                self.grid[i][j] = 1

        # Add some obstacles
        if self.grid_size >= 10:
            # Create a simple maze with a clear path
            obstacles = [
                (2, 2), (2, 3), (2, 4),
                (4, 5), (4, 6), (4, 7),
                (6, 3), (6, 4), (6, 5),
                (8, 6), (8, 7), (8, 8)
            ]

            for i, j in obstacles:
                if i < self.grid_size and j < self.grid_size:
                    self.grid[i][j] = 0

        # Ensure start and end are accessible
        self.grid[0][0] = 1
        self.grid[self.grid_size - 2][self.grid_size - 2] = 1

    def randomize_maze(self):
        """Generate a random maze"""
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                # 30% chance of being a wall, but not at start or end
                if random.random() < 0.3 and (i, j) != (0, 0) and (i, j) != (self.grid_size - 1, self.grid_size - 1):
                    self.grid[i][j] = 0
                else:
                    self.grid[i][j] = 1

        # Reset solution state
        self.reset_solution()

    def clear_maze(self):
        """Make all cells accessible"""
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                self.grid[i][j] = 1
        self.reset_solution()

    def reset_solution(self):
        """Reset all solution-related variables"""
        self.visited = [[False for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.current_path = []
        self.all_visited = []
        self.shortest_path = []
        self.solved = False
        self.no_path = False
        """ Pause le back tracking """
        self.stop_requested = False

    def is_valid(self, x, y):
        """Check if a cell is valid to move to"""
        return (0 <= x < self.grid_size and
                0 <= y < self.grid_size and
                self.grid[x][y] == 1 and
                not self.visited[x][y])

    def solve_maze(self):
        """Main solving function"""
        self.reset_solution()
        self.solving = True
        self.stop_requested = False

        # Initialize starting position
        self.visited[0][0] = True
        self.current_path.append((0, 0))
        self.all_visited.append((0, 0))

        # Try to find path
        found = self.backtrack(0, 0)

        if found and self.shortest_path:
            self.solved = True
            print(f"Found path with {len(self.shortest_path)} steps!")
        else:
            self.no_path = True
            print("No path found!")

        self.solving = False
        return found

    def backtrack(self, x, y):
        """Recursive backtracking function"""
        # Check if we should stop
        if self.stop_requested:
            return False

        # Add delay for visualization
        time.sleep(self.step_delay)

        # If we reached the destination
        if x == self.grid_size - 1 and y == self.grid_size - 1:
            # Store this path if it's shorter
            current_path = self.current_path.copy()
            if not self.shortest_path or len(current_path) < len(self.shortest_path):
                self.shortest_path = current_path
            return True

        # Define movement directions (up, down, left, right)
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        found_path = False

        for dx, dy in directions:
            nx, ny = x + dx, y + dy

            if self.is_valid(nx, ny):
                # Mark as visited
                self.visited[nx][ny] = True
                self.current_path.append((nx, ny))
                self.all_visited.append((nx, ny))

                # Recursive call
                if self.backtrack(nx, ny):
                    found_path = True

                # Backtrack: remove from current path
                self.current_path.pop()
                self.visited[nx][ny] = False

        return found_path

    def draw(self, screen):
        """Draw the maze and current state"""
        # Draw grid background
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                rect = pygame.Rect(j * CELL_SIZE, i * CELL_SIZE, CELL_SIZE, CELL_SIZE)

                # Cell color
                if self.grid[i][j] == 0:  # Wall
                    pygame.draw.rect(screen, BLACK, rect)
                else:  # Path
                    pygame.draw.rect(screen, WHITE, rect)

                # Cell border
                pygame.draw.rect(screen, GRAY, rect, 1)

        # Draw visited cells (light blue)
        for x, y in self.all_visited:
            if (x, y) != (0, 0) and (x, y) != (self.grid_size - 1, self.grid_size - 1):
                rect = pygame.Rect(y * CELL_SIZE, x * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(screen, LIGHT_BLUE, rect)

        # Draw current path (orange)
        for i, (x, y) in enumerate(self.current_path):
            if (x, y) != (0, 0) and (x, y) != (self.grid_size - 1, self.grid_size - 1):
                rect = pygame.Rect(y * CELL_SIZE, x * CELL_SIZE, CELL_SIZE, CELL_SIZE)

                # Gradient color based on position in path
                intensity = 150 + min(100, i * 10)
                color = (255, intensity, 0)  # Orange to yellow gradient
                pygame.draw.rect(screen, color, rect)

                # Draw path number
                font = pygame.font.SysFont(None, 20)
                text = font.render(str(i + 1), True, BLACK)
                text_rect = text.get_rect(center=rect.center)
                screen.blit(text, text_rect)

        # Draw final solution path (blue)
        if self.solved and self.shortest_path:
            for i, (x, y) in enumerate(self.shortest_path):
                if (x, y) != (0, 0) and (x, y) != (self.grid_size - 1, self.grid_size - 1):
                    rect = pygame.Rect(y * CELL_SIZE, x * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    pygame.draw.rect(screen, BLUE, rect)

                    # Draw path number
                    font = pygame.font.SysFont(None, 20)
                    text = font.render(str(i + 1), True, WHITE)
                    text_rect = text.get_rect(center=rect.center)
                    screen.blit(text, text_rect)

        # Draw start and end points
        start_rect = pygame.Rect(0, 0, CELL_SIZE, CELL_SIZE)
        end_rect = pygame.Rect((self.grid_size - 1) * CELL_SIZE, (self.grid_size - 1) * CELL_SIZE, CELL_SIZE, CELL_SIZE)

        pygame.draw.rect(screen, GREEN, start_rect)
        pygame.draw.rect(screen, RED, end_rect)

        # Draw start/end labels
        font = pygame.font.SysFont(None, 24)
        start_text = font.render("S", True, BLACK)
        end_text = font.render("E", True, BLACK)

        screen.blit(start_text, (CELL_SIZE // 2 - 5, CELL_SIZE // 2 - 10))
        screen.blit(end_text, ((self.grid_size - 1) * CELL_SIZE + CELL_SIZE // 2 - 5,
                               (self.grid_size - 1) * CELL_SIZE + CELL_SIZE // 2 - 10))

        # Draw buttons
        for button_name, button_rect in self.buttons.items():
            color = LIGHT_BLUE
            if button_name == "start" and self.solving:
                color = ORANGE
            elif button_name == "stop" and not self.solving:
                color = GRAY

            pygame.draw.rect(screen, color, button_rect, border_radius=5)
            pygame.draw.rect(screen, BLACK, button_rect, 2, border_radius=5)

            # Button text
            font = pygame.font.SysFont(None, 24)
            if button_name == "start":
                text = "Start Solving" if not self.solving else "Solving..."
            elif button_name == "stop":
                text = "Stop"
            elif button_name == "random":
                text = "Random Maze"
            elif button_name == "clear":
                text = "Clear Maze"

            text_surface = font.render(text, True, BLACK)
            text_rect = text_surface.get_rect(center=button_rect.center)
            screen.blit(text_surface, text_rect)

        # Draw status
        font = pygame.font.SysFont(None, 28)
        status_y = HEIGHT - 40

        if self.solving:
            status = f"Solving... Current path: {len(self.current_path)} cells"
            color = ORANGE
        elif self.solved:
            status = f"Solved! Shortest path: {len(self.shortest_path)} cells"
            color = GREEN
        elif self.no_path:
            status = "No path exists!"
            color = RED
        else:
            status = "Click cells to toggle walls, then click Start"
            color = BLACK

        status_text = font.render(status, True, color)
        screen.blit(status_text, (10, status_y))

        # Draw legend
        legend_font = pygame.font.SysFont(None, 20)
        legend = [
            "Green: Start | Red: End | Black: Wall",
            "Orange: Current Path | Blue: Final Solution | Light Blue: Visited"
        ]

        for i, text in enumerate(legend):
            legend_text = legend_font.render(text, True, (80, 80, 80))
            screen.blit(legend_text, (10, HEIGHT - 130 + i * 20))


def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Maze Solver with Backtracking")
    clock = pygame.time.Clock()

    solver = MazeSolver(GRID_SIZE)

    running = True
    solving_thread = None

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()

                # Check if click is in grid area
                if y < GRID_SIZE * CELL_SIZE and not solver.solving:
                    grid_x = y // CELL_SIZE
                    grid_y = x // CELL_SIZE

                    # Toggle cell (except start and end)
                    if (grid_x, grid_y) != (0, 0) and (grid_x, grid_y) != (GRID_SIZE - 1, GRID_SIZE - 1):
                        solver.grid[grid_x][grid_y] = 0 if solver.grid[grid_x][grid_y] == 1 else 1
                        solver.reset_solution()

                # Check button clicks
                elif solver.buttons["start"].collidepoint(x, y) and not solver.solving:
                    # Start solving in a new thread
                    import threading
                    solving_thread = threading.Thread(target=solver.solve_maze, daemon=True)
                    solving_thread.start()

                elif solver.buttons["stop"].collidepoint(x, y) and solver.solving:
                    solver.stop_requested = True

                elif solver.buttons["random"].collidepoint(x, y) and not solver.solving:
                    solver.randomize_maze()

                elif solver.buttons["clear"].collidepoint(x, y) and not solver.solving:
                    solver.clear_maze()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not solver.solving:
                    import threading
                    solving_thread = threading.Thread(target=solver.solve_maze, daemon=True)
                    solving_thread.start()
                elif event.key == pygame.K_r and not solver.solving:
                    solver.randomize_maze()
                elif event.key == pygame.K_c and not solver.solving:
                    solver.clear_maze()
                elif event.key == pygame.K_ESCAPE:
                    running = False

        # Clear screen
        screen.fill((240, 240, 240))

        # Draw everything
        solver.draw(screen)

        # Update display
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()