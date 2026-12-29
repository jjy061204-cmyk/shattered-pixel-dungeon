/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대한 도서관 보스(25층): 잠식된 도서관장 (12-29)
 *  공중에 조금 떠서 마도서를 읽는 사람 크기의 보스. 모든 기술은 ChampionStrike로 예고하고, 시간제한은 없음
 *  읽기 쉽게 (12-29, 사용자 요청): 바닥에는 한 번에 한 가지 예고만 뜨고(정령과 번갈아 씀), 모양은 늘 반듯하며 구멍을 뚫지 않음
 *   주황 = 서가. 움직일 서가가 갈 쪽으로 덜컹거리다 두 턴 뒤 휩쓺. 영웅이 걸어서 벗어날 수 있는 수만 고르고, 국면이 오르면 둘·셋이 함께 움직임
 *   파랑 = 룬. 광선(한 칸 너비의 곧은 줄, 책장이 막아 줌)·문양(두 칸씩 띄운 줄무늬, 세로와 가로가 번갈아)은 한 턴 뒤 → 한 걸음 옆으로
 *             폭발(발밑의 3x3, 국면이 오르면 양옆·위아래에도)은 두 턴 뒤 → 두 걸음, 뒤쫓아 한 번 더
 *   보라 = 잉크. 도서관장에게서 퍼지는 좁은 부채꼴, 두 턴 뒤. 맞으면 앞이 보이지 않음
 *   원시 정령   — 바람·바위·번개의 정령을 불러냄. 정령이 하나 살아 있을 때마다 받는 피해가 20% 줄어듦
 *  체력 2/3·1/3에서 국면이 바뀌며 모든 서가가 새로 늘어섬 (LibraryBossLevel.rearrange)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.AbyssRoot;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.EarthCore;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.LightDarkShard;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionChapter;
import com.shatteredpixel.shatteredpixeldungeon.levels.LibraryBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.LibrarySprites;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.HashSet;

public class HeadLibrarian extends Mob implements ChampionStrike.Struck {

	{
		spriteClass = LibrarySprites.Keeper.class;

		HP = HT = strong() ? 1250 : 1000;
		EXP = 60;
		maxLvl = 99;
		defenseSkill = 25;
		viewDistance = 14;
		flying = true;

		state = PASSIVE;
		HUNTING = new Duel();

		properties.add( Property.BOSS );

		immunities.add( AllyBuff.class );
		immunities.add( Corruption.class );
	}

	//기술
	private static final int SHELF = 0, RAYS = 1, BURST = 2, INK = 3, SUMMON = 4, LATTICE = 5, COUNT = 6;
	private static final int REARRANGE = 6;

	private static boolean strong(){ return Dungeon.isChallenged( Challenges.STRONGER_BOSSES ); }

	private boolean awake = false;
	private boolean scolded = false;       //'관내 화기엄금'을 한 번 일러 줌
	private int phase = 0;                 //0·1·2
	private boolean shift = false;         //서가를 새로 늘어세워야 함
	private int wait = 1;                  //다음 기술까지 남은 턴
	private int combo = 0;                 //이어지는 박자
	private int last = -1;
	private int aimed = -1;                //지금 겨눈 기술
	private int[] plan = new int[0];       //움직일 서가 (LibraryBossLevel.slide), 광선이 닿는 끝 칸들, 폭발의 가운데 칸들
	private int rayFrom = -1;              //광선이 뻗는 칸
	private boolean breath = false;        //겨눈 기술이 막 터짐: 그 순간에는 평타를 치지 않음
	private int summonRest = 0, slip = 0;

	public int phase(){ return phase; }

	private LibraryBossLevel hall(){ return Dungeon.level instanceof LibraryBossLevel ? (LibraryBossLevel) Dungeon.level : null; }

	@Override
	public int damageRoll() { return Random.NormalIntRange( 24, 36 ); }

	@Override
	public int attackSkill( Char target ) { return 40; }

	@Override
	public int drRoll() { return super.drRoll() + Random.NormalIntRange( 0, 14 ); }

	// ───── 깨어남과 차례 ─────

	public void awaken(){
		if (awake) return;
		awake = true;
		state = HUNTING;
		enemy = Dungeon.hero;
		wait = 2;
		if (sprite != null) sprite.showAlert();
		BossHealthBar.assignBoss( this );
		yell( Messages.get( this, "notice" ) );
		if (hall() != null) hall().onFightStart();
		for (Char ch : Actor.chars()) if (ch instanceof DriedRose.GhostHero) ((DriedRose.GhostHero) ch).sayBoss();
	}

	@Override
	public boolean reset() { return true; }

	@Override
	public void beckon( int cell ) {}

	@Override
	protected boolean act() {
		if (!awake){
			spend( TICK );
			return true;
		}
		if (paralysed > 0) combo = 0;
		else if (ChampionStrike.pending( this )){
			spend( TICK );
			return true;
		}
		aimed = -1;
		if (state != HUNTING && state != FLEEING) state = HUNTING;
		if (paralysed <= 0 && shift && hall() != null){
			rearrange();
			return true;
		}
		if (wait > 0 && combo == 0) wait--;
		if (summonRest > 0 && servants().isEmpty()) summonRest--;
		if (slip > 0) slip--;
		return super.act();
	}

	private class Duel extends Mob.Hunting {
		@Override
		public boolean act( boolean enemyInFOV, boolean justAlerted ) {
			//서고 안의 일은 책장 너머라도 알고 있음 (광선과 잉크는 보일 때만)
			boolean known = enemy != null && enemy.isAlive() && enemy.invisible <= 0 && !isCharmedBy( enemy )
					&& (enemyInFOV || hall() != null && hall().locked && hall().inArena( enemy.pos ));
			if (!known){
				combo = 0;
				if (enemy == null && Dungeon.hero.invisible <= 0 && Dungeon.hero.isAlive()) enemy = Dungeon.hero;
				if (enemy == null || enemy.invisible > 0){
					spend( TICK );
					return true;
				}
				return super.act( enemyInFOV, justAlerted );
			}
			enemySeen = enemyInFOV;
			target = enemy.pos;

			if (combo > 0 && !crowded()){
				combo--;
				if (use( last, enemyInFOV, false )) return true;
				combo = 0;
			}
			if (wait <= 0){
				float[] w = weights( enemyInFOV );
				for (int tries = 0; tries < 4; tries++){
					if (last >= 0 && w[last] > 0 && tries < 2) w[last] *= 0.2f;
					float sum = 0;
					for (float f : w) sum += f;
					if (sum <= 0) break;
					int m = Random.chances( w );
					if (m < 0) break;
					combo = 0;
					if (use( m, enemyInFOV, true )){
						last = m;
						wait = phase == 2 || strong() ? 2 : 3;
						return true;
					}
					w[m] = 0;
				}
			}
			//붙은 적을 피해 책장 사이로 흩어짐
			int d = Dungeon.level.distance( pos, enemy.pos );
			if (enemyInFOV && d <= 1 && slip <= 0 && !rooted && Random.Int( 3 ) == 0 && drift()) return true;
			//겨눈 기술이 터진 바로 그 순간에 평타까지 치면, 한 걸음 비켜 피한 적도 같은 때에 맞아 피할 수 없는 공격이 됨 (12-29, 사용자 제보)
			if (breath){
				breath = false;
				sprite.turnTo( pos, enemy.pos );
				spend( TICK );
				return true;
			}
			if (enemyInFOV && !Dungeon.level.adjacent( pos, enemy.pos ) && d <= 3){
				sprite.turnTo( pos, enemy.pos );
				spend( TICK );
				return true;
			}
			return super.act( enemyInFOV, justAlerted );
		}
	}

	private boolean crowded(){
		for (LibraryMobs.Primal p : servants()) if (ChampionStrike.pending( p )) return true;
		return false;
	}

	private float[] weights( boolean seen ){
		float[] w = new float[COUNT];
		int d = Dungeon.level.distance( pos, enemy.pos );
		//정령이 겨누는 동안에는 기다림: 바닥의 예고는 한 번에 하나만 (정령도 도서관장이 겨누면 기다림)
		if (crowded()) return w;
		w[SHELF] = hall() != null ? 4 : 0;
		w[RAYS] = seen ? 3 : 0;
		w[BURST] = seen ? 2.5f : 0;
		w[INK] = seen && d <= 4 ? 2.5f : 0;
		w[SUMMON] = servants().isEmpty() && summonRest <= 0 ? 4 : 0;
		w[LATTICE] = phase >= 1 ? 2.5f : 0;
		return w;
	}

	private boolean use( int m, boolean seen, boolean first ){
		switch (m){
			case SHELF:   return shelves();
			case RAYS:    return seen && rays();
			case BURST:   return burst( first );
			case INK:     return seen && ink();
			case SUMMON:  return summon();
			case LATTICE: return lattice( first );
			default:      return false;
		}
	}

	// ───── 겨눔 ─────

	private ChampionStrike aim( int m, ChampionStrike.Style style, Collection<Integer> cells, int min, int max, float extra, boolean wide ){
		float k = strong() ? 1.15f : 1f;
		ChampionStrike s = ChampionStrike.aim( this, style, cells, Math.round( min * k ), Math.round( max * k ), extra, wide );
		aimed = m;
		breath = false;
		spend( ChampionStrike.delay( this ) + extra );
		return s;
	}

	private void call( String key ){
		if (sprite != null && (sprite.visible || Dungeon.level.heroFOV[pos])) sprite.showStatus( CharSprite.WARNING, Messages.get( this, key ) );
	}

	private void cast( int cell ){ if (sprite != null) sprite.zap( cell ); }

	private void command( int cell ){
		if (sprite instanceof LibrarySprites.Keeper) ((LibrarySprites.Keeper) sprite).command( cell );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 0.7f );
	}

	private static boolean floor( int c ){

		return Dungeon.level.insideMap( c ) && !Dungeon.level.solid[c];
	}

	private static ArrayList<Integer> square( int center, int r ){
		ArrayList<Integer> out = new ArrayList<>();
		int w = Dungeon.level.width(), cx = center % w, cy = center / w;
		for (int y = cy - r; y <= cy + r; y++) for (int x = cx - r; x <= cx + r; x++){
			if (x > 0 && y > 0 && x < w - 1 && y < Dungeon.level.height() - 1 && floor( x + y * w )) out.add( x + y * w );
		}
		return out;
	}

	// ── 서가 부리기 ──

	private static final int SHELF_EXTRA = 1;

	//영웅이 터지기 전까지 걸을 수 있는 칸 수 안에 겨눠진 칸을 벗어날 수 있는지
	static boolean canDodge( Collection<Integer> cells, float extra ){
		Hero hero = Dungeon.hero;
		if (!cells.contains( hero.pos )) return true;
		if (hero.rooted || hero.paralysed > 0) return false;
		int steps = (int) ((1 + extra) * Math.min( 1.5f, hero.speed() ));
		HashSet<Integer> seen = new HashSet<>(), edge = new HashSet<>();
		edge.add( hero.pos );
		seen.add( hero.pos );
		for (int i = 0; i < steps; i++){
			HashSet<Integer> next = new HashSet<>();
			for (int c : edge) for (int n : PathFinder.NEIGHBOURS8){
				int to = c + n;
				if (seen.contains( to ) || !Dungeon.level.insideMap( to ) || !Dungeon.level.passable[to] || Actor.findChar( to ) != null) continue;
				if (!cells.contains( to )) return true;
				seen.add( to );
				next.add( to );
			}
			edge = next;
		}
		return false;
	}

	private boolean shelves(){
		LibraryBossLevel l = hall();
		if (l == null) return false;
		ArrayList<LibraryBossLevel.Move> all = l.moves( pos );
		Collections.shuffle( all );
		ArrayList<LibraryBossLevel.Move> chosen = new ArrayList<>();
		HashSet<Integer> swept = new HashSet<>();
		int many = phase + 1;
		for (LibraryBossLevel.Move m : all){
			if (chosen.size() >= many) break;
			boolean first = chosen.isEmpty();
			//첫 서가는 반드시 적을 덮치고, 나머지는 그 둘레를 휩쓺
			if (first ? !m.swept.contains( enemy.pos ) : !near( m, enemy.pos, 3 ) || m.dist < 2) continue;
			boolean clash = false;
			for (LibraryBossLevel.Move o : chosen) if (o.row == m.row) clash = true;
			for (int c : m.swept) if (swept.contains( c )) clash = true;
			if (clash) continue;
			HashSet<Integer> union = new HashSet<>( swept );
			union.addAll( m.swept );
			chosen.add( m );
			if (canDodge( union, SHELF_EXTRA ) && l.keepsOpen( chosen )) swept = union;
			else chosen.remove( m );
		}
		if (chosen.isEmpty()) return false;
		plan = new int[chosen.size() * 4];
		for (int i = 0; i < chosen.size(); i++){
			plan[i * 4] = chosen.get( i ).row;
			plan[i * 4 + 1] = chosen.get( i ).step;
			plan[i * 4 + 2] = chosen.get( i ).dist;
		}
		call( "shelf" );
		command( enemy.pos );
		l.brace( plan, aim( SHELF, ChampionStrike.Style.SHELF, swept, 30, 44, SHELF_EXTRA, true ) );
		return true;
	}

	private static boolean near( LibraryBossLevel.Move m, int cell, int r ){
		for (int c : m.swept) if (Dungeon.level.distance( c, cell ) <= r) return true;
		return false;
	}

	//국면이 바뀜: 가운데로 돌아와 모든 서가를 새로 늘어세움
	private void rearrange(){
		HashSet<Integer> cells = LibraryBossLevel.layoutCells( phase );
		int to = LibraryBossLevel.CENTER;
		if (pos != to && !rooted){
			if (Actor.findChar( to ) != null || Dungeon.level.solid[to]){
				to = -1;
				for (int n : PathFinder.NEIGHBOURS8){
					int c = LibraryBossLevel.CENTER + n;
					if (Dungeon.level.passable[c] && Actor.findChar( c ) == null && !cells.contains( c )) to = c;
				}
			}
			if (to != -1) ScrollOfTeleportation.appear( this, to );
		}
		combo = 0;
		wait = 2;
		summonRest = 0;
		call( "rearrange" );
		command( Dungeon.hero.pos );
		ChampionStrike s = aim( REARRANGE, ChampionStrike.Style.SHELF, cells, 30, 44, SHELF_EXTRA, true );
		if (hall() != null) hall().brace( null, s );
	}

	// ── 고대 마법 ──

	private static final int RAY_LENGTH = 11, RAY_GAP = 30;

	//한 줄기가 적을 곧장 꿰뚫고 나머지가 양옆으로 벌어짐. 광선마다 한 칸 너비의 줄 하나
	private boolean rays(){
		int w = Dungeon.level.width(), n = phase == 0 ? 3 : 5;
		double turn = Math.atan2( enemy.pos / w - pos / w, enemy.pos % w - pos % w );
		HashSet<Integer> cells = new HashSet<>();
		int[] ends = new int[n];
		for (int i = 0; i < n; i++){
			int side = i - (n - 1) / 2;
			ends[i] = ray( side == 0 ? enemy.pos : toward( turn + Math.toRadians( side * RAY_GAP ) ), cells );
		}
		cells.remove( pos );
		if (!cells.contains( enemy.pos )) return false;   //책장이 막아 줌
		plan = ends;
		rayFrom = pos;
		call( "rays" );
		cast( enemy.pos );
		aim( RAYS, ChampionStrike.Style.RUNE, cells, 24, 36, 0, false ).sparse();
		return true;
	}

	//그쪽으로 가장 멀리 있는 칸 (방 밖으로 나가지 않게)
	private int toward( double angle ){
		int w = Dungeon.level.width(), h = Dungeon.level.height();
		for (int k = RAY_LENGTH; k > 0; k--){
			int x = pos % w + (int) Math.round( Math.cos( angle ) * k ), y = pos / w + (int) Math.round( Math.sin( angle ) * k );
			if (x > 0 && y > 0 && x < w - 1 && y < h - 1) return x + y * w;
		}
		return pos;
	}

	//벽이나 책장에 막힐 때까지 지나는 칸을 cells에 더하고 마지막 칸을 돌려줌. 그려지는 광선도 이 줄을 따름
	private int ray( int to, HashSet<Integer> cells ){
		if (to == pos) return pos;
		int end = pos;
		Ballistica b = new Ballistica( pos, to, Ballistica.WONT_STOP );
		for (int i = 1; i < b.path.size() && i <= RAY_LENGTH; i++){
			int c = b.path.get( i );
			if (!Dungeon.level.insideMap( c ) || !floor( c )) break;
			cells.add( c );
			end = c;
		}
		return end;
	}

	private static final int BURST_EXTRA = 1, BURST_GAP = 4;

	//발밑의 3x3. 2국면부터는 양옆에, 3국면에는 위아래에도 — 사이마다 한 칸씩 길이 남음
	private boolean burst( boolean first ){
		if (first) combo = 1;   //한 번 더 뒤쫓음
		int w = Dungeon.level.width(), at = enemy.pos;
		HashSet<Integer> cells = new HashSet<>( square( at, 1 ) );
		ArrayList<Integer> mids = new ArrayList<>();
		mids.add( at );
		for (int i = 0; i < 2 * phase; i++){
			int x = at % w + (i == 0 ? -BURST_GAP : i == 1 ? BURST_GAP : 0), y = at / w + (i == 2 ? -BURST_GAP : i == 3 ? BURST_GAP : 0);
			if (x < 1 || y < 1 || x >= w - 1 || y >= Dungeon.level.height() - 1) continue;
			ArrayList<Integer> q = square( x + y * w, 1 );
			if (!q.contains( x + y * w ) || q.size() < 5) continue;   //책장이나 벽 속
			mids.add( x + y * w );
			cells.addAll( q );
		}
		cells.remove( pos );
		if (!canDodge( cells, BURST_EXTRA )){   //구석에 몰렸으면 발밑 하나만
			cells = new HashSet<>( square( at, 1 ) );
			cells.remove( pos );
			mids.clear();
			mids.add( at );
		}
		plan = new int[mids.size()];
		for (int i = 0; i < plan.length; i++) plan[i] = mids.get( i );
		call( "burst" );
		cast( at );
		aim( BURST, ChampionStrike.Style.RUNE, cells, 20, 30, BURST_EXTRA, canDodge( cells, BURST_EXTRA ) );
		return true;
	}

	private static final int INK_EXTRA = 1;

	private boolean ink(){
		ArrayList<Integer> cells = new ArrayList<>();
		ConeAOE cone = new ConeAOE( new Ballistica( pos, enemy.pos, Ballistica.WONT_STOP ), 5, 60, Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );
		for (int c : cone.cells) if (c != pos && floor( c ) && Dungeon.level.trueDistance( c, pos ) <= 5.2f) cells.add( c );
		if (!cells.contains( enemy.pos ) || !canDodge( cells, INK_EXTRA )) return false;
		call( "ink" );
		cast( enemy.pos );
		aim( INK, ChampionStrike.Style.VIOLET, cells, 24, 34, INK_EXTRA, true ).hex( Blindness.class, 3f );
		return true;
	}

	//두 칸씩 띄운 줄무늬. 영웅이 선 줄이 반드시 들어가고, 박자마다 세로와 가로가 바뀜
	private boolean lattice( boolean first ){
		if (first) combo = phase;
		boolean down = (phase - combo) % 2 == 0;
		int w = Dungeon.level.width(), line = down ? enemy.pos % w : enemy.pos / w;
		ArrayList<Integer> cells = new ArrayList<>();
		for (int c : square( enemy.pos, 6 )) if (((down ? c % w : c / w) - line) % 3 == 0 && c != pos) cells.add( c );
		call( "lattice" );
		cast( enemy.pos );
		aim( LATTICE, ChampionStrike.Style.RUNE, cells, 20, 30, 0, false ).sparse();
		return true;
	}

	// ── 원시 정령 소환술 ──

	private ArrayList<LibraryMobs.Primal> servants(){
		ArrayList<LibraryMobs.Primal> out = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof LibraryMobs.Primal && m.isAlive() && m.alignment == alignment) out.add( (LibraryMobs.Primal) m );
		return out;
	}

	@SuppressWarnings("unchecked")
	private boolean summon(){
		ArrayList<Integer> spots = new ArrayList<>();
		for (int c : square( pos, 6 )) if (Dungeon.level.passable[c] && Actor.findChar( c ) == null && Dungeon.level.distance( c, enemy.pos ) >= 3 && (hall() == null || hall().inArena( c ))) spots.add( c );
		if (spots.isEmpty()) return false;
		ArrayList<Class<? extends LibraryMobs.Primal>> kinds = new ArrayList<>();
		kinds.add( LibraryMobs.Gale.class );
		kinds.add( LibraryMobs.Boulder.class );
		kinds.add( LibraryMobs.Bolt.class );
		Collections.shuffle( kinds );
		for (int i = 0; i <= phase && i < 3 && !spots.isEmpty(); i++){
			int at = spots.remove( Random.Int( spots.size() ) );
			LibraryMobs.Primal p = Reflection.newInstance( kinds.get( i ) );
			p.pos = at;
			p.enemy = enemy;
			GameScene.add( p, 2f );
			ScrollOfTeleportation.appear( p, at );
			if (Dungeon.level.heroFOV[at]) MageFX.play( com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet.A_BLINK, MageFX.floor( at ) );
		}
		summonRest = 14;
		call( "summon" );
		command( enemy.pos );
		if (Random.Int( 2 ) == 0) yell( Messages.get( this, "summon_say" ) );
		spend( TICK );
		return true;
	}

	//붙은 적에게서 책장 사이로 물러남 (공격이 아님)
	private boolean drift(){
		ArrayList<Integer> out = new ArrayList<>();
		for (int c : square( enemy.pos, 6 )){
			if (Dungeon.level.distance( c, enemy.pos ) >= 4 && Dungeon.level.passable[c] && Actor.findChar( c ) == null && fieldOfView[c] && (hall() == null || hall().inArena( c ))) out.add( c );
		}
		if (out.isEmpty()) return false;
		int old = pos;
		LibrarySprites.pages( old, 10 );
		ScrollOfTeleportation.appear( this, Random.element( out ) );
		LibrarySprites.pages( pos, 10 );
		slip = phase == 2 ? 8 : 11;
		spend( TICK );
		return true;
	}

	// ── 터진 뒤 ──

	@Override
	public void onStrike( boolean hit, int from ) {
		LibraryBossLevel l = hall();
		breath = true;
		switch (aimed){
			case SHELF:
				if (l != null) l.slide( plan );
				break;
			case REARRANGE:
				shift = false;
				if (l != null) l.rearrange( phase );
				break;
			case BURST:
				for (int c : plan) if (Dungeon.level.heroFOV[c]) MageFX.play( com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet.A_HIT, c );
				break;
			case RAYS:
				if (sprite != null && sprite.parent != null && (sprite.visible || Dungeon.level.heroFOV[pos])){
					int book = rayFrom >= 0 ? rayFrom : from;
					for (int c : plan){
						if (c == book || c < 0 || c >= Dungeon.level.length()) continue;
						Beam b = new Beam.DeathRay( MageFX.middle( book ), MageFX.middle( c ) );
						b.hardlight( 0.35f, 0.85f, 1f );
						sprite.parent.add( b );
					}
					Sample.INSTANCE.play( Assets.Sounds.RAY, 0.8f, 1.1f );
				}
				break;
			default: break;
		}
		aimed = -1;
	}

	// ───── 피해와 국면 ─────

	@Override
	public void damage( int dmg, Object src ) {
		if (com.shatteredpixel.shatteredpixeldungeon.levels.BossGate.shut( this )){   //보스방 밖에서는 통하지 않고 깨어나지도 않음
			super.damage( dmg, src );
			return;
		}
		if (!awake) awaken();
		int helpers = servants().size();
		if (dmg > 0 && helpers > 0) dmg = Math.max( 1, Math.round( dmg * (1 - 0.2f * Math.min( 3, helpers )) ) );
		int floor = phase == 0 ? HT * 2 / 3 : phase == 1 ? HT / 3 : 0, before = HP;
		if (floor > 0 && HP > floor) dmg = Math.min( dmg, HP - floor + shielding() );
		super.damage( dmg, src );
		int lost = before - HP;
		LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
		if (lock != null && lost > 0 && !isImmune( src.getClass() )) lock.addTime( strong() ? lost / 2f : lost );
		if (phase < 2 && HP <= floor && isAlive()){
			phase++;
			shift = true;
			combo = 0;
			if (phase == 2) BossHealthBar.bleed( true );
			yell( Messages.get( this, "phase_" + phase ) );
			if (hall() != null) hall().musicLater();
		}
	}

	@Override
	public boolean isAlive() {
		//국면을 건너뛰지 않음
		return super.isAlive() || awake && phase < 2 && HT > 0 && buffs() != null && !gone;
	}

	private boolean gone = false;

	@Override
	public boolean add( Buff buff ) {
		boolean done = super.add( buff );
		if (done && buff instanceof Burning && awake && !scolded){
			scolded = true;
			yell( Messages.get( this, "fire" ) );
		}
		return done;
	}

	@Override
	public void destroy() {
		gone = true;
		super.destroy();
	}

	@Override
	public void die( Object cause ) {
		int where = pos;
		gone = true;
		for (LibraryMobs.Primal p : servants()) p.scatter();

		GameScene.bossSlain();
		if (strong()) Badges.validateBossChallengeCompleted();
		else Statistics.qualifiedForBossChallengeBadge = false;
		if (Statistics.bossScores.length > 4) Statistics.bossScores[4] += 5000;

		super.die( cause );

		if (hall() != null) hall().onBossDefeated( where );
		DimensionChapter.spawnAmulet( Dungeon.level, where );
		//서고에 간직되어 있던 유물 하나 (합성 재료)
		DimensionChapter.dropBeside( Random.oneOf( new AbyssRoot(), new LightDarkShard(), new EarthCore() ), where );
		yell( Messages.get( this, "defeated" ) );
		DimensionChapter.ensureAmulet();
	}

	@Override
	public String description() {
		String d = super.description();
		int n = Dungeon.level == null || !awake ? 0 : servants().size();
		if (n > 0) d += "\n\n" + Messages.get( this, "guarded", n * 20 );
		return d;
	}

	// ───── 저장 ─────

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "awake", awake );
		b.put( "scolded", scolded );
		b.put( "phase", phase );
		b.put( "shift", shift );
		b.put( "wait", wait );
		b.put( "combo", combo );
		b.put( "last", last );
		b.put( "aimed", aimed );
		b.put( "plan", plan );
		b.put( "ray_from", rayFrom );
		b.put( "summon_rest", summonRest );
		b.put( "slip", slip );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		awake = b.getBoolean( "awake" );
		scolded = b.getBoolean( "scolded" );
		phase = b.getInt( "phase" );
		shift = b.getBoolean( "shift" );
		wait = b.getInt( "wait" );
		combo = b.getInt( "combo" );
		last = b.getInt( "last" );
		aimed = b.getInt( "aimed" );
		plan = b.getIntArray( "plan" );
		if (plan == null) plan = new int[0];
		rayFrom = b.contains( "ray_from" ) ? b.getInt( "ray_from" ) : -1;
		summonRest = b.getInt( "summon_rest" );
		slip = b.getInt( "slip" );
		if (awake){
			BossHealthBar.assignBoss( this );
			if (phase == 2) BossHealthBar.bleed( true );
		}
	}
}
