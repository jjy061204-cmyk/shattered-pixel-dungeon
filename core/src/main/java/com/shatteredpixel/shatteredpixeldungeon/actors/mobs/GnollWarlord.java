/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 놀 제국 15층 보스: 놀 대족장 (원작 DM-300과 같은 예산: 체력, 전환 구간 2번(도전 3번), 전리품, 보스 점수)
 *
 *  1단계 '왕좌의 지휘' (100~66%): 왕좌를 지킴. 붙어 오면 드릴 도끼로 벰
 *     고철 투척 (흙점쟁이의 바위 던지기): 투기장의 고철 더미를 영웅이 서 있던 칸으로 던짐(1턴 예고)
 *        맞으면 피해·마비·밀려남, 떨어진 자리에 고철 더미가 새로 생김
 *     투창 열: 가로줄·세로줄을 통째로 표시하고 투창을 날림. 고철 더미·화로 뒤는 안전
 *  전환 '창병 방진' (66%·33%, 도전 75·50·25%): 대족장이 왕좌로 물러나 무적, 창병이 한 줄로 투기장을 가로지름
 *     틈은 두 칸. 앞을 막으면 밀어내며 찌르고, 밀 곳이 없으면 짓누름. 줄이 끝까지 가거나 다 쓰러지면 끝
 *     끝나면 대족장이 영웅이 있던 자리로 뛰어내림(둘레 9칸 예고)
 *  2단계 '투사': 돌진(방책에 박히면 기절, 고철 더미에 박히면 파편), 대지 가르기(흙점쟁이 낙석 변형: 7칸 균열,
 *     군데군데 고철이 솟음), 회오리, 가끔 고철 투척·투창 열
 *  3단계 '최후의 함성': 방책이 불타고 돌진한 길에 불이 남음, 빨라짐 (시간이 지나도 불리해지지 않음)
 *     분노: 맞을 때마다 분노가 쌓이고(5대) 가득 차면 '분노의 일격' — 둘레 2칸을 1턴 예고하고 내려찍음
 *     (큰 피해와 밀려남, 범위 안 고철 더미는 부서짐). 몰아치다 분노가 차면 한 발 물러나야 함
 *  더 악랄한 보스: 방진 세 번(마지막은 위아래에서 동시에), 투창 열 3개, 고철 두 덩이, 균열 세 갈래,
 *     분노가 4대에 차고, 일격 뒤 바깥 고리에 불이 남음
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
	public int wallsDone = 0;
	public boolean walling = false;
	public boolean finalStand = false;

	//쿨다운 (행동 횟수)
	private int throwCD = 2;
	private int laneCD = 4;
	private int chargeCD = 3;
	private int fissureCD = 2;
	private int whirlCD = 4;
	private int adjacentTurns = 0;

	//예고해 둔 공격
	private int[] throwFrom = null, throwTo = null;
	private int[] lanes = null;          //표시한 칸 (모든 줄을 이어 붙임)
	private int[] laneEnds = null;       //줄마다 [시작 칸, 끝 칸, 그 줄의 칸 수] 세 개씩
	private int chargeAim = -1;
	private int[] fissure = null;
	private boolean whirlAimed = false;
	private int leapAim = -1;

	//창병 방진: 줄마다 지금 줄 위치와 나아가는 방향 (줄이 없으면 방향 0)
	private int[] wallRow = { -1, -1 };
	private int[] wallDir = { 0, 0 };
	private int marchTicks = 0;

	//최후의 함성: 분노
	public int rage = 0;
	private boolean slamAimed = false;

	private boolean throwWarned, laneWarned, chargeWarned, fissureWarned, whirlWarned, wallWarned, slamWarned;

	private int rageNeeded(){
		return stronger() ? 4 : 5;
	}

	private static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	public int totalWalls(){
		return stronger() ? 3 : 2;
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

	//놀 편은 맞히지 않음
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
		if (!awake || paralysed > 0){
			return super.act();
		}

		//예고해 둔 공격부터
		if (slamAimed) return slam();
		if (leapAim != -1) return leap();
		if (throwFrom != null) return doThrow();
		if (lanes != null) return fireLanes();
		if (chargeAim != -1) return charge();
		if (fissure != null) return doFissure();
		if (whirlAimed) return whirl();

		//분노가 가득 차면 다른 무엇보다 먼저 내려찍음
		if (finalStand && rage >= rageNeeded() && !onThrone){
			aimSlam();
			return true;
		}

		if (throwCD > 0) throwCD--;
		if (laneCD > 0) laneCD--;
		if (chargeCD > 0) chargeCD--;
		if (fissureCD > 0) fissureCD--;
		if (whirlCD > 0) whirlCD--;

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

			if (onThrone){
				if (enemyInFOV && !isCharmedBy( enemy )){
					if (canAttack( enemy )){
						target = enemy.pos;
						return doAttack( enemy );
					}
					if (!walling && throwCD <= 0 && aimThrow( enemy )) return true;
					if (laneCD <= 0){
						aimLanes( enemy );
						return true;
					}
				}
				spend( TICK );
				return true;
			}

			if (enemyInFOV && !isCharmedBy( enemy )){
				int dist = Dungeon.level.distance( pos, enemy.pos );

				//붙어서 오래 버티면 회오리
				if (Dungeon.level.adjacent( pos, enemy.pos )){
					adjacentTurns++;
					if (whirlCD <= 0 && adjacentTurns >= 2){
						aimWhirl();
						return true;
					}
				} else {
					adjacentTurns = 0;
				}

				if (!rooted && chargeCD <= 0 && dist >= 2 && dist <= 6){
					if (aimCharge( enemy )) return true;
				}
				if (fissureCD <= 0 && dist >= 2 && dist <= 7){
					if (aimFissure( enemy )) return true;
				}
				if (throwCD <= 0 && dist >= 4 && aimThrow( enemy )) return true;
				if (laneCD <= 0 && dist >= 3){
					aimLanes( enemy );
					return true;
				}
			}

			return super.act( enemyInFOV, justAlerted );
		}
	}

	// ── 고철 투척 (흙점쟁이의 바위 던지기) ──

	private int heapFor( int targetCell, ArrayList<Integer> used ){
		GnollEmpireBossLevel a = arena();
		if (a == null) return -1;
		int best = -1;
		for (int h : a.heapCells()){
			if (used.contains( h )) continue;
			if (new Ballistica( h, targetCell, Ballistica.PROJECTILE ).collisionPos != targetCell) continue;
			if (best == -1 || Dungeon.level.trueDistance( h, targetCell ) < Dungeon.level.trueDistance( best, targetCell )){
				best = h;
			}
		}
		return best;
	}

	private boolean aimThrow( Char target ){
		ArrayList<Integer> from = new ArrayList<>();
		ArrayList<Integer> to = new ArrayList<>();
		int h = heapFor( target.pos, from );
		if (h == -1) return false;
		from.add( h );
		to.add( target.pos );

		//도전: 한 덩이 더, 영웅 옆 칸으로
		if (stronger()){
			ArrayList<Integer> around = new ArrayList<>();
			for (int n : PathFinder.NEIGHBOURS8){
				int c = target.pos + n;
				if (!Dungeon.level.solid[c]) around.add( c );
			}
			Random.shuffle( around );
			for (int c : around){
				int h2 = heapFor( c, from );
				if (h2 != -1){
					from.add( h2 );
					to.add( c );
					break;
				}
			}
		}

		throwFrom = new int[from.size()];
		throwTo = new int[to.size()];
		for (int i = 0; i < throwFrom.length; i++){
			throwFrom[i] = from.get( i );
			throwTo[i] = to.get( i );
			GameScene.targetedCell( throwTo[i], 1f );
			if (Dungeon.level.heroFOV[throwFrom[i]]){
				CellEmitter.get( throwFrom[i] ).burst( Speck.factory( Speck.DUST ), 6 );
			}
		}
		if (sprite != null){
			sprite.turnTo( pos, target.pos );
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "heave" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).roar();
		}
		if (!throwWarned && Dungeon.level.heroFOV[pos]){
			throwWarned = true;
			GLog.w( Messages.get( this, "throw_warn" ) );
		}
		Dungeon.hero.interrupt();
		spend( 1f );
		return true;
	}

	private boolean doThrow(){
		final int[] from = throwFrom, to = throwTo;
		throwFrom = throwTo = null;
		throwCD = onThrone ? (stronger() ? 3 : 4) : 7;
		spend( TICK );

		final GnollEmpireBossLevel a = arena();
		final int[] left = { 0 };
		boolean anim = false;
		for (int i = 0; i < from.length; i++){
			final int f = from[i];
			if (a == null || Dungeon.level.map[f] != Terrain.REGION_DECO) continue; //그새 부서진 더미
			a.clearHeap( f );
			final Ballistica path = new Ballistica( f, to[i], Ballistica.PROJECTILE );
			if (sprite != null && sprite.parent != null && (Dungeon.level.heroFOV[f] || Dungeon.level.heroFOV[path.collisionPos])){
				left[0]++;
				anim = true;
				Sample.INSTANCE.play( Assets.Sounds.MISS );
				((MissileSprite) sprite.parent.recycle( MissileSprite.class )).reset( f, path.collisionPos,
						new GnollGeomancer.Boulder(), new Callback() {
							@Override
							public void call() {
								scrapLands( path );
								if (--left[0] == 0) next();
							}
						} );
			} else {
				scrapLands( path );
			}
		}
		return !anim;
	}

	private void scrapLands( Ballistica path ){
		int cell = path.collisionPos;
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		Char ch = Actor.findChar( cell );
		GnollEmpireBossLevel a = arena();
		if (foe( ch )){
			PixelScene.shake( ch == Dungeon.hero ? 3 : 1, 0.6f );
			int dmg = stronger() ? Random.NormalIntRange( 10, 16 ) : Random.NormalIntRange( 8, 14 );
			ch.damage( dmg, new GnollGeomancer.Boulder() );
			hurtHero( ch, 100, "throw_kill" );
			if (ch.isAlive()){
				if (ch.buff( Paralysis.class ) == null) Buff.prolong( ch, Paralysis.class, 2f );
				if (path.path.size() > path.dist + 1){
					Ballistica knock = new Ballistica( ch.pos, path.path.get( path.dist + 1 ), Ballistica.MAGIC_BOLT );
					WandOfBlastWave.throwChar( ch, knock, 1, false, false, this );
				}
			}
			//고철은 그 앞 칸에 떨어짐
			int before = path.dist > 0 ? path.path.get( path.dist - 1 ) : -1;
			if (a != null && before != -1 && a.canPlaceHeap( before )) a.placeHeap( before );
		} else if (ch == null && !Dungeon.level.solid[cell] && a != null && a.canPlaceHeap( cell )){
			a.placeHeap( cell );
		} else if (Dungeon.level.heroFOV[cell]){
			CellEmitter.get( cell ).burst( Speck.factory( Speck.ROCK ), 8 );
		}
	}

	// ── 투창 열: 가로줄·세로줄을 통째로 ──

	private void aimLanes( Char target ){
		int w = Dungeon.level.width();
		int tx = target.pos % w, ty = target.pos / w;
		int count = stronger() ? 3 : 2;
		if (!onThrone && !finalStand) count--; //2단계엔 부하들의 지원 사격만

		boolean rows = Random.Int( 2 ) == 0;
		ArrayList<int[]> defs = new ArrayList<>(); //{rows?1:0, 줄 번호}
		defs.add( new int[]{ rows ? 1 : 0, rows ? ty : tx } );
		if (count >= 2){
			int off = (Random.Int( 2 ) == 0 ? -1 : 1) * Random.IntRange( 2, 4 );
			int line = (rows ? ty : tx) + off;
			int lo = rows ? GnollEmpireBossLevel.ARENA_T : GnollEmpireBossLevel.ARENA_L;
			int hi = rows ? GnollEmpireBossLevel.ARENA_B : GnollEmpireBossLevel.ARENA_R;
			if (line < lo || line > hi) line = (rows ? ty : tx) - off;
			defs.add( new int[]{ rows ? 1 : 0, line } );
		}
		if (count >= 3){
			//도전: 영웅을 지나는 수직 줄까지 → 대각선으로 빠져나가야 함
			defs.add( new int[]{ rows ? 0 : 1, rows ? tx : ty } );
		}

		ArrayList<Integer> cells = new ArrayList<>();
		ArrayList<Integer> ends = new ArrayList<>();
		for (int[] d : defs){
			boolean r = d[0] == 1;
			int line = d[1];
			boolean fromStart = Random.Int( 2 ) == 0;
			int lo = r ? GnollEmpireBossLevel.ARENA_L : GnollEmpireBossLevel.ARENA_T;
			int hi = r ? GnollEmpireBossLevel.ARENA_R : GnollEmpireBossLevel.ARENA_B;
			int startCoord = fromStart ? lo - 1 : hi + 1;
			int step = fromStart ? 1 : -1;
			int src = r ? startCoord + line * w : line + startCoord * w;
			int n = 0, last = src;
			for (int k = fromStart ? lo : hi; fromStart ? k <= hi : k >= lo; k += step){
				int c = r ? k + line * w : line + k * w;
				if (Dungeon.level.solid[c]) break; //고철 더미·화로 뒤는 안전
				cells.add( c );
				GameScene.targetedCell( c, 1f );
				last = c;
				n++;
			}
			if (n > 0){
				ends.add( src );
				ends.add( last );
				ends.add( n );
			}
		}
		lanes = new int[cells.size()];
		for (int i = 0; i < lanes.length; i++) lanes[i] = cells.get( i );
		laneEnds = new int[ends.size()];
		for (int i = 0; i < laneEnds.length; i++) laneEnds[i] = ends.get( i );

		if (sprite != null){
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "volley" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).aim();
		}
		if (!laneWarned && Dungeon.level.heroFOV[pos]){
			laneWarned = true;
			GLog.w( Messages.get( this, "lane_warn" ) );
		}
		Dungeon.hero.interrupt();
		spend( 1f );
	}

	private boolean fireLanes(){
		final int[] cells = lanes, ends = laneEnds;
		lanes = laneEnds = null;
		if (walling)          laneCD = 6;
		else if (onThrone)    laneCD = stronger() ? 4 : 5;
		else if (finalStand)  laneCD = 8;
		else                  laneCD = 9;
		spend( TICK );

		final int[] left = { 0 };
		boolean anim = false;
		int idx = 0;
		for (int k = 0; k + 2 < ends.length; k += 3){
			final int src = ends[k], end = ends[k+1], n = ends[k+2];
			final int[] laneCells = new int[n];
			System.arraycopy( cells, idx, laneCells, 0, n );
			idx += n;
			boolean seen = false;
			for (int c : laneCells) seen |= Dungeon.level.heroFOV[c];
			if (seen && sprite != null && sprite.parent != null){
				left[0]++;
				anim = true;
				((MissileSprite) sprite.parent.recycle( MissileSprite.class )).reset( src, end, new Javelin(), new Callback() {
					@Override
					public void call() {
						laneHits( laneCells );
						if (--left[0] == 0) next();
					}
				} );
			} else {
				laneHits( laneCells );
			}
		}
		if (anim) Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.8f );
		return !anim;
	}

	private void laneHits( int[] cells ){
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			int dmg = Random.NormalIntRange( 10, 18 ) - ch.drRoll();
			ch.damage( Math.max( 1, dmg ), this );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STAB );
			hurtHero( ch, 100, "javelin_kill" );
		}
		if (arena() != null && cells.length > 0) arena().stuckJavelin( cells[cells.length-1] );
	}

	// ── 돌진 ──

	private boolean aimCharge( Char target ){
		Ballistica b = new Ballistica( pos, target.pos, Ballistica.STOP_SOLID );
		if (b.dist < 2) return false;
		chargeAim = b.collisionPos;
		for (int c : b.subPath( 1, b.dist )){
			GameScene.targetedCell( c, 2f );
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
		spend( 2f );
		return true;
	}

	private boolean charge(){
		final int aim = chargeAim;
		chargeAim = -1;
		chargeCD = finalStand ? 4 : 6;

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
				int dmg = Random.NormalIntRange( 20, 32 ) - victim.drRoll();
				victim.damage( Math.max( 1, dmg ), this );
				if (victim.sprite != null) victim.sprite.flash();
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
				PixelScene.shake( 2, 0.3f );
				hurtHero( victim, 150, "charge_kill" );
				if (victim.isAlive()){
					Ballistica knock = new Ballistica( victim.pos, victim.pos + (victim.pos - pos), Ballistica.MAGIC_BOLT );
					WandOfBlastWave.throwChar( victim, knock, 2, false, true, this );
				}
			} else if (victim.sprite != null){
				victim.sprite.showStatus( CharSprite.NEUTRAL, victim.defenseVerb() );
			}
		} else if (hitWall && Dungeon.level.map[coll] == Terrain.REGION_DECO){
			//고철 더미에 박힘: 더미가 터지며 파편이 사방으로
			GnollEmpireBossLevel a = arena();
			if (a != null) a.clearHeap( coll );
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.2f );
			PixelScene.shake( 2, 0.5f );
			for (int n : PathFinder.NEIGHBOURS9){
				int s = coll + n;
				if (Dungeon.level.heroFOV[s]) CellEmitter.get( s ).burst( SparkParticle.FACTORY, 4 );
				Char ch = Actor.findChar( s );
				if (!foe( ch )) continue;
				ch.damage( Random.NormalIntRange( 6, 12 ), new GnollGeomancer.Boulder() );
				hurtHero( ch, 50, "shrapnel_kill" );
			}
			if (!fissureWarned && Dungeon.level.heroFOV[coll]) GLog.w( Messages.get( this, "shrapnel_warn" ) );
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
			Buff.prolong( this, Paralysis.class, 2f );
			if (sprite != null) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "stunned" ) );
		}
	}

	// ── 대지 가르기 (흙점쟁이 낙석의 변형) ──

	private boolean aimFissure( Char target ){
		ArrayList<Integer> cells = new ArrayList<>();
		addFissureLine( cells, target.pos );
		if (cells.isEmpty()) return false;
		if (stronger()){
			//부채꼴로 두 갈래 더
			int w = Dungeon.level.width();
			int dx = target.pos % w - pos % w, dy = target.pos / w - pos / w;
			int px = -Integer.signum( dy ), py = Integer.signum( dx );
			for (int s = -1; s <= 1; s += 2){
				int side = target.pos + (px * 2 * s) + (py * 2 * s) * w;
				if (side >= 0 && side < Dungeon.level.length()) addFissureLine( cells, side );
			}
		}
		fissure = new int[cells.size()];
		for (int i = 0; i < fissure.length; i++){
			fissure[i] = cells.get( i );
			GameScene.targetedCell( fissure[i], 1f );
			if (Dungeon.level.heroFOV[fissure[i]]) CellEmitter.get( fissure[i] ).burst( Speck.factory( Speck.DUST ), 2 );
		}
		if (sprite != null){
			sprite.turnTo( pos, target.pos );
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "fissure" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).rev();
		}
		if (!fissureWarned && Dungeon.level.heroFOV[pos]){
			fissureWarned = true;
			GLog.w( Messages.get( this, "fissure_warn" ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.6f, 0.8f );
		Dungeon.hero.interrupt();
		spend( 1f );
		return true;
	}

	private void addFissureLine( ArrayList<Integer> cells, int toward ){
		Ballistica b = new Ballistica( pos, toward, Ballistica.WONT_STOP );
		int n = 0;
		for (int c : b.subPath( 1, Math.min( b.path.size() - 1, 12 ) )){
			if (Dungeon.level.solid[c] || (arena() != null && !arena().inArena( c ))) break;
			if (!cells.contains( c )) cells.add( c );
			if (++n >= 7) break;
		}
	}

	private boolean doFissure(){
		final int[] cells = fissure;
		fissure = null;
		fissureCD = finalStand ? 5 : 6;
		spend( attackDelay() );

		PixelScene.shake( 2, 0.6f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).spin();
		GnollEmpireBossLevel a = arena();
		for (int c : cells){
			if (Dungeon.level.heroFOV[c]){
				CellEmitter.get( c ).start( Speck.factory( Speck.ROCK ), 0.07f, 4 );
			}
			Char ch = Actor.findChar( c );
			if (foe( ch )){
				int dmg = stronger() ? Random.NormalIntRange( 12, 20 ) : Random.NormalIntRange( 10, 18 );
				ch.damage( dmg, new GnollGeomancer.Boulder() );
				hurtHero( ch, 100, "fissure_kill" );
				if (ch.isAlive() && ch.buff( Paralysis.class ) == null) Buff.prolong( ch, Paralysis.class, 1f );
			} else if (ch == null && a != null && Random.Int( 5 ) == 0 && a.canPlaceHeap( c )){
				a.placeHeap( c );
			}
		}
		return true;
	}

	// ── 드릴 회오리: 둘레 8칸 ──

	private void aimWhirl(){
		whirlAimed = true;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (!Dungeon.level.solid[c]) GameScene.targetedCell( c, 1f );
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
		whirlCD = finalStand ? 5 : 7;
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
				int dmg = Random.NormalIntRange( 14, 24 ) - ch.drRoll();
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
			if (!Dungeon.level.solid[c]) GameScene.targetedCell( c, 1f );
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
		spend( 1f );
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
			int dmg = stronger() ? Random.NormalIntRange( 18, 28 ) : Random.NormalIntRange( 16, 26 );
			ch.damage( dmg, this );
			if (ch.sprite != null) ch.sprite.flash();
			hurtHero( ch, 150, "slam_kill" );
			if (ch.isAlive()){
				Ballistica knock = new Ballistica( ch.pos, ch.pos + (ch.pos - pos), Ballistica.MAGIC_BOLT );
				WandOfBlastWave.throwChar( ch, knock, 2, false, true, this );
			}
		}
		return true;
	}

	// ── 뛰어내리기: 방진이 끝나면 영웅이 있던 자리로 ──

	private void aimLeap( Char target ){
		leapAim = target.pos;
		for (int n : PathFinder.NEIGHBOURS9){
			int c = leapAim + n;
			if (!Dungeon.level.solid[c]) GameScene.targetedCell( c, 1f );
		}
		if (sprite != null){
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "leap" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).roar();
		}
		Dungeon.hero.interrupt();
		spend( 1f );
	}

	private boolean leap(){
		final int aim = leapAim;
		leapAim = -1;
		onThrone = false;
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
			ch.damage( Random.NormalIntRange( 12, 20 ), this );
			hurtHero( ch, 100, "leap_kill" );
		}
	}

	// ── 창병 방진 (전환 구간) ──

	@Override
	public void damage( int dmg, Object src ) {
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

		int threshold = stronger() ? HT / 4 * (3 - wallsDone) : HT / 3 * (2 - wallsDone);
		if (HP <= threshold && threshold > 0){
			HP = threshold;
			startWall();
		}
	}

	@Override
	public boolean isAlive() {
		return super.isAlive() || wallsDone < totalWalls();
	}

	@Override
	public boolean isInvulnerable( Class effect ) {
		return walling || super.isInvulnerable( effect );
	}

	private void startWall(){
		wallsDone++;
		walling = true;
		throwFrom = throwTo = null;
		lanes = laneEnds = null;
		chargeAim = -1;
		fissure = null;
		whirlAimed = false;
		leapAim = -1;
		laneCD = 4;
		marchTicks = 0;

		//왕좌로 물러남
		GnollEmpireBossLevel a = arena();
		if (a != null && !onThrone){
			int throne = a.throneCell();
			int to = throne;
			if (Actor.findChar( to ) != null && Actor.findChar( to ) != this){
				to = -1;
				for (int n : PathFinder.NEIGHBOURS8){
					int c = throne + n;
					if (Dungeon.level.passable[c] && Actor.findChar( c ) == null && c / Dungeon.level.width() <= GnollEmpireBossLevel.ARENA_T + 1){
						to = c;
						break;
					}
				}
			}
			if (to != -1){
				final int from = pos;
				pos = to;
				Dungeon.level.occupyCell( this );
				if (sprite != null) sprite.jump( from, to, 24, 0.4f, null );
			}
		}
		onThrone = true;

		//줄 짜기: 첫 방진은 아래에서 위로(왕좌 쪽으로 몰아붙임), 그다음은 위에서 아래로, 마지막은 위아래에서 동시에
		boolean last = wallsDone >= totalWalls();
		wallRow[0] = wallRow[1] = -1;
		wallDir[0] = wallDir[1] = 0;
		ArrayList<Integer> usedGaps = new ArrayList<>();
		if (last){
			spawnWall( 0, GnollEmpireBossLevel.ARENA_T + 2, 1, usedGaps );
			spawnWall( 1, GnollEmpireBossLevel.ARENA_B, -1, usedGaps );
		} else if (wallsDone == 1){
			spawnWall( 0, GnollEmpireBossLevel.ARENA_B, -1, usedGaps );
		} else {
			spawnWall( 0, GnollEmpireBossLevel.ARENA_T + 2, 1, usedGaps );
		}

		yell( Messages.get( this, last ? "wall_last" : "wall" ) );
		if (sprite != null){
			sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "invulnerable" ) );
			if (sprite instanceof GnollWarlordSprite) ((GnollWarlordSprite) sprite).roar();
		}
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 0.8f );
		if (!wallWarned){
			wallWarned = true;
			GLog.w( Messages.get( this, "wall_hint" ) );
		}
		spend( 1f );
	}

	private void spawnWall( int idx, int row, int dir, ArrayList<Integer> usedGaps ){
		int L = GnollEmpireBossLevel.ARENA_L, R = GnollEmpireBossLevel.ARENA_R;
		int w = Dungeon.level.width();
		//틈 두 칸: 서로 6칸 넘게 떨어지고, 다른 줄의 틈과 겹치지 않게
		ArrayList<Integer> gaps = new ArrayList<>();
		int tries = 50;
		while (gaps.size() < 2 && tries-- > 0){
			int g = Random.IntRange( L + 1, R - 1 );
			boolean ok = !usedGaps.contains( g );
			for (int o : gaps) if (Math.abs( o - g ) < 6) ok = false;
			for (int o : usedGaps) if (Math.abs( o - g ) < 3) ok = false;
			if (ok) gaps.add( g );
		}
		usedGaps.addAll( gaps );

		wallRow[idx] = row;
		wallDir[idx] = dir;
		boolean shown = false;
		for (int x = L; x <= R; x++){
			if (gaps.contains( x )) continue;
			int c = x + row * w;
			if (Dungeon.level.solid[c] || Actor.findChar( c ) != null) continue;
			GnollPhalanx p = new GnollPhalanx();
			p.wall = idx;
			p.pos = c;
			GameScene.add( p );
			Dungeon.level.occupyCell( p );
			if (Dungeon.level.heroFOV[c]){
				CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 4 );
				shown = true;
			}
		}
		if (shown) Sample.INSTANCE.play( Assets.Sounds.TRAMPLE, 1f, 0.8f );
		markWall( idx );
	}

	private ArrayList<GnollPhalanx> phalanx( int idx ){
		ArrayList<GnollPhalanx> out = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs){
			if (m instanceof GnollPhalanx && m.isAlive() && (idx < 0 || ((GnollPhalanx) m).wall == idx)) out.add( (GnollPhalanx) m );
		}
		return out;
	}

	private void markWall( int idx ){
		int w = Dungeon.level.width();
		for (GnollPhalanx p : phalanx( idx )){
			int c = p.pos + wallDir[idx] * w;
			int y = c / w;
			if (y >= GnollEmpireBossLevel.ARENA_T && y <= GnollEmpireBossLevel.ARENA_B && !Dungeon.level.solid[c]){
				GameScene.targetedCell( c, 1f );
			}
		}
	}

	//전투 시계에서 매 턴: 방진이 한 줄씩 전진
	private void marchTick(){
		marchTicks++;
		int w = Dungeon.level.width();

		for (int idx = 0; idx < 2; idx++){
			if (wallDir[idx] == 0) continue;
			int next = wallRow[idx] + wallDir[idx];
			ArrayList<GnollPhalanx> line = phalanx( idx );
			if (line.isEmpty() || next < GnollEmpireBossLevel.ARENA_T || next > GnollEmpireBossLevel.ARENA_B){
				dissolveWall( idx );
				continue;
			}
			//위아래 방진이 맞닿으면 함께 흩어짐
			int other = 1 - idx;
			if (wallDir[other] != 0 && Math.abs( wallRow[other] - next ) <= 1){
				dissolveWall( idx );
				dissolveWall( other );
				continue;
			}
			for (GnollPhalanx p : line){
				stepPhalanx( p, wallDir[idx] );
			}
			wallRow[idx] = next;
		}
		for (int idx = 0; idx < 2; idx++){
			if (wallDir[idx] != 0) markWall( idx );
		}

		if ((wallDir[0] == 0 && wallDir[1] == 0) || marchTicks > 30){
			endWalls();
		}
	}

	private void stepPhalanx( GnollPhalanx p, int dir ){
		int w = Dungeon.level.width();
		int to = p.pos + dir * w;
		Char occ = Actor.findChar( to );
		GnollEmpireBossLevel a = arena();

		if (occ != null){
			if (occ instanceof GnollPhalanx || occ == this || Char.hasProp( occ, Property.IMMOVABLE )) return;
			//앞을 막은 이를 밀어내며 찌름
			int push = to + dir * w;
			boolean canPush = push >= 0 && push < Dungeon.level.length() && Dungeon.level.passable[push]
					&& !Dungeon.level.solid[push] && Actor.findChar( push ) == null
					&& (a == null || a.inArena( push ));
			if (canPush){
				Actor.add( new Pushing( occ, to, push ) );
				occ.pos = push;
				Dungeon.level.occupyCell( occ );
				if (foe( occ )){
					int dmg = stronger() ? Random.NormalIntRange( 8, 12 ) : Random.NormalIntRange( 6, 10 );
					occ.damage( dmg, p );
					hurtHero( occ, 50, "wall_kill" );
				}
				if (occ == Dungeon.hero){
					Dungeon.hero.interrupt();
					Dungeon.observe();
				}
				p.sprite.attack( to );
			} else {
				//밀 곳이 없으면 짓누름 (방진은 그 자리에 멈춤)
				if (foe( occ )){
					int dmg = stronger() ? Random.NormalIntRange( 14, 20 ) : Random.NormalIntRange( 12, 18 );
					occ.damage( dmg, p );
					if (occ.isAlive() && occ.buff( Paralysis.class ) == null) Buff.prolong( occ, Paralysis.class, 1f );
					if (occ.sprite != null) occ.sprite.flash();
					Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
					hurtHero( occ, 100, "wall_kill" );
				}
				if (p.sprite != null) p.sprite.attack( to );
				return;
			}
		} else if (Dungeon.level.solid[to]){
			if (Dungeon.level.map[to] == Terrain.REGION_DECO && a != null){
				a.clearHeap( to ); //고철 더미는 밀어 부숨
			} else {
				//화로 같은 걸림돌은 타 넘음
				int over = to + dir * w;
				if (over >= 0 && over < Dungeon.level.length() && !Dungeon.level.solid[over]
						&& Actor.findChar( over ) == null && (a == null || a.inArena( over ))){
					int from = p.pos;
					p.pos = over;
					Dungeon.level.occupyCell( p );
					if (p.sprite != null) p.sprite.jump( from, over, 8, 0.2f, null );
				}
				return;
			}
		}

		int from = p.pos;
		p.pos = to;
		Dungeon.level.occupyCell( p );
		if (p.sprite != null) p.sprite.move( from, to );
	}

	private void dissolveWall( int idx ){
		for (GnollPhalanx p : phalanx( idx )) p.disperse();
		wallDir[idx] = 0;
		wallRow[idx] = -1;
	}

	private void endWalls(){
		dissolveWall( 0 );
		dissolveWall( 1 );
		for (GnollPhalanx p : phalanx( -1 )) p.disperse();
		walling = false;
		marchTicks = 0;
		chargeCD = 2;
		fissureCD = 3;
		throwCD = 3;
		laneCD = 6;

		if (wallsDone >= totalWalls()) startFinalStand();
		else yell( Messages.get( this, "wall_end" ) );

		//왕좌에서 뛰어내려 영웅을 덮침
		if (Dungeon.hero.isAlive()){
			aimLeap( Dungeon.hero );
		} else {
			onThrone = false;
		}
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

		if (walling){
			marchTick();
			return;
		}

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
		if (walling) desc += "\n\n" + Messages.get( this, "desc_wall" );
		else if (finalStand) desc += "\n\n" + Messages.get( this, "desc_final" );
		else if (onThrone) desc += "\n\n" + Messages.get( this, "desc_throne" );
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
	private static final String WALLS = "walls_done";
	private static final String WALLING = "walling";
	private static final String FINAL = "final_stand";
	private static final String CDS = "cooldowns";
	private static final String ADJ = "adjacent_turns";
	private static final String T_FROM = "throw_from";
	private static final String T_TO = "throw_to";
	private static final String LANES = "lanes";
	private static final String LANE_ENDS = "lane_ends";
	private static final String CHG_AIM = "charge_aim";
	private static final String FISSURE = "fissure";
	private static final String WHIRL_AIM = "whirl_aim";
	private static final String LEAP = "leap_aim";
	private static final String W_ROW = "wall_row";
	private static final String W_DIR = "wall_dir";
	private static final String MARCH = "march_ticks";
	private static final String RAGE = "rage";
	private static final String SLAM = "slam_aimed";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( AWAKE, awake );
		bundle.put( THRONE, onThrone );
		bundle.put( WALLS, wallsDone );
		bundle.put( WALLING, walling );
		bundle.put( FINAL, finalStand );
		bundle.put( CDS, new int[]{ throwCD, laneCD, chargeCD, fissureCD, whirlCD } );
		bundle.put( ADJ, adjacentTurns );
		if (throwFrom != null){
			bundle.put( T_FROM, throwFrom );
			bundle.put( T_TO, throwTo );
		}
		if (lanes != null){
			bundle.put( LANES, lanes );
			bundle.put( LANE_ENDS, laneEnds );
		}
		bundle.put( CHG_AIM, chargeAim );
		if (fissure != null) bundle.put( FISSURE, fissure );
		bundle.put( WHIRL_AIM, whirlAimed );
		bundle.put( LEAP, leapAim );
		bundle.put( W_ROW, wallRow );
		bundle.put( W_DIR, wallDir );
		bundle.put( MARCH, marchTicks );
		bundle.put( RAGE, rage );
		bundle.put( SLAM, slamAimed );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		awake = bundle.getBoolean( AWAKE );
		onThrone = !bundle.contains( THRONE ) || bundle.getBoolean( THRONE );
		wallsDone = bundle.getInt( WALLS );
		walling = bundle.getBoolean( WALLING );
		finalStand = bundle.getBoolean( FINAL );
		if (bundle.contains( CDS )){
			int[] c = bundle.getIntArray( CDS );
			throwCD = c[0]; laneCD = c[1]; chargeCD = c[2]; fissureCD = c[3]; whirlCD = c[4];
		}
		adjacentTurns = bundle.getInt( ADJ );
		if (bundle.contains( T_FROM )){
			throwFrom = bundle.getIntArray( T_FROM );
			throwTo = bundle.getIntArray( T_TO );
		}
		if (bundle.contains( LANES )){
			lanes = bundle.getIntArray( LANES );
			laneEnds = bundle.getIntArray( LANE_ENDS );
		}
		chargeAim = bundle.contains( CHG_AIM ) ? bundle.getInt( CHG_AIM ) : -1;
		fissure = bundle.contains( FISSURE ) ? bundle.getIntArray( FISSURE ) : null;
		whirlAimed = bundle.getBoolean( WHIRL_AIM );
		leapAim = bundle.contains( LEAP ) ? bundle.getInt( LEAP ) : -1;
		if (bundle.contains( W_ROW )){
			wallRow = bundle.getIntArray( W_ROW );
			wallDir = bundle.getIntArray( W_DIR );
		}
		marchTicks = bundle.getInt( MARCH );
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
