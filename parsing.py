
import re
from typing import Any


class ParseError(ValueError):
    """Raised when a map file does not match the expected Fly-in format."""


class Parser:
    """Parse and validate a Fly-in map file."""

    VALID_ZONE_TYPES = {"normal", "blocked", "restricted", "priority"}
    VALID_COLORS = {
        "red", "blue", "green", "white", "black", "yellow",
        "purple", "brown", "orange", "maroon", "gold", "darkred",
        "violet", "crimson", "rainbow"
    }
    DEFAULT_COLOR = "white"
    ZONE_METADATA_KEYS = {"zone", "color", "max_drones"}
    CONNECTION_METADATA_KEYS = {"max_link_capacity"}

    HUB_PATTERN = re.compile(
        r"^(hub|start_hub|end_hub):\s*([^\s-]+)\s+(-?\d+)\s+(-?\d+)"
        r"(?:\s*\[(.*?)\])?$",
        re.IGNORECASE,
    )

    CONNECTION_PATTERN = re.compile(
        r"^connection:\s*([^\s-]+)-([^\s-]+)(?:\s*\[(.*?)\])?$",
        re.IGNORECASE,
    )

    def __init__(self, filename: str) -> None:
        """Initialize the parser."""
        self.filename = filename
        self.lines = self._read_file()
        self.cleaned_lines = self._remove_comments()
        self.parsed: dict[str, Any] = {}

    def _read_file(self) -> list[str]:
        """Read the map file line by line."""
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                return file.read().splitlines()
        except OSError as error:
            raise ParseError(
                f"Cannot read map file '{self.filename}': {error}"
            ) from error

    def _remove_comments(self) -> list[tuple[int, str]]:
        """Remove comments while preserving original line numbers."""
        cleaned: list[tuple[int, str]] = []

        for line_number, line in enumerate(self.lines, start=1):
            without_comment = line.split("#", 1)[0].strip()

            if without_comment:
                cleaned.append((line_number, without_comment))

        return cleaned

    def parse_metadata(
        self,
        metadata_block: str,
        allowed_keys: set[str],
        context: str,
        line_number: int,
    ) -> dict[str, str | int]:
        """Parse and validate a metadata block."""
        metadata: dict[str, str | int] = {}

        for item in metadata_block.split():
            if "=" not in item:
                raise ParseError(
                    f"Line {line_number}: invalid {context} metadata: '{item}'"
                )

            key, value = item.split("=", 1)
            key_name = key.lower()

            if not key_name or not value:
                raise ParseError(
                    f"Line {line_number}: invalid {context} metadata: '{item}'"
                )

            if key_name not in allowed_keys:
                raise ParseError(
                    f"Line {line_number}: invalid metadata key '{key_name}'"
                )

            if key_name in metadata:
                raise ParseError(
                    f"Line {line_number}: duplicated metadata key '{key_name}'"
                )

            if key_name == "zone":
                zone_type = value.lower()

                if zone_type not in self.VALID_ZONE_TYPES:
                    raise ParseError(
                        f"Line {line_number}: invalid zone type '{value}'"
                    )

                metadata[key_name] = zone_type

            elif key_name in {"max_drones", "max_link_capacity"}:
                if not re.fullmatch(r"\d+", value):
                    raise ParseError(
                        f"Line {line_number}: {key_name} "
                        f"must be a positive integer"
                    )

                capacity = int(value)

                if capacity <= 0:
                    raise ParseError(
                        f"Line {line_number}: {key_name} "
                        f"must be strictly positive"
                    )

                metadata[key_name] = capacity

            elif key_name == "color":
                color = value.lower()

                if color not in self.VALID_COLORS:
                    raise ParseError(
                        f"Line {line_number}: invalid color '{value}'"
                    )

                metadata[key_name] = color

        return metadata

    def _parse_hub_line(
        self,
        line: str,
        line_number: int,
    ) -> dict[str, Any]:
        """Parse a zone definition line."""
        match = self.HUB_PATTERN.fullmatch(line)

        if match is None:
            raise ParseError(
                f"Line {line_number}: invalid hub declaration"
            )

        kind, name, x_text, y_text, metadata_block = match.groups()

        kind = kind.lower()

        metadata = self.parse_metadata(
            metadata_block or "",
            self.ZONE_METADATA_KEYS,
            f"hub '{name}'",
            line_number,
        )

        clean_metadata: dict[str, str | int] = {
            "zone": metadata.get("zone", "normal"),
            "color": metadata.get("color", self.DEFAULT_COLOR),
            "max_drones": metadata.get("max_drones", 1),
        }

        return {
            "type": kind,
            "name": name,
            "x": int(x_text),
            "y": int(y_text),
            "metadata": clean_metadata,
        }

    def _parse_connection_line(
        self,
        line: str,
        line_number: int,
    ) -> dict[str, Any]:
        """Parse a connection definition line."""
        match = self.CONNECTION_PATTERN.fullmatch(line)

        if match is None:
            raise ParseError(
                f"Line {line_number}: invalid connection declaration"
            )

        left_name, right_name, metadata_block = match.groups()

        metadata = self.parse_metadata(
            metadata_block or "",
            self.CONNECTION_METADATA_KEYS,
            f"connection '{left_name}-{right_name}'",
            line_number,
        )

        return {
            "start": left_name,
            "end": right_name,
            "max_link_capacity": metadata.get("max_link_capacity", 1),
        }

    def parse(self) -> dict[str, Any]:
        """Parse and validate the entire map file."""
        if not self.cleaned_lines:
            raise ParseError("Empty map file")

        first_line_number, first_line = self.cleaned_lines[0]

        first_match = re.fullmatch(
            r"nb_drones:\s*(\d+)",
            first_line,
            re.IGNORECASE,
        )

        if first_match is None:
            raise ParseError(
                f"Line {first_line_number}: invalid nb_drones declaration"
            )

        nb_drones = int(first_match.group(1))

        if nb_drones <= 0:
            raise ParseError(
                f"Line {first_line_number}: "
                "the number of drones must be positive"
            )

        hubs: list[dict[str, Any]] = []
        connections: list[dict[str, Any]] = []

        seen_hub_names: set[str] = set()
        seen_connections: set[tuple[str, str]] = set()

        start_name: str | None = None
        end_name: str | None = None

        for line_number, line in self.cleaned_lines[1:]:
            if re.match(r"^(hub|start_hub|end_hub):", line, re.IGNORECASE):
                parsed_hub = self._parse_hub_line(line, line_number)
                hub_name = parsed_hub["name"]
                hub_type = parsed_hub["type"]

                if hub_name in seen_hub_names:
                    raise ParseError(
                        f"Line {line_number}: "
                        f"duplicate hub name '{hub_name}'"
                    )

                if hub_type == "start_hub":
                    if start_name is not None:
                        raise ParseError(
                            f"Line {line_number}: "
                            "there must be exactly one start_hub"
                        )
                    start_name = hub_name

                elif hub_type == "end_hub":
                    if end_name is not None:
                        raise ParseError(
                            f"Line {line_number}: "
                            "there must be exactly one end_hub"
                        )
                    end_name = hub_name

                seen_hub_names.add(hub_name)
                hubs.append(parsed_hub)
                continue

            if re.match(r"^connection:", line, re.IGNORECASE):
                parsed_connection = self._parse_connection_line(
                    line,
                    line_number,
                )

                start = parsed_connection["start"]
                end = parsed_connection["end"]

                if start == end:
                    raise ParseError(
                        f"Line {line_number}: "
                        "a connection cannot link a hub to itself"
                    )

                if start not in seen_hub_names or end not in seen_hub_names:
                    raise ParseError(
                        f"Line {line_number}: connection '{start}-{end}' "
                        "references a hub that has not been declared yet"
                    )

                normalized = tuple(sorted((start, end)))

                if normalized in seen_connections:
                    raise ParseError(
                        f"Line {line_number}: duplicate connection "
                        f"'{start}-{end}'"
                    )

                seen_connections.add(normalized)
                connections.append(parsed_connection)
                continue

            raise ParseError(
                f"Line {line_number}: unknown instruction type"
            )

        if start_name is None:
            raise ParseError("A start_hub is required")

        if end_name is None:
            raise ParseError("An end_hub is required")

        self.parsed = {
            "nb_drones": nb_drones,
            "hubs": hubs,
            "connections": connections,
            "start": start_name,
            "end": end_name,
        }

        return self.parsed
