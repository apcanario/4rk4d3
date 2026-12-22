import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from rlx_teaser import teaser

teaser("rlx-post-1080x1440.png", H=180, HZ=120, SD=146, R=11, dy=0, tag=90, catch=86, soon=127, putt=166)
