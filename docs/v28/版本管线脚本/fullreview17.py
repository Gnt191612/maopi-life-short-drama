from base17 import *
from recheck17 import make_panels
import time
end=N/24
while not MOV.exists() or not (HERE/'画面复查区段.json').exists():time.sleep(2)
play(MOV,'V17整片正常速度',[(0,end)])
make_panels(HERE/'V17整片正常速度','V17全片',[(0,end)])

