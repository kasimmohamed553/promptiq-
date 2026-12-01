"""PromptIQ: offline natural-language analysis for tabular datasets."""

from .core import ask
from .analyzer import analyze
from .visualizer import create_chart

__version__ = "4.0.2"
last_chart = None
last_chart_path = None

__all__ = ["ask", "analyze", "create_chart", "__version__", "last_chart", "last_chart_path"]
