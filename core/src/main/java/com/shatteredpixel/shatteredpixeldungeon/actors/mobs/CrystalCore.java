/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 수정 DM-300 2단계: 수정 핵 (껍데기가 터진 뒤 방 한가운데 뿌리내린 거대한 수정)
 *  - 움직이지 않음. 체력은 DM-300에게서 그대로 이어받음 (40%부터)
 *  - 공명 파동: 핵에서 고리가 한 턴에 한 칸씩 퍼져 나감(다음 고리를 1턴 앞서 표시).
 *    핵과 나 사이에 수정 덩어리·벽이 있으면 그늘이라 안전. 도전: 두 칸 뒤에 고리 하나 더
 *  - 굴절 광선: 영웅을 노린 광선이 수정 덩어리에 닿으면 양옆으로 갈라짐(1턴 예고). 도전: 갈라진 빛이 또 갈라짐
 *  - 결정 성장: 영웅 둘레에 수정 덩어리가 솟음(1턴 예고). 가끔 핵 바로 옆에도
 *  - 결정 갑주: 핵 바로 옆에 수정 덩어리가 붙어 있으면 받는 피해 절반
 *  - 수정 덩어리는 두 번 내리치면 부서짐. 핵 바로 옆 덩어리를 깨면 공명이 끊겨 핵이 크게 다침
 *  - 붙어 서면 둘레 8칸으로 파편을 터뜨림(1턴 예고)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LloydsBeacon;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.MetalShard;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.levels.CavesBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CrystalSpireSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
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
import java.util.HashMap;

public class CrystalCore extends Mob {

	{
		spriteClass = CrystalSpireSprite.Blue.class;

		HP = HT = Dungeon.isChallenged( Challenges.STRONGER_BOSSES ) ? 400 : 300;
		EXP = 30;
		defenseSkill = 0;

		properties.add( Property.BOSS );
		properties.add( Property.IMMOVABLE );
		properties.add( Property.INORGANIC );
		properties.add( Property.STATIC );

		state = HUNTING;
	}

	private static final int RING_MAX = 10;

	private int ringR = 0;        //지금 퍼지는 고리 (0이면 쉼)
	private int ringTimer = 3;
	private int beamCD = 2;
	private int growCD = 5;
	private int burstCD = 2;

	private int[] beamCells = null;   //예고한 광선이 지나갈 칸
	private int[] beamSegs = null;    //[시작, 끝] 쌍 (그림용)
	private int[] growCells = null;
	private boolean burstAimed = false;

	private final HashMap<Integer, Integer> clusterHits = new HashMap<>();

	private boolean ringWarned, beamWarned, armorWarned;

	private static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 10 );
	}

	@Override
	public int damageRoll() {
		return 0;
	}

	@Override
	protected boolean canAttack( Char enemy ) {
		return false; //직접 베지 않고 파편·고리·광선으로만 싸움
	}

	@Override
	protected boolean getCloser( int target ) {
		return false;
	}

	@Override
	protected boolean getFurther( int target ) {
		return false;
	}

	private boolean foe( Char ch ){
		return ch != null && ch != this && ch.isAlive() && ch.alignment != alignment
				&& !(ch instanceof DM300) && !(ch instanceof Pylon);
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

	// ── 등장 ──

	public void release( int shellPos ){
		BossHealthBar.assignBoss( this );
		BossHealthBar.bleed( true );
		yell( Messages.get( this, "release" ) );
		GLog.w( Messages.get( this, "release_hint" ) );

		//처음엔 네 방향에 수정 갑주가 붙어 있음
		for (int n : PathFinder.NEIGHBOURS4){
			growCluster( pos + n );
		}
		ringTimer = 3;
		beamCD = 2;
		growCD = 5;
		burstCD = 2;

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

	@Override
	public void notice() {
		super.notice();
		if (!BossHealthBar.isAssigned()) BossHealthBar.assignBoss( this );
	}

	// ── 행동 ──

	@Override
	protected boolean act() {
		if (fieldOfView == null || fieldOfView.length != Dungeon.level.length()){
			fieldOfView = new boolean[Dungeon.level.length()];
		}
		Dungeon.level.updateFieldOfView( this, fieldOfView );

		ringTick();

		if (beamCells != null){
			fireBeam();
			spend( TICK );
			return true;
		}
		if (growCells != null){
			doGrow();
			spend( TICK );
			return true;
		}
		if (burstAimed){
			doBurst();
			spend( TICK );
			return true;
		}

		if (beamCD > 0) beamCD--;
		if (growCD > 0) growCD--;
		if (burstCD > 0) burstCD--;

		Char h = Dungeon.hero;
		if (h != null && h.isAlive() && fieldOfView[h.pos] && h.invisible <= 0){
			if (Dungeon.level.adjacent( pos, h.pos ) && burstCD <= 0){
				aimBurst();
			} else if (beamCD <= 0 && aimBeam( h )){
				//광선 예고
			} else if (growCD <= 0){
				aimGrow( h );
			}
		}
		spend( TICK );
		return true;
	}

	// ── 공명 파동: 퍼져 나가는 고리 ──

	private ArrayList<Integer> ringCells( int r ){
		ArrayList<Integer> out = new ArrayList<>();
		if (r < 1 || r > RING_MAX) return out;
		int w = Dungeon.level.width();
		int cx = pos % w, cy = pos / w;
		for (int y = cy - r - 1; y <= cy + r + 1; y++){
			for (int x = cx - r - 1; x <= cx + r + 1; x++){
				if (x < 0 || y < 0 || x >= w || y >= Dungeon.level.height()) continue;
				int c = x + y * w;
				if (Dungeon.level.solid[c]) continue;
				if (Math.round( Dungeon.level.trueDistance( pos, c ) ) != r) continue;
				//핵과 그 칸 사이에 수정·벽이 있으면 그늘
				if (new Ballistica( pos, c, Ballistica.STOP_SOLID ).collisionPos != c) continue;
				out.add( c );
			}
		}
		return out;
	}

	private void ringTick(){
		if (ringR == 0){
			if (--ringTimer <= 0){
				ringR = 1;
				markRings();
				if (!ringWarned){
					ringWarned = true;
					GLog.w( Messages.get( this, "ring_warn" ) );
				}
				Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 1.4f );
			}
			return;
		}
		hitRing( ringR );
		if (stronger()) hitRing( ringR - 2 );
		ringR++;
		int last = stronger() ? ringR - 2 : ringR;
		if (last > RING_MAX){
			ringR = 0;
			ringTimer = stronger() ? 5 : 7;
		} else {
			markRings();
		}
	}

	private void markRings(){
		for (int c : ringCells( ringR )) GameScene.targetedCell( c, CrystalDM300.WARN_COLOR, 1f );
		if (stronger()) for (int c : ringCells( ringR - 2 )) GameScene.targetedCell( c, CrystalDM300.WARN_COLOR, 1f );
		Dungeon.hero.interrupt();
	}

	private void hitRing( int r ){
		ArrayList<Integer> cells = ringCells( r );
		if (cells.isEmpty()) return;
		boolean seen = false;
		for (int c : cells){
			if (Dungeon.level.heroFOV[c]){
				seen = true;
				CellEmitter.get( c ).burst( Speck.factory( Speck.STAR ), 1 );
			}
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			int dmg = stronger() ? com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 12, 18 ) ) : com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 10, 16 ) );
			ch.damage( dmg, new Resonance() );
			hurtHero( ch, "ring_kill" );
		}
		if (seen){
			Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.4f, 1.6f );
		}
	}

	public static class Resonance {}

	// ── 굴절 광선 ──

	private static int sign( int v ){
		return Integer.signum( v );
	}

	//한 줄기: from에서 (dx,dy) 방향으로 수정·벽에 닿을 때까지. 수정에 닿으면 depth만큼 양옆으로 갈라짐
	private void traceRay( int from, int dx, int dy, int depth, ArrayList<Integer> cells, ArrayList<Integer> segs ){
		int w = Dungeon.level.width();
		int x = from % w, y = from / w;
		int last = from;
		for (int k = 0; k < 14; k++){
			x += dx; y += dy;
			if (x < 0 || y < 0 || x >= w || y >= Dungeon.level.height()) break;
			int c = x + y * w;
			if (Dungeon.level.solid[c]){
				segs.add( from );
				segs.add( c );
				if (Dungeon.level.map[c] == Terrain.MINE_CRYSTAL && depth > 0){
					//수직인 두 방향으로 갈라짐 (갈라진 빛은 수정 바로 앞 칸에서 시작)
					traceRay( last, -dy, dx, depth - 1, cells, segs );
					traceRay( last, dy, -dx, depth - 1, cells, segs );
				}
				return;
			}
			if (c != pos && !cells.contains( c )) cells.add( c );
			last = c;
		}
		segs.add( from );
		segs.add( last );
	}

	private boolean aimBeam( Char target ){
		int w = Dungeon.level.width();
		int dx = sign( target.pos % w - pos % w ), dy = sign( target.pos / w - pos / w );
		if (dx == 0 && dy == 0) return false;
		ArrayList<Integer> cells = new ArrayList<>();
		ArrayList<Integer> segs = new ArrayList<>();
		//곧은 8방향이 아니면 영웅을 똑바로 노리는 줄을 따라감
		Ballistica aim = new Ballistica( pos, target.pos, Ballistica.STOP_SOLID );
		int dirX = dx, dirY = dy;
		int start = pos, last = pos;
		for (int c : aim.subPath( 1, aim.dist )){
			if (Dungeon.level.solid[c]){
				segs.add( start );
				segs.add( c );
				if (Dungeon.level.map[c] == Terrain.MINE_CRYSTAL){
					int depth = stronger() ? 2 : 1;
					int px = c % w - last % w, py = c / w - last / w;
					dirX = sign( px ); dirY = sign( py );
					traceRay( last, -dirY, dirX, depth - 1, cells, segs );
					traceRay( last, dirY, -dirX, depth - 1, cells, segs );
				}
				start = -1;
				break;
			}
			if (!cells.contains( c )) cells.add( c );
			last = c;
		}
		if (start != -1){
			segs.add( start );
			segs.add( last );
		}
		if (cells.isEmpty()) return false;

		beamCells = new int[cells.size()];
		for (int i = 0; i < beamCells.length; i++){
			beamCells[i] = cells.get( i );
			GameScene.targetedCell( beamCells[i], CrystalDM300.WARN_COLOR, 1f );
		}
		beamSegs = new int[segs.size()];
		for (int i = 0; i < beamSegs.length; i++) beamSegs[i] = segs.get( i );

		if (sprite != null) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "beam" ) );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 1.6f );
		if (!beamWarned && Dungeon.level.heroFOV[pos]){
			beamWarned = true;
			GLog.w( Messages.get( this, "beam_warn" ) );
		}
		Dungeon.hero.interrupt();
		return true;
	}

	private void fireBeam(){
		int[] cells = beamCells, segs = beamSegs;
		beamCells = null;
		beamSegs = null;
		beamCD = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.pace( stronger() ? 4 : 5 );

		if (segs != null){
			for (int i = 0; i + 1 < segs.length; i += 2){
				int a = segs[i], b = segs[i+1];
				if (!Dungeon.level.heroFOV[a] && !Dungeon.level.heroFOV[b]) continue;
				Beam beam = new Beam.LightRay( DungeonTilemap.raisedTileCenterToWorld( a ), DungeonTilemap.raisedTileCenterToWorld( b ) );
				beam.hardlight( 0.45f, 0.8f, 1f );
				GameScene.effect( beam );
			}
		}
		Sample.INSTANCE.play( Assets.Sounds.RAY );
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			int dmg = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 12, 20 ) );
			ch.damage( dmg, new Refraction() );
			if (ch.sprite != null) ch.sprite.flash();
			hurtHero( ch, "beam_kill" );
		}
	}

	public static class Refraction {}

	// ── 결정 성장 ──

	private void aimGrow( Char target ){
		int n = stronger() ? 3 : 2;
		ArrayList<Integer> cand = new ArrayList<>();
		for (int i = 0; i < Dungeon.level.length(); i++){
			int d = Dungeon.level.distance( i, target.pos );
			if (d >= 2 && d <= 4 && canGrow( i )) cand.add( i );
		}
		Random.shuffle( cand );
		ArrayList<Integer> pick = new ArrayList<>();
		for (int c : cand){
			if (pick.size() >= n) break;
			pick.add( c );
		}
		//가끔 핵 바로 옆에도 다시 갑주가 자람
		if (Random.Int( 3 ) == 0){
			ArrayList<Integer> near = new ArrayList<>();
			for (int k : PathFinder.NEIGHBOURS8) if (canGrow( pos + k )) near.add( pos + k );
			if (!near.isEmpty()) pick.add( Random.element( near ) );
		}
		growCD = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.pace( stronger() ? 5 : 7 );
		if (pick.isEmpty()) return;
		growCells = new int[pick.size()];
		for (int i = 0; i < growCells.length; i++){
			growCells[i] = pick.get( i );
			GameScene.targetedCell( growCells[i], CrystalDM300.WARN_COLOR, 1f );
			if (Dungeon.level.heroFOV[growCells[i]]) CellEmitter.get( growCells[i] ).burst( Speck.factory( Speck.STAR ), 2 );
		}
	}

	private void doGrow(){
		int[] cells = growCells;
		growCells = null;
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (ch != null){
				//그 자리에 서 있었으면 솟는 결정에 찔림 (덩어리는 생기지 않음)
				if (foe( ch )){
					ch.damage( com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 6, 10 ) ), new Resonance() );
					hurtHero( ch, "grow_kill" );
				}
				continue;
			}
			growCluster( c );
		}
	}

	// ── 둘레 8칸 파편 ──

	private void aimBurst(){
		burstAimed = true;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (!Dungeon.level.solid[c]) GameScene.targetedCell( c, CrystalDM300.WARN_COLOR, 1f );
		}
		if (sprite != null) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "burst" ) );
		Dungeon.hero.interrupt();
	}

	private void doBurst(){
		burstAimed = false;
		burstCD = com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.pace( 4 );
		Sample.INSTANCE.play( Assets.Sounds.SHATTER );
		PixelScene.shake( 2, 0.4f );
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (Dungeon.level.heroFOV[c] && !Dungeon.level.solid[c]) Splash.at( c, 0x66B3FF, 4 );
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			ch.damage( com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 12, 20 ) ), new Resonance() );
			hurtHero( ch, "burst_kill" );
			if (ch.isAlive()){
				Ballistica knock = new Ballistica( ch.pos, ch.pos + n, Ballistica.MAGIC_BOLT );
				WandOfBlastWave.throwChar( ch, knock, 1, false, true, this );
			}
		}
	}

	// ── 결정 갑주 ──

	public boolean armored(){
		for (int n : PathFinder.NEIGHBOURS8){
			if (Dungeon.level.map[pos + n] == Terrain.MINE_CRYSTAL) return true;
		}
		return false;
	}

	@Override
	public void damage( int dmg, Object src ) {
		if (dmg > 0 && armored() && !(src instanceof ResonanceBreak)){
			dmg = (dmg + 1) / 2;
			if (sprite != null) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "armored" ) );
			if (!armorWarned){
				armorWarned = true;
				GLog.w( Messages.get( this, "armor_hint" ) );
			}
		}
		int preHP = HP;
		super.damage( dmg, src );
		int taken = preHP - HP;
		if (taken > 0){
			LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
			if (lock != null && !isImmune( src.getClass() )){
				if (stronger()) lock.addTime( taken / 2f );
				else            lock.addTime( taken );
			}
			if (sprite instanceof CrystalSpireSprite) ((CrystalSpireSprite) sprite).updateIdle();
		}
	}

	public static class ResonanceBreak {}

	// ── 수정 덩어리 (낙석·성장으로 생기고, 두 번 내리치면 부서짐) ──

	public static CrystalCore core(){
		if (Dungeon.level == null) return null;
		for (Mob m : Dungeon.level.mobs){
			if (m instanceof CrystalCore && m.isAlive()) return (CrystalCore) m;
		}
		return null;
	}

	public static boolean isCluster( int cell ){
		return Dungeon.level instanceof CavesBossLevel && cell >= 0 && cell < Dungeon.level.length()
				&& Dungeon.level.map[cell] == Terrain.MINE_CRYSTAL;
	}

	private static int clusterCount(){
		int n = 0;
		for (int i = 0; i < Dungeon.level.length(); i++) if (Dungeon.level.map[i] == Terrain.MINE_CRYSTAL) n++;
		return n;
	}

	private static boolean canGrow( int cell ){
		if (!(Dungeon.level instanceof CavesBossLevel)) return false;
		if (cell < 0 || cell >= Dungeon.level.length() || !Dungeon.level.insideMap( cell )) return false;
		int t = Dungeon.level.map[cell];
		if (t != Terrain.EMPTY && t != Terrain.EMPTY_DECO && t != Terrain.EMPTY_SP && t != Terrain.INACTIVE_TRAP) return false;
		if (Actor.findChar( cell ) != null || Dungeon.level.heaps.get( cell ) != null) return false;
		if (!CavesBossLevel.mainArena.inside( Dungeon.level.cellToPoint( cell ) )) return false;
		for (int p : CavesBossLevel.pylonPositions) if (Dungeon.level.distance( cell, p ) <= 1) return false;
		return true;
	}

	public static void growCluster( int cell ){
		if (!canGrow( cell ) || clusterCount() >= 16) return;
		com.shatteredpixel.shatteredpixeldungeon.levels.Level.set( cell, Terrain.MINE_CRYSTAL );
		GameScene.updateMap( cell );
		if (Dungeon.level.heroFOV[cell]){
			Splash.at( cell, 0x66B3FF, 6 );
			CellEmitter.get( cell ).burst( Speck.factory( Speck.STAR ), 3 );
		}
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.4f, 0.8f );
		Dungeon.observe();
	}

	//영웅이 수정 덩어리를 내리침 (두 번이면 부서짐)
	public static void hitCluster( int cell ){
		CrystalCore c = core();
		if (c == null){
			shatterCluster( cell, true );
			return;
		}
		int h = (c.clusterHits.containsKey( cell ) ? c.clusterHits.get( cell ) : 0) + 1;
		if (h >= 2){
			c.clusterHits.remove( cell );
			shatterCluster( cell, true );
		} else {
			c.clusterHits.put( cell, h );
			Splash.at( cell, 0x66B3FF, 4 );
			Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.5f, 1.4f );
			GLog.i( Messages.get( CrystalCore.class, "cluster_crack" ) );
		}
	}

	public static void shatterCluster( int cell, boolean byHero ){
		if (Dungeon.level.map[cell] != Terrain.MINE_CRYSTAL) return;
		com.shatteredpixel.shatteredpixeldungeon.levels.Level.set( cell, Terrain.EMPTY_DECO );
		for (int i : PathFinder.NEIGHBOURS9){
			if (cell + i >= 0 && cell + i < Dungeon.level.length()) GameScene.updateMap( cell + i );
		}
		if (Dungeon.level.heroFOV[cell]){
			Splash.at( cell, 0x66B3FF, 12 );
			CellEmitter.center( cell ).burst( Speck.factory( Speck.STAR ), 5 );
			PixelScene.shake( 1, 0.3f );
		}
		Sample.INSTANCE.play( Assets.Sounds.SHATTER );

		CrystalCore core = core();
		if (core != null) core.clusterHits.remove( cell );
		for (int n : PathFinder.NEIGHBOURS8){
			Char ch = Actor.findChar( cell + n );
			if (ch == null || !ch.isAlive()) continue;
			if (ch == core){
				//핵 바로 옆 덩어리가 깨지면 공명이 끊겨 크게 다침
				ch.damage( com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( stronger() ? 10 : 12 ), new ResonanceBreak() );
				if (ch.sprite != null) ch.sprite.showStatus( CharSprite.NEGATIVE, Messages.get( CrystalCore.class, "resonance_break" ) );
				continue;
			}
			if (ch instanceof DM300 || ch instanceof Pylon) continue;
			if (byHero && ch == Dungeon.hero) continue; //깨는 이는 다치지 않음
			ch.damage( com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 4, 8 ) ), new ResonanceBreak() );
			if (ch.isAlive()) Buff.prolong( ch, Blindness.class, 1f );
			else if (ch == Dungeon.hero){
				Dungeon.fail( new ResonanceBreak() );
				GLog.n( Messages.get( CrystalCore.class, "grow_kill" ) );
			}
		}
		Dungeon.observe();
	}

	// ── 죽음 ──

	@Override
	public void die( Object cause ) {
		super.die( cause );

		GameScene.bossSlain();
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (Dungeon.level.map[i] == Terrain.MINE_CRYSTAL) shatterCluster( i, true );
		}
		Dungeon.level.unseal();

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
		if (beacon != null) beacon.upgrade();

		yell( Messages.get( this, "defeated" ) );
	}

	@Override
	public String description() {
		String desc = super.description();
		if (armored()) desc += "\n\n" + Messages.get( this, "desc_armored" );
		return desc;
	}

	{
		immunities.add( Sleep.class );
		immunities.add( Paralysis.class );
		immunities.add( Terror.class );
		immunities.add( Charm.class );
		immunities.add( Amok.class );
		immunities.add( Vertigo.class );
		immunities.add( Slow.class );
		immunities.add( Frost.class );
		immunities.add( Blindness.class );
	}

	// ── 저장 ──

	private static final String RING = "ring";
	private static final String CDS = "cooldowns";
	private static final String BEAM_C = "beam_cells";
	private static final String BEAM_S = "beam_segs";
	private static final String GROW = "grow";
	private static final String BURST = "burst";
	private static final String HIT_C = "hit_cells";
	private static final String HIT_N = "hit_counts";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( RING, new int[]{ ringR, ringTimer } );
		bundle.put( CDS, new int[]{ beamCD, growCD, burstCD } );
		if (beamCells != null){
			bundle.put( BEAM_C, beamCells );
			bundle.put( BEAM_S, beamSegs );
		}
		if (growCells != null) bundle.put( GROW, growCells );
		bundle.put( BURST, burstAimed );
		int[] hc = new int[clusterHits.size()], hn = new int[clusterHits.size()];
		int k = 0;
		for (int c : clusterHits.keySet()){
			hc[k] = c;
			hn[k] = clusterHits.get( c );
			k++;
		}
		bundle.put( HIT_C, hc );
		bundle.put( HIT_N, hn );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		if (bundle.contains( RING )){
			int[] r = bundle.getIntArray( RING );
			ringR = r[0]; ringTimer = r[1];
		}
		if (bundle.contains( CDS )){
			int[] c = bundle.getIntArray( CDS );
			beamCD = c[0]; growCD = c[1]; burstCD = c[2];
		}
		beamCells = bundle.contains( BEAM_C ) ? bundle.getIntArray( BEAM_C ) : null;
		beamSegs = bundle.contains( BEAM_S ) ? bundle.getIntArray( BEAM_S ) : null;
		growCells = bundle.contains( GROW ) ? bundle.getIntArray( GROW ) : null;
		burstAimed = bundle.getBoolean( BURST );
		clusterHits.clear();
		if (bundle.contains( HIT_C )){
			int[] hc = bundle.getIntArray( HIT_C ), hn = bundle.getIntArray( HIT_N );
			for (int i = 0; i < hc.length; i++) clusterHits.put( hc[i], hn[i] );
		}
		BossHealthBar.assignBoss( this );
		BossHealthBar.bleed( true );
	}
}
