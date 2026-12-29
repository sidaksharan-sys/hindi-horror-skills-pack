import sys,os;sys.path.insert(0,'../kit');from capkit import *
C=[("“Chacha… time\nkya hua hai?”",'W',.6,2.3),("“Yahan time…",'Y',2.6,3.7),("RUK gaya hai.”",'R',3.75,5.2,100),("“Tumhara bhi…",'Y',8.6,9.7),("ruk jayega.”",'R',9.75,10.9,100)]
finish(sys.argv[1],'aud/mix.wav',sys.argv[2],C,13.0,11.0,1330,'Time check kiya?',small=len(sys.argv)>3,work='out/cap')
