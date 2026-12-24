"""EraTrace local procedural rendering engines (Cairo 2D, Pixel Art, Pure-CPU 3D)."""

from .pipeline import render_project, render_single_frame

__all__ = ["render_project", "render_single_frame"]
