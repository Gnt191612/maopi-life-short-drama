from finishpack import *
import lowslots,time
def main():
 er=ROOT/'前段/交付.json';mr=ROOT/'中段/中段逐镜交付.json';tail=ROOT/'后段/后段合成清单.json'
 deadline=__import__('time').monotonic()+3600
 while not (er.is_file() and mr.is_file() and (HERE/'开始最终合成').is_file()):
  if time.monotonic()>deadline:raise RuntimeError('等待最终确认超时')
  time.sleep(2)
 s=HERE/'全片修订安排.json';paths=[HERE/'一分钟安排.json',HERE/'看手机安排.json',HERE/'跑道告别安排.json',HERE/'并肩安排.json',er,mr,tail]
 assert '道具连戏定稿' in (SHORT/'制作/选片.json').read_text('utf-8-sig')
 combine(paths);cadence()
 sys.argv=['合成','final',str(s)];lowslots.start()
if __name__=='__main__':main()
