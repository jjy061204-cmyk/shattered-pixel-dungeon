/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머의 마도구, 테이밍 캡슐
 *  - 쓰러뜨린 적이 남긴 '쓰러진 기운'에 던져 몬스터를 잡음
 *  - 잡은 몬스터를 담아 두고, 한 번에 하나씩 꺼내 함께 싸움 (캡슐 안에서는 쉬며 체력을 되찾음)
 *  - 강화하면 담을 수 있는 수와 동료의 능력치가 늘어남
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTamer;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundlable;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class TamingCapsule extends Item {

	public static final String AC_CAPTURE  = "CAPTURE";
	public static final String AC_PARTNERS = "PARTNERS";

	{
		image = ItemSpriteSheet.TAMING_CAPSULE;
		defaultAction = AC_PARTNERS;
		unique = true;
		bones = false;
	}

	//캡슐 안에서 쉬는 동료 (나와 있는 동료는 층에 있음)
	public final ArrayList<Mob> stored = new ArrayList<>();
	private int nextUid = 1;

	//모드: 새 동료 번호 (소환사의 소환 주문서가 씀)
	public int newUid(){
		return nextUid++;
	}

	//다른 캡슐의 번호를 이어받음 (소환사 보관함으로 옮길 때)
	protected void adoptUid( TamingCapsule old ){
		nextUid = Math.max( nextUid, old.nextUid );
	}

	public static TamingCapsule get(){
		if (Dungeon.hero == null || Dungeon.hero.belongings == null) return null;
		//소환사: 『이차원 소환서』 속의 저장소
		com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome tome = Dungeon.hero.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome.class );
		if (tome != null) return tome.vault();
		return Dungeon.hero.belongings.getItem( TamingCapsule.class );
	}

	//테이머 레벨에 따라 캡슐이 강해짐: 담을 수 있는 수 3 → 레벨 7·13·19에 하나씩 늘어 최대 6
	public static int slotsFor( int heroLvl ){
		return 3 + (heroLvl >= 7 ? 1 : 0) + (heroLvl >= 13 ? 1 : 0) + (heroLvl >= 19 ? 1 : 0);
	}

	public int slots(){
		return slotsFor( Dungeon.hero == null ? 1 : Dungeon.hero.lvl );
	}

	//캡슐의 강화 수치 (강화 주문서로 올림)
	public static int capLevel(){
		TamingCapsule c = get();
		return c == null ? 0 : Math.max( 0, c.level() );
	}

	//동료 체력·공격력 보너스: 캡슐 강화 한 번마다 10% (테이머 레벨로는 더 이상 오르지 않음)
	public static final float POWER_PER_UPGRADE = 0.10f;
	public static float powerBonus(){
		//소환사의 소환서: 강화 한 번마다 1.5%만 (대신 +5 전용기·+10 궁극기)
		if (get() instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault) return 1f + 0.015f * capLevel();
		return 1f + POWER_PER_UPGRADE * capLevel();
	}

	public static void onHeroLevelUp( Hero hero ){
		TamingCapsule cap = get();
		if (cap == null) return;
		cap.refreshPartners();
		//동료 레벨 상한이 풀림 → 모아 둔 경험치로 이어서 오름
		for (Mob m : cap.partners()){
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			if (b != null) b.catchUp();
		}
		if (slotsFor( hero.lvl ) > slotsFor( hero.lvl - 1 )){
			GLog.p( Messages.get( TamingCapsule.class, "more_slots", slotsFor( hero.lvl ) ) );
		}
	}

	public void refreshPartners(){
		for (Mob m : partners()){
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			if (b != null) b.refreshHT();
		}
	}

	public int count(){
		return stored.size() + TamerPartner.activePartners().size();
	}

	//나와 있는 동료가 먼저, 그다음 캡슐 안의 동료 (창에 보이는 순서)
	public ArrayList<Mob> partners(){
		ArrayList<Mob> out = new ArrayList<>();
		out.addAll( TamerPartner.activePartners() );
		out.addAll( stored );
		return out;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_CAPTURE );
		actions.add( AC_PARTNERS );
		return actions;
	}

	@Override
	public String defaultAction(){
		if (Dungeon.hero != null && (anyRemnant() || anyWeakened())) return AC_CAPTURE;
		return AC_PARTNERS;
	}

	public static boolean anyRemnant(){
		TamerPartner.Remnants r = Dungeon.hero == null ? null : Dungeon.hero.buff( TamerPartner.Remnants.class );
		return r != null && r.anyVisible();
	}

	//약해진 적 포획 특성: 체력이 15%(+2는 25%) 이하인 살아 있는 적도 잡을 수 있음
	public static float weakThreshold(){
		int p = Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.WEAKENED_CAPTURE );
		return p <= 0 ? 0f : (p >= 2 ? 0.25f : 0.15f);
	}

	//쓰러지지 않고 주저앉아 회복하는 몬스터(수정 수호자)는 주저앉은 동안 특성 없이도 잡을 수 있음
	public static boolean downed( Mob m ){
		return m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.CrystalGuardian
				&& ((com.shatteredpixel.shatteredpixeldungeon.actors.mobs.CrystalGuardian) m).recovering()
				&& TamerPartner.tamable( m );
	}

	public static boolean weakened( Mob m ){
		if (m != null && downed( m )) return true;
		float t = weakThreshold();
		return t > 0 && m != null && m.isAlive() && TamerPartner.tamable( m ) && m.HP <= m.HT * t;
	}

	public static boolean anyWeakened(){
		if (Dungeon.level == null) return false;
		for (Mob m : Dungeon.level.mobs){
			if (Dungeon.level.heroFOV[m.pos] && weakened( m )) return true;
		}
		return false;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_CAPTURE )){
			if (count() >= slots()){
				GLog.w( Messages.get( this, "full", slots() ) );
				return;
			}
			if (!anyRemnant() && !anyWeakened()){
				GLog.w( Messages.get( this, weakThreshold() > 0 ? "no_target" : "no_remnant" ) );
				return;
			}
			GameScene.selectCell( catcher );
		} else if (action.equals( AC_PARTNERS )){
			GameScene.show( WndTamer.open( this ) );
		}
	}

	private final CellSelector.Listener catcher = new CellSelector.Listener(){
		@Override
		public void onSelect( Integer cell ){
			if (cell == null) return;
			Hero hero = Dungeon.hero;
			TamerPartner.Remnants r = TamerPartner.Remnants.get();
			TamerPartner.Remnants.Entry e = r == null ? null : r.at( cell );
			Char ch = Actor.findChar( cell );
			Mob weak = ch instanceof Mob && weakened( (Mob) ch ) ? (Mob) ch : null;
			if ((e == null && weak == null) || !Dungeon.level.heroFOV[cell]){
				GLog.w( Messages.get( TamingCapsule.class, ch instanceof Mob && weakThreshold() > 0 ? "not_weak" : "no_remnant_there" ) );
				return;
			}
			if (weak != null){
				Ballistica wp = new Ballistica( hero.pos, cell, Ballistica.PROJECTILE );
				if (wp.collisionPos != (int) cell){
					GLog.w( Messages.get( TamingCapsule.class, "blocked" ) );
					return;
				}
				throwAtWeak( hero, cell, weak );
				return;
			}
			Ballistica path = new Ballistica( hero.pos, cell, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID );
			if (path.collisionPos != (int) cell){
				GLog.w( Messages.get( TamingCapsule.class, "blocked" ) );
				return;
			}
			throwAt( hero, cell, e );
		}

		@Override
		public String prompt(){
			return Messages.get( TamingCapsule.class, "capture_prompt" );
		}
	};

	private void throwAt( final Hero hero, final int cell, final TamerPartner.Remnants.Entry e ){
		hero.busy();
		hero.sprite.zap( cell );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 0.8f, 1.2f );
		((MissileSprite) hero.sprite.parent.recycle( MissileSprite.class )).reset( hero.sprite, cell, this, new Callback(){
			@Override
			public void call(){
				resolve( cell, e );
				hero.spendAndNext( 1f );
			}
		} );
	}

	//살아 있는 약해진 적에게 던짐: 성공하면 그 자리에서 캡슐로 빨려 들어감 (쓰러뜨린 것으로 침)
	private void throwAtWeak( final Hero hero, final int cell, final Mob target ){
		hero.busy();
		hero.sprite.zap( cell );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 0.8f, 1.2f );
		((MissileSprite) hero.sprite.parent.recycle( MissileSprite.class )).reset( hero.sprite, cell, this, new Callback(){
			@Override
			public void call(){
				resolveWeak( cell, target );
				hero.spendAndNext( 1f );
			}
		} );
	}

	private void resolveWeak( int cell, Mob target ){
		if (!target.isAlive() || target.pos != cell) return;
		boolean rare = TamerPartner.isRare( target.getClass() ) || !target.buffs( ChampionEnemy.class ).isEmpty();
		if (Random.Float() >= captureChance( rare )){
			CellEmitter.get( cell ).burst( Speck.factory( Speck.WOOL ), 6 );
			Sample.INSTANCE.play( Assets.Sounds.PUFF );
			GLog.w( Messages.get( this, "broke_free", target.name() ) );
			return;
		}
		Class<? extends ChampionEnemy> champ = null;
		for (ChampionEnemy c : target.buffs( ChampionEnemy.class )){ champ = c.getClass(); break; }
		//석상은 들고 있던 장비를 그대로 지님 (쓰러뜨린 것으로 쳐서 장비는 따로 떨어뜨림)
		Mob m = TamerPartner.create( target.getClass(), TamerPartner.wildLevel( Dungeon.depth ), nextUid++, champ, false, TamerPartner.gearOf( target ) );
		if (m == null) return;
		//쓰러뜨린 것으로 침: 전리품·퀘스트 진행·경험치는 그대로 (쓰러진 기운만 남기지 않음)
		TamerPartner.SUPPRESS_REMNANT = true;
		try {
			target.die( Dungeon.hero );
		} finally {
			TamerPartner.SUPPRESS_REMNANT = false;
		}
		if (target.sprite != null) target.sprite.killAndErase();
		if (Actor.chars().contains( target )) target.destroy();
		caught( cell, m, rare );
	}

	public static float captureChance( boolean rare ){
		if (!rare) return 1f;
		int p = Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.CAPTURE_SENSE );
		return 0.65f + 0.15f * p;
	}

	//테이머가 처음부터 데리고 시작하는 1레벨 슬라임
	public void giveStarter(){
		Mob m = TamerPartner.create( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Slime.class, 1, nextUid++, null, false, null );
		if (m != null) stored.add( m );
	}

	private void caught( int cell, Mob m, boolean rare ){
		stored.add( m );
		CellEmitter.get( cell ).burst( Speck.factory( Speck.LIGHT ), 10 );
		CellEmitter.center( cell ).burst( Speck.factory( Speck.STAR ), 5 );
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 1.2f );
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		GLog.p( Messages.get( this, rare ? "caught_rare" : "caught", m.name(), b.level ) );
		if (b.exclusive != null){
			GLog.p( Messages.get( this, "has_exclusive", m.name(), b.exclusive.title() ) );
		} else if (!b.skills.isEmpty()){
			GLog.p( Messages.get( this, "has_golden", m.name(), b.skills.get( 0 ).title() ) );
		}
		updateQuickslot();
	}

	@SuppressWarnings("unchecked")
	private void resolve( int cell, TamerPartner.Remnants.Entry e ){
		TamerPartner.Remnants r = TamerPartner.Remnants.get();
		if (r != null) r.remove( e );
		Mob m = null;
		try {
			Class<? extends ChampionEnemy> champ = e.champ == null ? null : (Class<? extends ChampionEnemy>) Class.forName( e.champ );
			//희귀 몬스터와 챔피언은 빠져나갈 수 있음 (65%, 포획 감각 특성으로 오름)
			if (Random.Float() < captureChance( e.rare || e.champ != null )){
				m = TamerPartner.create( (Class<? extends Mob>) Class.forName( e.cls ), e.level, nextUid++, champ, e.golden, e.gear );
			}
		} catch (Exception ex){
			m = null;
		}
		if (m == null){
			CellEmitter.get( cell ).burst( Speck.factory( Speck.WOOL ), 6 );
			Sample.INSTANCE.play( Assets.Sounds.PUFF );
			GLog.w( Messages.get( this, "escaped" ) );
			return;
		}
		caught( cell, m, e.rare || e.golden );
	}

	// ───────────────────────── 꺼내기·들이기·놓아주기 ─────────────────────────

	//빠른 휴식 특성: 체력 35%(+2는 25%)면 다시 나올 수 있음
	public static float summonThreshold(){
		int p = Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.QUICK_REST );
		if (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( Dungeon.hero )) return 0.5f - 0.05f * p;   //소환서에서는 0.15를 뺌 → 35% · 30% · 25%
		return p <= 0 ? 0.5f : (p >= 2 ? 0.25f : 0.35f);
	}

	public boolean canSummon( Mob m ){
		return m.HP >= m.HT * restThreshold() && !ridden( m );
	}

	//모드: 테이머가 지금 등에 타고 있는 동료인지 (캡슐에 든 것으로 치지만 꺼낼 수는 없음)
	private static boolean ridden( Mob m ){
		return com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide.mount( Dungeon.hero ) == m;
	}

	//캡슐 속 동료를 그 칸에 바로 내려놓음 (턴을 쓰지 않음)
	public void setDown( Mob m, int cell ){
		if (!stored.remove( m )) return;
		m.pos = cell;
		m.state = m.WANDERING;
		m.timeToNow();
		for (Buff b : m.buffs()) b.timeToNow();
		m.clearTime();
		GameScene.add( m );
		Dungeon.level.occupyCell( m );
		CellEmitter.get( cell ).burst( Speck.factory( Speck.LIGHT ), 6 );
		updateQuickslot();
	}

	//모드: 사냥 개시로 쓰러뜨린 사냥감을 그대로 담음. 담았으면 true
	@SuppressWarnings("unchecked")
	public boolean claim( Mob prey, Class<? extends ChampionEnemy> champ ){
		if (count() >= slots()) return false;
		boolean rare = TamerPartner.isRare( prey.getClass() ) || champ != null;
		Mob m = TamerPartner.create( prey.getClass(), TamerPartner.wildLevel( Dungeon.depth ), nextUid++, champ, false, TamerPartner.gearOf( prey ) );
		if (m == null) return false;
		caught( prey.pos, m, rare );
		return true;
	}

	//다시 꺼낼 수 있는 체력 비율 (소환서는 더 낮음)
	protected float restThreshold(){
		return summonThreshold();
	}

	public int restPercent(){
		return Math.round( restThreshold() * 100 );
	}

	//동료를 꺼냄 (꺼내 둘 수 있는 수가 차 있으면 먼저 나온 동료를 캡슐로 들여보내고 바꿈). 1턴
	public void summon( Mob m ){
		Hero hero = Dungeon.hero;
		if (!stored.contains( m )) return;
		if (!canSummon( m )){
			GLog.w( Messages.get( this, "too_tired", m.name(), Math.round( restThreshold() * 100 ) ) );
			return;
		}
		ArrayList<Integer> cells = new ArrayList<>();
		for (int n : PathFinder.NEIGHBOURS8){
			int c = hero.pos + n;
			if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null) cells.add( c );
		}
		ArrayList<Mob> out = TamerPartner.activePartners();
		Mob old = out.size() >= TamerPartner.maxOut() && !out.isEmpty() ? out.get( 0 ) : null;
		if (cells.isEmpty() && old != null && Dungeon.level.adjacent( old.pos, hero.pos )) cells.add( old.pos );
		if (cells.isEmpty()){
			GLog.w( Messages.get( this, "no_room" ) );
			return;
		}
		if (old != null){
			stow( old );
			GLog.i( Messages.get( this, "recalled", old.name() ) );
		}
		stored.remove( m );
		m.pos = Random.element( cells );
		m.state = m.WANDERING;
		//캡슐에 들어가 있던 동안 멈춘 시간을 지금으로 맞춤 (밀린 턴을 한꺼번에 움직이지 않게)
		m.timeToNow();
		for (Buff b : m.buffs()) b.timeToNow();
		m.clearTime();
		GameScene.add( m );
		Dungeon.level.occupyCell( m );
		if (m.sprite != null && m.sprite.parent != null){
			m.sprite.alpha( 0f );
			m.sprite.parent.add( new com.watabou.noosa.tweeners.AlphaTweener( m.sprite, 1f, 0.3f ) );
		}
		CellEmitter.get( m.pos ).burst( Speck.factory( Speck.LIGHT ), 8 );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.7f, 1.3f );
		hero.sprite.zap( m.pos );
		GLog.i( Messages.get( this, "summoned", m.name() ) );
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.say( m, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.LegendVoice.APPEAR );
		//군세의 소환사: 적이 보이지 않고 빈자리가 있으면 턴을 쓰지 않음
		if (old == null && hero.visibleEnemies() == 0 && com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isSummoner( hero )
				&& hero.subClass == com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.PACKMASTER) hero.next();
		else hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//나와 있는 동료를 들여보냄. 1턴
	public void recall(){
		recall( TamerPartner.activePartner() );
	}

	public void recall( Mob m ){
		if (m == null || !TamerPartner.activePartners().contains( m )) return;
		CellEmitter.get( m.pos ).burst( Speck.factory( Speck.LIGHT ), 6 );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.6f, 1.6f );
		stow( m );
		GLog.i( Messages.get( this, "recalled", m.name() ) );
		Dungeon.hero.sprite.zap( Dungeon.hero.pos );
		Dungeon.hero.spendAndNext( 1f );
		updateQuickslot();
	}

	//동료를 층에서 빼 캡슐에 넣음. 유대·챔피언의 기운만 남기고 나머지 효과는 풀림
	public void stow( Mob m ){
		ArrayList<Buff> keep = new ArrayList<>();
		for (Buff b : m.buffs()){
			if (b instanceof TamerPartner.Bond || b instanceof ChampionEnemy) keep.add( b );
		}
		for (Buff b : keep) m.remove( b );
		Dungeon.level.mobs.remove( m );
		Actor.remove( m );
		if (m.sprite != null) m.sprite.killAndErase();
		for (Buff b : keep) m.add( b );
		m.state = m.WANDERING;
		if (TamerPartner.bond( m ) != null) TamerPartner.bond( m ).leaveFloor();
		if (!stored.contains( m )) stored.add( 0, m );
		updateQuickslot();
	}

	//진화: 같은 동료(레벨·경험치·기술·훈련 점수 그대로)가 새 모습으로 바뀜. 체력 비율은 유지
	//어느 갈래로 진화할지는 고르기 창(WndTamer.evolveMenu)에서 정함
	public Mob evolve( Mob m, TamerPartner.Evolution ev ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (ev == null || b == null || !TamerPartner.evolutionsOf( m ).contains( ev ) || !TamerPartner.canEvolve( m, ev )) return null;
		int hadHT = m.HT;
		Mob n = evolve( m, ev.to, ev.nativeLvl > 0 ? ev.nativeLvl : b.nativeLvl );
		if (n != null){
			//진화해서 최대 체력이 줄지는 않게 (원래 나오는 깊이가 다르면 줄 수 있음)
			if (n.HT < hadHT){
				float ratio = n.HP / (float) n.HT;
				b.baseHT = (int) Math.ceil( b.baseHT * (hadHT - b.devoured) / (float) Math.max( 1, n.HT - b.devoured ) );
				b.refreshHT();
				n.HP = Math.max( 1, Math.round( n.HT * ratio ) );
			}
			TamerPartner.Skill s = TamerPartner.traitOf( ev.to );
			if (s != null && b.has( s )) GLog.p( Messages.get( this, "has_exclusive", n.name(), s.title() ) );
		}
		return n;
	}

	//바뀐 새 모습을 돌려줌 (소환수 승급 진화도 이것을 씀: Summoning.evolve)
	public Mob evolve( Mob m, Class<? extends Mob> to, int nativeLvl ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		Mob n = b == null ? null : com.watabou.utils.Reflection.newInstance( to );
		if (n == null) return null;
		boolean wasOut = TamerPartner.activePartners().contains( m );
		int pos = m.pos;
		if (wasOut) stow( m );
		float ratio = m.HT > 0 ? m.HP / (float) m.HT : 1f;
		String oldName = m.name();
		ArrayList<Buff> keep = new ArrayList<>();
		for (Buff x : m.buffs()){
			if (x instanceof TamerPartner.Bond || x instanceof ChampionEnemy) keep.add( x );
		}
		for (Buff x : keep) m.remove( x );
		b.baseHT = n.HT;
		b.nativeLvl = nativeLvl;
		//희귀 변종으로 진화하면 그 전용 기술을 얻음 (이미 전용 기술·챔피언 기운이 있으면 그대로)
		if (b.exclusive == null) b.exclusive = TamerPartner.exclusiveOf( to );
		for (Buff x : keep) x.attachTo( n );
		b.refreshHT();
		n.HP = Math.max( 1, Math.round( n.HT * ratio ) );
		int idx = stored.indexOf( m );
		if (idx >= 0) stored.set( idx, n ); else stored.add( 0, n );
		GLog.p( Messages.get( this, "evolved", oldName, n.name() ) );
		Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.8f, 0.8f );
		if (wasOut){
			//진화한 모습으로 그 자리에 다시 나옴 (턴을 쓰지 않음)
			if (Actor.findChar( pos ) != null || !Dungeon.level.passable[pos]){
				pos = -1;
				for (int c : PathFinder.NEIGHBOURS8){
					int cc = Dungeon.hero.pos + c;
					if (Dungeon.level.passable[cc] && Actor.findChar( cc ) == null){ pos = cc; break; }
				}
			}
			if (pos >= 0){
				stored.remove( n );
				n.pos = pos;
				n.state = n.WANDERING;
				n.timeToNow();
				for (Buff x : n.buffs()) x.timeToNow();
				n.clearTime();
				GameScene.add( n );
				Dungeon.level.occupyCell( n );
				CellEmitter.get( n.pos ).burst( Speck.factory( Speck.STAR ), 12 );
				CellEmitter.get( n.pos ).burst( Speck.factory( Speck.LIGHT ), 8 );
			}
		}
		updateQuickslot();
		return n;
	}

	public void release( Mob m ){
		if (TamerPartner.activePartners().contains( m )){
			stow( m );
		}
		stored.remove( m );
		GLog.i( Messages.get( this, "released", m.name() ) );
		updateQuickslot();
	}

	public void teach( Mob m, TamerPartner.Skill s, TamerPartner.Skill replace ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return;
		int lv = TamerPartner.learnLevel( m, s ), cost = TamerPartner.learnCost( m, s );
		if (!TamerPartner.learnable( m ).contains( s ) || b.tp < cost || b.level < lv || b.skills.contains( s )) return;
		if (replace != null) b.skills.remove( replace );
		if (b.skills.size() >= TamerPartner.skillSlots( b.level )) return;
		b.tp -= cost;
		b.skills.add( s );
		b.refreshHT();
		GLog.p( Messages.get( this, "learned", m.name(), s.title() ) );
		if (m.sprite != null && m.sprite.parent != null){
			m.sprite.emitter().burst( Speck.factory( Speck.STAR ), 6 );
		}
	}

	//캡슐 안에서 쉬며 체력을 되찾음 (매 턴)
	public void restTick(){
		int p = Dungeon.hero == null ? 0 : Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.QUICK_REST );
		float rate = 1f + 0.5f * p;
		for (Mob m : stored){
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			if (b != null && b.activeCd > 0) b.activeCd--;
			if (m.HP < m.HT && !ridden( m )) m.HP = Math.min( m.HT, m.HP + Math.max( 1, Math.round( m.HT / 60f * rate ) ) );
		}
	}

	@Override
	public boolean isUpgradable(){
		return true;
	}

	//강화하면 동료가 바로 강해지고, +5부터는 한 마리 더 꺼내 둘 수 있음
	@Override
	public Item upgrade(){
		int outBefore = TamerPartner.maxOut();
		super.upgrade();
		refreshPartners();
		GLog.p( Messages.get( this, "upgraded", Math.round( (powerBonus() - 1f) * 100 ) ) );
		if (TamerPartner.maxOut() > outBefore){
			GLog.p( Messages.get( this, "more_out", TamerPartner.maxOut() ) );
		}
		return this;
	}

	@Override
	public boolean isIdentified(){
		return true;
	}

	@Override
	public String status(){
		return count() + "/" + slots();
	}

	@Override
	public String desc(){
		String d = Messages.get( this, "desc", slots(), Math.round( (powerBonus() - 1f) * 100 ), TamerPartner.maxOut() );
		ArrayList<Mob> ps = partners();
		if (!ps.isEmpty()){
			d += "\n\n" + Messages.get( this, "list_head" );
			for (Mob m : ps){
				TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
				d += "\n- " + Messages.get( this, "list_line", m.name(), b == null ? 1 : b.level, m.HP, m.HT );
			}
		}
		return d;
	}

	@Override
	public int value(){
		return 0;
	}

	private static final String PARTNERS = "partners", NEXT_UID = "next_uid";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( PARTNERS, stored );
		bundle.put( NEXT_UID, nextUid );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		stored.clear();
		if (bundle.contains( PARTNERS )){
			for (Bundlable b : bundle.getCollection( PARTNERS )){
				if (b instanceof Mob) stored.add( (Mob) b );
			}
		}
		nextUid = Math.max( 1, bundle.getInt( NEXT_UID ) );
	}
}
