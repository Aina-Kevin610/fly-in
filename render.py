"""Pygame visualization for the Fly-in drone simulation."""

from math import cos, sin, tau

import pygame

from simulation import DroneFlight, Simulation
from utils import Graph, Zone


class PygameRenderer:
    """Draw the network and animate simulation turns in a Pygame window."""

    BACKGROUND = (145, 138, 134)
    INK = (37, 35, 34)
    PANEL = (48, 46, 45)
    MUTED = (190, 185, 181)
    DRONE_COLORS = (
        (34, 91, 120),
        (181, 67, 55),
        (67, 124, 84),
        (181, 126, 48),
        (116, 77, 139),
        (45, 130, 131),
        (183, 91, 125),
        (84, 99, 139),
    )

    def __init__(
        self,
        graph: Graph,
        simulation: Simulation,
        capacity_info: bool = False,
    ) -> None:
        """Prepare the window, fonts, controls, and animation state."""
        pygame.init()
        pygame.display.set_caption("FLY-IN | Drone network")
        self.screen = pygame.display.set_mode(
            (1180, 760), pygame.RESIZABLE
        )
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("dejavusans", 16)
        self.small_font = pygame.font.SysFont("dejavusans", 12)
        self.title_font = pygame.font.SysFont("dejavusans", 20, bold=True)
        self.graph = graph
        self.parsed_map = graph.parsed_map
        self.simulation = simulation
        self.capacity_info = capacity_info
        self.zone_by_name = {zone.name: zone for zone in graph.zone}
        self.paused = False
        self.running = True
        self.step_delay_ms = 760
        self.animation_duration_ms = 430
        self.animation_started = pygame.time.get_ticks()
        self.last_step_time = self.animation_started
        self.buttons: dict[str, pygame.Rect] = {}
        self.reported_result = False
        self.previous_positions = self._drone_positions()
        self.target_positions = dict(self.previous_positions)

    def _reload(self) -> None:
        """Reset the graph and simulation to their initial state."""
        self.graph = Graph(self.parsed_map)
        self.simulation = Simulation(self.graph)
        self.zone_by_name = {zone.name: zone for zone in self.graph.zone}
        self.paused = False
        self.reported_result = False
        self.previous_positions = self._drone_positions()
        self.target_positions = dict(self.previous_positions)
        now = pygame.time.get_ticks()
        self.animation_started = now
        self.last_step_time = now

    @staticmethod
    def _zone_world_position(zone: Zone) -> tuple[float, float]:
        return float(zone.x1), float(zone.y1)

    def _drone_positions(self) -> dict[int, tuple[float, float]]:
        """Return each drone's position in map coordinates."""
        positions: dict[int, tuple[float, float]] = {}
        for flight in self.simulation.flights:
            if flight.transit_to is not None:
                origin = flight.path[flight.path_index]
                destination = flight.transit_to
                positions[flight.identifier] = (
                    (origin.x1 + destination.x1) / 2,
                    (origin.y1 + destination.y1) / 2,
                )
            else:
                zone = flight.path[flight.path_index]
                positions[flight.identifier] = self._zone_world_position(zone)
        return positions

    def _zone_group(self, flight: DroneFlight) -> tuple[str, ...]:
        if flight.transit_to is not None:
            origin = flight.path[flight.path_index]
            return "link", origin.name, flight.transit_to.name
        zone = flight.path[flight.path_index]
        return "zone", zone.name

    def _map_positions(self) -> dict[Zone, tuple[float, float]]:
        """Fit map coordinates into the drawable area without stretching."""
        width, height = self.screen.get_size()
        left, right = 54.0, float(width - 54)
        top, bottom = 148.0, float(height - 56)
        xs = [float(zone.x1) for zone in self.graph.zone]
        ys = [float(zone.y1) for zone in self.graph.zone]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        x_span = max(x_max - x_min, 1.0)
        y_span = max(y_max - y_min, 1.0)
        scale = min((right - left) / x_span, (bottom - top) / y_span)
        center_x = (left + right) / 2
        center_y = (top + bottom) / 2
        map_center_x = (x_min + x_max) / 2
        map_center_y = (y_min + y_max) / 2
        return {
            zone: (
                center_x + (zone.x1 - map_center_x) * scale,
                center_y - (zone.y1 - map_center_y) * scale,
            )
            for zone in self.graph.zone
        }

    @staticmethod
    def _zone_color(zone: Zone) -> pygame.Color:
        """Resolve named colors, including arbitrary single-word map colors."""
        color_name = str(zone.color).lower()
        try:
            return pygame.Color(color_name)
        except ValueError:
            color = pygame.Color(0, 0, 0)
            hue = sum(ord(character) for character in color_name) % 360
            color.hsva = (hue, 68, 78, 100)
            return color

    def _draw_capacity_label(
        self,
        text: str,
        position: tuple[float, float],
    ) -> None:
        label = self.small_font.render(text, True, self.BACKGROUND)
        rect = label.get_rect(center=position)
        rect.inflate_ip(10, 5)
        pygame.draw.rect(self.screen, self.PANEL, rect, border_radius=4)
        self.screen.blit(label, label.get_rect(center=rect.center))

    def _draw_network(
        self,
        positions: dict[Zone, tuple[float, float]],
    ) -> None:
        for connection in self.graph.connections:
            start = self.zone_by_name.get(connection.start)
            end = self.zone_by_name.get(connection.end)
            if start is None or end is None:
                continue
            start_pos = positions[start]
            end_pos = positions[end]
            pygame.draw.line(self.screen, self.INK, start_pos, end_pos, 2)

            dx = end_pos[0] - start_pos[0]
            dy = end_pos[1] - start_pos[1]
            length = max((dx * dx + dy * dy) ** 0.5, 1.0)
            label_pos = (
                (start_pos[0] + end_pos[0]) / 2 + dy / length * 13,
                (start_pos[1] + end_pos[1]) / 2 - dx / length * 13,
            )
            self._draw_capacity_label(
                str(connection.max_link_capacity), label_pos
            )

        for zone in self.graph.zone:
            point = positions[zone]
            pygame.draw.circle(
                self.screen, self._zone_color(zone), point, 22, width=3
            )
            name = self.small_font.render(zone.name, True, self.INK)
            name_rect = name.get_rect(center=(point[0], point[1] + 35))
            self.screen.blit(name, name_rect)

    def _draw_drones(
        self,
        positions: dict[Zone, tuple[float, float]],
        progress: float,
    ) -> None:
        flights = self.simulation.flights
        grouped: dict[tuple[str, ...], list[DroneFlight]] = {}
        for flight in flights:
            grouped.setdefault(self._zone_group(flight), []).append(flight)

        for group in grouped.values():
            count = len(group)
            radius = min(30.0, 10.0 + count * 2.0)
            for index, flight in enumerate(group):
                old = self.previous_positions.get(
                    flight.identifier,
                    self.target_positions[flight.identifier],
                )
                new = self.target_positions[flight.identifier]
                world_x = old[0] + (new[0] - old[0]) * progress
                world_y = old[1] + (new[1] - old[1]) * progress
                center = self._world_to_screen(world_x, world_y, positions)

                if count > 1:
                    angle = tau * index / count
                    center = (
                        center[0] + cos(angle) * radius,
                        center[1] + sin(angle) * radius,
                    )

                color = self.DRONE_COLORS[
                    (flight.identifier - 1) % len(self.DRONE_COLORS)
                ]
                pygame.draw.circle(self.screen, color, center, 13)
                pygame.draw.circle(self.screen, self.INK, center, 13, width=2)
                number = self.small_font.render(
                    str(flight.identifier), True, (255, 255, 255)
                )
                self.screen.blit(number, number.get_rect(center=center))

    def _world_to_screen(
        self,
        x: float,
        y: float,
        positions: dict[Zone, tuple[float, float]],
    ) -> tuple[float, float]:
        x_min = min(zone.x1 for zone in self.graph.zone)
        x_max = max(zone.x1 for zone in self.graph.zone)
        y_min = min(zone.y1 for zone in self.graph.zone)
        y_max = max(zone.y1 for zone in self.graph.zone)
        width, height = self.screen.get_size()
        left, right = 54.0, float(width - 54)
        top, bottom = 148.0, float(height - 56)
        scale = min(
            (right - left) / max(x_max - x_min, 1),
            (bottom - top) / max(y_max - y_min, 1),
        )
        center_x = (left + right) / 2
        center_y = (top + bottom) / 2
        map_center_x = (x_min + x_max) / 2
        map_center_y = (y_min + y_max) / 2
        return (
            center_x + (x - map_center_x) * scale,
            center_y - (y - map_center_y) * scale,
        )

    def _draw_panel(self) -> None:
        panel = pygame.Rect(18, 16, 246, 104)
        pygame.draw.rect(self.screen, self.PANEL, panel, border_radius=8)
        title = self.title_font.render(
            "FLY-IN / NETWORK", True, self.BACKGROUND
        )
        self.screen.blit(title, (32, 25))

        arrived = sum(flight.delivered for flight in self.simulation.flights)
        total = len(self.simulation.flights)
        status = "PAUSED" if self.paused else "RUNNING"
        if self.simulation.finished:
            status = "COMPLETE"
        turn_text = self.font.render(
            f"TURN  {self.simulation.turn:03d}", True, (255, 255, 255)
        )
        drone_text = self.font.render(
            f"DRONES  {arrived}/{total} delivered", True, (255, 255, 255)
        )
        status_text = self.small_font.render(status, True, self.MUTED)
        self.screen.blit(turn_text, (32, 57))
        self.screen.blit(drone_text, (32, 81))
        self.screen.blit(status_text, (190, 88))

    def _draw_buttons(self) -> None:
        labels = (
            ("pause", "Resume" if self.paused else "Pause"),
            ("reload", "Reload"),
            ("quit", "Quit"),
        )
        width, _ = self.screen.get_size()
        button_width = 92
        gap = 10
        right = width - 18
        self.buttons.clear()

        for action, label in reversed(labels):
            rect = pygame.Rect(
                right - button_width, 28, button_width, 38
            )
            self.buttons[action] = rect
            pygame.draw.rect(self.screen, self.PANEL, rect, border_radius=7)
            text = self.font.render(label, True, (255, 255, 255))
            self.screen.blit(text, text.get_rect(center=rect.center))
            right -= button_width + gap

    def _draw_footer(self) -> None:
        width, height = self.screen.get_size()
        if self.simulation.finished:
            text = f"TOTAL SIMULATION COST: {self.simulation.turn} TURNS"
        else:
            text = "SPACE: pause   R: reload   ESC: quit"
        surface = self.font.render(text, True, self.INK)
        self.screen.blit(surface, (20, height - 33))

    def _draw(self, now: int) -> None:
        self.screen.fill(self.BACKGROUND)
        positions = self._map_positions()
        progress = min(
            1.0,
            (now - self.animation_started) / self.animation_duration_ms,
        )
        self._draw_network(positions)
        self._draw_drones(positions, progress)
        start_zone = self.zone_by_name.get(self.parsed_map["start"])
        if start_zone is not None:
            pygame.draw.circle(
                self.screen,
                self._zone_color(start_zone),
                positions[start_zone],
                22,
                width=3,
            )
        self._draw_panel()
        self._draw_buttons()
        self._draw_footer()
        pygame.display.flip()

    def _activate(self, action: str) -> None:
        if action == "pause":
            self.paused = not self.paused
            self.last_step_time = pygame.time.get_ticks()
        elif action == "reload":
            self._reload()
        elif action == "quit":
            self.running = False

    def run(self) -> None:
        """Open the interactive visualization until the user quits."""
        try:
            while self.running:
                now = pygame.time.get_ticks()
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            self.running = False
                        elif event.key in (pygame.K_SPACE, pygame.K_p):
                            self._activate("pause")
                        elif event.key == pygame.K_r:
                            self._activate("reload")
                    elif (
                        event.type == pygame.MOUSEBUTTONDOWN
                        and event.button == 1
                    ):
                        for action, rect in self.buttons.items():
                            if rect.collidepoint(event.pos):
                                self._activate(action)
                                break

                now = pygame.time.get_ticks()
                if (
                    not self.paused
                    and not self.simulation.finished
                    and now - self.last_step_time >= self.step_delay_ms
                ):
                    self.previous_positions = self._drone_positions()
                    self.simulation.advance_turn()
                    if self.capacity_info:
                        self.simulation.live()
                    self.target_positions = self._drone_positions()
                    self.animation_started = now
                    self.last_step_time = now

                if self.simulation.finished and not self.reported_result:
                    print(f"Turns: {self.simulation.turn}")
                    self.reported_result = True

                self._draw(now)
                self.clock.tick(60)
        finally:
            pygame.quit()
