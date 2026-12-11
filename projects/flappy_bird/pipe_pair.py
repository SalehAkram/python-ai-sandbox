from pathlib import Path

import pygame


class PipePair:
    def __init__(self, horizontal_position=600.0, gap_center_y=260.0,
                 gap_height=180, pipe_width=80, scroll_speed=120.0,
                 ground_top=544):
        # Both pipes share an X position and move at the same speed.
        self._horizontal_position = float(horizontal_position)
        self._pipe_width = pipe_width
        self._scroll_speed = scroll_speed

        self._gap_center_y = gap_center_y
        self._gap_height = gap_height
        self._ground_top = ground_top
        self._gap_top = round(self._gap_center_y - self._gap_height / 2)
        self._gap_bottom = round(self._gap_center_y + self._gap_height / 2)

        self._upper_collision_bound = pygame.Rect(
            round(self._horizontal_position), 0,
            self._pipe_width, self._gap_top,
        )
        self._lower_collision_bound = pygame.Rect(
            round(self._horizontal_position), self._gap_bottom,
            self._pipe_width, self._ground_top - self._gap_bottom,
        )

        self._load_images()
        self._scored = False

    def update(self, dt: float):
        self._horizontal_position -= self._scroll_speed * dt
        self._upper_collision_bound.x = round(self._horizontal_position)
        self._lower_collision_bound.x = round(self._horizontal_position)

    def is_off_screen(self):
        return self._horizontal_position + self._pipe_width <= 0

    def draw(self, surface):
        surface.blit(self._upper_image, self._upper_collision_bound.topleft)
        surface.blit(self._lower_image, self._lower_collision_bound.topleft)

    def _load_images(self):
        image_path = (
                Path(__file__).resolve().parent
                / "assets" / "images" / "pipes" / "pipe.png"
        )
        source = pygame.image.load(str(image_path)).convert_alpha()
        # Ignore faint pixels outside the pipe when removing empty margins.
        source = source.subsurface(source.get_bounding_rect(min_alpha=128))

        # This artwork's rim occupies the first 220 pixels after cropping.
        rim_height = 220
        rim = source.subsurface((0, 0, source.get_width(), rim_height))
        shaft = source.subsurface((
            0, rim_height, source.get_width(), source.get_height() - rim_height,
        ))

        self._lower_image = self._build_pipe_image(
            # Overlap the scalloped grass edge; the ground is drawn on top.
            rim, shaft, self._lower_collision_bound.height + 8
        )
        upper_upright = self._build_pipe_image(
            rim, shaft, self._upper_collision_bound.height
        )
        self._upper_image = pygame.transform.flip(upper_upright, False, True)

    def _build_pipe_image(self, rim, shaft, height):
        # Keep the rim proportional to the width; only stretch the shaft.
        rim_height = min(height, max(1, round(
            rim.get_height() * self._pipe_width / rim.get_width()
        )))
        image = pygame.Surface((self._pipe_width, height), pygame.SRCALPHA)
        image.blit(pygame.transform.smoothscale(
            rim, (self._pipe_width, rim_height)
        ), (0, 0))

        shaft_height = height - rim_height
        if shaft_height > 0:
            image.blit(pygame.transform.smoothscale(
                shaft, (self._pipe_width, shaft_height)
            ), (0, rim_height))
        return image

    def bird_collision(self, bird_collision_bound):
        return (self._upper_collision_bound.colliderect(bird_collision_bound)
                or self._lower_collision_bound.colliderect(bird_collision_bound))
