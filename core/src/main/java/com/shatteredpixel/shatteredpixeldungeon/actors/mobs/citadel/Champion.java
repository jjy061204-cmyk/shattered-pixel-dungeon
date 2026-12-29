/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕의 광장에서 기다리는 직업별 보스의 바탕. 모든 기술은 ChampionStrike 로 미리 바닥에 보이고, 터진 다음에야 다음 기술을 겨눔. 체력 절반에서 두 번째 국면.
 * 체력이 다하면 기사들처럼 무릎을 꿇고, 죽일지 보내 줄지 정해야 성문이 열림
 * 보내 준 보스는 어두운 그림자와 싸울 때 다친 몸으로 돌아와 거들고(friend), 체력이 다하면 물러남
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;

import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.tweeners.AlphaTweener;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

public abstract class Champion extends Mob implements ChampionStrike.Struck, CitadelSprites.Fallen {

	{
		EXP = 50;
		maxLvl = 99;
		defenseSkill = 25;
		viewDistance = 12;
		state = PASSIVE;
		HUNTING = new Duel();

		properties.add( Property.BOSS );
	}

	//영웅 직업(어나더 포함)에 맞는 보스
	public static Class<? extends Champion> forHero( Hero hero ){
		switch (hero.heroClass){
			case WARRIOR: default:               return RoyalCommander.class;
			case MAGE:                           return TowerArchmage.class;
			case ROGUE: case COLLECTOR:          return GuildMaster.class;
			case HUNTRESS: case ELEMENTALIST:    return ElfArcher.class;
			case DUELIST: case MAGIC_KNIGHT:     return ChosenHero.class;
			case CLERIC: case VAMPIRE:           return Saint.class;
			case TAMER:                          return Dragoon.class;
			case GAMBLER:                        return Astrologer.class;
		}
	}

	//강한 보스 도전: 체력 1.25배, 예고 공격 피해 1.15배, 첫 국면의 틈이 한 턴 짧음
	public static boolean strong(){ return Dungeon.isChallenged( Challenges.STRONGER_BOSSES ); }

	protected void hp( int base ){ HP = HT = strong() ? base * 5 / 4 : base; }

	protected boolean awake = false, second = false;
	protected int wait = 1;       //다음 기술까지 남은 턴
	protected int combo = 0;      //이어지는 박자
	protected int move = -1, last = -1;
	protected int slip = 0;       //자리를 옮기는 기술을 다시 쓰기까지 (붙은 영웅이 때릴 틈)
	protected int anchor = -1;    //박자가 이어지는 동안 기준이 되는 칸
	private boolean stepped = false;
	private boolean breath = false;   //겨눈 기술이 막 터진 순간 (이때는 평타를 치지 않음 — 비켜 피한 영웅이 같은 때에 맞지 않게, 12-29)

	public boolean second(){ return second; }

	private boolean downed = false;     //무릎을 꿇음: 처분을 기다림
	private boolean finished = false;   //숨통이 끊김

	@Override
	public boolean downed(){ return downed; }

	private boolean friend = false;     //살려 보냈더니 그림자와의 싸움을 도우러 옴
	public static final float FRIEND_HP = 0.3f;

	public boolean friend(){ return friend; }

	//체력이 다하면 무릎을 꿇는지 (어두운 그림자는 그대로 스러짐)
	protected boolean yields(){ return true; }

	// ───── 보스마다 정하는 것 ─────

	protected abstract float[] weights();              //기술마다 고를 비중 (0이면 지금은 안 씀)
	protected abstract boolean use( int m );           //겨눔에 성공하면 참 (시간도 여기서 씀)
	protected boolean beat( int m, int left ){ return false; }   //이어지는 박자
	protected int pace(){ return second ? 2 : 3; }     //기술 사이에 두는 턴
	protected boolean ranged(){ return false; }        //멀리서 싸움
	protected boolean roam(){ return false; }          //멀리서 다음 기술을 기다리는 동안 자리를 옮김 (옮겼으면 참, 시간도 여기서 씀)
	protected void onSecond(){}
	protected int guard( int dmg, Object src ){ return dmg; }

	@Override
	public int attackSkill( Char target ) { return 40; }

	@Override
	public int drRoll() { return super.drRoll() + Random.NormalIntRange( 0, 14 ); }

	// ───── 싸움 ─────

	public void awaken(){
		if (awake) return;
		awake = true;
		state = HUNTING;
		if (sprite != null) sprite.showAlert();
		BossHealthBar.assignBoss( this );
		yell( Messages.get( this, "notice" ) );
		if (Dungeon.level instanceof CitadelSquareLevel) ((CitadelSquareLevel) Dungeon.level).onFightStart();
		for (Char ch : Actor.chars()) if (ch instanceof DriedRose.GhostHero) ((DriedRose.GhostHero) ch).sayBoss();
	}

	@Override
	protected boolean act() {
		if (friend && downed){
			RoyalKnight.vanish( this );
			return true;
		}
		if (downed || !awake){
			spend( TICK );
			return true;
		}
		if (paralysed > 0) combo = 0;
		else if (ChampionStrike.pending( this )){
			spend( TICK );
			return true;
		}
		if (wait > 0 && combo == 0) wait--;   //기술이 다 끝난 다음부터 셈 = 영웅이 다가가 때릴 틈
		if (slip > 0) slip--;
		return super.act();
	}

	@Override
	public void onStrike( boolean hit, int from ){}

	private class Duel extends Mob.Hunting {
		@Override
		public boolean act( boolean enemyInFOV, boolean justAlerted ) {
			if (!enemyInFOV || enemy == null || isCharmedBy( enemy )){
				combo = 0;
				return super.act( enemyInFOV, justAlerted );
			}
			enemySeen = true;
			target = enemy.pos;
			if (combo > 0){
				combo--;
				if (beat( move, combo )) return true;
				combo = 0;
			}
			if (wait <= 0){
				float[] w = weights();
				for (int tries = 0; tries < 4; tries++){
					if (last >= 0 && last < w.length && w[last] > 0 && tries < 2) w[last] *= 0.15f;
					float sum = 0;
					for (float f : w) sum += f;
					if (sum <= 0) break;
					int m = Random.chances( w );
					if (m < 0) break;
					combo = 0;
					move = m;
					wait = pace() > 2 && strong() ? 2 : pace();
					if (use( m )){
						last = m;
						return true;
					}
					w[m] = 0;
				}
			}
			if (breath){
				breath = false;
				if (!friend){
					sprite.turnTo( pos, enemy.pos );
					spend( TICK );
					return true;
				}
			}
			if (ranged()){
				int d = Dungeon.level.distance( pos, enemy.pos );
				if (d <= 2 && !stepped && !rooted && Random.Int( 2 ) == 0 && retreat()){
					stepped = true;
					return true;
				}
				stepped = false;
				if (!canAttack( enemy ) && d <= 8){
					if (roam()) return true;
					sprite.turnTo( pos, enemy.pos );
					spend( TICK );
					return true;
				}
			}
			return super.act( true, justAlerted );
		}
	}

	private boolean retreat(){
		int best = -1, far = Dungeon.level.distance( pos, enemy.pos ), w = Dungeon.level.width();
		float score = 0;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (!free( c ) || Dungeon.level.distance( c, enemy.pos ) < far) continue;
			//구석으로 몰리지 않게 광장 가운데에서 덜 먼 쪽을 고름
			float s = 10 + Dungeon.level.trueDistance( c, enemy.pos ) * 2 - Dungeon.level.trueDistance( c, middle() ) * 0.7f;
			if (best == -1 || s > score){ best = c; score = s; }
		}
		if (best == -1) return false;
		int old = pos;
		move( best );
		spend( 1 / speed() );
		return moveSprite( old, pos );
	}

	// ───── 겨눔 ─────

	protected ChampionStrike aim( ChampionStrike.Style style, Collection<Integer> cells, int min, int max, float extra ){
		ChampionStrike s = ChampionStrike.aim( this, style, cells, min, max, extra );
		spend( ChampionStrike.delay( this ) + extra );
		breath = true;
		if (enemy != null && sprite != null) sprite.turnTo( pos, enemy.pos );
		return s;
	}

	//기술 이름을 머리 위에
	protected void call( String key ){
		if (sprite != null && (sprite.visible || Dungeon.level.heroFOV[pos])) sprite.showStatus( shoutColor(), Messages.get( this, key ) );
	}

	//적의 기술 이름은 주황, 도우러 온 이의 것은 초록
	protected int shoutColor(){ return friend ? CharSprite.POSITIVE : CharSprite.WARNING; }

	protected void cast(){ if (sprite != null && enemy != null) sprite.zap( enemy.pos ); }

	// ───── 칸 모양 ─────

	protected int middle(){ return Dungeon.level instanceof CitadelSquareLevel ? ((CitadelSquareLevel) Dungeon.level).center() : pos; }

	public static boolean floor( int c ){
		return c >= 0 && c < Dungeon.level.length() && Dungeon.level.insideMap( c ) && !Dungeon.level.solid[c]
				&& (!(Dungeon.level instanceof CitadelSquareLevel) || ((CitadelSquareLevel) Dungeon.level).inArena( c ));
	}

	public static boolean free( int c ){ return floor( c ) && Dungeon.level.passable[c] && Actor.findChar( c ) == null; }

	//가로세로 거리가 a~b칸인 네모 고리 (a = 0이면 꽉 찬 네모)
	public static ArrayList<Integer> ring( int center, int a, int b ){
		ArrayList<Integer> out = new ArrayList<>();
		int w = Dungeon.level.width(), cx = center % w, cy = center / w;
		for (int dy = -b; dy <= b; dy++) for (int dx = -b; dx <= b; dx++){
			int d = Math.max( Math.abs( dx ), Math.abs( dy ) ), x = cx + dx, y = cy + dy;
			if (d < a || x < 0 || x >= w || y < 0 || y >= Dungeon.level.height()) continue;
			if (floor( x + y * w )) out.add( x + y * w );
		}
		return out;
	}

	//center에서 뻗는 곧은 줄들. straight: 가로세로, slant: 빗금. 벽·석상에 막힘
	public static ArrayList<Integer> rays( int center, int len, boolean straight, boolean slant ){
		ArrayList<Integer> out = new ArrayList<>();
		if (floor( center )) out.add( center );
		int w = Dungeon.level.width();
		for (int n : PathFinder.NEIGHBOURS8){
			boolean st = n == 1 || n == -1 || n == w || n == -w;
			if (st ? !straight : !slant) continue;
			for (int i = 1, c = center + n; i <= len && floor( c ); i++, c += n) out.add( c );
		}
		return out;
	}

	//나에게서 to를 지나 len칸까지의 길
	protected ArrayList<Integer> line( int to, int len ){
		ArrayList<Integer> out = new ArrayList<>();
		if (to == pos) return out;
		Ballistica b = new Ballistica( pos, to, Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );
		for (int c : b.subPath( 1, Math.min( b.dist, len ) )){
			if (!floor( c )) break;
			out.add( c );
		}
		return out;
	}

	protected ArrayList<Integer> cone( int to, int range, float degrees ){
		ArrayList<Integer> out = new ArrayList<>();
		ConeAOE cone = new ConeAOE( new Ballistica( pos, to, Ballistica.WONT_STOP ), range, degrees, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );
		for (int c : cone.cells) if (c != pos && floor( c )) out.add( c );
		return out;
	}

	protected static int end( List<Integer> path ){ return path.get( path.size() - 1 ); }

	//영웅 쪽으로 한 걸음 (기술을 겨누기 직전에)
	protected void step(){
		if (rooted || Dungeon.level.adjacent( pos, enemy.pos )) return;
		int old = pos;
		if (getCloser( enemy.pos )) moveSprite( old, pos );
	}

	//적에게서 lo~hi칸 떨어진 빈칸
	protected int away( int lo, int hi ){
		ArrayList<Integer> out = new ArrayList<>();
		for (int c : ring( enemy.pos, lo, hi )) if (free( c ) && fieldOfView != null && c < fieldOfView.length && fieldOfView[c]) out.add( c );
		return out.isEmpty() ? -1 : Random.element( out );
	}

	//자리를 바로 옮김 (공격이 아님)
	protected void hop( int to, boolean blink ){
		int old = pos;
		pos = to;
		if (blink){
			if (Dungeon.level.heroFOV[old]) MageFX.play( FxSheet.A_BLINK, MageFX.floor( old ) );
			sprite.place( to );
			if (Dungeon.level.heroFOV[to]) MageFX.play( FxSheet.A_BLINK, MageFX.floor( to ) );
			Sample.INSTANCE.play( Assets.Sounds.PUFF );
		} else if (sprite.parent != null && (Dungeon.level.heroFOV[old] || Dungeon.level.heroFOV[to])) sprite.jump( old, to, 16, 0.25f, null );
		else sprite.place( to );
		Dungeon.level.occupyCell( this );
	}

	// ───── 피해와 국면 ─────

	@Override
	public void damage( int dmg, Object src ) {
		if (com.shatteredpixel.shatteredpixeldungeon.levels.BossGate.shut( this )){   //보스방 밖에서는 통하지 않고 깨어나지도 않음
			super.damage( dmg, src );
			return;
		}
		if (downed || friend){
			super.damage( friend && !downed && dmg > 0 ? guard( dmg, src ) : dmg, src );
			return;
		}
		if (!awake) awaken();
		if (dmg > 0) dmg = guard( dmg, src );
		int half = HT / 2, before = HP;
		if (!second && HP > half) dmg = Math.min( dmg, HP - half + shielding() );
		super.damage( dmg, src );
		int lost = before - HP;
		LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
		if (lock != null && lost > 0 && !isImmune( src.getClass() )) lock.addTime( strong() ? lost / 2f : lost );
		if (!second && HP <= half){
			second = true;
			HP = Math.max( HP, half );
			combo = 0;
			wait = 1;
			BossHealthBar.bleed( true );
			yell( Messages.get( this, "second" ) );
			onSecond();
			if (Dungeon.level instanceof CitadelSquareLevel) ((CitadelSquareLevel) Dungeon.level).musicLater();
		}
	}

	@Override
	public boolean isAlive() {
		if (friend && HP <= 0 && !downed && buffs() != null) withdraw();
		if (HP <= 0 && second && !downed && awake && yields()) fall();
		if (downed && !finished) HP = Math.max( 1, HP );
		return super.isAlive() || !second;
	}

	@Override
	public void die( Object cause ) {
		super.die( cause );
		if (friend) return;
		if (!downed) beaten();
		yell( Messages.get( this, "defeated" ) );
		if (Dungeon.level instanceof CitadelSquareLevel) ((CitadelSquareLevel) Dungeon.level).onJudged();
	}

	//싸움이 끝남
	private void beaten(){
		GameScene.bossSlain();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof Follower && m.isAlive()) ((Follower) m).scatter();
		if (Dungeon.level instanceof CitadelSquareLevel) ((CitadelSquareLevel) Dungeon.level).onBeaten();
	}

	// ───── 무릎을 꿇은 뒤: 죽일지 보내 줄지 (12-26, 사용자 요청 — 정해야 성문이 열림) ─────

	//하던 것을 멈춤
	protected void onFall(){}

	private void fall(){
		downed = true;
		HP = 1;
		combo = 0;
		onFall();
		for (Buff b : buffs()) b.detach();
		alignment = Alignment.NEUTRAL;
		state = PASSIVE;
		enemy = null;
		RoyalKnight.reward( this );
		if (sprite != null){
			sprite.hideEmo();
			if (sprite instanceof CitadelSprites.Kneeling) ((CitadelSprites.Kneeling) sprite).kneel();
			sprite.showStatus( CharSprite.NEUTRAL, Messages.get( RoyalKnight.class, "downed" ) );
		}
		BossHealthBar.bleed( false );
		beaten();
		yell( Messages.get( this, "fallen" ) );
		GLog.w( Messages.get( Champion.class, "kneel", Messages.titleCase( name() ) ) );
		next();   //제 공격 동작이 끊겼으면 그 끝을 기다리던 차례를 넘김
	}

	@Override
	public boolean add( Buff buff ) { return !downed && super.add( buff ); }

	@Override
	public boolean isInvulnerable( Class effect ) { return downed && !finished || super.isInvulnerable( effect ); }

	@Override
	public int defenseSkill( Char enemy ) { return downed ? 0 : super.defenseSkill( enemy ); }

	@Override
	public boolean surprisedBy( Char enemy, boolean attacking ) { return !downed && super.surprisedBy( enemy, attacking ); }

	@Override
	public boolean reset() { return downed || super.reset(); }

	@Override
	public boolean canInteract( Char c ) { return downed ? Dungeon.level.adjacent( pos, c.pos ) : super.canInteract( c ); }

	@Override
	public boolean interact( Char c ) {
		if (friend && downed) return true;
		if (!downed || c != Dungeon.hero) return super.interact( c );
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				GameScene.show( new WndOptions( sprite(), Messages.titleCase( name() ), Messages.get( Champion.class, "ask" ),
						Messages.get( Champion.class, "kill" ), Messages.get( Champion.class, "spare" ) ){
					@Override
					protected void onSelect( int index ) {
						if (index == 0) execute();
						else if (index == 1) release();
					}
				} );
			}
		} );
		return true;
	}

	private boolean waiting(){
		return downed && !friend && !finished && Actor.chars().contains( this ) && Dungeon.hero.isAlive() && Dungeon.level.adjacent( pos, Dungeon.hero.pos );
	}

	public void execute(){
		if (!waiting()) return;
		final Hero hero = Dungeon.hero;
		hero.busy();
		hero.sprite.attack( pos, new Callback() {
			@Override
			public void call() {
				finished = true;
				HP = 0;
				if (sprite != null) sprite.bloodBurstA( hero.sprite.center(), HT );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STAB );
				CitadelLevel.slain++;
				CitadelLevel.setFriend( null );
				Statistics.enemiesSlain++;
				Statistics.qualifiedForNoKilling = false;
				die( hero );
				GLog.n( Messages.get( RoyalKnight.class, "stirs" ) );
				hero.spendAndNext( hero.attackDelay() );
			}
		} );
	}

	public void release(){
		if (!waiting()) return;
		yell( Messages.get( this, "spared" ) );
		CitadelLevel.setFriend( getClass() );
		RoyalKnight.recall( this );
		if (Dungeon.level instanceof CitadelSquareLevel) ((CitadelSquareLevel) Dungeon.level).onJudged();
		Dungeon.hero.spendAndNext( Actor.TICK );
	}

	// ───── 살려 보낸 보스가 도우러 옴 (12-27, 사용자 요청) ─────

	public static Champion comeBack( Class<? extends Champion> cls ){
		Champion c = Reflection.newInstance( cls );
		c.friend = true;
		c.alignment = Alignment.ALLY;
		c.awake = true;
		c.second = !(c instanceof Dragoon);   //비룡을 타고 옴
		c.state = c.HUNTING;
		c.EXP = 0;
		c.HP = Math.round( c.HT * FRIEND_HP );
		c.onFriend();
		return c;
	}

	protected void onFriend(){}

	//빛과 함께 나타나 영웅에게 힘을 건넴
	public void arrive( Hero hero ){
		if (sprite != null){
			sprite.alpha( 0 );
			if (sprite.parent != null) sprite.parent.add( new AlphaTweener( sprite, 1, 0.6f ) );
			CellEmitter.get( pos ).start( Speck.factory( Speck.LIGHT ), 0.08f, 8 );
		}
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		yell( Messages.get( this, "return" ) );
		SparedGrace.give( hero, this );
	}

	//체력이 다함: 무릎을 꿇었다가 다음 턴에 주문서로 물러남
	private void withdraw(){
		downed = true;
		HP = 1;
		combo = 0;
		onFall();
		for (Buff b : buffs()) b.detach();
		alignment = Alignment.NEUTRAL;
		state = PASSIVE;
		enemy = null;
		for (Mob m : Dungeon.level.mobs) if (m instanceof Champion && ((Champion) m).enemy == this) ((Champion) m).enemy = Dungeon.hero;
		if (sprite != null){
			sprite.hideEmo();
			if (sprite instanceof CitadelSprites.Kneeling) ((CitadelSprites.Kneeling) sprite).kneel();
			sprite.showStatus( CharSprite.NEUTRAL, Messages.get( Champion.class, "withdraw" ) );
		}
		yell( Messages.get( this, "retreat" ) );
		next();   //제 공격 동작이 끊겼으면 그 끝을 기다리던 차례를 넘김
	}

	//그림자가 스러짐: 영웅 곁에 남아 있음
	public void rest(){
		if (!friend || downed) return;
		combo = 0;
		//겨누던 것과 해로운 효과를 거둠 (이긴 뒤에 독이나 출혈로 쓰러지지 않게)
		for (Buff b : buffs()) if (b instanceof ChampionStrike || b.type == Buff.buffType.NEGATIVE) b.detach();
		state = PASSIVE;
		enemy = null;
		if (sprite != null) sprite.turnTo( pos, Dungeon.hero.pos );
		yell( Messages.get( this, "won" ) );
	}

	@Override
	public boolean attack( Char enemy, float dmgMulti, float dmgBonus, float accMulti ) {
		return super.attack( enemy, friend ? dmgMulti * ChampionStrike.ALLY_DAMAGE : dmgMulti, dmgBonus, accMulti );
	}

	//도우러 온 이의 말은 초록으로
	@Override
	public void yell( String str ) {
		if (!friend){
			super.yell( str );
			return;
		}
		GLog.newLine();
		GLog.p( "%s: \"%s\" ", Messages.titleCase( name() ), str );
	}

	//보스가 쓰러지면 함께 물러나는 이
	public interface Follower { void scatter(); }

	@Override
	public String description() {
		String d = super.description();
		if (friend) return d + "\n\n" + Messages.get( Champion.class, "desc_friend" );
		if (downed) d += "\n\n" + Messages.get( Champion.class, "desc_downed" );
		else if (second) d += "\n\n" + Messages.get( this, "desc_second" );
		return d;
	}

	// ───── 저장 ─────

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "awake", awake );
		b.put( "second", second );
		b.put( "wait", wait );
		b.put( "slip", slip );
		b.put( "combo", combo );
		b.put( "move", move );
		b.put( "last", last );
		b.put( "anchor", anchor );
		b.put( "downed", downed );
		b.put( "friend", friend );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		awake = b.getBoolean( "awake" );
		second = b.getBoolean( "second" );
		wait = b.getInt( "wait" );
		slip = b.getInt( "slip" );
		combo = b.getInt( "combo" );
		move = b.getInt( "move" );
		last = b.getInt( "last" );
		anchor = b.getInt( "anchor" );
		downed = b.getBoolean( "downed" );
		friend = b.getBoolean( "friend" );
		if (friend){
			EXP = 0;
			alignment = downed ? Alignment.NEUTRAL : Alignment.ALLY;
			return;
		}
		if (downed){
			alignment = Alignment.NEUTRAL;
			state = PASSIVE;
			return;
		}
		if (awake) BossHealthBar.assignBoss( this );
		if (second) BossHealthBar.bleed( true );
	}
}
