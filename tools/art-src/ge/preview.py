exec(open('/home/claude/work/ge/scene.py').read())
camp=[
"#################",
"#B######B####B###",
"#===============#",
"#=^^..,......^^=#",
"#=^.....t....._=#",
"#=..._.....%..,=#",
"#=,...._f_.....=.",
"#=......_......=.",
"#=^....,.....&.=#",
"#=^^.......,...=#",
"#======...======#",
"#######...#######",
]
img=render(camp)
# 장치: 북, 우리, 바리케이드
put_sprite(img, props,16,16, 0, 5,6, row=0, per_row=8)          # 북
put_sprite(img, props,16,16, 0, 12,3, row=1, per_row=8)         # 우리
put_sprite(img, props,16,16, 0, 3,8, row=2, per_row=8)          # 고철 바리케이드
put_sprite(img, props,16,16, 1, 9,4, row=3, per_row=8)          # 깃발(펄럭)
# 몹
put_sprite(img, mobs,12,16, 0, 4,5, row=0)            # 척후병
put_sprite(img, mobs,12,16, 2, 10,6, row=1, flip=True) # 투척병
put_sprite(img, mobs,12,16, 0, 11,8, row=2, flip=True) # 고철 갑주 놀
put_sprite(img, mobs,12,16, 0, 7,8, row=3)             # 백부장
put_sprite(img, mobs,12,16, 0, 8,11, row=4)            # 문지기
img.resize((img.size[0]*4,img.size[1]*4),Image.NEAREST).save('/home/claude/work/ge/out/camp.png')

arena=[
"#########################",
"##########.....##########",
"##########..>..##########",
"##########.....##########",
"############B############",
"##==========P==========##",
"##=.B......_T_......B.=##",
"##=........___........=##",
"##=...,...........,...=##",
"#Gg....f....,....f....gG#",
"##=..,...............,=##",
"##=.......,...,.......=##",
"#Gg....f.........f....gG#",
"##=.B......,.,......B.=##",
"##=========...=========##",
"############.############",
"############.############",
"##########.....##########",
"##########..<..##########",
"##########.....##########",
"#########################",
]
conv={'P':'=','T':'_','G':',','g':'.','B':'.','S':'#'}
rows=[''.join(conv.get(c,c) for c in r) for r in arena]
rows[4]=rows[4][:12]+'#'+rows[4][13:]
img=render(rows)
for (x,y) in ((4,6),(20,6),(4,13),(20,13)):
    put_sprite(img, props,16,16, 0, x,y, row=3, per_row=8)
put_sprite(img, warlord,24,20, 0, 12,6)
put_sprite(img, mobs,12,16, 4, 2,9, row=0)
put_sprite(img, mobs,12,16, 5, 22,12, row=0, flip=True)
img.resize((img.size[0]*3,img.size[1]*3),Image.NEAREST).save('/home/claude/work/ge/out/arena.png')
print('ok')
