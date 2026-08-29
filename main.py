import sys

import numpy as np
import pygame

pygame.init()



SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)


# NET PROPERTIES
NET_X = 100
NET_Y = 100

NET_WIDTH = 600
NET_HEIGHT = 400

BORDER_RADIUS = 2
INNER_BORDER_WIDTH = 1


# CELL PROPERTIES
CELL_WIDTH = 30
CELL_HEIGHT = 30


# HOLE PROPERTIES
HOLE_X = 350
HOLE_Y = 250

HOLE_WIDTH = 90
HOLE_HEIGHT = 120

# The asymmetric hole 
HOLE_PARTS = [
    pygame.Rect(HOLE_X, HOLE_Y, 30, 90),
    pygame.Rect(HOLE_X + 30, HOLE_Y + 30, 60, 30),
    pygame.Rect(HOLE_X + 60, HOLE_Y + 60, 30, 60),
]


# ============================================================
# ROTATION PROPERTIES
# ============================================================

# Centre of the entire net
NET_CENTER = np.array([
    NET_X + NET_WIDTH / 2,
    NET_Y + NET_HEIGHT / 2
])

ROTATION_180 = np.array([
    [-1, 0],
    [0, -1]
])


rotated = False

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

pygame.display.set_caption(
    "PHEDORA - Net Rotation Simulation"
)


# Background surface
background = pygame.Surface(
    screen.get_size()
).convert()

background.fill(BLACK)


# ============================================================
# FUNCTIONS
# ============================================================

def draw_net(surface, x, y, width, height):
    """
    Draw one mesh cell of the net.
    """

    pygame.draw.rect(
        surface=surface,
        color=RED,
        rect=pygame.Rect(
            x,
            y,
            width,
            height
        ),
        border_radius=BORDER_RADIUS,
        width=INNER_BORDER_WIDTH
    )


def is_overlapping_hole(x, y, width, height):
    """
    Check whether a net cell overlaps
    any part of the asymmetric hole.
    """

    cell = pygame.Rect(
        x,
        y,
        width,
        height
    )

    for hole in HOLE_PARTS:

        if cell.colliderect(hole):
            return True

    return False


def rotate_point(point, center, rotation_matrix):
    """
    Rotate a point around a given center.
    """

    # Move the point so that the center becomes the origin.
    relative_point = point - center

    # Apply the rotation matrix.
    rotated_point = rotation_matrix @ relative_point

    # Move the point back.
    final_point = center + rotated_point

    return final_point


def rotate_rect_180(rect, center):
    """
    Rotate an axis-aligned rectangle by 180 degrees
    around the given center.
    """

    # Original rectangle corners
    top_left = np.array([
        rect.left,
        rect.top
    ])

    bottom_right = np.array([
        rect.right,
        rect.bottom
    ])

    # Rotate both corners
    new_top_left = rotate_point(
        top_left,
        center,
        ROTATION_180
    )

    new_bottom_right = rotate_point(
        bottom_right,
        center,
        ROTATION_180
    )

    # Convert NumPy values to integers for Pygame
    new_x = int(round(new_bottom_right[0]))
    new_y = int(round(new_bottom_right[1]))

    new_width = rect.width
    new_height = rect.height

    return pygame.Rect(
        new_x,
        new_y,
        new_width,
        new_height
    )


# ============================================================
# MAIN LOOP
# ============================================================

running = True

while running:

    # --------------------------------------------------------
    # EVENTS
    # --------------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Rotate the net by 180 degrees
            if event.key == pygame.K_r:
                rotated = not rotated

            # Reset rotation
            if event.key == pygame.K_SPACE:
                rotated = False

            # Quit
            if event.key == pygame.K_ESCAPE:
                running = False


    # --------------------------------------------------------
    # BACKGROUND
    # --------------------------------------------------------

    screen.blit(
        background,
        (0, 0)
    )


    # ========================================================
    # DRAW NET
    # ========================================================

    for x in range(
        NET_X,
        NET_X + NET_WIDTH,
        CELL_WIDTH
    ):

        for y in range(
            NET_Y,
            NET_Y + NET_HEIGHT,
            CELL_HEIGHT
        ):

            # Create the current mesh cell
            cell = pygame.Rect(
                x,
                y,
                CELL_WIDTH,
                CELL_HEIGHT
            )


            # ------------------------------------------------
            # ORIGINAL POSITION
            # ------------------------------------------------

            if not rotated:

                if not is_overlapping_hole(
                    x,
                    y,
                    CELL_WIDTH,
                    CELL_HEIGHT
                ):

                    draw_net(
                        screen,
                        x,
                        y,
                        CELL_WIDTH,
                        CELL_HEIGHT
                    )


            # ------------------------------------------------
            # ROTATED POSITION
            # ------------------------------------------------

            else:

                # Rotate the cell around the net centre
                rotated_cell = rotate_rect_180(
                    cell,
                    NET_CENTER
                )


                # Draw rotated cell
                draw_net(
                    screen,
                    rotated_cell.x,
                    rotated_cell.y,
                    rotated_cell.width,
                    rotated_cell.height
                )


    # ========================================================
    # DRAW HOLE
    # ========================================================

    # We draw the hole in green temporarily
    # so that we can see its geometry.

    if not rotated:

        for hole in HOLE_PARTS:

            pygame.draw.rect(
                screen,
                GREEN,
                hole
            )

    else:

        for hole in HOLE_PARTS:

            rotated_hole = rotate_rect_180(
                hole,
                NET_CENTER
            )

            pygame.draw.rect(
                screen,
                GREEN,
                rotated_hole
            )


    pygame.display.flip()



pygame.quit()

sys.exit()