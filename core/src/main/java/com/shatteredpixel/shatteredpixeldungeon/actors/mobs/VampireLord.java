/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 흡혈귀의 성 보스: 흡혈 군주 (15층 옥좌실 25x15). 체력·전리품·보스 점수는 DM-300과 같음
 *  빛 규칙: 화로·달빛 칸에서는 어둠 속 회복과 흡혈이 막히고, 빛 속에서 받는 피해가 25% 늘어남
 *  1단계: 근접 흡혈, 세 갈래 피의 화살, 박쥐 떼 돌진(영웅을 꿰뚫는 직선 예고, 어두운 칸에서 맞힌 만큼 흡혈,
 *         밝은 칸을 가로지르면 박쥐가 타서 군주가 다침)
 *  전환 '그림자 군단' (66%, 도전 75·50%): 똑같은 그림자 셋(도전 다섯)과 흩어짐. 화로가 모두 꺼짐
 *         가짜는 한 대에 흩어지고 빛에 들어서면 타 사라짐. 진짜는 빛 속에서만 다침 → 빛 속에서 맞히면 붙들림(2턴)
 *  2단계: 피의 사슬, 박쥐 떼 돌진, 곁의 화로를 끔, 가끔 그림자 미끼와 자리를 바꿈
 *  전환 '핏빛 달' (33%, 도전 25%): 관 속으로 숨어 무적. 화로 3개(도전 4개)를 켜면 끌려 나옴. 창의 혈광이 옆으로 쓸기 시작
 *  3단계: 혈광 쓸기(창 네 줄기가 한 칸씩 옆으로, 1턴 예고, 도전은 양쪽으로), 화로가 하나씩 꺼짐, 어둠 속 회복 2배
 *  영웅이 뱀파이어면 등장·패배 대사만 다름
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.NightBlood;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LloydsBeacon;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.MetalShard;
import com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle;
import com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastleBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.VampireCastleSprites;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class VampireLord extends Mob {

	{
		spriteClass = VampireCastleSprites.VampireLord.class;

		HP = HT = Dungeon.isChallenged( Challenges.STRONGER_BOSSES ) ? 400 : 300;
		EXP = 30;
		defenseSkill = 15;

		properties.add( Property.BOSS );
		properties.add( Property.UNDEAD );

		state = PASSIVE; //옥좌에서 기다림
	}

	public boolean awake = false;
	public int shiftsDone = 0;        //전환 횟수
	public boolean legion = false;    //그림자 군단
	public boolean misted = false;    //핏빛 달 의식 (관 속)
	public boolean moonPhase = false; //3단계 핏빛 달

	private int boltCD = 2;
	private int dashCD = 4;
	private int chainCD = 4;
	private int decoyCD = 10;
	private int legionTicks = 0;
	private int moonTimer = 6;

	private int[] dash = null;        //예고한 박쥐 떼 돌진 길 (마지막 칸이 내려앉는 곳)

	//핏빛 달 혈광 쓸기
	private int sweepTimer = 3;
	private int sweepStep = 0;
	private int sweepDir = 1;
	private int[] sweepCols = null;

	private boolean dashWarned, legionWarned, sweepWarned, shadeWarned;

	private static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	public int totalShifts(){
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

	public int phase(){
		if (moonPhase) return 3;
		return shiftsDone == 0 ? 1 : 2;
	}

	private boolean vampireHero(){
		return Dungeon.hero != null && Dungeon.hero.heroClass == HeroClass.VAMPIRE;
	}

	private VampireCastleBossLevel hall(){
		return Dungeon.level instanceof VampireCastleBossLevel ? (VampireCastleBossLevel) Dungeon.level : null;
	}

	private boolean foe( Char ch ){
		return ch != null && ch != this && ch.isAlive() && ch.alignment != alignment && !(ch instanceof VampireShade)
				&& !(ch instanceof CastleLight);
	}

	private void hurtHero( Char ch, String killKey ){
		if (ch != Dungeon.hero) return;
		Statistics.qualifiedForBossChallengeBadge = false;
		Statistics.bossScores[2] -= 100;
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
		NightBlood.grant( this );
		Buff.affect( this, MoonClock.class );
		notice();
		if (hall() != null) hall().onFightStart();
	}

	@Override
	public void notice() {
		super.notice();
		if (!BossHealthBar.isAssigned()){
			BossHealthBar.assignBoss( this );
			yell( Messages.get( this, vampireHero() ? "notice_vampire" : "notice" ) );
			for (Char ch : Actor.chars()){
				if (ch instanceof DriedRose.GhostHero){
					((DriedRose.GhostHero) ch).sayBoss();
				}
			}
		}
	}

	// ── 행동 ──

	@Override
	protected boolean act() {
		if (!awake){
			spend( TICK );
			return true;
		}
		if (misted){
			//관 속에서 의식 중
			spend( TICK );
			return true;
		}
		if (paralysed > 0){
			return super.act();
		}

		if (dash != null) return doDash();

		if (boltCD > 0) boltCD--;
		if (dashCD > 0) dashCD--;
		if (chainCD > 0) chainCD--;
		if (decoyCD > 0) decoyCD--;

		//그림자 군단 동안에는 그림자들과 똑같이 쫓아오기만 함
		if (!legion && state == HUNTING && enemy != null && enemy.isAlive()){
			boolean adjacent = Dungeon.level.adjacent( pos, enemy.pos );
			int dist = Dungeon.level.distance( pos, enemy.pos );
			boolean los = new Ballistica( pos, enemy.pos, Ballistica.MAGIC_BOLT ).collisionPos == enemy.pos;

			//2단계부터: 곁의 화로를 끔 (영웅과 붙어 있지 않을 때)
			if (phase() >= 2 && !adjacent && Random.Int( 3 ) == 0){
				for (Mob m : Dungeon.level.mobs){
					if (m instanceof CastleLight && !(m instanceof Chandelier) && ((CastleLight) m).lit
							&& !((CastleLight) m).permanent && Dungeon.level.adjacent( pos, m.pos )){
						if (sprite != null) sprite.turnTo( pos, m.pos );
						((CastleLight) m).snuff( this );
						spend( TICK );
						return true;
					}
				}
			}

			//2단계부터: 피의 사슬 (밝은 칸에 들어서면 끊김)
			if (phase() >= 2 && chainCD <= 0 && los && enemy == Dungeon.hero && dist <= 4
					&& !VampireCastle.isLit( enemy.pos ) && enemy.buff( BloodChain.class ) == null){
				chainCD = moonPhase ? 10 : 8;
				BloodChain c = Buff.affect( enemy, BloodChain.class );
				c.lord = id();
				c.left = 6;
				tether( enemy );
				if (Dungeon.level.heroFOV[pos]) Sample.INSTANCE.play( Assets.Sounds.CHAINS );
				GLog.w( Messages.get( this, "chain" ) );
				spend( TICK );
				return true;
			}

			//박쥐 떼 돌진
			if (dashCD <= 0 && dist >= 2 && dist <= 7 && aimDash( enemy )) return true;

			//2단계: 그림자 미끼
			if (phase() == 2 && decoyCD <= 0){
				spawnShades( stronger() ? 3 : 2, true );
				decoyCD = stronger() ? 10 : 12;
				spend( TICK );
				return true;
			}

			//세 갈래 피의 화살
			if (!adjacent && los && boltCD <= 0){
				boltCD = 4;
				return volley( enemy );
			}
		}

		return super.act();
	}

	// ── 세 갈래 피의 화살 ──

	private boolean volley( Char target ){
		int w = Dungeon.level.width();
		int dx = Integer.signum( target.pos % w - pos % w );
		int dy = Integer.signum( target.pos / w - pos / w );
		ArrayList<Integer> aims = new ArrayList<>();
		aims.add( target.pos );
		int[] sides = { target.pos + (-dy) + dx * w, target.pos + dy - dx * w };
		for (int s : sides){
			if (s >= 0 && s < Dungeon.level.length() && !Dungeon.level.solid[s] && s != pos && !aims.contains( s )) aims.add( s );
		}

		spend( TICK );
		if (sprite != null && (sprite.visible || target.sprite.visible)){
			sprite.turnTo( pos, target.pos );
			if (sprite instanceof VampireCastleSprites.VampireLord) ((VampireCastleSprites.VampireLord) sprite).cast( target.pos );
			Sample.INSTANCE.play( Assets.Sounds.ZAP );
			final int[] left = { aims.size() };
			for (int a : aims){
				final int land = new Ballistica( pos, a, Ballistica.MAGIC_BOLT ).collisionPos;
				((VampireCastleSprites.VampireLord) sprite).bolt( land, new Callback() {
					@Override
					public void call() {
						boltHit( land );
						if (--left[0] == 0) next();
					}
				} );
			}
			return false;
		} else {
			for (int a : aims){
				boltHit( new Ballistica( pos, a, Ballistica.MAGIC_BOLT ).collisionPos );
			}
			return true;
		}
	}

	private void boltHit( int cell ){
		Char ch = Actor.findChar( cell );
		if (!foe( ch )) return;
		if (hit( this, ch, true )){
			int dmg = Random.NormalIntRange( 5, 10 );
			ch.damage( dmg, this );
			if (ch.sprite != null && ch.sprite.visible) ch.sprite.emitter().burst( BloodParticle.BURST, 6 );
			hurtHero( ch, "bolt_kill" );
		} else if (ch.sprite != null){
			ch.sprite.showStatus( CharSprite.NEUTRAL, ch.defenseVerb() );
		}
	}

	public void tether( Char ch ){
		if (sprite != null && ch.sprite != null && sprite.parent != null && (sprite.visible || ch.sprite.visible)){
			Beam beam = new Beam.LightRay( sprite.center(), ch.sprite.center() );
			beam.hardlight( 0.9f, 0.1f, 0.15f );
			sprite.parent.add( beam );
		}
	}

	@Override
	public int attackProc( Char enemy, int damage ) {
		damage = super.attackProc( enemy, damage );
		//근접 흡혈 (어둠 속에서만)
		if (!VampireCastle.isLit( pos )){
			int reg = Math.min( VampireCastle.enemyDrain( damage / 2 ), HT - HP );
			if (reg > 0){
				HP += reg;
				if (sprite != null) sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( reg ), FloatingText.HEALING );
			}
		}
		return damage;
	}

	// ── 박쥐 떼 돌진: 영웅을 꿰뚫는 직선 ──

	private boolean aimDash( Char target ){
		Ballistica b = new Ballistica( pos, target.pos, Ballistica.STOP_SOLID );
		ArrayList<Integer> path = new ArrayList<>();
		int end = -1;
		boolean passedTarget = false;
		for (int c : b.subPath( 1, Math.min( b.dist, 8 ) )){
			if (Dungeon.level.solid[c]) break;
			path.add( c );
			if (c == target.pos) passedTarget = true;
			if (passedTarget && Actor.findChar( c ) == null && Dungeon.level.passable[c]) end = c;
		}
		if (end == -1) return false;
		while (path.get( path.size() - 1 ) != end) path.remove( path.size() - 1 );

		dash = new int[path.size()];
		for (int i = 0; i < dash.length; i++){
			dash[i] = path.get( i );
			GameScene.targetedCell( dash[i], 1f );
		}
		if (sprite != null){
			sprite.turnTo( pos, target.pos );
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "dash" ) );
			sprite.emitter().burst( ShadowParticle.CURSE, 8 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GHOST, 0.8f, 1.3f );
		if (!dashWarned && Dungeon.level.heroFOV[pos]){
			dashWarned = true;
			GLog.w( Messages.get( this, "dash_warn" ) );
		}
		Dungeon.hero.interrupt();
		spend( 1f );
		return true;
	}

	private boolean doDash(){
		final int[] path = dash;
		dash = null;
		dashCD = moonPhase ? 4 : (shiftsDone >= 1 ? 6 : 5);
		spend( TICK );

		final int end = path[path.length - 1];
		if (Actor.findChar( end ) != null || Dungeon.level.solid[end]){
			return true; //내려앉을 곳이 막혔으면 흩어지지 않음
		}
		final int from = pos;
		if (sprite != null && (sprite.visible || Dungeon.level.heroFOV[end])){
			for (int c : path){
				if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).burst( ShadowParticle.UP, 4 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GHOST );
			sprite.jump( from, end, 0, 0.04f * path.length, new Callback() {
				@Override
				public void call() {
					dashLands( path );
					next();
				}
			} );
			return false;
		}
		dashLands( path );
		return true;
	}

	private void dashLands( int[] path ){
		int end = path[path.length - 1];
		pos = end;
		if (sprite != null) sprite.place( end );
		Dungeon.level.occupyCell( this );

		int litCrossed = 0;
		int drained = 0;
		for (int c : path){
			if (VampireCastle.isLit( c )) litCrossed++;
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			int dmg = stronger() ? Random.NormalIntRange( 10, 18 ) : Random.NormalIntRange( 8, 16 );
			ch.damage( dmg, this );
			if (ch.sprite != null) ch.sprite.emitter().burst( BloodParticle.BURST, 6 );
			if (stronger() && ch.isAlive()) Buff.affect( ch, Bleeding.class ).set( 3 );
			if (!VampireCastle.isLit( c )) drained += dmg / 2;
			hurtHero( ch, "dash_kill" );
		}
		int heal = Math.min( VampireCastle.enemyDrain( drained ), HT - HP );
		if (heal > 0){
			HP += heal;
			if (sprite != null) sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
		}
		//빛을 가로지른 박쥐는 타 버림
		if (litCrossed > 0 && !legion){
			if (sprite != null){
				sprite.showStatus( CharSprite.NEGATIVE, Messages.get( this, "burned" ) );
				sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 6 );
			}
			damage( 6 * litCrossed, new LightBurn() );
		}
	}

	public static class LightBurn {}

	// ── 피해와 전환 ──

	@Override
	public void damage( int dmg, Object src ) {
		if (!awake) awaken();
		if (!BossHealthBar.isAssigned()) notice();

		//빛 속에서는 25% 더 아픔
		boolean lit = VampireCastle.isLit( pos );
		if (lit && !misted && dmg > 0) dmg = Math.round( dmg * 1.25f );

		int preHP = HP;
		super.damage( dmg, src );
		if (isInvulnerable( src.getClass() )) return;

		int dmgTaken = preHP - HP;
		if (dmgTaken > 0){
			LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
			if (lock != null && !isImmune( src.getClass() )){
				if (stronger()) lock.addTime( dmgTaken / 2f );
				else            lock.addTime( dmgTaken );
			}
			//그림자 군단: 빛 속의 진짜가 맞으면 붙들림
			if (legion){
				endLegion( true );
				return;
			}
		}

		int threshold = stronger() ? HT / 4 * (3 - shiftsDone) : HT / 3 * (2 - shiftsDone);
		if (HP <= threshold && threshold > 0){
			HP = threshold;
			shift();
		}
	}

	@Override
	public boolean isAlive() {
		return super.isAlive() || shiftsDone < totalShifts();
	}

	@Override
	public boolean isInvulnerable( Class effect ) {
		if (misted) return true;
		if (legion && !VampireCastle.isLit( pos )) return true;
		return super.isInvulnerable( effect );
	}

	private void shift(){
		shiftsDone++;
		dash = null;
		for (BloodChain c : Dungeon.hero.buffs( BloodChain.class )) c.detach();
		if (shiftsDone >= totalShifts()) startBloodMoon();
		else startLegion();
	}

	private void snuffAll(){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m instanceof CastleLight && !(m instanceof Chandelier)) ((CastleLight) m).snuff( null );
		}
	}

	// ── 그림자 군단 ──

	private ArrayList<Integer> darkCells( int near, int minDist, int maxDist ){
		ArrayList<Integer> out = new ArrayList<>();
		VampireCastleBossLevel h = hall();
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (!Dungeon.level.passable[i] || Dungeon.level.solid[i] || Actor.findChar( i ) != null) continue;
			if (h != null && !h.inArena( i )) continue;
			if (VampireCastle.isLit( i )) continue;
			int d = Dungeon.level.distance( i, near );
			if (d < minDist || d > maxDist) continue;
			out.add( i );
		}
		Random.shuffle( out );
		return out;
	}

	private void blinkTo( int cell ){
		if (sprite != null && Dungeon.level.heroFOV[pos]) CellEmitter.get( pos ).burst( ShadowParticle.CURSE, 10 );
		pos = cell;
		if (sprite != null) sprite.place( cell );
		Dungeon.level.occupyCell( this );
		if (sprite != null && Dungeon.level.heroFOV[cell]) CellEmitter.get( cell ).burst( ShadowParticle.UP, 8 );
	}

	private void spawnShades( int count, boolean shuffleSelf ){
		ArrayList<Integer> cells = shuffleSelf ? darkCells( pos, 1, 3 ) : darkCells( Dungeon.hero.pos, 3, 99 );
		if (cells.isEmpty()) return;
		ArrayList<VampireShade> made = new ArrayList<>();
		for (int i = 0; i < count && i < cells.size(); i++){
			VampireShade s = new VampireShade();
			s.HT = HT;
			s.HP = HP;
			s.pos = cells.get( i );
			GameScene.add( s );
			Dungeon.level.occupyCell( s );
			if (Dungeon.level.heroFOV[s.pos]) CellEmitter.get( s.pos ).burst( ShadowParticle.UP, 8 );
			made.add( s );
		}
		//진짜도 그림자 사이에 섞임
		if (shuffleSelf && !made.isEmpty()){
			VampireShade swap = Random.element( made );
			int a = pos, b = swap.pos;
			swap.pos = a;
			if (swap.sprite != null) swap.sprite.place( a );
			pos = b;
			if (sprite != null) sprite.place( b );
			Dungeon.level.occupyCell( swap );
			Dungeon.level.occupyCell( this );
		}
		Sample.INSTANCE.play( Assets.Sounds.GHOST );
		if (!shadeWarned){
			shadeWarned = true;
			GLog.w( Messages.get( this, "shade_hint" ) );
		}
	}

	private void clearShades(){
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m instanceof VampireShade) ((VampireShade) m).vanish();
		}
	}

	private void startLegion(){
		legion = true;
		legionTicks = 0;
		snuffAll();

		ArrayList<Integer> cells = darkCells( Dungeon.hero.pos, 3, 99 );
		if (!cells.isEmpty()) blinkTo( cells.get( 0 ) );
		spawnShades( stronger() ? 5 : 3, false );

		yell( Messages.get( this, "legion" ) );
		if (sprite != null) sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "shadowed" ) );
		Sample.INSTANCE.play( Assets.Sounds.GHOST, 1f, 0.7f );
		if (!legionWarned){
			legionWarned = true;
			GLog.w( Messages.get( this, "legion_hint" ) );
		}
		spend( TICK );
	}

	private void endLegion( boolean caught ){
		legion = false;
		legionTicks = 0;
		clearShades();
		boltCD = 2;
		dashCD = 3;
		chainCD = 2;
		decoyCD = 12;
		if (caught){
			Buff.prolong( this, Paralysis.class, 2f );
			if (sprite != null) CellEmitter.get( pos ).burst( Speck.factory( Speck.LIGHT ), 8 );
			yell( Messages.get( this, "caught" ) );
		} else {
			yell( Messages.get( this, "legion_end" ) );
		}
	}

	// ── 핏빛 달 의식 ──

	private void startBloodMoon(){
		misted = true;
		if (legion){
			legion = false;
			clearShades();
		}

		VampireCastleBossLevel lvl = hall();
		int home = lvl != null ? lvl.coffinCell() : pos;
		if (Actor.findChar( home ) != null && Actor.findChar( home ) != this){
			for (int n : PathFinder.NEIGHBOURS8){
				if (Dungeon.level.passable[home + n] && Actor.findChar( home + n ) == null){
					home = home + n;
					break;
				}
			}
		}
		if (Dungeon.level.heroFOV[pos]) CellEmitter.get( pos ).burst( Speck.factory( Speck.SMOKE ), 10 );
		if (Actor.findChar( home ) == null || Actor.findChar( home ) == this){
			pos = home;
			if (sprite != null) sprite.place( pos );
			Dungeon.level.occupyCell( this );
		}
		CellEmitter.get( pos ).burst( ShadowParticle.CURSE, 12 );
		if (sprite instanceof VampireCastleSprites.VampireLord) ((VampireCastleSprites.VampireLord) sprite).mist( true );
		Sample.INSTANCE.play( Assets.Sounds.GHOST );

		snuffAll();
		if (lvl != null) lvl.bloodMoon();
		sweepTimer = 2;
		sweepStep = 0;
		BossHealthBar.bleed( true );

		yell( Messages.get( this, "mist" ) );
		GLog.w( Messages.get( this, "mist_hint", pullNeeded() ) );
	}

	private int pullNeeded(){
		return stronger() ? 4 : 3;
	}

	//화로가 켜질 때마다 관 둘레의 빛을 셈
	public void checkPull(){
		if (!misted) return;
		int lit = 0;
		for (Mob m : Dungeon.level.mobs){
			if (m instanceof CastleLight && !(m instanceof Chandelier) && ((CastleLight) m).lit) lit++;
		}
		if (lit < pullNeeded()){
			GLog.i( Messages.get( this, "pull_count", lit, pullNeeded() ) );
			return;
		}
		misted = false;
		moonPhase = true;
		if (sprite instanceof VampireCastleSprites.VampireLord) ((VampireCastleSprites.VampireLord) sprite).setMisted( false );
		if (sprite != null){
			CellEmitter.get( pos ).burst( ShadowParticle.UP, 10 );
			CellEmitter.get( pos ).burst( Speck.factory( Speck.LIGHT ), 8 );
		}
		Buff.prolong( this, Paralysis.class, 2f );
		yell( Messages.get( this, "pulled" ) );

		moonTimer = stronger() ? 4 : 6;
		NightBlood nb = buff( NightBlood.class );
		if (nb != null) nb.power = 2;
		dashCD = 2;
		boltCD = 2;
		chainCD = 4;
		GLog.n( Messages.get( this, "blood_moon" ) );
	}

	// ── 매 턴 시계: 그림자 군단의 시간, 핏빛 달의 혈광 쓸기와 화로 꺼짐 ──

	private void tick(){
		if (!awake || !isAlive()) return;

		if (legion){
			legionTicks++;
			if (sprite != null && VampireCastle.isLit( pos ) && Dungeon.level.heroFOV[pos]){
				//빛 속의 진짜는 붉게 드러남
				sprite.emitter().burst( BloodParticle.BURST, 5 );
			}
			if (legionTicks > 25) endLegion( false );
		}

		if (misted || moonPhase) sweepTick();

		if (moonPhase && --moonTimer <= 0){
			moonTimer = stronger() ? 4 : 6;
			ArrayList<CastleLight> litOnes = new ArrayList<>();
			for (Mob m : Dungeon.level.mobs){
				if (m instanceof CastleLight && ((CastleLight) m).lit && !((CastleLight) m).permanent) litOnes.add( (CastleLight) m );
			}
			if (!litOnes.isEmpty()){
				Random.element( litOnes ).snuff( null );
				GLog.w( Messages.get( this, "moon_snuff" ) );
			}
		}
	}

	private void sweepTick(){
		if (sweepCols != null){
			hitColumns( sweepCols );
			sweepCols = null;
		}
		if (sweepStep > 0){
			if (sweepStep >= 3){
				sweepStep = 0;
				sweepTimer = stronger() ? 3 : 4;
				return;
			}
			sweepStep++;
			markColumns();
		} else if (--sweepTimer <= 0){
			sweepStep = 1;
			sweepDir = Random.Int( 2 ) == 0 ? -1 : 1;
			markColumns();
			if (!sweepWarned){
				sweepWarned = true;
				GLog.w( Messages.get( this, "sweep_warn" ) );
			}
		}
	}

	private void markColumns(){
		VampireCastleBossLevel h = hall();
		if (h == null) return;
		ArrayList<Integer> cols = new ArrayList<>();
		for (int wx : h.windows()){
			int a = wx + sweepDir * sweepStep;
			if (!cols.contains( a )) cols.add( a );
			if (stronger()){
				int b = wx - sweepDir * sweepStep;
				if (!cols.contains( b )) cols.add( b );
			}
		}
		sweepCols = new int[cols.size()];
		int w = Dungeon.level.width();
		for (int i = 0; i < sweepCols.length; i++){
			sweepCols[i] = cols.get( i );
			for (int y = VampireCastleBossLevel.ARENA_T; y <= VampireCastleBossLevel.ARENA_B; y++){
				int c = sweepCols[i] + y * w;
				if (sweepCols[i] >= VampireCastleBossLevel.ARENA_L && sweepCols[i] <= VampireCastleBossLevel.ARENA_R
						&& !Dungeon.level.solid[c]){
					GameScene.targetedCell( c, 1f );
				}
			}
		}
		Dungeon.hero.interrupt();
	}

	private void hitColumns( int[] cols ){
		VampireCastleBossLevel h = hall();
		if (h == null) return;
		int w = Dungeon.level.width();
		boolean any = false;
		for (int x : cols){
			if (x < VampireCastleBossLevel.ARENA_L || x > VampireCastleBossLevel.ARENA_R) continue;
			h.bloodBeam( x );
			any = true;
			for (int y = VampireCastleBossLevel.ARENA_T; y <= VampireCastleBossLevel.ARENA_B; y++){
				int c = x + y * w;
				if (Dungeon.level.heroFOV[c] && !Dungeon.level.solid[c]) CellEmitter.get( c ).burst( BloodParticle.BURST, 2 );
				Char ch = Actor.findChar( c );
				if (!foe( ch )) continue;
				int dmg = stronger() ? Random.NormalIntRange( 10, 16 ) : Random.NormalIntRange( 8, 14 );
				ch.damage( dmg, new BloodBeam() );
				if (ch.isAlive()) Buff.affect( ch, Bleeding.class ).set( 3 );
				hurtHero( ch, "beam_kill" );
			}
		}
		if (any) Sample.INSTANCE.play( Assets.Sounds.RAY, 0.7f, 0.7f );
	}

	public static class BloodBeam {}

	@Override
	public void updateSpriteState() {
		super.updateSpriteState();
		if (misted && sprite instanceof VampireCastleSprites.VampireLord){
			((VampireCastleSprites.VampireLord) sprite).setMisted( true );
		}
	}

	// ── 죽음 ──

	@Override
	public void die( Object cause ) {

		super.die( cause );

		GameScene.bossSlain();

		clearShades();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m instanceof Bat && m.alignment == Alignment.ENEMY) m.die( null );
		}
		for (BloodChain c : Dungeon.hero.buffs( BloodChain.class )) c.detach();

		if (hall() != null) hall().onBossDefeated();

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

		yell( Messages.get( this, vampireHero() ? "defeated_vampire" : "defeated" ) );
	}

	@Override
	public String description() {
		String desc = super.description();
		if (misted) desc += "\n\n" + Messages.get( this, "desc_mist" );
		else if (moonPhase) desc += "\n\n" + Messages.get( this, "desc_moon" );
		return desc;
	}

	{
		immunities.add( Sleep.class );
		resistances.add( Terror.class );
		resistances.add( Charm.class );
	}

	private static final String AWAKE = "awake";
	private static final String SHIFTS = "shifts";
	private static final String LEGION = "legion";
	private static final String MISTED = "misted";
	private static final String MOON = "moon_phase";
	private static final String CDS = "cooldowns";
	private static final String LEGION_T = "legion_ticks";
	private static final String MOON_T = "moon_t";
	private static final String DASH = "dash";
	private static final String SWEEP = "sweep";
	private static final String SWEEP_COLS = "sweep_cols";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( AWAKE, awake );
		bundle.put( SHIFTS, shiftsDone );
		bundle.put( LEGION, legion );
		bundle.put( MISTED, misted );
		bundle.put( MOON, moonPhase );
		bundle.put( CDS, new int[]{ boltCD, dashCD, chainCD, decoyCD } );
		bundle.put( LEGION_T, legionTicks );
		bundle.put( MOON_T, moonTimer );
		if (dash != null) bundle.put( DASH, dash );
		bundle.put( SWEEP, new int[]{ sweepTimer, sweepStep, sweepDir } );
		if (sweepCols != null) bundle.put( SWEEP_COLS, sweepCols );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		awake = bundle.getBoolean( AWAKE );
		shiftsDone = bundle.getInt( SHIFTS );
		legion = bundle.getBoolean( LEGION );
		misted = bundle.getBoolean( MISTED );
		moonPhase = bundle.getBoolean( MOON );
		if (bundle.contains( CDS )){
			int[] c = bundle.getIntArray( CDS );
			boltCD = c[0]; dashCD = c[1]; chainCD = c[2]; decoyCD = c[3];
		}
		legionTicks = bundle.getInt( LEGION_T );
		moonTimer = bundle.getInt( MOON_T );
		dash = bundle.contains( DASH ) ? bundle.getIntArray( DASH ) : null;
		if (bundle.contains( SWEEP )){
			int[] sw = bundle.getIntArray( SWEEP );
			sweepTimer = sw[0]; sweepStep = sw[1]; sweepDir = sw[2];
		}
		sweepCols = bundle.contains( SWEEP_COLS ) ? bundle.getIntArray( SWEEP_COLS ) : null;
		if (awake){
			BossHealthBar.assignBoss( this );
			if (misted || moonPhase) BossHealthBar.bleed( true );
		}
	}

	//매 턴 보스의 시계를 돌리는 숨은 버프
	public static class MoonClock extends Buff {
		@Override
		public boolean act() {
			if (target instanceof VampireLord) ((VampireLord) target).tick();
			spend( TICK );
			return true;
		}
	}


	//피의 사슬: 매 턴 영웅의 피를 군주에게 빨아들임. 밝은 칸에 서거나 군주와 멀어지면 끊김
	public static class BloodChain extends Buff {

		{
			type = buffType.NEGATIVE;
			announced = true;
		}

		public int lord = -1;
		public int left = 6;

		@Override
		public boolean act() {
			Actor a = Actor.findById( lord );
			if (!(a instanceof VampireLord) || !((VampireLord) a).isAlive() || ((VampireLord) a).misted
					|| VampireCastle.isLit( target.pos ) || Dungeon.level.distance( target.pos, ((VampireLord) a).pos ) > 5){
				if (target == Dungeon.hero && a instanceof VampireLord) GLog.p( Messages.get( VampireLord.class, "chain_broken" ) );
				detach();
				return true;
			}
			VampireLord l = (VampireLord) a;
			int dmg = 3;
			target.damage( dmg, l );
			if (target.sprite != null) target.sprite.emitter().burst( BloodParticle.BURST, 4 );
			l.HP = Math.min( l.HT, l.HP + VampireCastle.enemyDrain( dmg ) );
			l.tether( target );
			if (target == Dungeon.hero && !target.isAlive()){
				Dungeon.fail( l );
				GLog.n( Messages.get( VampireLord.class, "chain_kill" ) );
			}
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override
		public int icon() {
			return BuffIndicator.BLEEDING;
		}

		@Override
		public void tintIcon( com.watabou.noosa.Image icon ) {
			icon.hardlight( 0.6f, 0f, 0.1f );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", left );
		}

		private static final String LORD = "lord";
		private static final String LEFT = "left";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( LORD, lord );
			bundle.put( LEFT, left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			lord = bundle.getInt( LORD );
			left = bundle.getInt( LEFT );
		}
	}
}
