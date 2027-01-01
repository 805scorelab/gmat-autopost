"""Cover for the taxi staircase (studio-stairs-v1): a city square with a gold staircase route and the dashed diagonal.
Clean cover standard (film_cover.py): one title, one drawn object, flat ground, handle."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
ART = """<svg width="640" height="640" viewBox="0 0 640 640" xmlns="http://www.w3.org/2000/svg">
<rect x="60" y="60" width="520" height="520" fill="#1a1e2a" stroke="#3a4152" stroke-width="6"/>
<line x1="125.0" y1="60" x2="125.0" y2="580" stroke="#0c0e14" stroke-width="7"/><line x1="60" y1="125.0" x2="580" y2="125.0" stroke="#0c0e14" stroke-width="7"/><line x1="190.0" y1="60" x2="190.0" y2="580" stroke="#0c0e14" stroke-width="7"/><line x1="60" y1="190.0" x2="580" y2="190.0" stroke="#0c0e14" stroke-width="7"/><line x1="255.0" y1="60" x2="255.0" y2="580" stroke="#0c0e14" stroke-width="7"/><line x1="60" y1="255.0" x2="580" y2="255.0" stroke="#0c0e14" stroke-width="7"/><line x1="320.0" y1="60" x2="320.0" y2="580" stroke="#0c0e14" stroke-width="7"/><line x1="60" y1="320.0" x2="580" y2="320.0" stroke="#0c0e14" stroke-width="7"/><line x1="385.0" y1="60" x2="385.0" y2="580" stroke="#0c0e14" stroke-width="7"/><line x1="60" y1="385.0" x2="580" y2="385.0" stroke="#0c0e14" stroke-width="7"/><line x1="450.0" y1="60" x2="450.0" y2="580" stroke="#0c0e14" stroke-width="7"/><line x1="60" y1="450.0" x2="580" y2="450.0" stroke="#0c0e14" stroke-width="7"/><line x1="515.0" y1="60" x2="515.0" y2="580" stroke="#0c0e14" stroke-width="7"/><line x1="60" y1="515.0" x2="580" y2="515.0" stroke="#0c0e14" stroke-width="7"/>
<line x1="60" y1="580" x2="580" y2="60" stroke="#f8f2e6" stroke-width="6" stroke-dasharray="20 13"/>
<path d="M60 580 L125.0 580.0 L125.0 515.0 L190.0 515.0 L190.0 450.0 L255.0 450.0 L255.0 385.0 L320.0 385.0 L320.0 320.0 L385.0 320.0 L385.0 255.0 L450.0 255.0 L450.0 190.0 L515.0 190.0 L515.0 125.0 L580.0 125.0 L580.0 60.0" stroke="#ffc85a" stroke-width="16" fill="none" stroke-linejoin="miter" opacity=".35"/>
<path d="M60 580 L125.0 580.0 L125.0 515.0 L190.0 515.0 L190.0 450.0 L255.0 450.0 L255.0 385.0 L320.0 385.0 L320.0 320.0 L385.0 320.0 L385.0 255.0 L450.0 255.0 L450.0 190.0 L515.0 190.0 L515.0 125.0 L580.0 125.0 L580.0 60.0" stroke="#ffc85a" stroke-width="9" fill="none" stroke-linejoin="miter"/>
<circle cx="60" cy="580" r="14" fill="#f8f2e6"/><circle cx="580" cy="60" r="14" fill="#f8f2e6"/>
</svg>"""

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-stairs-v1" / "sl-stairs-v1-cover.jpg"
    make(out, "Smaller blocks. Shorter *trip?*", ground="navy", art=ART)
