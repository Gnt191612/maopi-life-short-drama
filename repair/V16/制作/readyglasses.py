from pathlib import Path
import time,runpy
p=Path(__file__).parent
while not (p.parent/'中段/中段镜框定稿.json').exists():time.sleep(2)
runpy.run_path(str(p/'finalglasses.py'),run_name='__main__')
