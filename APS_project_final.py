import random # for random shuffle
import pygame # GUI
import os # for accessing images from my device
import time  # for timer

pygame.init()

#initialization
WIDTH, HEIGHT = 600, 600
pink = (219,112,147)
purple = (102,2,60)
blue = (0, 0, 255)
green = (0, 255, 0)
gray = (128, 128, 128)
fps = 60
rows, cols = 6,8
board_dict = {}
correct = set()
matches = 0
best_time = None  
game_over = False

# for timer
start_time = time.time() #time issue fixed
elapsed_time = 0
image_folder = r"C:\Users\Lamia Munir Shaikh\Desktop\APS memory game\images" 
image_files = [f"{image_folder}/{img}" for img in os.listdir(image_folder) if img.endswith(".png") or img.endswith(".jpg") or img.endswith(".jpeg")]
image_list = [pygame.image.load(img) for img in image_files] #makes a list of images
image_list = [pygame.transform.scale(img, (50, 50)) for img in image_list] #scaling images to fit card size

# Ensure enough pairs for the board(for eg 24 needed)
assert len(image_list) >= rows * cols // 2, "Not enough unique images for the board!"

image_pairs = image_list[: rows * cols // 2] * 2 #make a list with duplicated elements of image_list
random.shuffle(image_pairs) #shufle elements in list

#populating the board dictionary (recursion)
def populate_board(index, image_pairs, board_dict):
    if index >= rows * cols:  # Base case: all positions are filled
        return board_dict
    board_dict[index] = image_pairs[index]
    return populate_board(index + 1, image_pairs, board_dict)

# function call
board_dict = populate_board(0, image_pairs, {})

# pygame setup
screen = pygame.display.set_mode([WIDTH, HEIGHT])
pygame.display.set_caption('Matching Game')
title_font = pygame.font.Font('freesansbold.ttf', 40)
small_font = pygame.font.Font('freesansbold.ttf', 26)
clock = pygame.time.Clock() #different from timer clock

# Draw background
def draw_layout():
    pygame.draw.rect(screen, purple, [0, 0, WIDTH, 100])
    title_text = title_font.render('Meme-Match', True, pink)
    how_to_play=small_font.render("HOW TO PLAY?",True,gray)
    rule_1=pygame.font.Font('freesansbold.ttf', 16).render("Click on the restart button to start your ",True,gray)
    rule_2=pygame.font.Font('freesansbold.ttf', 16).render("timer. Try to match memes as quickly ",True,gray)
    rule_3=pygame.font.Font('freesansbold.ttf', 16).render("as possible!  ",True,gray)
    screen.blit(how_to_play,(295,10))
    screen.blit(rule_1,(295,40))
    screen.blit(rule_2,(295,60))
    screen.blit(rule_3,(295,80))
    screen.blit(title_text, (10, 30))
    pygame.draw.rect(screen, gray, [0, 100, WIDTH, HEIGHT - 200], 0)
    pygame.draw.rect(screen, purple, [0, HEIGHT - 100, WIDTH, 100], 0)

    restart_button = pygame.draw.rect(screen, gray, [10, HEIGHT - 90, 200, 80], 0, 5)
    restart_text = small_font.render('Restart', True, purple)
    screen.blit(restart_text, (55, HEIGHT - 60))
    return restart_button

# Draw the game board
def grid():
    global board_dict, correct
    board_list = []
    for i in range(cols):
        for j in range(rows):
            x, y = i * 75 + 12, j * 65 + 112
            rect = pygame.draw.rect(screen, pink, [x, y, 50, 50], 0, 4)
            board_list.append((rect, i + j * cols))

            # If the position is matched, show the image
            if i + j * cols in correct:
                screen.blit(board_dict[i + j * cols], (x, y))

    return board_list

# Check for matches
def check_guesses(first, second):
    global matches, correct
    if board_dict[first] == board_dict[second]:
        correct.add(first)
        correct.add(second)
        matches += 1
    

# Game loop variables
running = True
first_guess = None
second_guess = None

# Main Game Loop
while running:
    clock.tick(fps)
    screen.fill(pink)

    draw_layout()
    restart_button = draw_layout()
    board = grid()

    #timer logic
    if not game_over:
        elapsed_time = round(time.time() - start_time, 1) #time.time() gives you current time, hence we subtract starting time from it

    if first_guess is not None and second_guess is not None:
        check_guesses(first_guess, second_guess)
        pygame.time.delay(1000)
        first_guess = None
        second_guess = None

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            #restart button
            if restart_button.collidepoint(event.pos):
                board_dict = populate_board(0, random.sample(image_pairs, len(image_pairs)), {})
                correct.clear()
                matches = 0
                game_over = False
                start_time = time.time()  # reset timer
                first_guess = None
                second_guess = None

            # clicking on cards
            for rect, index in board:
                if rect.collidepoint(event.pos) and index not in correct:
                    if first_guess is None:
                        first_guess = index
                    elif second_guess is None:
                        second_guess = index

    if matches == rows * cols // 2:
        game_over = True
        pygame.draw.rect(screen, gray, [10, HEIGHT - 300, WIDTH - 20, 80], 0, 5)
        win_text = title_font.render(f'You Won in {elapsed_time} seconds!', True, pink)
        screen.blit(win_text, (30, HEIGHT - 280))

        # updating best_time
        if best_time is None or elapsed_time < best_time:
            best_time = elapsed_time

    # display elapsed time and best time
    time_text = small_font.render(f'Time: {elapsed_time:.1f}s', True, pink)
    screen.blit(time_text, (350, HEIGHT - 70))
    if best_time is not None:
        best_time_text = small_font.render(f'Best Time: {best_time:.1f}s', True, pink)
        screen.blit(best_time_text, (350, HEIGHT - 40))

    # display the currently selected guesses
    if first_guess is not None:
        x = (first_guess % cols) * 75 + 12 #using i + j* col so remainder gives row(i)
        y = (first_guess // cols) * 65 + 112 #using i + j* col so round down gives column(j)
        screen.blit(board_dict[first_guess], (x, y))

    if second_guess is not None:
        x = (second_guess % cols) * 75 + 12
        y = (second_guess // cols) * 65 + 112
        screen.blit(board_dict[second_guess], (x, y))

    pygame.display.flip()

pygame.quit()

