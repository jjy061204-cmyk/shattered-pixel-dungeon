W,H=41,39
def blank(): return [['#']*W for _ in range(H)]
def room(m,x0,y0,x1,y1,c='.'):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): m[y][x]=c
def put(m,x,y,c): m[y][x]=c
m=blank()
# 남쪽 도착실 (룬 원 + 귀환 문)
room(m,15,29,25,36,'.'); room(m,18,31,22,35,'_'); put(m,20,33,'O')
for x,y in ((15,29),(25,29),(15,36),(25,36)): put(m,x,y,'S')
# 도착실 → 대전당 통로
room(m,19,26,21,28,'.'); put(m,20,28,'+') if False else None
# 대전당
room(m,10,11,30,25,'.')
for y in (12,15,18,21,24):
    put(m,12,y,'S'); put(m,28,y,'S')
room(m,16,15,24,21,'_'); room(m,17,16,23,20,'~'); room(m,19,17,21,19,'~')
put(m,20,14,'_'); put(m,20,22,'_')
for x in range(13,28,2):
    if m[11][x]=='.': put(m,x,11,',')
# 북쪽 관문실 (내려가는 계단)
room(m,13,2,27,8,'.'); room(m,18,3,22,5,'_'); put(m,20,3,'>')
for x in (14,26):
    for y in (3,5,7): put(m,x,y,'S')
room(m,19,9,21,10,'.')
put(m,20,10,'+')
# 서쪽 성유물실 (받침대 4개)
room(m,1,13,8,23,'.'); room(m,3,15,6,21,'_')
for y in (15,17,19,21): put(m,2,y,'P')
for y in (15,17,19,21): put(m,7,y,'P')
put(m,9,18,'+')
# 동쪽 공허 정원 (풀, 웅덩이, 상자 2개)
room(m,32,13,39,23,'`'); room(m,34,15,37,17,'~'); room(m,33,20,35,22,'"')
put(m,38,14,'C'); put(m,38,22,'C')
put(m,31,18,'+')
# 북서·북동 서고
room(m,2,3,9,9,'.')
for x in range(2,10): put(m,x,3,'B')
put(m,10,5,'+'); room(m,11,5,12,5,'.')
room(m,31,3,38,9,'.')
for x in range(31,39): put(m,x,3,'B')
put(m,30,5,'+'); room(m,28,5,29,5,'.')
# 남서·남동 무너진 제단
room(m,3,28,12,35,',')
room(m,5,30,10,33,'.'); put(m,7,31,'S'); put(m,8,32,'_')
room(m,13,32,14,32,'.'); put(m,14,32,'+') if False else None
room(m,11,26,12,27,'.'); put(m,11,26,'+')
room(m,28,28,37,35,',')
room(m,30,30,35,33,'.'); put(m,33,31,'S'); put(m,32,32,'_')
room(m,28,26,29,27,'.'); put(m,29,26,'+')
# 남서/남동 제단과 도착실 사이 연결
room(m,13,33,14,33,'.'); room(m,26,33,27,33,'.')
MAP1=[''.join(r) for r in m]

# ===== 2층: 수호자의 방 =====
W2,H2=27,33
m=[['#']*W2 for _ in range(H2)]
def room2(x0,y0,x1,y1,c='.'):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): m[y][x]=c
# 전실 (계단)
room2(9,25,17,31,'.'); m[29][13]='<'
for x,y in ((10,26),(16,26),(10,30),(16,30)): m[y][x]='S'
room2(12,27,14,28,'_')
# 통로
room2(12,21,14,24,'_')
m[21][13]='+'; m[21][12]='#'; m[21][14]='#'
# 투기장 (둥근 방)
import math
cx,cy=13,12
for y in range(2,21):
    for x in range(1,26):
        if ((x-cx)/11.5)**2+((y-cy)/9.6)**2<=1: m[y][x]='.'
for y in range(2,21):
    for x in range(1,26):
        d=((x-cx)/11.5)**2+((y-cy)/9.6)**2
        if m[y][x]=='.' and 0.78<d<=1: m[y][x]=','
room2(10,9,16,15,'_')
m[12][13]='o'
# 기둥 4개
for x,y in ((7,8),(19,8),(7,16),(19,16)): m[y][x]='S'
# 왕좌 (보스 자리) + 소환 받침대 4개
room2(11,3,15,4,'_'); m[4][13]='T'
for x,y in ((4,12),(22,12),(9,5),(17,5)): m[y][x]='P'
m[20][13]='.'
MAP2=[''.join(r) for r in m]
if __name__=='__main__':
    for r in MAP1: print(r)
    print()
    for r in MAP2: print(r)
