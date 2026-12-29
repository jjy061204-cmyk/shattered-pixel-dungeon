/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 놀 제국 15층 보스: 놀 대족장 (원작 DM-300과 같은 예산: 체력, 전환 구간 2번(도전 3번), 전리품, 보스 점수)
 *  투기장 21x11. 곳곳의 바위 뭉치가 시야와 공격을 막음 (돌진을 바위로 유도하면 기절)
 *
 *  등장: 왕좌에서 영웅이 선 자리로 뛰어내림 (둘레 9칸 1턴 예고)
 *  1단계 (100~66%): 드릴 도끼 근접
 *     돌진: 2턴 예고(가는 길 전체 표시) 뒤 직선 돌진. 맞으면 큰 피해와 2칸 밀려남, 벽·바위·방책에 박히면 2턴 기절
 *     도약 내려찍기: 영웅이 선 자리 둘레 9칸을 1턴 예고하고 뛰어내림
 *     회오리: 붙어서 2턴 넘게 버티면 둘레 8칸을 1턴 예고하고 크게 돌림
 *  전환 '지하 추격' (66%·33%, 도전 75·50·25%): 드릴로 땅속을 파고들어 무적.
 *     영웅이 선 자리 둘레 9칸을 1턴 예고하고 솟구치기를 3번(다음엔 4번), 마지막에 그 자리로 튀어나옴
 *  2단계 (66~33%): 튕김 돌진(벽·바위에 박히면 박차고 튕겨 나와 1턴 예고로 다시 돌진, 두 번째도 박히면 3턴 기절),
 *     기습 굴착(멀리 떨어지거나 바위 뒤에 숨으면 땅속으로 파고들어 영웅 발밑에서 솟구침)
 *  3단계 '최후의 함성': 방책이 불타고 돌진한 길에 불이 남음, 빨라짐 (시간이 지나도 불리해지지 않음)
 *     분노: 맞을 때마다 쌓이고(5대) 가득 차면 '분노의 일격' — 둘레 2칸을 1턴 예고하고 내려찍음
 *  더 악랄한 보스: 전환 세 번, 지하 추격 때 솟구치는 자리가 둘, 도약이 잦아짐,
 *     최후의 함성에서 돌진 예고 1턴, 분노 4대, 일격 뒤 바깥 고리에 불
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LloydsBeacon;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.MetalShard;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.Javelin;
import com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpireBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.GnollWarlordSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class GnollWarlord extends Mob {

	//예고 칸 색: 놀 대족장 — 주황
	public static final int WARN_COLOR = 0xFF8A1E;

	{
		spriteClass = GnollWarlordSprite.class;

		HP = HT = Dungeon.isChallenged( Challenges.STRONGER_BOSSES ) ? 400 : 300;
		EXP = 30;
		defenseSkill = 15;

		properties.add( Property.BOSS );

		HUNTING = new WarlordHunting();
		state = PASSIVE; //왕좌에서 기다림
	}

	public boolean awake = false;
	public boolean onThrone = true;
	public int windowsDone = 0;
	public boolean finalStand = false;

	//땅속 (지하 추격·기습 굴착)
	public boolean burrowed = false;
	private boolean burrowWindow = false;
	private int burrowLeft = 0;
	private int[] eruptCells = null;
	private int eruptCenter = -1;
	private int eruptWait = 0; //솟구치기 전 남은 예고 턴

	private int chargeCD = 3;
	private int leapCD = 5;
	private int whirlCD = 4;
	private int ambushCD = 6;
	private int adjacentTurns = 0;

	private int chargeAim = -1;
	private boolean ricochet = false;
	private boolean whirlAimed = false;
	private int leapAim = -1;

	//최후의 함성: 분노
	public int rage = 0;
	private boolean slamAimed = false;

	private boolean chargeWarned, whirlWarned, slamWarned, leapWarned, burrowWarned, ricochetWarned;

	private static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	public int totalWindows(){
		if (com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.on()) return stronger() ? 2 : 1;
		return stronger() ? 3 : 2;
	}

	public int phase(){
		if (finalStand) return 3;
		return windowsDone == 0 ? 1 : 2;
	}

	private int rageNeeded(){
		return stronger() ? 4 : 5;
	}

	@Override
	public int damageRoll() {
		return Random.NormalIntRange( 15, 25 );
	}

	@Override
	public int attackSkill( Char target ) {
		return 20;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 10 );
	}

	@Override
	public float speed() {
		return super.speed() * (finalStand ? 1.25f : 1f);
	}

	private GnollEmpireBossLevel arena(){
		return Dungeon.level instanceof GnollEmpireBossLevel ? (GnollEmpireBossLevel) Dungeon.level : null;
	}

	private boolean foe( Char ch ){
		return ch != null && ch != this && ch.isAlive() && ch.alignment != alignment
				&& !(ch instanceof GnollPhalanx) && !(ch instanceof WarBanner);
	}

	private void hurtHero( Char ch, int score, String killKey ){
		if (ch != Dungeon.hero) return;
		Statistics.qualifiedForBossChallengeBadge = false;
		Statistics.bossScores[2] -= score;
		if (!ch.isAlive()){
			Dungeon.fail( this );
			GLog.n( Messages.get( this, killKey ) );
		}
	}

	// ── 싸움 시작 ──

	public void awaken(){
		if (awake) return;
		awake = true;
		state = HUNTING;
		notice();
		Buff.affect( this, BattleClock.class );
		if (arena() != null) arena().onFightStart();
	}

	@Override
	public void notice() {
		super.notice();
		if (!BossHealthBar.isAssigned()){
			BossHealthBar.assignBoss( this );
			yell( Messages.get( this, "notice" ) );
			for (Char ch : Actor.chars()){
				if (ch instanceof DriedRose.GhostHero){
					((DriedRose.GhostHero) ch).sayBoss();
				}
			}
		}
	}

	@Override
	protected boolean act() {
		if (!awake){
			return super.act();
		}
		if (burrowed){
			//땅속에서는 전투 시계가 솟구침을 다룸
			spend( TICK );
			return true;
		}
		if (paralysed > 0){
			return super.act();
		}

		//예고해 둔 공격부터
		if (slamAimed) return slam();
		if (leapAim != -1) return leap();
		if (chargeAim != -1) return charge();
		if (whirlAimed) return whirl();

		//분노가 가득 차면 다른 무엇보다 먼저 내려찍음
		if (finalStand && rage >= rageNeeded()){
			aimSlam();
			return true;
		}

		if (chargeCD > 0) chargeCD--;
		if (leapCD > 0) leapCD--;
		if (whirlCD > 0) whirlCD--;
		if (ambushCD > 0) ambushCD--;

		return super.act();
	}

	@Override
	protected boolean getCloser( int target ) {
		if (onThrone) return false;
		return super.getCloser( target );
	}

	private class WarlordHunting extends Mob.Hunting {

		@Override
		public boolean act( boolean enemyInFOV, boolean justAlerted ) {
			enemySeen = enemyInFOV;
			Char h = Dungeon.hero;

			//첫 등장: 왕좌에서 영웅에게 뛰어내림
			if (onThrone){
				if (h.isAlive()){
					aimLeap( h );
					yell( Messages.get( GnollWarlord.this, "descend" ) );
					return true;
				}
				spend( TICK );
				return true;
			}

			//2단계부터: 멀리 떨어지거나 바위 뒤에 숨으면 땅속으로 파고들어 발밑에서 솟구침
			if (phase() >= 2 && ambushCD <= 0 && h.isAlive()
					&& (!enemyInFOV || Dungeon.level.distance( pos, h.pos ) >= 5)){
				ambushCD = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.pace( stronger() ? 8 : 10 );
				startBurrow( 1, false );
				return true;
			}

			if (enemyInFOV && !isCharmedBy( enemy )){
				int dist = Dungeon.level.distance( pos, enemy.pos );

				if (Dungeon.level.adjacent( pos, enemy.pos )){
					adjacentTurns++;
					if (whirlCD <= 0 && adjacentTurns >= 2){
						aimWhirl();
						return true;
					}
				} else {
					adjacentTurns = 0;
				}

				if (!rooted && chargeCD <= 0 && dist >= 2 && dist <= 7){
					if (aimCharge( enemy )) return true;
				}
				if (!rooted && leapCD <= 0 && dist >= 3){
					aimLeap( enemy );
					return true;
				}
			}

			return super.act( enemyInFOV, justAlerted );
		}
	}

	// ── 돌진 ──

	private boolean aimCharge( Char target ){
		Ballistica b = new Ballistica( pos, target.pos, Ballistica.STOP_SOLID );
		if (b.dist < 2) return false;
		chargeAim = b.collisionPos;
		for (int c : b.subPath( 1, b.dist )){
			GameScene.targetedCell( c, WARN_COLOR, (ricochet || (finalStand && stronger())) ? 1f : 2f );
		}
		if (sprite != null){
			sprite.turnTo( pos, target.pos );
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "revving" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).rev();
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.8f );
		if (!chargeWarned && Dungeon.level.heroFOV[pos]){
			chargeWarned = true;
			GLog.w( Messages.get( this, "charge_warn" ) );
		}
		Dungeon.hero.interrupt();
		//튕겨 나온 두 번째 돌진과 도전 모드의 최후의 함성은 1턴, 그 밖엔 2턴 예고
		spend( (ricochet || (finalStand && stronger())) ? 1f : 2f );
		return true;
	}

	private boolean charge(){
		final int aim = chargeAim;
		chargeAim = -1;
		chargeCD = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.pace( finalStand ? 4 : 5 );

		final Ballistica b = new Ballistica( pos, aim, Ballistica.STOP_SOLID | Ballistica.STOP_CHARS );
		int coll = b.collisionPos;
		Char c = Actor.findChar( coll );
		final Char victim;
		final int end;
		final int wall;
		if (c != null && c != this){
			victim = c;
			end = b.path.get( Math.max( 0, b.dist - 1 ) );
			wall = -1;
		} else if (Dungeon.level.solid[coll]){
			victim = null;
			end = b.path.get( Math.max( 0, b.dist - 1 ) );
			wall = coll;
		} else {
			victim = null;
			end = coll;
			wall = b.dist + 1 < b.path.size() ? b.path.get( b.dist + 1 ) : -1;
		}
		final boolean hitWall = victim == null && wall != -1 && Dungeon.level.solid[wall];
		final int impact = hitWall ? wall : coll;

		//최후의 함성: 달려간 길에 불이 남음
		if (finalStand){
			for (int p : b.subPath( 0, Math.max( 0, b.path.indexOf( end ) ) )){
				if (p != end && !Dungeon.level.solid[p]) GameScene.add( Blob.seed( p, 3, Fire.class ) );
			}
		}

		spend( 1f );
		if (end == pos){
			land( end, victim, hitWall, impact );
			return true;
		}
		if (sprite != null && (sprite.visible || Dungeon.level.heroFOV[end])){
			sprite.jump( pos, end, 0, 0.06f * Math.max( 1, b.dist ), new Callback() {
				@Override
				public void call() {
					land( end, victim, hitWall, impact );
					next();
				}
			} );
			return false;
		}
		land( end, victim, hitWall, impact );
		return true;
	}

	private void land( int end, Char victim, boolean hitWall, int coll ){
		pos = end;
		if (sprite != null){
			sprite.place( end );
			sprite.idle();
		}
		Dungeon.level.occupyCell( this );

		if (foe( victim )){
			if (hit( this, victim, Char.INFINITE_ACCURACY, false )){
				int dmg = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 20, 32 ) ) - victim.drRoll();
				victim.damage( Math.max( 1, dmg ), this );
				if (victim.sprite != null) victim.sprite.flash();
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
				PixelScene.shake( 2, 0.3f );
				hurtHero( victim, 150, "charge_kill" );
				if (victim.isAlive()){
					Ballistica knock = new Ballistica( victim.pos, Ballistica.beyond( pos, victim.pos ), Ballistica.MAGIC_BOLT );
					WandOfBlastWave.throwChar( victim, knock, 2, false, true, this );
				}
			} else if (victim.sprite != null){
				victim.sprite.showStatus( CharSprite.NEUTRAL, victim.defenseVerb() );
			}
		} else if (hitWall){
			//벽이나 방책에 박힘: 잠시 기절
			Sample.INSTANCE.play( Assets.Sounds.ROCKS );
			PixelScene.shake( 3, 0.5f );
			if (Dungeon.level.heroFOV[coll]){
				CellEmitter.get( coll ).burst( Speck.factory( Speck.ROCK ), 8 );
			}
			if (Dungeon.level.map[coll] == Terrain.BARRICADE){
				Dungeon.level.destroy( coll );
				GameScene.updateMap( coll );
				Dungeon.observe();
			}
			if (phase() >= 2 && !ricochet && Dungeon.hero.isAlive()){
				//2단계부터: 벽을 박차고 튕겨 나와 다시 돌진 (1턴 예고). 두 번째도 벽에 박히면 더 오래 기절
				ricochet = true;
				if (sprite != null) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "ricochet" ) );
				if (!ricochetWarned){
					ricochetWarned = true;
					GLog.w( Messages.get( this, "ricochet_warn" ) );
				}
				if (!aimCharge( Dungeon.hero )){
					ricochet = false;
				}
			} else {
				Buff.prolong( this, Paralysis.class, ricochet ? 3f : 2f );
				if (sprite != null) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "stunned" ) );
				ricochet = false;
			}
			return;
		}
		ricochet = false;
	}

	// ── 드릴 회오리: 둘레 8칸 ──

	private void aimWhirl(){
		whirlAimed = true;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (!Dungeon.level.solid[c]) GameScene.targetedCell( c, WARN_COLOR, 1f );
		}
		if (sprite != null){
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "whirl" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).rev();
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 1.2f );
		if (!whirlWarned && Dungeon.level.heroFOV[pos]){
			whirlWarned = true;
			GLog.w( Messages.get( this, "whirl_warn" ) );
		}
		Dungeon.hero.interrupt();
		spend( 1f );
	}

	private boolean whirl(){
		whirlAimed = false;
		whirlCD = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.pace( finalStand ? 5 : 7 );
		adjacentTurns = 0;
		spend( attackDelay() );
		if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).spin();
		Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 0.8f );
		PixelScene.shake( 2, 0.4f );
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (Dungeon.level.heroFOV[c] && !Dungeon.level.solid[c]){
				CellEmitter.center( c ).burst( SparkParticle.FACTORY, 3 );
			}
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			if (hit( this, ch, Char.INFINITE_ACCURACY, false )){
				int dmg = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 14, 24 ) ) - ch.drRoll();
				ch.damage( Math.max( 1, dmg ), this );
				if (ch.sprite != null) ch.sprite.flash();
				hurtHero( ch, 100, "whirl_kill" );
			} else if (ch.sprite != null){
				ch.sprite.showStatus( CharSprite.NEUTRAL, ch.defenseVerb() );
			}
		}
		return true;
	}

	// ── 분노의 일격 (최후의 함성): 둘레 2칸 내려찍기 ──

	private ArrayList<Integer> slamCells(){
		ArrayList<Integer> out = new ArrayList<>();
		int w = Dungeon.level.width();
		for (int dy = -2; dy <= 2; dy++){
			for (int dx = -2; dx <= 2; dx++){
				if (dx == 0 && dy == 0) continue;
				int c = pos + dx + dy * w;
				if (c < 0 || c >= Dungeon.level.length()) continue;
				if (Dungeon.level.solid[c] && Dungeon.level.map[c] != Terrain.REGION_DECO) continue;
				out.add( c );
			}
		}
		return out;
	}

	private void aimSlam(){
		slamAimed = true;
		for (int c : slamCells()){
			if (!Dungeon.level.solid[c]) GameScene.targetedCell( c, WARN_COLOR, 2f );
		}
		if (sprite != null){
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "slam" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).roar();
		}
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 1.1f );
		if (!slamWarned && Dungeon.level.heroFOV[pos]){
			slamWarned = true;
			GLog.w( Messages.get( this, "slam_warn" ) );
		}
		Dungeon.hero.interrupt();
		//2턴 예고: 붙어 있던 영웅이 둘레 2칸 밖으로 나갈 수 있게
		spend( 2f );
	}

	private boolean slam(){
		slamAimed = false;
		rage = 0;
		spend( attackDelay() );
		if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).spin();
		PixelScene.shake( 4, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		GnollEmpireBossLevel a = arena();
		for (int c : slamCells()){
			if (Dungeon.level.map[c] == Terrain.REGION_DECO){
				if (a != null) a.clearHeap( c );
				continue;
			}
			if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 3 );
			boolean outer = Dungeon.level.distance( pos, c ) == 2;
			if (stronger() && outer && !Dungeon.level.solid[c]) GameScene.add( Blob.seed( c, 3, Fire.class ) );
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			int dmg = stronger() ? com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 18, 28 ) ) : com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 16, 26 ) );
			ch.damage( dmg, this );
			if (ch.sprite != null) ch.sprite.flash();
			hurtHero( ch, 150, "slam_kill" );
			if (ch.isAlive()){
				Ballistica knock = new Ballistica( ch.pos, Ballistica.beyond( pos, ch.pos ), Ballistica.MAGIC_BOLT );
				WandOfBlastWave.throwChar( ch, knock, 2, false, true, this );
			}
		}
		return true;
	}

	// ── 도약 내려찍기: 영웅이 서 있던 자리로 뛰어내림 (둘레 9칸 2턴 예고) ──

	private void aimLeap( Char target ){
		leapAim = target.pos;
		for (int n : PathFinder.NEIGHBOURS9){
			int c = leapAim + n;
			if (!Dungeon.level.solid[c]) GameScene.targetedCell( c, WARN_COLOR, 2f );
		}
		if (sprite != null){
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "leap" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).roar();
		}
		if (!leapWarned && Dungeon.level.heroFOV[pos]){
			leapWarned = true;
			GLog.w( Messages.get( this, "leap_warn" ) );
		}
		Dungeon.hero.interrupt();
		//2턴 예고: 영웅 둘레 3x3은 한 턴(한 칸)으로는 벗어날 수 없으므로
		spend( 2f );
	}

	private boolean leap(){
		final int aim = leapAim;
		leapAim = -1;
		onThrone = false;
		leapCD = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.pace( stronger() ? 5 : 7 );
		spend( TICK );

		int land = aim;
		if (Actor.findChar( land ) != null || Dungeon.level.solid[land]){
			land = -1;
			for (int n : PathFinder.NEIGHBOURS8){
				int c = aim + n;
				if (!Dungeon.level.solid[c] && Dungeon.level.passable[c] && Actor.findChar( c ) == null){
					land = c;
					break;
				}
			}
		}
		if (land == -1){
			return true; //내릴 곳이 없으면 다음 턴에 그냥 걸어 내려감
		}
		final int to = land;
		if (sprite != null && (sprite.visible || Dungeon.level.heroFOV[to])){
			sprite.jump( pos, to, 24, 0.5f, new Callback() {
				@Override
				public void call() {
					leapLands( to, aim );
					next();
				}
			} );
			return false;
		}
		leapLands( to, aim );
		return true;
	}

	private void leapLands( int to, int center ){
		pos = to;
		if (sprite != null) sprite.place( to );
		Dungeon.level.occupyCell( this );
		PixelScene.shake( 3, 0.6f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 0.8f );
		for (int n : PathFinder.NEIGHBOURS9){
			int c = center + n;
			if (Dungeon.level.heroFOV[c] && !Dungeon.level.solid[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 3 );
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			ch.damage( com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 12, 20 ) ), this );
			hurtHero( ch, 100, "leap_kill" );
			if (ch.isAlive() && ch.pos != center){
				Ballistica knock = new Ballistica( ch.pos, Ballistica.beyond( center, ch.pos ), Ballistica.MAGIC_BOLT );
				WandOfBlastWave.throwChar( ch, knock, 1, false, true, this );
			}
		}
	}

	// ── 지하 추격 · 기습 굴착: 땅속으로 파고들어 영웅 발밑에서 솟구침 ──

	private void startBurrow( int count, boolean window ){
		burrowed = true;
		burrowWindow = window;
		burrowLeft = count;
		eruptCells = null;
		eruptCenter = -1;
		eruptWait = 0;
		chargeAim = -1;
		leapAim = -1;
		whirlAimed = false;
		slamAimed = false;
		ricochet = false;

		if (Dungeon.level.heroFOV[pos]){
			CellEmitter.get( pos ).burst( Speck.factory( Speck.ROCK ), 10 );
			CellEmitter.get( pos ).burst( Speck.factory( Speck.DUST ), 8 );
		}
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		PixelScene.shake( 2, 0.6f );

		GnollEmpireBossLevel a = arena();
		if (a != null){
			pos = a.burrowCell();
			if (sprite != null) sprite.place( pos );
			Dungeon.observe();
		}
		if (!burrowWarned){
			burrowWarned = true;
			GLog.w( Messages.get( this, "burrow_warn" ) );
		}
		spend( TICK );
	}

	private ArrayList<Integer> eruptArea( int center ){
		ArrayList<Integer> out = new ArrayList<>();
		for (int n : PathFinder.NEIGHBOURS9){
			int c = center + n;
			if (c >= 0 && c < Dungeon.level.length() && !Dungeon.level.solid[c]) out.add( c );
		}
		return out;
	}

	private void burrowTick(){
		Char h = Dungeon.hero;
		if (eruptCells == null){
			//영웅 발밑이 울리기 시작 (2턴 예고)
			int center = h.isAlive() ? h.pos : eruptCenter;
			if (center == -1 && arena() != null) center = arena().throneCell() + 3 * Dungeon.level.width();
			ArrayList<Integer> cells = eruptArea( center );
			//도전: 지하 추격 때 영웅 둘레 2칸 떨어진 한 곳이 더 솟구침
			if (stronger() && burrowWindow){
				ArrayList<Integer> near = new ArrayList<>();
				for (int i = 0; i < Dungeon.level.length(); i++){
					if (Dungeon.level.distance( i, center ) == 2 && !Dungeon.level.solid[i]
							&& arena() != null && arena().inArena( i )) near.add( i );
				}
				if (!near.isEmpty()){
					for (int c : eruptArea( Random.element( near ) )) if (!cells.contains( c )) cells.add( c );
				}
			}
			eruptCenter = center;
			eruptCells = new int[cells.size()];
			for (int i = 0; i < eruptCells.length; i++){
				eruptCells[i] = cells.get( i );
				GameScene.targetedCell( eruptCells[i], WARN_COLOR, 2f );
				if (Dungeon.level.heroFOV[eruptCells[i]]) CellEmitter.get( eruptCells[i] ).burst( Speck.factory( Speck.DUST ), 2 );
			}
			Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.5f, 0.7f );
			PixelScene.shake( 1, 0.4f );
			Dungeon.hero.interrupt();
			//2턴 예고: 영웅 발밑 3x3은 한 칸 움직여서는 벗어날 수 없으므로 한 턴 더 기다림
			eruptWait = 1;
			return;
		}
		if (eruptWait > 0){
			eruptWait--;
			return;
		}

		//솟구침
		int[] cells = eruptCells;
		eruptCells = null;
		burrowLeft--;
		PixelScene.shake( 3, 0.6f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 0.9f );
		for (int c : cells){
			if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 4 );
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			int dmg = stronger() ? com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 14, 20 ) ) : com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 12, 18 ) );
			ch.damage( dmg, this );
			if (ch.sprite != null) ch.sprite.flash();
			hurtHero( ch, 100, "burrow_kill" );
			if (ch.isAlive() && ch.pos != eruptCenter){
				Ballistica knock = new Ballistica( ch.pos, Ballistica.beyond( eruptCenter, ch.pos ), Ballistica.MAGIC_BOLT );
				WandOfBlastWave.throwChar( ch, knock, 1, false, true, this );
			}
		}
		if (burrowLeft <= 0) emerge( eruptCenter );
	}

	private void emerge( int center ){
		int to = -1;
		if (center != -1 && !Dungeon.level.solid[center] && Dungeon.level.passable[center] && Actor.findChar( center ) == null){
			to = center;
		} else if (center != -1){
			for (int r = 1; r <= 3 && to == -1; r++){
				for (int i = 0; i < Dungeon.level.length(); i++){
					if (Dungeon.level.distance( i, center ) == r && Dungeon.level.passable[i] && !Dungeon.level.solid[i]
							&& Actor.findChar( i ) == null && (arena() == null || arena().inArena( i ))){
						to = i;
						break;
					}
				}
			}
		}
		if (to == -1 && arena() != null) to = arena().throneCell();
		if (to == -1) return;
		pos = to;
		burrowed = false;
		onThrone = false;
		if (sprite != null){
			sprite.place( to );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).roar();
		}
		Dungeon.level.occupyCell( this );
		Dungeon.observe();
		if (Dungeon.level.heroFOV[to]) CellEmitter.get( to ).burst( Speck.factory( Speck.ROCK ), 10 );

		chargeCD = Math.max( chargeCD, 2 );
		leapCD = Math.max( leapCD, 3 );
		if (burrowWindow){
			burrowWindow = false;
			if (windowsDone >= totalWindows()) startFinalStand();
			else yell( Messages.get( this, "emerge" ) );
		}
	}

	// ── 전환 구간 ──

	@Override
	public void damage( int dmg, Object src ) {
		if (com.shatteredpixel.shatteredpixeldungeon.levels.BossGate.shut( this )){   //보스방 밖에서는 통하지 않고 깨어나지도 않음
			super.damage( dmg, src );
			return;
		}
		if (!awake) awaken();
		if (!BossHealthBar.isAssigned()) notice();

		int preHP = HP;
		super.damage( dmg, src );
		if (isInvulnerable( src.getClass() )) return;

		int dmgTaken = preHP - HP;
		if (dmgTaken > 0){
			LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
			if (lock != null && !isImmune( src.getClass() )){
				if (stronger()) lock.addTime( dmgTaken/2f );
				else            lock.addTime( dmgTaken );
			}
			//최후의 함성: 맞을수록 분노가 쌓임
			if (finalStand && !slamAimed && rage < rageNeeded()){
				rage++;
				if (sprite != null){
					sprite.emitter().burst( SparkParticle.FACTORY, 2 + rage );
					if (rage >= rageNeeded()){
						sprite.showStatus( CharSprite.WARNING, Messages.get( this, "rage_full" ) );
					}
				}
			}
		}

		int threshold = HT / (totalWindows() + 1) * (totalWindows() - windowsDone);
		if (HP <= threshold && threshold > 0 && !burrowed){
			HP = threshold;
			windowsDone++;
			yell( Messages.get( this, windowsDone >= totalWindows() ? "burrow_last" : "burrow" ) );
			if (sprite != null) sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "invulnerable" ) );
			startBurrow( windowsDone == 1 ? 3 : 4, true );
		}
	}

	@Override
	public boolean isAlive() {
		return super.isAlive() || windowsDone < totalWindows();
	}

	@Override
	public boolean isInvulnerable( Class effect ) {
		return burrowed || super.isInvulnerable( effect );
	}

	private void startFinalStand(){
		finalStand = true;
		rage = 0;
		yell( Messages.get( this, "final_stand" ) );
		GLog.w( Messages.get( this, "rage_hint", rageNeeded() ) );
		BossHealthBar.bleed( true );
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
		PixelScene.shake( 2, 1f );
		if (arena() != null) arena().ignitePalisades();
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				Music.INSTANCE.fadeOut( 0.5f, new Callback() {
					@Override
					public void call() {
						Music.INSTANCE.play( Assets.Music.CAVES_BOSS_FINALE, true );
					}
				} );
			}
		} );
	}

	// ── 전투 시계 (매 턴) ──

	private void tick(){
		if (!isAlive() || !awake) return;
		if (burrowed) burrowTick();
	}

	// ── 죽음 ──

	@Override
	public void die( Object cause ) {

		super.die( cause );

		GameScene.bossSlain();

		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m instanceof GnollPhalanx) ((GnollPhalanx) m).disperse();
			else if ((m instanceof GnollScout && ((GnollScout) m).minion) || m instanceof WarBanner) m.die( null );
		}

		if (arena() != null) arena().onBossDefeated();

		//DM-300과 같은 전리품: 금속 조각 2~4개 (평균 2.5)
		int shards = Random.chances( new float[]{0, 0, 6, 3, 1} );
		for (int i = 0; i < shards; i++){
			int ofs;
			int tries = 20;
			do {
				ofs = PathFinder.NEIGHBOURS8[Random.Int( 8 )];
			} while (!Dungeon.level.passable[pos + ofs] && --tries > 0);
			if (!Dungeon.level.passable[pos + ofs]) ofs = 0;
			Dungeon.level.drop( new MetalShard(), pos + ofs ).sprite.drop( pos );
		}

		com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossReward( this );
		Badges.validateBossSlain();
		if (Statistics.qualifiedForBossChallengeBadge){
			Badges.validateBossChallengeCompleted();
		}
		Statistics.bossScores[2] += 3000;

		LloydsBeacon beacon = Dungeon.hero.belongings.getItem( LloydsBeacon.class );
		if (beacon != null){
			beacon.upgrade();
		}

		yell( Messages.get( this, "defeated" ) );
	}

	@Override
	public String description() {
		String desc = super.description();
		if (finalStand) desc += "\n\n" + Messages.get( this, "desc_final" );
		else if (phase() >= 2) desc += "\n\n" + Messages.get( this, "desc_phase2" );
		return desc;
	}

	{
		immunities.add( Sleep.class );

		resistances.add( Terror.class );
		resistances.add( Charm.class );
		resistances.add( Vertigo.class );
		resistances.add( Cripple.class );
		resistances.add( Chill.class );
		resistances.add( Frost.class );
		resistances.add( Roots.class );
		resistances.add( Slow.class );
		resistances.add( Burning.class );
		resistances.add( Fire.class );
	}

	// ── 저장 ──

	private static final String AWAKE = "awake";
	private static final String THRONE = "on_throne";
	private static final String WINDOWS = "windows_done";
	private static final String FINAL = "final_stand";
	private static final String BURROW = "burrow";
	private static final String ERUPT = "erupt_cells";
	private static final String CDS = "cooldowns2";
	private static final String ADJ = "adjacent_turns";
	private static final String CHG_AIM = "charge_aim";
	private static final String RICO = "ricochet";
	private static final String WHIRL_AIM = "whirl_aim";
	private static final String LEAP = "leap_aim";
	private static final String RAGE = "rage";
	private static final String SLAM = "slam_aimed";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( AWAKE, awake );
		bundle.put( THRONE, onThrone );
		bundle.put( WINDOWS, windowsDone );
		bundle.put( FINAL, finalStand );
		bundle.put( BURROW, new int[]{ burrowed ? 1 : 0, burrowWindow ? 1 : 0, burrowLeft, eruptCenter } );
		if (eruptCells != null) bundle.put( ERUPT, eruptCells );
		bundle.put( "erupt_wait", eruptWait );
		bundle.put( CDS, new int[]{ chargeCD, leapCD, whirlCD, ambushCD } );
		bundle.put( ADJ, adjacentTurns );
		bundle.put( CHG_AIM, chargeAim );
		bundle.put( RICO, ricochet );
		bundle.put( WHIRL_AIM, whirlAimed );
		bundle.put( LEAP, leapAim );
		bundle.put( RAGE, rage );
		bundle.put( SLAM, slamAimed );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		awake = bundle.getBoolean( AWAKE );
		onThrone = !bundle.contains( THRONE ) || bundle.getBoolean( THRONE );
		windowsDone = bundle.getInt( WINDOWS );
		finalStand = bundle.getBoolean( FINAL );
		if (bundle.contains( BURROW )){
			int[] b = bundle.getIntArray( BURROW );
			burrowed = b[0] == 1; burrowWindow = b[1] == 1; burrowLeft = b[2]; eruptCenter = b[3];
		}
		eruptCells = bundle.contains( ERUPT ) ? bundle.getIntArray( ERUPT ) : null;
		eruptWait = bundle.getInt( "erupt_wait" );
		if (bundle.contains( CDS )){
			int[] c = bundle.getIntArray( CDS );
			chargeCD = c[0]; leapCD = c[1]; whirlCD = c[2]; ambushCD = c[3];
		}
		adjacentTurns = bundle.getInt( ADJ );
		chargeAim = bundle.contains( CHG_AIM ) ? bundle.getInt( CHG_AIM ) : -1;
		ricochet = bundle.getBoolean( RICO );
		whirlAimed = bundle.getBoolean( WHIRL_AIM );
		leapAim = bundle.contains( LEAP ) ? bundle.getInt( LEAP ) : -1;
		rage = bundle.getInt( RAGE );
		slamAimed = bundle.getBoolean( SLAM );

		if (awake){
			BossHealthBar.assignBoss( this );
			if (finalStand) BossHealthBar.bleed( true );
		}
	}

	//매 턴 보스의 전투 시계를 돌리는 숨은 버프
	public static class BattleClock extends Buff {

		@Override
		public boolean act() {
			if (target instanceof GnollWarlord){
				((GnollWarlord) target).tick();
			}
			spend( TICK );
			return true;
		}
	}
}
