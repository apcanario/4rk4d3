import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from rlx_teaser import teaser

teaser("rlx-story-1080x1920.png", H=240, HZ=150, SD=186, R=20, dy=16, tag=107, catch=112, soon=163, putt=203)
