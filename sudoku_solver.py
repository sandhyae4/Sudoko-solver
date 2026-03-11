import random
import copy

import utils.transport
import utils.session
class SudokuSolver:
    def __init__(self):
        self.board = [[0 for _ in range(9)] for _ in range(9)]
        
    def is_valid(self, board, row, col, num):
        """Check if placing num at (row, col) is valid"""
        # Check row
        if num in board[row]:
            return False
        
        # Check column
        if num in [board[i][col] for i in range(9)]:
            return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if board[i][j] == num:
                    return False
        
        return True
    
    def get_candidates(self, board, row, col):
        """Get all possible candidates for a cell (fast pruning)"""
        if board[row][col] != 0:
            return []
        
        candidates = set(range(1, 10))
        
        # Remove row values
        candidates -= set(board[row])
        
        # Remove column values
        candidates -= set(board[i][col] for i in range(9))
        
        # Remove box values
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                candidates.discard(board[i][j])
        
        return list(candidates)
    
    def find_empty(self, board):
        """Find empty cell with minimum candidates (MRV heuristic)"""
        min_candidates = 10
        best_cell = None
        
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    candidates = self.get_candidates(board, i, j)
                    if len(candidates) < min_candidates:
                        min_candidates = len(candidates)
                        best_cell = (i, j, candidates)
                        if min_candidates == 0:
                            return best_cell
        
        return best_cell
    
    def solve(self, board):
        """Solve Sudoku using backtracking with constraint propagation"""
        result = self.find_empty(board)
        
        if result is None:
            return True
        
        row, col, candidates = result
        
        if not candidates:
            return False
        
        for num in candidates:
            board[row][col] = num
            
            if self.solve(board):
                return True
            
            board[row][col] = 0
        
        return False
    
    def generate(self, difficulty='medium'):
        """Generate a Sudoku puzzle"""
        # Create a solved board
        board = [[0 for _ in range(9)] for _ in range(9)]
        self._fill_diagonal_boxes(board)
        self.solve(board)
        
        # Remove numbers based on difficulty
        cells_to_remove = {'easy': 30, 'medium': 40, 'hard': 50}
        remove_count = cells_to_remove.get(difficulty, 40)
        
        cells = [(i, j) for i in range(9) for j in range(9)]
        random.shuffle(cells)
        
        for i, j in cells[:remove_count]:
            board[i][j] = 0
        
        return board
    
    def _fill_diagonal_boxes(self, board):
        """Fill the three diagonal 3x3 boxes"""
        for box in range(0, 9, 3):
            nums = list(range(1, 10))
            random.shuffle(nums)
            idx = 0
            for i in range(box, box + 3):
                for j in range(box, box + 3):
                    board[i][j] = nums[idx]
                    idx += 1
    
    def display(self, board):
        """Display the Sudoku board"""
        print("\n  " + " ".join(str(i) for i in range(9)))
        print("  " + "-" * 17)
        for i in range(9):
            row = f"{i}|"
            for j in range(9):
                if board[i][j] == 0:
                    row += ". "
                else:
                    row += f"{board[i][j]} "
                if j in [2, 5]:
                    row += "| "
            print(row)
            if i in [2, 5]:
                print("  " + "-" * 17)
        print()
    
    def load_board(self, board_str):
        """Load board from string (0 for empty cells)"""
        board = []
        rows = board_str.strip().split('\n')
        for row in rows:
            board.append([int(x) for x in row.split()])
        return board
    
    def is_solved(self, board):
        """Check if board is completely solved"""
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    return False
        return True
    
    def validate_board(self, board):
        """Validate if board configuration is valid"""
        for i in range(9):
            for j in range(9):
                if board[i][j] != 0:
                    num = board[i][j]
                    board[i][j] = 0
                    if not self.is_valid(board, i, j, num):
                        board[i][j] = num
                        return False
                    board[i][j] = num
        return True

def main():
    print("=== Sudoku Solver ===\n")
    
    solver = SudokuSolver()
    current_board = None
    
    print("Commands:")
    print("  generate [easy|medium|hard] - Generate new puzzle")
    print("  solve                        - Solve current puzzle")
    print("  show                         - Display current puzzle")
    print("  load                         - Load custom puzzle")
    print("  sample                       - Load sample puzzle")
    print("  exit                         - Quit\n")
    
    while True:
        try:
            cmd = input("sudoku> ").strip().split()
            
            if not cmd:
                continue
            
            if cmd[0] == 'exit':
                break
            
            elif cmd[0] == 'generate':
                difficulty = cmd[1] if len(cmd) > 1 else 'medium'
                current_board = solver.generate(difficulty)
                print(f"Generated {difficulty} puzzle:")
                solver.display(current_board)
            
            elif cmd[0] == 'solve':
                if current_board is None:
                    print("No puzzle loaded. Use 'generate' or 'load' first.\n")
                    continue
                
                print("Solving puzzle...")
                solve_board = copy.deepcopy(current_board)
                
                if solver.solve(solve_board):
                    print("Solved!\n")
                    solver.display(solve_board)
                else:
                    print("No solution exists!\n")
            
            elif cmd[0] == 'show':
                if current_board is None:
                    print("No puzzle loaded.\n")
                else:
                    solver.display(current_board)
            
            elif cmd[0] == 'sample':
                # Sample puzzle
                current_board = [
                    [5, 3, 0, 0, 7, 0, 0, 0, 0],
                    [6, 0, 0, 1, 9, 5, 0, 0, 0],
                    [0, 9, 8, 0, 0, 0, 0, 6, 0],
                    [8, 0, 0, 0, 6, 0, 0, 0, 3],
                    [4, 0, 0, 8, 0, 3, 0, 0, 1],
                    [7, 0, 0, 0, 2, 0, 0, 0, 6],
                    [0, 6, 0, 0, 0, 0, 2, 8, 0],
                    [0, 0, 0, 4, 1, 9, 0, 0, 5],
                    [0, 0, 0, 0, 8, 0, 0, 7, 9]
                ]
                print("Loaded sample puzzle:")
                solver.display(current_board)
            
            elif cmd[0] == 'load':
                print("Enter 9 rows of 9 numbers (0 for empty cells):")
                print("Example: 5 3 0 0 7 0 0 0 0")
                board = []
                for i in range(9):
                    row = input(f"Row {i}: ").strip().split()
                    if len(row) != 9:
                        print("Invalid input. Each row must have 9 numbers.\n")
                        break
                    board.append([int(x) for x in row])
                
                if len(board) == 9:
                    if solver.validate_board(board):
                        current_board = board
                        print("Puzzle loaded:")
                        solver.display(current_board)
                    else:
                        print("Invalid puzzle configuration!\n")
            
            else:
                print("Invalid command\n")
                
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}\n")

if __name__ == '__main__':
    main()
