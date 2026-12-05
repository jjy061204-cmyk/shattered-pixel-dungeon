base='/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/'
B='com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner'
def edit(p, pairs):
    s=open(base+p).read()
    for o,n in pairs:
        n=n.replace('@B@', B)
        assert s.count(o)==1, (p, s.count(o), o[:80])
        s=s.replace(o,n)
    open(base+p,'w').write(s)
edit('actors/Char.java', [
("""			//모드: 마법 기사 '반격의 점토'
			if (enemy instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero){""",
"""			//모드: 테이머 동료가 공격을 피함 (노련한 수도승의 역습)
			@B@.onDodge( this, enemy );

			//모드: 마법 기사 '반격의 점토'
			if (enemy instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero){"""),
("""		if (buff(ChampionEnemy.Giant.class) != null) {
			props.add(Property.LARGE);
		}
		return props;""",
"""		if (buff(ChampionEnemy.Giant.class) != null) {
			props.add(Property.LARGE);
		}
		//모드: 테이머의 동료는 원래 움직이지 않던 몬스터(DM-201 등)도 따라다님
		if (buff(@B@.Bond.class) != null) {
			props.remove(Property.IMMOVABLE);
		}
		return props;"""),
])
edit('actors/mobs/DM201.java', [
("""	@Override
	protected boolean getCloser(int target) {
		return false;
	}

	@Override
	protected boolean getFurther(int target) {
		return false;
	}""","""	@Override
	protected boolean getCloser(int target) {
		//모드: 테이머의 동료가 되면 움직일 수 있음
		if (buff(TamerPartner.Bond.class) != null) return super.getCloser(target);
		return false;
	}

	@Override
	protected boolean getFurther(int target) {
		if (buff(TamerPartner.Bond.class) != null) return super.getFurther(target);
		return false;
	}"""),
("""			if (threatened && enemyInFOV){""","""			//모드: 동료일 때는 테이머 곁(2칸 안)의 적에게 부식 가스를 던지지 않음
			if (threatened && enemyInFOV && (buff(TamerPartner.Bond.class) == null
					|| Dungeon.level.distance(enemy.pos, Dungeon.hero.pos) > 2)){"""),
])
edit('actors/mobs/DM200.java', [
("""	protected boolean canVent(int target){
		if (ventCooldown > 0) return false;""","""	protected boolean canVent(int target){
		if (ventCooldown > 0) return false;
		//모드: 테이머의 동료는 테이머 곁(2칸 안)에 독가스를 뿜지 않음
		if (buff(TamerPartner.Bond.class) != null && Dungeon.level.distance(target, Dungeon.hero.pos) <= 2) return false;"""),
])
edit('actors/mobs/Piranha.java', [
("""	protected boolean act() {
		if (!Dungeon.level.water[pos] || flying) {""","""	protected boolean act() {
		//모드: 테이머의 동료가 된 피라냐는 물 밖에서도 살 수 있음
		if (partner()) return super.act();
		if (!Dungeon.level.water[pos] || flying) {"""),
("""	@Override
	protected boolean getCloser( int target ) {
		if (rooted) {
			return false;
		}""","""	boolean partner(){
		return buff(TamerPartner.Bond.class) != null;
	}

	@Override
	protected boolean getCloser( int target ) {
		if (partner()) return super.getCloser( target );
		if (rooted) {
			return false;
		}"""),
("""	protected boolean getFurther( int target ) {
		int step""","""	protected boolean getFurther( int target ) {
		if (partner()) return super.getFurther( target );
		int step"""),
])
s=open(base+'actors/mobs/Piranha.java').read()
o="""			if (enemyInFOV) {
				PathFinder.buildDistanceMap(enemy.pos, Dungeon.level.water, viewDistance);"""
n="""			if (enemyInFOV && !partner()) {
				PathFinder.buildDistanceMap(enemy.pos, Dungeon.level.water, viewDistance);"""
print('piranha water checks', s.count(o)); s=s.replace(o,n); open(base+'actors/mobs/Piranha.java','w').write(s)
edit('actors/mobs/PhantomPiranha.java', [
("""	public void damage(int dmg, Object src) {
		Char dmgSource = null;""","""	public void damage(int dmg, Object src) {
		//모드: 테이머의 동료는 맞아도 물속으로 달아나지 않음
		if (partner()){
			super.damage(dmg, src);
			return;
		}
		Char dmgSource = null;"""),
])
edit('actors/mobs/CrystalGuardian.java', [
("""	public boolean isAlive() {
		if (HP <= 0){""","""	public boolean isAlive() {
		//모드: 테이머의 동료는 쓰러지면 캡슐로 돌아감 (주저앉아 회복하지 않음)
		if (HP <= 0 && buff(TamerPartner.Bond.class) != null) return super.isAlive();
		if (HP <= 0){"""),
])
edit('actors/mobs/GnollSapper.java', [
("""	public class Hunting extends Mob.Hunting {
		@Override
		public boolean act(boolean enemyInFOV, boolean justAlerted) {""","""	public class Hunting extends Mob.Hunting {
		@Override
		public boolean act(boolean enemyInFOV, boolean justAlerted) {
			//모드: 테이머의 동료는 퀘스트 광산의 바위 던지기·낙석 대신 평범하게 싸움
			if (buff(TamerPartner.Bond.class) != null) return super.act(enemyInFOV, justAlerted);"""),
])
print('ok')
