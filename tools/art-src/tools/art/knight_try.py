from px import *
from mob_pal import MOB as P
K = [
"......uv........",
".....utxyx......",
"....stwyzyw.....",
".....swxEFE.....",
"......qxxwq.....",
".......qwq......",
"....yzxwxwxyzyx.",
"...xyxuvuqxuvuw.",
"...wxwuiuqxujtw.",
"..qqwqtutqxijiw.",
".hihhiihg.xtitw.",
"..z.qtutsqwttsq.",
"..z.xw.xw..wsq..",
"..z.yw.xq...q...",
"..y.xq.wq.......",
"...wxwqxwwq.....",
]
for r in K: assert len(r)==16,(len(r),r)
im=img(K,P)
bg=Image.new('RGBA',(16,16),(60,56,66,255)); bg.alpha_composite(im)
zoom(bg,16).save('knight_try.png')
