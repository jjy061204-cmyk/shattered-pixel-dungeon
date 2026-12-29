#!/usr/bin/env python3
# lockprobe.py 작업폴더 : 봇 빌드의 소스에만 LockProbe.at을 끼워 넣음 (저장소의 게임 코드는 건드리지 않음)
import re,sys,os,shutil
W=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); N=W+'/SPD-classes/src/main/java/com/watabou/noosa/'; J=W+'/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
shutil.copy(H+'/LockProbe.java.txt',N+'LockProbe.java'); P='com.watabou.noosa.LockProbe.'; cnt=0
def sync(path,call,static=None):
    global cnt
    s=open(path,encoding='utf8').read()
    def f(m):
        global cnt
        if static is not None and ('static' in m.group(1))!=static: return m.group(0)
        cnt+=1; return m.group(0)+' '+call
    s=re.sub(r'\n([ \t]*(?:public|protected|private)?[ \t]*(?:static )?synchronized [^\n;{]*\{)',f,s); open(path,'w',encoding='utf8').write(s)
sync(N+'Group.java',P+'group( this );')
sync(J+'actors/Char.java',P+'at( "Char", this );')
sync(J+'actors/Actor.java',P+'at( "Actor.class", com.shatteredpixel.shatteredpixeldungeon.actors.Actor.class );',True)
sync(J+'actors/buffs/BloodWings.java',P+'at( "BloodWings.class", BloodWings.class );',True)
sync(J+'actors/hero/abilities/vampire/CrimsonCrown.java',P+'at( "Crown.class", Crown.class );',True)
def ins(path,pat,call):
    global cnt
    s=open(path,encoding='utf8').read(); k=len(re.findall(pat,s)); assert k,(path,pat); cnt+=k; s=re.sub(pat,lambda m:m.group(0)+' '+call,s); open(path,'w',encoding='utf8').write(s)
ins(J+'actors/Actor.java',r'synchronized \(Actor\.class\) \{',P+'at( "Actor.class", Actor.class );')
ins(J+'actors/Char.java',r'synchronized \(this\) \{',P+'at( "Char", this );')
ins(J+'actors/Char.java',r'public void destroy\(\) \{',P+'died( this, Actor.currentActor() );')
ins(J+'sprites/CharSprite.java',r'synchronized \(State\.class\) \{',P+'at( "State.class", State.class );')
ins(J+'sprites/CharSprite.java',r'synchronized \(EmoIcon\.class\) \{',P+'at( "EmoIcon.class", EmoIcon.class );')
ins(J+'sprites/CharSprite.java',r'public void update\(\) \{',P+'at( "Sprite", this );')
ins(J+'effects/TargetedCell.java',r'synchronized \(cells\) ?\{',P+'at( "TargetedCell.cells", cells );')
ins(J+'effects/FloatingText.java',r'synchronized \(stacks\) \{',P+'at( "FloatingText.stacks", stacks );')
ins(J+'ui/ActionIndicator.java',r'synchronized \(ActionIndicator\.class\) \{',P+'at( "ActionIndicator.class", ActionIndicator.class );')
print('자물쇠 살핌',cnt)
