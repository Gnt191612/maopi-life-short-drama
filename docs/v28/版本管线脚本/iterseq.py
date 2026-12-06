from versionreview import setup
import scan17,boards17,time
def scan_version(n):
 _,movie,work,_=setup(n)
 while not movie.exists() or not (work/'画面复查区段.json').exists():time.sleep(2)
 for prog in (scan17,boards17):prog.V=movie;prog.HERE=work
 scan17.scan();boards17.main()
if __name__=='__main__':
 import sys
 scan_version(int(sys.argv[1]))

