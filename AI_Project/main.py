import pygame
import random
import copy
#  utility functions
 # shimaa
def directions(x, y, min_X=0, min_Y=0, max_X=7, max_Y=7):
    #Determine valid directions from the current cell...

    correct_dir = []
    if x != min_X: correct_dir.append((x - 1, y))
    if x != min_X and y != min_Y: correct_dir.append((x - 1, y - 1))
    if x != min_X and y != max_Y: correct_dir.append((x - 1, y + 1))

    if x!= max_X: correct_dir.append((x + 1, y))
    if x != max_X and y != min_Y: correct_dir.append((x + 1, y - 1))
    if x != max_X and y != max_Y: correct_dir.append((x + 1, y + 1))

    if y != min_Y: correct_dir.append((x, y - 1))
    if y != max_Y: correct_dir.append((x, y + 1))

    return correct_dir

def load_img(path, SZ):
    # Load and scale an image into the game

    image = pygame.image.load(f"{path}").convert_alpha()
    image = pygame.transform.scale(image, SZ)
    return image


# load an empty surface, load a part of the sprite sheet onto it, and return the surface as an image

def load__and_resize_sprite_sheet(sheet, row, col, newSize, size):
    image = pygame.Surface((32, 32)).convert_alpha()
    image.blit(sheet, (0, 0), (row * size[0], col * size[1], size[0], size[1]))
    image = pygame.transform.scale(image, newSize)
    image.set_colorkey('Black')
    return image


#Amal
def assess_board(grid, player):

    total_score = 0
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            total_score -= col
    return total_score


#  Classes
class Othello_Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1100, 800))
        pygame.display.set_caption('Othello_Game')
#shimaa
        self.player_1 = 1
        self.player_2 = -1

        self.curr_player = 1

        self.time = 0

        self.rows = 8
        self.columns = 8

        self.gameOver = True

        self.grid = Grid(self.rows, self.columns, (80, 80), self)
        self.computer_player = ComputerPlayer(self.grid)

        self.RUN = True
        self.difficulty = "Medium"

    



    def run(self):
        while self.RUN == True:
            self.input()
            self.update_state()
            self.draw()

    def input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.RUN = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3:
                    self.grid.printGameLogicBoard()
#shimaa
                if event.button == 1:
                    if self.curr_player == 1 and not self.gameOver:
                        x, y = pygame.mouse.get_pos()
                        x, y = (x - 80) // 80, (y - 80) // 80
                        val_cells = self.grid.find_aval_moves(self.grid.grid_logic, self.curr_player)
                        if not val_cells:
                            pass
                        else:
                            if (y, x) in val_cells:
                                self.grid.insert_Tok(self.grid.grid_logic, self.curr_player, y, x)
                                swappableTiles = self.grid.swappableTiles(y, x, self.grid.grid_logic,
                                                                          self.curr_player)
                                for tile in swappableTiles:
                                    self.grid.transition_animation(tile, self.curr_player)
                                    self.grid.grid_logic[tile[0]][tile[1]] *= -1
                                self.curr_player *= -1
                                self.time = pygame.time.get_ticks()

                    if self.gameOver:
                        x, y = pygame.mouse.get_pos()
                        if x >= 320 and x <= 480 and y >= 400 and y <= 480:
                            self.grid.newGame()
                            self.gameOver = False
            
            
            if event.type == pygame.KEYDOWN:
               if event.key == pygame.K_1:
                self.difficulty = "Easy"
               elif event.key == pygame.K_2:
                self.difficulty = "Medium"
               elif event.key == pygame.K_3:
                self.difficulty = "Hard"                
#Amal
    def update_state(self):
        if self.curr_player == -1:
            new_time = pygame.time.get_ticks()
            if new_time - self.time >= 100:
                if not self.grid.find_aval_moves(self.grid.grid_logic, self.curr_player):
                   self.gameOver = True
                   return
            
            depth=3
            if self.difficulty == "Easy":
                depth=1
            elif self.difficulty=="Medium":
                depth=3
            elif self.difficulty=="Hard":
                depth=5      
            cell, score = self.computer_player.computer_Hard(self.grid.grid_logic, depth, -64, 64, -1)
            self.grid.insert_Tok(self.grid.grid_logic, self.curr_player, cell[0], cell[1])
            changeable_tiles = self.grid.swappableTiles(cell[0], cell[1], self.grid.grid_logic, self.curr_player)
            for tile in changeable_tiles:
                self.grid.transition_animation(tile, self.curr_player)
                self.grid.grid_logic[tile[0]][tile[1]] *= -1
            self.curr_player *= -1


    def draw(self):
        self.screen.fill((0, 0, 0))
        self.grid.draw(self.screen)
        pygame.display.update()
        
        

class Grid:
    def __init__(self, rows, columns, size, main):
        self.GAME = main
        self.y = rows
        self.x = columns
        self.size = size
        self.whitetoken = load_img('assets/WhiteToken.png', size)
        self.blacktoken = load_img('assets/BlackToken.png', size)
        self.transition_W_To_B = [load_img(f'assets/BlackToWhite{i}.png', self.size) for i in range(1, 4)]
        self.transition_B_To_W = [load_img(f'assets/WhiteToBlack{i}.png', self.size) for i in range(1, 4)]
        self.bg = self.load_BG_image()

        self.tokens = {}

        self.gridBg = self.createbgimg()

        self.grid_logic = self.regenGrid(self.y, self.x)

        self.player1_Score = 0
        self.player2_Score = 0

        self.font = pygame.font.SysFont('Arial', 20, True, False)

    def newGame(self):
        self.tokens.clear()
        self.grid_logic = self.regenGrid(self.y, self.x)

    def load_BG_image(self):
        alpha = 'ABCDEFGHI'
        spriteSheet = pygame.image.load('assets/Image77.png').convert_alpha()
        imageDict = {}
        for i in range(3):
            for j in range(7):
                imageDict[alpha[j]+str(i)] = load__and_resize_sprite_sheet(spriteSheet, j, i, (self.size), (32, 32))
        return imageDict

    def createbgimg(self):
        gridBg = [
            ['C0', 'D0', 'D0', 'D0', 'D0', 'D0', 'D0', 'D0', 'D0', 'E0'],
            ['C1', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'E1'],
            ['C1', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'E1'],
            ['C1', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'E1'],
            ['C1', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'E1'],
            ['C1', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'E1'],
            ['C1', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'E1'],
            ['C1', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'E1'],
            ['C1', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'B0', 'A0', 'E1'],
            ['C2', 'D2', 'D2', 'D2', 'D2', 'D2', 'D2', 'D2', 'D2', 'E2'],
        ]
        image = pygame.Surface((960, 960))
        for j, row in enumerate(gridBg):
            for i, img in enumerate(row):
                image.blit(self.bg[img], (i * self.size[0], j * self.size[1]))
        return image

    def regenGrid(self, rows, columns):
        #generate empty grid in order to logic use
        grid = []
        for y in range(rows):
            line = []
            for x in range(columns):
                line.append(0)
            grid.append(line)

            # shimaa
        self.insert_Tok(grid, 1, 3, 3)
        self.insert_Tok(grid, -1, 3, 4)
        self.insert_Tok(grid, 1, 4, 4)
        self.insert_Tok(grid, -1, 4, 3)

        return grid
#Amal
    def calc_Score(self, player):
        score = 0
        for row in self.grid_logic:
            for col in row:
                if col == player:
                    score += 1
        return score

    def drawScore(self, player, score):
        textImg = self.font.render(f'{player} : {score}', 1, 'White')
        return textImg

    def exit_screen(self):
        if self.GAME.gameOver:
            endScreenImg = pygame.Surface((320, 320))
            endText = self.font.render(f'{"Congratulations, You Won!!" if self.player1_Score > self.player2_Score else "Bad Luck, You Lost"}', 1, 'White')
            endScreenImg.blit(endText, (0, 0))
            newGame = pygame.draw.rect(endScreenImg, 'White', (80, 160, 160, 80))
            newGameText = self.font.render('Play Again', 1, 'Black')
            endScreenImg.blit(newGameText, (120, 190))
        return endScreenImg

#shimaa
    def draw(self, window):
        window.blit(self.gridBg, (0, 0))

        window.blit(self.drawScore('White', self.player1_Score), (900, 100))
        window.blit(self.drawScore('Black', self.player2_Score), (900, 200))

        for token in self.tokens.values():
            token.draw(window)

        availMoves = self.find_aval_moves(self.grid_logic, self.GAME.curr_player)
        if self.GAME.curr_player == 1:
            for move in availMoves:
                pygame.draw.rect(window, 'White', (80 + (move[1] * 80) + 30, 80 + (move[0] * 80) + 30, 20, 20))

        if self.GAME.gameOver:
            window.blit(self.exit_screen(), (240, 240))

    def printGameLogicBoard(self):
        print('  | A | B | C | D | E | F | G | H |')
        for i, row in enumerate(self.grid_logic):
            line = f'{i} |'.ljust(3, " ")
            for item in row:
                line += f"{item}".center(3, " ") + '|'
            print(line)
        print()
#shimaa
    def findValidCells(self, grid, curPlayer):
        #Conducts a check to identify all empty cells adjacent to the opposing player"..

        validCellToClick = []
        for gridX, row in enumerate(grid):
            for gridY, col in enumerate(row):
                if grid[gridX][gridY] != 0:
                    continue
                DIRECTIONS = directions(gridX, gridY)

                for direction in DIRECTIONS:
                    dirX, dirY = direction
                    checkedCell = grid[dirX][dirY]

                    if checkedCell == 0 or checkedCell == curPlayer:
                        continue

                    if (gridX, gridY) in validCellToClick:
                        continue

                    validCellToClick.append((gridX, gridY))
        return validCellToClick

    def swappableTiles(self, x, y, grid, player):
        surroundCells = directions(x, y)
        if len(surroundCells) == 0:
            return []

        swappableTiles = []
        for checkCell in surroundCells:
            checkX, checkY = checkCell
            difX, difY = checkX - x, checkY - y
            currentLine = []

            RUN = True
            while RUN:
                if grid[checkX][checkY] == player * -1:
                    currentLine.append((checkX, checkY))
                elif grid[checkX][checkY] == player:
                    RUN = False
                    break
                elif grid[checkX][checkY] == 0:
                    currentLine.clear()
                    RUN = False
                checkX += difX
                checkY += difY

                if checkX < 0 or checkX > 7 or checkY < 0 or checkY > 7:
                    currentLine.clear()
                    RUN = False

            if len(currentLine) > 0:
                swappableTiles.extend(currentLine)

        return swappableTiles

    def find_aval_moves(self, grid, currentPlayer):
        #Iterates through the list of valid cells and verifies if each is playable"..

        validCells = self.findValidCells(grid, currentPlayer)
        playableCells = []

        for cell in validCells:
            x, y = cell
            if cell in playableCells:
                continue
            swapTiles = self.swappableTiles(x, y, grid, currentPlayer)


            if len(swapTiles) > 0:
                playableCells.append(cell)

        return playableCells

    # shimaa
    def insert_Tok(self, grid, curplayer, y, x):
        tokenImage = self.whitetoken if curplayer == 1 else self.blacktoken
        self.tokens[(y, x)] = Token(curplayer, y, x, tokenImage, self.GAME)
        grid[y][x] = self.tokens[(y, x)].player

    def transition_animation(self, cell, player):
        if player == 1:
            self.tokens[(cell[0], cell[1])].transition(self.transition_W_To_B, self.whitetoken)
        else:
            self.tokens[(cell[0], cell[1])].transition(self.transition_B_To_W, self.blacktoken)

#shimaa
class Token:
    def __init__(self, player, gridX, gridY, image, main):
        self.player = player
        self.gridX = gridX
        self.gridY = gridY
        self.posX = 80 + (gridY * 80)
        self.posY = 80 + (gridX * 80)
        self.GAME = main

        self.image = image

    def transition(self, transitionImages, tokenImage):
        for i in range(30):
            self.image = transitionImages[i // 10]
            self.GAME.draw()
        self.image = tokenImage

    def draw(self, window):
        window.blit(self.image, (self.posX, self.posY))

#Amal
class ComputerPlayer:
    def __init__(self, gridObject):
        self.grid = gridObject
   
    def computer_Hard(self, grid, depth, alpha, beta, player):
        newGrid = copy.deepcopy(grid)
        availMoves = self.grid.find_aval_moves(newGrid, player)


        if depth == 0 or len(availMoves) == 0:
            bestMove, Score = None, assess_board(grid, player)
            return bestMove, Score



        if player < 0:
            bestScore = -64
            bestMove = None

            for move in availMoves:
                x, y = move
                swappableTiles = self.grid.swappableTiles(x, y, newGrid, player)
                newGrid[x][y] = player
                for tile in swappableTiles:
                    newGrid[tile[0]][tile[1]] = player

                bMove, value = self.computer_Hard(newGrid, depth - 1, alpha, beta, player * -1)

                if value > bestScore:
                    bestScore = value
                    bestMove = move
                alpha = max(alpha, bestScore)
                if beta <= alpha:
                    break

                newGrid = copy.deepcopy(grid)
            return bestMove, bestScore

        if player > 0:
            bestScore = 64
            bestMove = None

            for move in availMoves:
                x, y = move
                swappableTiles = self.grid.swappableTiles(x, y, newGrid, player)
                newGrid[x][y] = player
                for tile in swappableTiles:
                    newGrid[tile[0]][tile[1]] = player

                bMove, value = self.computer_Hard(newGrid, depth - 1, alpha, beta, player)

                if value < bestScore:
                    bestScore = value
                    bestMove = move
                beta = min(beta, bestScore)
                if beta <= alpha:
                    break

                newGrid = copy.deepcopy(grid)
            return bestMove, bestScore



if __name__ == '__main__':
    game = Othello_Game()
    game.run()
    pygame.quit()