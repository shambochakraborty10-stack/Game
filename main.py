import pygame
import cv2
import sys
from hand_logic import HandFinder

# --- 1. SETTINGS (The "Rules") ---
WIDTH, HEIGHT = 600, 800
BLOCK_W, BLOCK_H = 100, 40
SKY_BLUE = (135, 206, 235)
RED = (255, 100, 100)
GREEN = (50, 200, 50)
GRAY = (100, 100, 100)

# --- 2. START THE ENGINES ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Magic Gesture Tower")
clock = pygame.time.Clock()

# Initialize the camera and our Hand Brain
cam = cv2.VideoCapture(0)
brain = HandFinder()

# --- 3. GAME PIECES ---
current_block = {"x": WIDTH // 2, "y": 100}
tower_blocks = []
is_dropping = False
score = 0

# --- 4. THE MAIN LOOP (The game heartbeat) ---
while True:
    screen.fill(SKY_BLUE) # Clear the screen with sky color

    # Check if the player clicked the 'X' to close the game
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cam.release()
            pygame.quit()
            sys.exit()

    # Get data from our webcam/Hand Brain
    success, frame = cam.read()
    if not success:
        break
    frame = cv2.flip(frame, 1) # Mirror image so it's easier to play
    finger_x, is_pinching = brain.get_hand_data(frame)

    # Move the block based on your finger
    if not is_dropping:
        if finger_x is not None:
            current_block["x"] = int(finger_x * WIDTH)
        
        # If you pinch, the block starts falling!
        if is_pinching:
            is_dropping = True
    else:
        current_block["y"] += 12 # Gravity!

    # Check if the block landed
    # The floor is either the ground or the top of the last block
    floor_y = HEIGHT - 50 if not tower_blocks else tower_blocks[-1]["y"] - BLOCK_H
    
    if current_block["y"] >= floor_y:
        # It landed! Save it to the tower
        tower_blocks.append({"x": current_block["x"], "y": floor_y})
        score += 1
        print(f"Score: {score}")
        
        # Bring a new block to the top
        current_block = {"x": current_block["x"], "y": 100}
        is_dropping = False

    # --- 5. DRAWING EVERYTHING ---
    # Draw the Floor
    pygame.draw.rect(screen, GRAY, (0, HEIGHT - 50, WIDTH, 50))

    # Draw the Tower (all the blocks we already dropped)
    for block in tower_blocks:
        pygame.draw.rect(screen, GREEN, (block["x"] - BLOCK_W // 2, block["y"], BLOCK_W, BLOCK_H))

    # Draw the Falling Block
    pygame.draw.rect(screen, RED, (current_block["x"] - BLOCK_W // 2, current_block["y"], BLOCK_W, BLOCK_H))

    # Show the webcam feed in a small window so you can see your hand
    cv2.imshow("Hand Control - Pinch to Drop", frame)
    
    pygame.display.update()
    clock.tick(60) # Keep the game running at 60 frames per second