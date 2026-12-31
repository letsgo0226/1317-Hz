import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import online
from dialogue_engine import AxisChat
from tensor_codec import verify_shapes
def main():
    verify_shapes(ROOT/"1317-Hz.sh")
    if sys.argv[1:]==["--selftest"]:
        online.selftest();print("G-AXIS-OMEGA 1.0.0 SELFTEST_OK");return
    online.Chat=AxisChat
    print("G–AXIS–Ω 1.0.0｜/axis /checkpoint /resume",flush=True)
    online.main()
if __name__=="__main__":main()
