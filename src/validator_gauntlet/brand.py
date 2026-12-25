"""Terminal brand: the Armored Tau Shield, drawn in ASCII.

A serious tool announces itself. The banner prints on interactive runs
only — piped output, CI logs, and --json stay clean. NO_COLOR and
--no-banner/--no-color are respected.
"""
from __future__ import annotations

import os
import sys

from . import __version__

EMERALD = "\033[38;2;16;185;129m"
SILVER = "\033[38;2;212;212;216m"
RED = "\033[38;2;248;113;113m"
AMBER = "\033[38;2;251;191;36m"
RESET = "\033[0m"
BOLD = "\033[1m"

LOGO = r"""
@@@                                                                @@@
                @@@@                                                            @@@@
                @@@@@@                                                        @@@@@@
                @@@@@@@@                                                    @@@@@@@@     <<
                 @@@@@@@@                       @@@@                       @@@@@@@@   <<<
                 @@@@@@@@@@@               @@@@@@@@@@@@@@               @@@@@@@@@@@<<<<
                 @@@@@@@@@@@@@         @@@@@@@@@@@@@@@@@@@@@@         @@@@@@@@@@%})<<
                  @@@@@@@@@@@@@@    @@@@@@@@@@@@@@@@@@@@@@@@@@@@     @@@@@@@@@#(<<<<
                  @@@@@@@@@@@@@@  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@  @@@@@@@%[<<<(#
                  @@@@@@@@@@@@@@  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@  @@@@%})<<<){@@
                  @@@@@@@@@@@@@@   @@@@@@@@@@@@@         @@@@@@@@   @@#)<<<<){@@@@
                   @@@@@@@@@@@@@@  @@@@@@@@              @@@@@@@@  {[<<<<<<}@@@@@@
                    @@@@@@@@@@@@@  @@@@@@@@@@@@@@  @@@@@@@@@@@@@@  <<<<<<[%@@@@@
                      @@@@@@@@@@@  @@@@@@@@@@@@@@  @@@@@@@@@@@@@@  <<<<]%@@@@@
                        @@@@@@@@@  @@@@@@@@@@@@@@  @@@@@@@@@@@@@@  <<]%@@@@@
                      @@  @@@@@@@  @@@@@@@@@@@@@@  @@@@@@@@@@@@@@ <(#@@@@@  @@
                      @@@@  @@@@@@  @@@@@@@@@@@@@  @@@@@@@@@@@@@  @@@@@@  @@@@
                      @@@@@@  @@@@  @@@@@@@@@@@@@  @@@@@@@@@@@@@  @@@@  @@@@@@
                       @@@@@@@  @@  @@@@@@@@@@@@@  @@@@@@@@@@@@@  @@  @@@@@@@
                       @@@@@@@@@    @@@@@@@@@@@@@    @@@@@@@@@@@    @@@@@@@@@
                       @@@@@@@@@@@  @@@@@@@@@@@@@@@    @@@@@@@@@  @@@@@@@@@@@
                        @@@@@@@@@@@@  @@@@@@@@@@@@@@@@@@@@@@@@  @@@@@@@@@@@@
                        @@@@@@@@@@@@@  @@@@@@@@@@@@@@@@@@@@  @@@@@@@@@@@@@
                        @@@@@@@@@@@@@@  @@@@@@@@@@@@@@@@@@@@   @@@@@@@@@@@@@@
                         @@@@@@@@@@@@@@@@@  @@@@@@@@@@@@  @@@@@@@@@@@@@@@@@
                           @@@@@@@@@@@@@@@@  @@@@@@@@@@  @@@@@@@@@@@@@@@@
                             @@@@@@@@@@@@@@@@   @@@@@  @@@@@@@@@@@@@@@
                               @@@@@@@@@@@@@@@@@  @ @@@@@@@@@@@@@@@@@
                                 @@@@@@@@@@@@@@@@  @@@@@@@@@@@@@@@@
                                   @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
                                     @@@@@@@@@@@@@@@@@@@@@@@@@@
                                       @@@@@@@@@@@@@@@@@@@@@
                                         @@@@@@@@@@@@@@@@@@
                                           @@@@@@@@@@@@@
                                            @@@@@@@@@@@
                                               @@@@@
                                                @@@
"""

BANNER_LINES = [
    "VALIDATOR GAUNTLET",
    "Attack your subnet before miners do. Keep the honest paid.",
]


def use_color(stream=None) -> bool:
    stream = stream or sys.stdout
    return bool(getattr(stream, "isatty", lambda: False)()) and "NO_COLOR" not in os.environ


def banner(color: bool = True) -> str:
    logo = LOGO.strip("\n")
    title, tagline = BANNER_LINES
    version = f"v{__version__} · 10 attacks x 7 mechanisms · zero dependencies"
    if color:
        logo = f"{EMERALD}{logo}{RESET}"
        title = f"{BOLD}{title}{RESET}"
        tagline = f"{SILVER}{tagline}{RESET}"
        version = f"{SILVER}{version}{RESET}"
    return f"{logo}\n\n{title}\n{tagline}\n{version}\n"


def verdict(text: str, color: bool = True) -> str:
    if not color:
        return text
    paint = {"PASS": EMERALD, "WARN": AMBER, "FAIL": RED}.get(text, "")
    return f"{paint}{BOLD}{text}{RESET}" if paint else text
