from mobs_common import *
L = [
"................",
"........HIIH....",
".....k.HIzvzH.k.",
".....qtHAAAAH.tq",
".....quHEAEBHuq.",
"....wqtIBAACItqw",
"....wqtkCvBCktqw",
"...wqqtuIBCIutqqw"[:16],
"...wqsut.hiw.tsq",
"..wqqsutwhihwtsq",
"..wqqsutwiihtsAB",
"..wqqsutwhhwtsBC",
".wqqqsut.qw.tsqw",
".wqqqsut.qw.tsqw",
".wqqqsut.qw.tsqq",
"wqqqqsut.qw.tsqq",
"wqqqqsut.qw.utsq",
"kqqqssut.kk.utsk",
]
L[7]="...wqqtuIBCIutqq"
check(L,16)
preview([('lord',[layer(L,16,18)])],'lord_try.png',16,18,14)
