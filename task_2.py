#!/usr/bin/env python3
"""
task_2.py — Draw a Koch snowflake with a user-defined recursion level.

Usage:
    python task_2.py 3
    python task_2.py --level 4
    python task_2.py --level 5 --size 700
"""

import argparse
import turtle
from math import sqrt


def koch_segment(t: turtle.Turtle, length: float, level: int) -> None:
    """Draw a single Koch curve segment using recursion."""
    if level == 0:
        t.forward(length)
    else:
        third = length / 3.0
        koch_segment(t, third, level - 1)
        t.left(60)
        koch_segment(t, third, level - 1)
        t.right(120)
        koch_segment(t, third, level - 1)
        t.left(60)
        koch_segment(t, third, level - 1)


def koch_snowflake(t: turtle.Turtle, length: float, level: int) -> None:
    """Draw a full Koch snowflake (three Koch segments forming a triangle)."""
    for _ in range(3):
        koch_segment(t, length, level)
        t.right(120)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Draw a Koch snowflake with a given recursion level."
    )
    parser.add_argument(
        "level",
        nargs="?",
        type=int,
        default=3,
        help="recursion level (non-negative integer, default: 3)",
    )
    parser.add_argument(
        "--size",
        type=int,
        default=800,
        help="window size in pixels (default: 800)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    level = args.level
    if level < 0:
        raise SystemExit("Error: level must be a non-negative integer.")

    # Setup screen
    size = max(300, args.size)  # keep reasonable minimum
    screen = turtle.Screen()
    screen.setup(width=size, height=size)
    screen.title(f"Koch Snowflake — level {level}")

    # Prepare turtle
    t = turtle.Turtle(visible=False)
    t.speed(0)               # fastest
    t.pensize(2)
    t.color("#1e90ff")       # DodgerBlue
    turtle.tracer(False)     # manual screen updates for speed

    # Choose an edge length that fits nicely in the window
    # Height of an equilateral triangle with side L is L*sqrt(3)/2.
    # Leave some margin so higher levels still fit.
    margin = size * 0.10
    max_side_by_width = size - 2 * margin
    max_side_by_height = (size - 2 * margin) * 2 / sqrt(3)
    edge = min(max_side_by_width, max_side_by_height)

    # Position turtle so the snowflake is centered.
    # Start at the left-bottom-ish point of the triangle.
    # Coordinates chosen to roughly center the figure.
    start_x = -edge / 2
    start_y = -edge / (2 * sqrt(3))
    t.penup()
    t.goto(start_x, start_y)
    t.setheading(0)  # face right
    t.pendown()

    # Draw
    koch_snowflake(t, edge, level)

    turtle.update()
    turtle.done()


if __name__ == "__main__":
    main()
