/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층 보스: 요그제바 분체 - 시공의 힘으로 이 차원에 투사된 요그제바의 일면.
 *  가슴에 요그제바의 눈을 박은 날렵한 기동 기사의 모습 (그림·동작은 YogFragmentSprite)
 *
 *  - 가운데 발판에 떠 있음. 3턴마다 가운데·균열 발판 중 다른 곳으로 잔상을 남기며 돌진
 *  - 시공 화살: 칼을 거두고 주먹 포구로 영웅이 선 칸을 1턴 앞서 겨눈 뒤 다음 턴에 그 칸으로 쏨.
 *    맞으면 피해 + 잠시 느려짐 (표시된 칸에서 비키면 피할 수 있음). 붙어 서면 에너지 검으로 벰
 *  - 분열 (66%·33%): 허공으로 숨어 무적이 되고, 균열 발판 두 곳의 가지 끝에 지나온 보스의 '메아리'가 맺힘.
 *    둘을 쓰러뜨리면 아뮬렛의 빛이 그 가지를 끊고 분체가 돌아옴 (한 번에 체력 구간을 건너뛰지 않음)
 *  - 2단계(66~33%)부터: 바닥에 느린 원·빠른 원을 그림 (안에서는 영웅·몹 모두 행동 속도가 바뀜)
 *  - 3단계(33% 아래): 4턴마다 가장자리 발판이 무너짐(1턴 전 표시). 가운데 발판과 입구 길은 남음
 *  - 쓰러지면 남은 가지가 모두 걷히고 이차원의 봉인이 풀림 → 아뮬렛을 들고 지상으로 역행
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.TimeField;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionChapter;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.YogFragmentSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Collections;

public class YogFragment extends Mob {

	{
		spriteClass = YogFragmentSprite.class;

		HP = HT = stronger() ? 1300 : 1000;
		EXP = 60;
		defenseSkill = 30;
		viewDistance = 12;
		flying = true;

		properties.add( Property.BOSS );
		properties.add( Property.DEMONIC );
		properties.add( Property.IMMOVABLE );
		properties.add( Property.STATIC );

		state = PASSIVE;
	}

	private static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	//0: 1단계, 1: 2단계(시간의 원), 2: 3단계(발판 붕괴)
	private int phase = 0;
	private int splitsDone = 0;
	private boolean splitting = false;
	private boolean awake = false;

	private int arrowCell = -1;
	private int arrowCD = 1;
	private int teleCD = 3;
	private int fieldCD = 1;
	private int collapseCD = 3;
	private int[] collapseCells = null;

	private boolean arrowWarned, fieldWarned, collapseWarned;

	public boolean splitting(){
		return splitting;
	}

	//주먹 포구로 겨누는 중 (다음 턴에 쏨)
	public boolean isAiming(){
		return arrowCell != -1;
	}

	//칼을 들고 솟구친 채 버티는 중 (다음 턴에 내리꽂아 발판을 무너뜨림)
	public boolean isSlamming(){
		return collapseCells != null;
	}

	private YogFragmentSprite knight(){
		return sprite instanceof YogFragmentSprite ? (YogFragmentSprite) sprite : null;
	}

	private DimensionBossLevel level(){
		return Dungeon.level instanceof DimensionBossLevel ? (DimensionBossLevel) Dungeon.level : null;
	}

	private boolean foe( Char ch ){
		return ch != null && ch != this && ch.isAlive() && ch.alignment != alignment && !(ch instanceof BossEcho);
	}

	private void hurtHero( Char ch, String killKey ){
		if (ch != Dungeon.hero) return;
		Statistics.qualifiedForBossChallengeBadge = false;
		if (Statistics.bossScores.length > 5) Statistics.bossScores[5] -= 100;
		if (!ch.isAlive()){
			Dungeon.fail( this );
			GLog.n( Messages.get( this, killKey ) );
		}
	}

	// ── 깨어남 ──

	public void awaken(){
		if (awake) return;
		awake = true;
		state = HUNTING;
		BossHealthBar.assignBoss( this );
		//틈에서 기사의 몸이 맞춰지며 나타남
		if (knight() != null) knight().materialize();
		yell( Messages.get( this, "notice" ) );
		arrowCD = 1;
		teleCD = 3;
		branches( null );
	}

	@Override
	public void notice() {
		super.notice();
		if (awake && !BossHealthBar.isAssigned()) BossHealthBar.assignBoss( this );
	}

	// ── 능력치 ──

	@Override
	public int damageRoll() {
		return stronger() ? Random.NormalIntRange( 20, 32 ) : Random.NormalIntRange( 18, 28 );
	}

	@Override
	public int attackSkill( Char target ) {
		return 45;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 12 );
	}

	@Override
	protected boolean getCloser( int target ) {
		return false;
	}

	@Override
	protected boolean getFurther( int target ) {
		return false;
	}

	@Override
	public boolean isInvulnerable( Class effect ) {
		return splitting || !awake || super.isInvulnerable( effect );
	}

	//체력 구간 (분열이 시작되는 체력)
	private int threshold(){
		if (splitsDone == 0) return Math.round( HT * 2 / 3f );
		if (splitsDone == 1) return Math.round( HT / 3f );
		return -1;
	}

	@Override
	public void damage( int dmg, Object src ) {
		if (!awake){
			DimensionBossLevel lv = level();
			if (lv != null && !lv.locked) return;
			awaken();
		}
		if (splitting){
			if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "invulnerable" ) );
			return;
		}

		int t = threshold();
		//한 번에 체력 구간을 건너뛰지 않음
		if (t > 0 && HP - dmg < t) dmg = Math.max( 0, HP - t );

		int pre = HP;
		super.damage( dmg, src );

		LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
		if (lock != null && src != null && !isImmune( src.getClass() ) && !isInvulnerable( src.getClass() )){
			lock.addTime( (pre - HP) * 0.5f );
		}

		if (t > 0 && isAlive() && HP <= t){
			HP = t;
			startSplit();
		}
		if (HP <= HT / 2 && !BossHealthBar.isBleeding() && isAlive()){
			BossHealthBar.bleed( true );
			DimensionBossLevel lv = level();
			if (lv != null) lv.playLevelMusicLater();
		}
	}

	// ── 행동 ──

	@Override
	protected boolean act() {
		if (fieldOfView == null || fieldOfView.length != Dungeon.level.length()){
			fieldOfView = new boolean[Dungeon.level.length()];
		}
		Dungeon.level.updateFieldOfView( this, fieldOfView );

		if (!awake){
			spend( TICK );
			return true;
		}

		if (splitting){
			if (echoesAlive() == 0){
				endSplit();
			}
			spend( TICK );
			return true;
		}

		if (arrowCell != -1){
			return fireArrow();
		}
		if (collapseCells != null){
			doCollapse();
			spend( TICK );
			return true;
		}

		if (arrowCD > 0) arrowCD--;
		if (teleCD > 0) teleCD--;
		if (fieldCD > 0) fieldCD--;
		if (collapseCD > 0) collapseCD--;

		Char h = Dungeon.hero;
		boolean see = h != null && h.isAlive() && fieldOfView[h.pos] && h.invisible <= 0;
		if (see) enemy = h;

		//3단계: 발판 붕괴
		if (phase >= 2 && collapseCD <= 0 && aimCollapse()){
			spend( TICK );
			return true;
		}

		//2단계부터: 시간의 원 (칼을 하늘로 들어 그리는 데 한 턴)
		if (phase >= 1 && fieldCD <= 0 && see){
			drawFields( h );
			spend( TICK );
			return true;
		}

		//순간이동
		if (teleCD <= 0){
			teleport();
			teleCD = 3;
			spend( TICK );
			return true;
		}

		if (see && Dungeon.level.adjacent( pos, h.pos ) && arrowCD > 0){
			return doAttack( h );
		}

		if (see && arrowCD <= 0){
			aimArrow( h );
			spend( TICK );
			return true;
		}

		spend( TICK );
		return true;
	}

	@Override
	protected boolean canAttack( Char enemy ) {
		return enemy != null && Dungeon.level.adjacent( pos, enemy.pos );
	}

	// ── 시공 화살 ──

	private void aimArrow( Char target ){
		arrowCell = target.pos;
		GameScene.targetedCell( arrowCell, 1f );
		if (stronger()){
			//도전: 영웅이 피할 만한 옆 칸 하나도 함께 노림
			ArrayList<Integer> side = new ArrayList<>();
			for (int n : com.watabou.utils.PathFinder.NEIGHBOURS4){
				int c = arrowCell + n;
				DimensionBossLevel lv = level();
				if (lv != null && lv.isPlatform( c )) side.add( c );
			}
			extraArrow = side.isEmpty() ? -1 : Random.element( side );
			if (extraArrow != -1) GameScene.targetedCell( extraArrow, 1f );
		}
		if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "arrow" ) );
		if (knight() != null) knight().aim( arrowCell );
		else Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.3f );
		if (!arrowWarned){
			arrowWarned = true;
			GLog.w( Messages.get( this, "arrow_warn" ) );
		}
		Dungeon.hero.interrupt();
	}

	private int extraArrow = -1;

	//쏘기: 보이면 포구에서 화살이 날아가 닿을 때 피해를 줌 (그동안 다음 행동을 기다림)
	private boolean fireArrow(){
		final int c = arrowCell;
		final int c2 = extraArrow;
		arrowCell = -1;
		extraArrow = -1;
		arrowCD = phase >= 2 ? 1 : 2;
		spend( TICK );

		Sample.INSTANCE.play( Assets.Sounds.ZAP );
		YogFragmentSprite k = knight();
		if (k != null && k.parent != null && c >= 0 && c < Dungeon.level.length()
				&& (Dungeon.level.heroFOV[pos] || Dungeon.level.heroFOV[c])){
			k.fire( c, new Callback() {
				@Override
				public void call() {
					hitArrow( c );
					hitArrow( c2 );
					next();
				}
			} );
			if (c2 != -1) k.fire( c2, null );
			return false;
		}
		hitArrow( c );
		hitArrow( c2 );
		return true;
	}

	private void hitArrow( int c ){
		if (c < 0 || c >= Dungeon.level.length()) return;
		Char ch = Actor.findChar( c );
		if (!foe( ch )) return;
		int dmg = stronger() ? Random.NormalIntRange( 18, 28 ) : Random.NormalIntRange( 16, 25 );
		ch.damage( dmg, new TimeArrow() );
		if (ch.isAlive()) Buff.prolong( ch, Slow.class, 2f );
		if (ch.sprite != null) ch.sprite.flash();
		hurtHero( ch, "arrow_kill" );
	}

	public static class TimeArrow {}

	// ── 순간이동 ──

	private ArrayList<Integer> anchors(){
		ArrayList<Integer> out = new ArrayList<>();
		DimensionBossLevel lv = level();
		if (lv == null) return out;
		out.add( lv.centerCell() );
		for (int r : lv.riftCells()) out.add( r );
		return out;
	}

	private void teleport(){
		ArrayList<Integer> cand = new ArrayList<>();
		DimensionBossLevel lv = level();
		for (int a : anchors()){
			if (a == pos) continue;
			if (Actor.findChar( a ) != null) continue;
			//무너진 발판 위로는 가지 않음 (영웅이 닿을 수 있는 곳에만)
			if (lv != null && !lv.isPlatform( a )) continue;
			cand.add( a );
		}
		if (cand.isEmpty()) return;
		int to = Random.element( cand );
		int from = pos;
		//잔상을 남기며 돌진 (몸은 바로 옮기고 그림이 따라감)
		move( to, false );
		if (knight() != null && knight().parent != null){
			knight().dash( from, to );
		} else if (sprite != null){
			sprite.place( to );
		}
		branches( null );
	}

	//네 균열 발판에서 분체로 이어진 힘의 가지 (보랏빛 번개)
	private void branches( int[] only ){
		if (sprite == null || sprite.parent == null) return;
		ArrayList<Lightning.Arc> arcs = new ArrayList<>();
		int[] from = only != null ? only : (level() != null ? level().riftCells() : new int[0]);
		for (int r : from){
			if (r == pos) continue;
			if (!Dungeon.level.heroFOV[r] && !Dungeon.level.heroFOV[pos]) continue;
			arcs.add( new Lightning.Arc( DungeonTilemap.raisedTileCenterToWorld( r ),
					knight() != null ? knight().destinationEye() : sprite.center() ) );
		}
		if (arcs.isEmpty()) return;
		sprite.parent.add( new Lightning( arcs, null ) );
	}

	// ── 분열 ──

	private int echoesAlive(){
		int n = 0;
		for (Mob m : Dungeon.level.mobs){
			if (m instanceof BossEcho && m.isAlive()) n++;
		}
		return n;
	}

	private void startSplit(){
		splitting = true;
		splitsDone++;
		arrowCell = -1;
		extraArrow = -1;
		collapseCells = null;

		yell( Messages.get( this, "split" ) );
		GLog.w( Messages.get( this, "split_hint" ) );
		if (knight() != null) knight().vanish();
		else if (Dungeon.level.heroFOV[pos]) CellEmitter.get( pos ).burst( ShadowParticle.UP, 20 );
		Sample.INSTANCE.play( Assets.Sounds.CURSED );

		DimensionBossLevel lv = level();
		if (lv == null) return;

		ArrayList<Integer> rifts = new ArrayList<>();
		for (int r : lv.riftCells()) rifts.add( r );
		Collections.shuffle( rifts, new java.util.Random( Random.Long() ) );

		ArrayList<BossEcho.Kind> pool = new ArrayList<>();
		if (splitsDone == 1){
			Collections.addAll( pool, BossEcho.Kind.GOO, BossEcho.Kind.TENGU, BossEcho.Kind.CAVES );
		} else {
			Collections.addAll( pool, BossEcho.Kind.KING, BossEcho.Kind.HALLS, BossEcho.Kind.CAVES );
		}
		Collections.shuffle( pool, new java.util.Random( Random.Long() ) );

		int n = stronger() ? 3 : 2;
		ArrayList<Integer> used = new ArrayList<>();
		for (int i = 0; i < n && i < pool.size(); i++){
			int anchor = -1;
			for (int r : rifts){
				if (used.contains( r )) continue;
				anchor = r;
				break;
			}
			if (anchor == -1) break;
			used.add( anchor );
			int cell = freeNear( lv, anchor );
			if (cell == -1) continue;

			BossEcho e = new BossEcho();
			e.setup( pool.get( i ), anchor );
			e.pos = cell;
			e.state = e.HUNTING;
			GameScene.add( e );
			e.beckon( Dungeon.hero.pos );
			if (Dungeon.level.heroFOV[cell]){
				CellEmitter.get( cell ).burst( ShadowParticle.UP, 12 );
			}
		}
		int[] us = new int[used.size()];
		for (int i = 0; i < us.length; i++) us[i] = used.get( i );
		branches( us );
	}

	private int freeNear( DimensionBossLevel lv, int anchor ){
		if (lv.isPlatform( anchor ) && Actor.findChar( anchor ) == null) return anchor;
		for (int nb : com.watabou.utils.PathFinder.NEIGHBOURS8){
			int c = anchor + nb;
			if (lv.isPlatform( c ) && Actor.findChar( c ) == null) return c;
		}
		return lv.nearestPlatform( anchor );
	}

	//메아리 하나가 쓰러졌을 때: 아뮬렛의 빛이 그 가지를 끊음
	public void onEchoDefeated( BossEcho e ){
		if (Dungeon.hero != null && Dungeon.hero.isAlive() && e.anchor() >= 0){
			int to = e.anchor();
			if (Dungeon.level.heroFOV[to] || Dungeon.level.heroFOV[Dungeon.hero.pos]){
				Beam beam = new Beam.LightRay( DungeonTilemap.raisedTileCenterToWorld( Dungeon.hero.pos ),
						DungeonTilemap.raisedTileCenterToWorld( to ) );
				beam.hardlight( 1f, 0.95f, 0.7f );
				GameScene.effect( beam );
				CellEmitter.get( to ).burst( Speck.factory( Speck.LIGHT ), 10 );
			}
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.6f, 1.4f );
		}
		GLog.p( Messages.get( this, "branch_cut" ) );
	}

	private void endSplit(){
		splitting = false;
		phase = Math.min( 2, splitsDone );
		if (knight() != null) knight().materialize();
		else if (sprite != null) sprite.alpha( 1f );
		yell( Messages.get( this, phase == 1 ? "return_1" : "return_2" ) );
		if (phase == 1 && !fieldWarned){
			fieldWarned = true;
			GLog.w( Messages.get( this, "fields_warn" ) );
		}
		if (phase == 2 && !collapseWarned){
			collapseWarned = true;
			GLog.w( Messages.get( this, "collapse_warn" ) );
		}
		arrowCD = 2;
		teleCD = 3;
		fieldCD = 1;
		collapseCD = 3;
		branches( null );
	}

	// ── 시간의 원 ──

	private void drawFields( Char target ){
		DimensionBossLevel lv = level();
		if (lv == null) return;
		fieldCD = stronger() ? 6 : 7;
		int turns = 8;

		//느린 원: 영웅 근처
		ArrayList<Integer> near = new ArrayList<>();
		for (int i = 0; i < lv.length(); i++){
			if (lv.isPlatform( i ) && lv.distance( i, target.pos ) <= 1) near.add( i );
		}
		if (!near.isEmpty()) seedCircle( lv, Random.element( near ), TimeField.Slow.class, turns );

		//빠른 원: 조금 떨어진 발판
		ArrayList<Integer> far = new ArrayList<>();
		for (int i = 0; i < lv.length(); i++){
			int d = lv.distance( i, target.pos );
			if (lv.isPlatform( i ) && d >= 3 && d <= 6) far.add( i );
		}
		if (!far.isEmpty()) seedCircle( lv, Random.element( far ), TimeField.Fast.class, turns );
		if (knight() != null) knight().castFields();

		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.6f, 0.7f );
	}

	private void seedCircle( DimensionBossLevel lv, int c, Class<? extends TimeField> type, int turns ){
		for (int i = 0; i < lv.length(); i++){
			if (lv.isPlatform( i ) && lv.distance( i, c ) <= 1){
				GameScene.add( Blob.seed( i, turns, type ) );
			}
		}
	}

	// ── 발판 붕괴 ──

	private boolean aimCollapse(){
		DimensionBossLevel lv = level();
		if (lv == null) return false;
		//가운데에서 먼 칸부터, 영웅이 가운데로 돌아올 길은 끊지 않음
		int[] pick = lv.pickCollapse( stronger() ? 6 : 4 );
		if (pick.length == 0) return false;
		collapseCells = pick;
		if (knight() != null) knight().slamRaise();
		for (int c : collapseCells){
			GameScene.targetedCell( c, 1f );
		}
		collapseCD = stronger() ? 3 : 4;
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.4f, 1.4f );
		Dungeon.hero.interrupt();
		return true;
	}

	private void doCollapse(){
		int[] cells = collapseCells;
		collapseCells = null;
		if (knight() != null) knight().slamStrike();
		DimensionBossLevel lv = level();
		if (lv != null && cells != null) lv.collapse( cells );
	}

	// ── 죽음 ──

	@Override
	public void die( Object cause ) {
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m instanceof BossEcho && m.isAlive()) m.die( cause );
		}

		GameScene.bossSlain();
		if (Statistics.bossScores.length > 5) Statistics.bossScores[5] += 5000;

		super.die( cause );

		yell( Messages.get( this, "defeated" ) );

		DimensionBossLevel lv = level();
		if (lv != null){
			lv.onFragmentDefeated();
		} else {
			DimensionChapter.onFragmentDefeated();
		}
	}

	{
		immunities.add( Charm.class );
		immunities.add( Terror.class );
		immunities.add( Amok.class );
		immunities.add( Sleep.class );
		immunities.add( Paralysis.class );
		immunities.add( Frost.class );
		immunities.add( Vertigo.class );
		immunities.add( Corruption.class );
	}

	// ── 저장 ──

	private static final String PHASE = "phase";
	private static final String SPLITS = "splits";
	private static final String SPLITTING = "splitting";
	private static final String AWAKE = "awake";
	private static final String ARROW = "arrow";
	private static final String ARROW2 = "arrow2";
	private static final String CDS = "cds";
	private static final String COLLAPSE = "collapse";
	private static final String WARNED = "warned";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( PHASE, phase );
		bundle.put( SPLITS, splitsDone );
		bundle.put( SPLITTING, splitting );
		bundle.put( AWAKE, awake );
		bundle.put( ARROW, arrowCell );
		bundle.put( ARROW2, extraArrow );
		bundle.put( CDS, new int[]{ arrowCD, teleCD, fieldCD, collapseCD } );
		if (collapseCells != null) bundle.put( COLLAPSE, collapseCells );
		bundle.put( WARNED, new boolean[]{ arrowWarned, fieldWarned, collapseWarned } );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		phase = bundle.getInt( PHASE );
		splitsDone = bundle.getInt( SPLITS );
		splitting = bundle.getBoolean( SPLITTING );
		awake = bundle.getBoolean( AWAKE );
		arrowCell = bundle.contains( ARROW ) ? bundle.getInt( ARROW ) : -1;
		extraArrow = bundle.contains( ARROW2 ) ? bundle.getInt( ARROW2 ) : -1;
		int[] cds = bundle.getIntArray( CDS );
		if (cds != null && cds.length >= 4){
			arrowCD = cds[0]; teleCD = cds[1]; fieldCD = cds[2]; collapseCD = cds[3];
		}
		collapseCells = bundle.contains( COLLAPSE ) ? bundle.getIntArray( COLLAPSE ) : null;
		boolean[] w = bundle.getBooleanArray( WARNED );
		if (w != null && w.length >= 3){
			arrowWarned = w[0]; fieldWarned = w[1]; collapseWarned = w[2];
		}
		if (awake){
			BossHealthBar.assignBoss( this );
			if (HP <= HT / 2) BossHealthBar.bleed( true );
		}
	}
}
