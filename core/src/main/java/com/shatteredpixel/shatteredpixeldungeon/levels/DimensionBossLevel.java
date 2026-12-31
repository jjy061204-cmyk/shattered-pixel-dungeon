/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층: 요그제바 분체전 (깨어진 이차원의 끝)
 *
 *  1페이즈: 드워프 제왕의 방(옥좌만 뺌)을 옮겨 놓은 막힌 방. 입구 복도 → 아래 문 → 방.
 *           방에 들어서면 문이 잠기고, 비어 있는 옥좌 자리에 분체가 투사됨
 *  체력 50%: 분체가 뒤(위쪽) 벽을 부수고 나가고, 방의 네 벽이 세 차례에 걸쳐 무너짐
 *           (위쪽 → 양옆 → 아래쪽·복도). 무너진 벽은 잔해 바닥이 됨
 *  2페이즈: 방을 둘러싸고 있던 '깨진 차원 바닥'(하수도·감옥·광산·도시·악마의 전당 바닥 조각을
 *           이어 붙인 넓은 바닥, 이음매마다 균열)까지 이어진 큰 보스방.
 *           네 모서리의 균열 발판에서 힘의 가지가 뻗고, 바닥이 허공으로 무너지기도 함(1턴 전 표시)
 *
 *  - 허공(CHASM)은 무너진 바닥에만 생김. 빠지면 가까운 바닥으로 튕겨 나오며 다침
 *  - 방(과 복도)은 끝까지 무너지지 않음. 분체가 쓰러지면 무너진 바닥은 다시 이어짐
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Bones;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.TimeField;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.TimeCircle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.Chasm;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.Painter;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTileSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.Tilemap;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

public class DimensionBossLevel extends Level {

	{
		color1 = 0x5A2A9A;
		color2 = 0xB08CFF;
	}

	//12-28 새 배치: 싸우는 바닥(25x24)을 돌 난간으로 두르고, 그 바깥은 허공을 넓게 두어 큰 기사의 몸이 벽에 잘리지 않게 함 (사용자 요청)
	public static final int W = 35, H = 37;
	//싸우는 바닥
	private static final int FL_L = 5, FL_T = 8, FL_R = 29, FL_B = 31;

	//드워프 제왕의 방(CityBossLevel의 arena, x 1~13 · y 25~37)을 옮겨 놓은 자리: 원작 좌표 + (OX, OY)에 이 층이 밀린 만큼(sx, sy)을 더함
	private static final int OX = 7, OY = -18;
	//방 (벽 포함)
	private static final int AR_L = 8, AR_T = 7, AR_R = 20, AR_B = 19;
	//입구 복도 (벽 포함)
	private static final int COR_L = 13, COR_T = 20, COR_R = 15, COR_B = 24;
	//방 가운데 (옥좌가 있던 자리)
	private static final int CX = 14, CY = 13;
	//벽을 부수고 나간 분체가 내려서는 곳 (예전 배치)
	private static final int BREACH_X = 14, BREACH_Y = 3;

	//방과 복도가 밀린 만큼. 예전 저장(29x29)은 0, 0
	private int sx = 3, sy = 6;
	//바깥이 허공과 난간인 새 배치인지
	private boolean fenced = true;

	//바깥 바닥 조각이 가져온 지역
	public static final int Z_SEWERS = 0, Z_PRISON = 1, Z_CAVES = 2, Z_CITY = 3, Z_HALLS = 4;
	private static final int ZONES = 5;

	//무너뜨릴 수 있는 바닥 수 상한 (시간 제한처럼 되지 않게)
	private static final int MAX_COLLAPSE = 120;

	private int center = -1;
	private final int[] rifts = new int[4];
	private final int[] pedestals = new int[4];
	private int door = -1;
	private int[] zone;

	private boolean opened = false;
	private int crumbled = 0;
	private boolean bossDefeated = false;
	private boolean legacy = false;

	//무너진 바닥 칸 → 원래 지형 (분체가 쓰러지면 되돌림)
	private final HashMap<Integer, Integer> collapsed = new HashMap<>();

	@Override
	public String tilesTex() {
		return legacy ? Assets.Environment.TILES_HALLS : Assets.Environment.TILES_CITY;
	}

	@Override
	public String waterTex() {
		return legacy ? Assets.Environment.WATER_HALLS : Assets.Environment.WATER_CITY;
	}

	@Override
	public String entryText() {
		return bossDefeated ? null : Messages.get( this, "entry" );
	}

	@Override
	public void playLevelMusic() {
		if (locked && BossHealthBar.isAssigned()){
			if (BossHealthBar.isBleeding()){
				Music.INSTANCE.play( Assets.Music.HALLS_BOSS_FINALE, true );
			} else {
				Music.INSTANCE.play( Assets.Music.HALLS_BOSS, true );
			}
		} else if (!bossDefeated){
			Music.INSTANCE.end();
		} else {
			Music.INSTANCE.play( Assets.Music.THEME_FINALE, true );
		}
	}

	//싸우는 동안에는 방 전체가 (벽이 무너진 뒤로는 허공 너머까지) 보임 (12-28, 사용자 요청)
	@Override
	public void updateFieldOfView( Char c, boolean[] fieldOfView ) {
		super.updateFieldOfView( c, fieldOfView );
		if (legacy || c != Dungeon.hero || !c.isAlive() || (!locked && !opened)) return;
		if (c.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness.class ) != null) return;
		for (int i = 0; i < length() && i < fieldOfView.length; i++){
			if (opened || inInner( i )) fieldOfView[i] = true;
		}
		if (fieldOfView == heroFOV){
			for (int i = 0; i < length() && i < visited.length; i++) if (fieldOfView[i]) visited[i] = true;
			GameScene.updateFog();
		}
	}

	//싸우는 동안 화면을 넓게: 짧은 쪽으로 tiles 타일이 들어오게 물러남 (그 뒤로 손으로 바꾸면 바꾼 대로). 싸움이 끝나면 되돌림
	public static final float WIDE_ROOM = 10f, WIDE_OPEN = 12.5f;
	private static float zoomWas = 0;

	public void widen( final float tiles ){
		if (!fenced) return;
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				if (Camera.main == null || !(Game.scene() instanceof GameScene)) return;
				float z = Math.max( Math.max( 2, PixelScene.minZoom ), (float) Math.floor( Math.min( Game.width, Game.height ) / (tiles * DungeonTilemap.SIZE) ) );
				if (z >= Camera.main.zoom) return;
				if (zoomWas <= 0) zoomWas = Camera.main.zoom;
				Camera.main.zoom( z );
			}
		} );
	}

	private void narrow(){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				//이미 아뮬렛 장면으로 넘어갔으면 건드리지 않음 (그 장면이 지도만큼 커짐)
				if (zoomWas > 0 && Camera.main != null && Game.scene() instanceof GameScene && Camera.main.zoom < zoomWas) Camera.main.zoom( zoomWas );
				zoomWas = 0;
			}
		} );
	}

	public void playLevelMusicLater(){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				playLevelMusic();
			}
		} );
	}

	private int cell( int x, int y ){
		return x + y * width();
	}

	//방 좌표(원래 자리) → 칸
	private int at( int x, int y ){
		return cell( x + sx, y + sy );
	}

	@Override
	protected boolean build() {
		setSize( W, H );
		Arrays.fill( map, Terrain.CHASM );
		for (int x = 0; x < W; x++) map[cell( x, 0 )] = map[cell( x, H - 1 )] = Terrain.WALL;
		for (int y = 0; y < H; y++) map[cell( 0, y )] = map[cell( W - 1, y )] = Terrain.WALL;

		// ── 바깥: 깨진 차원 바닥 (모서리를 깎아 둥그스름하게) ──
		for (int y = FL_T; y <= FL_B; y++){
			for (int x = FL_L; x <= FL_R; x++){
				if (Math.min( x - FL_L, FL_R - x ) + Math.min( y - FL_T, FL_B - y ) >= 3) map[cell( x, y )] = Terrain.EMPTY;
			}
		}
		// ── 바닥 끝을 두르는 돌 난간 (그 너머는 허공) ──
		for (int y = 1; y < H - 1; y++){
			for (int x = 1; x < W - 1; x++){
				int c = cell( x, y );
				if (map[c] != Terrain.CHASM) continue;
				for (int n : new int[]{ -1, 1, -W, W, -W - 1, -W + 1, W - 1, W + 1 }){
					if (map[c + n] == Terrain.EMPTY){
						map[c] = Terrain.CUSTOM_DECO;
						break;
					}
				}
			}
		}

		// ── 드워프 제왕의 방 (옥좌 뺌) ──
		Painter.fill( this, AR_L + sx, AR_T + sy, AR_R - AR_L + 1, AR_B - AR_T + 1, Terrain.WALL );
		Painter.fillDiamond( this, AR_L + sx + 1, AR_T + sy + 1, 11, 11, Terrain.EMPTY );

		map[at( CX - 3, CY )] = Terrain.STATUE;
		map[at( CX - 4, CY )] = Terrain.STATUE;
		map[at( CX + 3, CY )] = Terrain.STATUE;
		map[at( CX + 4, CY )] = Terrain.STATUE;

		pedestals[0] = at( CX - 3, CY - 3 );
		pedestals[1] = at( CX + 3, CY - 3 );
		pedestals[2] = at( CX + 3, CY + 3 );
		pedestals[3] = at( CX - 3, CY + 3 );
		for (int p : pedestals) map[p] = Terrain.PEDESTAL;

		//입구에서 옥좌 자리까지 이어진 융단
		Painter.fill( this, CX + sx, CY + sy + 1, 1, 5, Terrain.CUSTOM_DECO_EMPTY );

		//벽에 걸린 깃발
		map[at( CX - 1, AR_T )] = Terrain.WALL_DECO;
		map[at( CX + 1, AR_T )] = Terrain.WALL_DECO;
		map[at( CX - 4, AR_T + 3 )] = Terrain.WALL_DECO;
		map[at( CX + 4, AR_T + 3 )] = Terrain.WALL_DECO;

		door = at( CX, AR_B );
		map[door] = Terrain.DOOR;

		// ── 입구 복도 ──
		Painter.fill( this, COR_L + sx, COR_T + sy, COR_R - COR_L + 1, COR_B - COR_T + 1, Terrain.WALL );
		Painter.fill( this, CX + sx, COR_T + sy, 1, 3, Terrain.EMPTY );
		int entrance = at( CX, COR_T + 3 );
		map[entrance] = Terrain.ENTRANCE;
		transitions.add( new LevelTransition( this, entrance, LevelTransition.Type.REGULAR_ENTRANCE ) );

		// ── 균열 발판 넷 (힘의 가지가 뻗은 곳, 분열 때 메아리가 맺히는 곳) ──
		rifts[0] = cell( FL_L + 3, FL_T + 3 );
		rifts[1] = cell( FL_R - 3, FL_T + 3 );
		rifts[2] = cell( FL_L + 3, FL_B - 3 );
		rifts[3] = cell( FL_R - 3, FL_B - 3 );
		for (int r : rifts) map[r] = Terrain.EMPTY_SP;

		center = at( CX, CY );

		// ── 바닥 조각 나누기: 씨앗 9개에서 가까운 칸끼리 같은 지역 ──
		zone = new int[length()];
		Arrays.fill( zone, -1 );
		int seeds = 9;
		int[] sx = new int[seeds], sy = new int[seeds], sz = new int[seeds];
		ArrayList<Integer> order = new ArrayList<>();
		for (int i = 0; i < seeds; i++) order.add( i % ZONES );
		Collections.shuffle( order, new java.util.Random( Random.Long() ) );
		for (int i = 0; i < seeds; i++){
			int x, y, tries = 0;
			do {
				x = Random.IntRange( FL_L + 1, FL_R - 1 );
				y = Random.IntRange( FL_T + 1, FL_B - 1 );
				tries++;
			} while (tries < 50 && (inInner( cell( x, y ) ) || map[cell( x, y )] != Terrain.EMPTY));
			sx[i] = x; sy[i] = y; sz[i] = order.get( i );
		}
		for (int i = 0; i < length(); i++){
			if (inInner( i )) continue;
			if (map[i] != Terrain.EMPTY && map[i] != Terrain.EMPTY_SP && map[i] != Terrain.CUSTOM_DECO) continue;
			int x = i % width(), y = i / width();
			float best = Float.MAX_VALUE;
			int z = Z_CITY;
			for (int s = 0; s < seeds; s++){
				float d = (x - sx[s]) * (x - sx[s]) + (y - sy[s]) * (y - sy[s]) + Random.Float( 2.5f );
				if (d < best){
					best = d;
					z = sz[s];
				}
			}
			zone[i] = z;
		}

		feeling = Feeling.NONE;
		addCustomVisuals();
		return entrance != -1;
	}

	private void addCustomVisuals(){
		CustomTilemap ground = new ArenaGround(), upper = new ArenaTerrain(), top = new ArenaWalls();
		for (CustomTilemap t : new CustomTilemap[]{ ground, upper, top }) t.pos( OX + sx, 24 + OY + sy );
		customTiles.add( ground );
		for (int z = 0; z < ZONES; z++){
			ZoneFloor f = new ZoneFloor();
			f.setRegion( z );
			customTiles.add( f );
		}
		customTiles.add( new RiftFence() );
		customTerrain.add( upper );
		customWalls.add( top );
	}

	// ── 자리 ──

	public int centerCell(){
		return center;
	}

	public int[] riftCells(){
		return rifts.clone();
	}

	public int[] pedestalCells(){
		return pedestals.clone();
	}

	public boolean isOpened(){
		return opened;
	}

	public boolean isLegacy(){
		return legacy;
	}

	//방과 입구 복도 (벽 포함)
	public boolean inInner( int cell ){
		if (legacy || cell < 0 || cell >= length()) return false;
		int x = cell % width() - sx, y = cell / width() - sy;
		return (x >= AR_L && x <= AR_R && y >= AR_T && y <= AR_B)
				|| (x >= COR_L && x <= COR_R && y >= COR_T && y <= COR_B);
	}

	//방 안쪽 (벽 빼고)
	public boolean inRoom( int cell ){
		if (legacy || cell < 0 || cell >= length()) return false;
		int x = cell % width() - sx, y = cell / width() - sy;
		return x > AR_L && x < AR_R && y > AR_T && y < AR_B;
	}

	//예전 이름 (가운데 둘레: 무너지지 않는 곳)
	public boolean inMiddle( int cell ){
		if (legacy) return cell >= 0 && cell < length() && center >= 0 && distance( cell, center ) <= 3;
		return inInner( cell );
	}

	public boolean isPlatform( int cell ){
		if (cell < 0 || cell >= length()) return false;
		return !solid[cell] && !pit[cell] && map[cell] != Terrain.CHASM;
	}

	//지금 싸울 수 있는 바닥 (벽이 무너지기 전에는 방·복도 안만)
	public boolean playable( int cell ){
		return isPlatform( cell ) && (opened || inInner( cell ));
	}

	private boolean nearRift( int cell ){
		for (int r : rifts){
			if (r >= 0 && distance( cell, r ) <= 1) return true;
		}
		return false;
	}

	//무너질 수 있는 바닥 (방·복도·균열 발판 둘레·입구는 끝까지 남음)
	public ArrayList<Integer> collapsibleCells(){
		ArrayList<Integer> out = new ArrayList<>();
		if (collapsed.size() >= MAX_COLLAPSE) return out;
		for (int i = 0; i < length(); i++){
			if (!isPlatform( i )) continue;
			if (map[i] == Terrain.ENTRANCE || map[i] == Terrain.EMPTY_SP) continue;
			if (inMiddle( i ) || nearRift( i )) continue;
			if (!legacy && (zone == null || zone[i] < 0)) continue;
			out.add( i );
		}
		return out;
	}

	//가운데에서 걸어서 닿는 바닥 (removed 칸은 없는 셈 침)
	public boolean[] reachableFromCenter( Set<Integer> removed ){
		boolean[] seen = new boolean[length()];
		if (center < 0 || !isPlatform( center )) return seen;
		ArrayDeque<Integer> q = new ArrayDeque<>();
		q.add( center );
		seen[center] = true;
		while (!q.isEmpty()){
			int c = q.poll();
			for (int n : PathFinder.NEIGHBOURS8){
				int nc = c + n;
				if (nc < 0 || nc >= length() || seen[nc]) continue;
				if (!playable( nc )) continue;
				if (removed != null && removed.contains( nc )) continue;
				seen[nc] = true;
				q.add( nc );
			}
		}
		return seen;
	}

	//무너뜨릴 바닥 고르기: 가운데에서 먼 끝자락 한 곳에서부터 이어진 한 덩어리 (12-28: 흩어진 칸보다 알아보기 쉽게)
	// 영웅이 가운데로 돌아올 길은 끊지 않고, 영웅이 선 칸을 노리면 한 걸음에 벗어날 칸을 남김
	public int[] pickCollapse( int n ){
		ArrayList<Integer> cells = collapsibleCells();
		if (cells.isEmpty()) return new int[0];
		final int mid = center;
		Collections.sort( cells, new Comparator<Integer>() {
			@Override
			public int compare( Integer a, Integer b ) {
				return Float.compare( trueDistance( b, mid ), trueDistance( a, mid ) );
			}
		} );
		final int seed = cells.get( Random.Int( Math.min( cells.size(), 14 ) ) );
		Collections.sort( cells, new Comparator<Integer>() {
			@Override
			public int compare( Integer a, Integer b ) {
				return Float.compare( trueDistance( a, seed ), trueDistance( b, seed ) );
			}
		} );

		HashSet<Integer> removed = new HashSet<>();
		int hero = Dungeon.hero != null ? Dungeon.hero.pos : -1;
		for (int c : cells){
			if (removed.size() >= n || collapsed.size() + removed.size() >= MAX_COLLAPSE) break;
			if (trueDistance( c, seed ) > 4f) break;
			//앞서 고른 칸과 이어진 것만
			if (!removed.isEmpty()){
				boolean joined = false;
				for (int d : PathFinder.NEIGHBOURS4) if (removed.contains( c + d )) joined = true;
				if (!joined) continue;
			}
			removed.add( c );
			if (hero >= 0 && isPlatform( hero )){
				boolean ok;
				if (removed.contains( hero )){
					int free = 0;
					for (int d : PathFinder.NEIGHBOURS8) if (isPlatform( hero + d ) && !removed.contains( hero + d ) && Actor.findChar( hero + d ) == null) free++;
					ok = free >= 2;
				} else ok = reachableFromCenter( removed )[hero];
				if (!ok) removed.remove( c );
			}
		}
		int[] r = new int[removed.size()];
		int i = 0;
		for (int c : removed) r[i++] = c;
		return r;
	}

	//가장 가까운 바닥 (가운데에서 걸어서 닿는 곳, 방 안을 조금 더 좋아함)
	public int nearestPlatform( int from ){
		int best = nearestPlatform( from, reachableFromCenter( null ) );
		return best != -1 ? best : nearestPlatform( from, null );
	}

	private int nearestPlatform( int from, boolean[] only ){
		int best = -1;
		float bestD = Float.MAX_VALUE;
		for (int i = 0; i < length(); i++){
			if (!playable( i ) || map[i] == Terrain.ENTRANCE) continue;
			if (only != null && !only[i]) continue;
			if (Actor.findChar( i ) != null) continue;
			float d = from >= 0 && from < length() ? trueDistance( from, i ) : 0;
			if (inRoom( i )) d -= 0.5f;
			if (d < bestD){
				bestD = d;
				best = i;
			}
		}
		return best;
	}

	//벽을 부수고 나간 분체가 내려설 곳 (방 위쪽 바깥)
	public int breachTarget(){
		if (legacy) return center;
		int want = cell( BREACH_X, BREACH_Y );
		if (isPlatform( want ) && Actor.findChar( want ) == null) return want;
		int best = -1;
		float bestD = Float.MAX_VALUE;
		for (int i = 0; i < length(); i++){
			if (!isPlatform( i ) || inInner( i ) || Actor.findChar( i ) != null) continue;
			if (i / width() > AR_T) continue;
			float d = trueDistance( i, want );
			if (d < bestD){
				bestD = d;
				best = i;
			}
		}
		return best != -1 ? best : center;
	}

	// ── 몹·물건 ──

	@Override
	protected void createMobs() {
		//분체는 방에 들어설 때 나타남
	}

	@Override
	public Actor addRespawner() {
		return null;
	}

	@Override
	protected void createItems() {
		Random.pushGenerator( Random.Long() );
			ArrayList<Item> bonesItems = Bones.get();
			if (bonesItems != null){
				int pos = randomRespawnCell( null );
				if (pos != -1){
					for (Item i : bonesItems){
						drop( i, pos ).setHauntedIfCursed().type = Heap.Type.REMAINS;
					}
				}
			}
		Random.popGenerator();
	}

	@Override
	public int randomRespawnCell( Char ch ) {
		ArrayList<Integer> candidates = new ArrayList<>();
		int e = entrance();
		for (int i : PathFinder.NEIGHBOURS8){
			int cell = e + i;
			if (cell >= 0 && cell < length() && passable[cell] && !pit[cell] && Actor.findChar( cell ) == null){
				candidates.add( cell );
			}
		}
		if (candidates.isEmpty()){
			for (int i = 0; i < length(); i++){
				if (playable( i ) && passable[i] && Actor.findChar( i ) == null) candidates.add( i );
			}
		}
		return candidates.isEmpty() ? -1 : Random.element( candidates );
	}

	//허공·벽에 떨어진 물건은 가까운 바닥에 놓음
	@Override
	public Heap drop( Item item, int cell ) {
		if (item != null && cell >= 0 && cell < length() && (pit[cell] || map[cell] == Terrain.CHASM || solid[cell])){
			int safe = nearestPlatform( cell );
			if (safe == -1) safe = entrance();
			if (safe != -1 && safe != cell){
				return super.drop( item, safe );
			}
		}
		return super.drop( item, cell );
	}

	//벽이 무너지기 전에는 방 바깥(아직 이어지지 않은 차원 조각)에 설 수 없음
	@Override
	public boolean invalidHeroPos( int tile ) {
		if (!legacy && !opened && !inInner( tile )) return true;
		return super.invalidHeroPos( tile );
	}

	// ── 싸움 ──

	public YogFragment fragment(){
		for (Mob m : mobs){
			if (m instanceof YogFragment && m.isAlive()) return (YogFragment) m;
		}
		return null;
	}

	@Override
	public void occupyCell( Char ch ) {
		super.occupyCell( ch );
		if (ch instanceof Hero && ch.isAlive() && !bossDefeated && !locked){
			if (legacy ? inMiddle( ch.pos ) : inRoom( ch.pos )){
				seal();
			}
		}
	}

	@Override
	public void seal() {
		if (locked || bossDefeated) return;
		super.seal();
		Statistics.qualifiedForBossChallengeBadge = true;

		//입구 계단은 싸움 동안 닫힘 (벽이 무너지면 닿을 수 있게 되므로)
		int e = entrance();
		set( e, Terrain.EMPTY_SP );
		GameScene.updateMap( e );
		if (heroFOV[e]) CellEmitter.get( e ).start( ShadowParticle.UP, 0.1f, 10 );

		//아래 문이 잠김
		if (!legacy && door >= 0 && (map[door] == Terrain.DOOR || map[door] == Terrain.OPEN_DOOR)){
			Heap h = heaps.get( door );
			if (h != null){
				ArrayList<Item> items = new ArrayList<>( h.items );
				h.destroy();
				for (Item i : items){
					Heap nh = drop( i, door - width() );
					if (nh != null && nh.sprite != null) nh.sprite.drop( door );
				}
			}
			set( door, Terrain.LOCKED_DOOR );
			GameScene.updateMap( door );
		}

		YogFragment f = fragment();
		if (f == null){
			f = new YogFragment();
			f.pos = center;
			Char occupant = Actor.findChar( center );
			if (occupant != null){
				int to = -1;
				for (int i : PathFinder.NEIGHBOURS8){
					int c = center + i;
					if (playable( c ) && Actor.findChar( c ) == null){
						to = c;
						break;
					}
				}
				if (to == -1) to = nearestPlatform( center );
				if (to != -1){
					occupant.pos = to;
					Actor.add( new Pushing( occupant, center, to ) );
				}
			}
			GameScene.add( f );
		}
		f.awaken();
		zoomWas = 0;
		widen( WIDE_ROOM );

		PixelScene.shake( 2, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.CURSED );
		Dungeon.observe();
		playLevelMusicLater();
	}

	@Override
	public void unseal() {
		super.unseal();
		int e = entrance();
		if (map[e] != Terrain.ENTRANCE){
			set( e, Terrain.ENTRANCE );
			GameScene.updateMap( e );
		}
		if (door >= 0 && map[door] == Terrain.LOCKED_DOOR){
			set( door, Terrain.DOOR );
			GameScene.updateMap( door );
		}
		Dungeon.observe();
	}

	//방의 벽이 무너짐: 0 위쪽(분체가 부수고 나가는 쪽) → 1 양옆 → 2 아래쪽·복도
	public void crumbleWave( int wave ){
		if (legacy) {
			opened = true;
			return;
		}
		if (wave == 0) opened = true;
		boolean any = false;
		for (int i = 0; i < length(); i++){
			if (!inInner( i )) continue;
			int t = map[i];
			if (t != Terrain.WALL && t != Terrain.WALL_DECO && t != Terrain.DOOR
					&& t != Terrain.LOCKED_DOOR && t != Terrain.OPEN_DOOR && (!fenced || t != Terrain.STATUE)) continue;
			int y = i / width() - sy;
			int w = y <= AR_T + 3 ? 0 : (y <= AR_B - 3 ? 1 : 2);
			if (w != wave) continue;
			set( i, Terrain.EMPTY_DECO );
			any = true;
			if (heroFOV[i] || Dungeon.level.heroFOV[i]){
				CellEmitter.get( i ).burst( Speck.factory( Speck.ROCK ), Random.IntRange( 2, 4 ) );
			}
		}
		crumbled = Math.max( crumbled, wave + 1 );
		if (!any) return;

		buildFlagMaps();
		cleanWalls();
		GameScene.updateMap();
		Dungeon.observe();
		GameScene.updateFog();
		PixelScene.shake( wave == 0 ? 4 : 3, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		if (wave == 0) Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 0.8f );
		if (wave == 0) GLog.w( Messages.get( this, "crumble" ) );
	}

	public void onFragmentDefeated(){
		if (bossDefeated) return;
		bossDefeated = true;

		//혹시 벽이 다 무너지지 않았으면 마저 무너뜨림
		if (!legacy){
			for (int w = crumbled; w < 3; w++) crumbleWave( w );
		}
		restorePlatforms();
		narrow();
		for (Class<? extends Blob> c : new Class[]{ TimeField.Slow.class, TimeField.Fast.class }){
			Blob b = blobs.get( c );
			if (b != null) b.fullyClear();
		}
		unseal();

		GLog.h( Messages.get( this, "victory" ) );
		DimensionChapter.onFragmentDefeated();

		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				Music.INSTANCE.fadeOut( 5f, new Callback() {
					@Override
					public void call() {
						Music.INSTANCE.play( Assets.Music.THEME_FINALE, true );
					}
				} );
			}
		} );
	}

	// ── 허공 ──

	public static class VoidFall implements Hero.Doom {
		@Override
		public void onDeath() {
			Dungeon.fail( DimensionBossLevel.class );
			GLog.n( Messages.get( DimensionBossLevel.class, "void_kill" ) );
		}
	}

	//허공에 떨어질 뻔한 캐릭터를 가까운 바닥으로 내던짐
	public void catchFromVoid( Char ch ){
		if (ch == null || !ch.isAlive()) return;
		int safe = nearestPlatform( ch.pos );
		if (safe == -1) safe = randomRespawnCell( ch );
		if (safe == -1) safe = center;

		if (ch.sprite != null && ch.sprite.parent != null){
			ScrollOfTeleportation.appear( ch, safe );
		} else {
			ch.pos = safe;
			occupyCell( ch );
		}
		if (ch == Dungeon.hero){
			Dungeon.hero.interrupt();
			Dungeon.observe();
			GameScene.updateFog();
			GLog.n( Messages.get( this, "void_catch" ) );
			Buff.prolong( ch, Cripple.class, 2f );
			ch.damage( Math.max( 1, ch.HT / 10 ), new VoidFall() );
		} else {
			ch.damage( Math.max( 1, ch.HT / 10 ), new VoidFall() );
		}
	}

	//바닥을 허공으로 무너뜨림 (2페이즈)
	public void collapse( int[] cells ){
		boolean any = false;
		//표시한 뒤 영웅이 움직였을 수 있으므로, 지금 자리에서 가운데로 돌아올 길을 끊는 칸은 남김
		HashSet<Integer> removed = new HashSet<>();
		int hero = Dungeon.hero != null ? Dungeon.hero.pos : -1;
		for (int c : cells){
			if (c < 0 || c >= length()) continue;
			if (!isPlatform( c ) || inMiddle( c ) || nearRift( c ) || map[c] == Terrain.ENTRANCE
					|| map[c] == Terrain.EMPTY_SP) continue;
			removed.add( c );
			if (hero >= 0 && !removed.contains( hero ) && isPlatform( hero ) && !reachableFromCenter( removed )[hero]){
				removed.remove( c );
			}
		}
		for (int c : cells){
			if (!removed.contains( c )) continue;
			if (!collapsed.containsKey( c )) collapsed.put( c, map[c] );
			set( c, Terrain.CHASM );
			GameScene.updateMap( c );
			any = true;
			if (heroFOV[c]){
				CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 4 );
				CellEmitter.get( c ).burst( ShadowParticle.UP, 6 );
			}
			addStars( c );

			//그 칸에 있던 물건은 가까운 바닥으로
			Heap h = heaps.get( c );
			if (h != null){
				ArrayList<Item> items = new ArrayList<>( h.items );
				h.destroy();
				int safe = nearestPlatform( c );
				for (Item it : items){
					Heap nh = drop( it, safe != -1 ? safe : center );
					if (nh != null && nh.sprite != null) nh.sprite.drop( c );
				}
			}
		}
		if (!any) return;
		dropFence();
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.8f, 0.8f );
		PixelScene.shake( 1, 0.4f );
		buildFlagMaps();
		Dungeon.observe();

		//무너진 칸 위에 있던 캐릭터
		for (int c : cells){
			if (c < 0 || c >= length() || !pit[c]) continue;
			Char ch = Actor.findChar( c );
			if (ch == null || ch.flying) continue;
			if (ch == Dungeon.hero){
				catchFromVoid( ch );
			} else if (ch instanceof Mob){
				if (Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.IMMOVABLE )){
					catchFromVoid( ch );
				} else {
					Chasm.mobFall( (Mob) ch );
				}
			} else {
				catchFromVoid( ch );
			}
		}
	}

	//곁에 남은 바닥이 없는 난간은 함께 떨어짐
	private void dropFence(){
		if (!fenced) return;
		ArrayList<Integer> gone = new ArrayList<>();
		for (int i = width(); i < length() - width(); i++){
			if (map[i] != Terrain.CUSTOM_DECO) continue;
			boolean held = false;
			for (int n : PathFinder.NEIGHBOURS8) if (isPlatform( i + n )) held = true;
			if (!held) gone.add( i );
		}
		for (int c : gone){
			collapsed.put( c, Terrain.CUSTOM_DECO );
			set( c, Terrain.CHASM );
			GameScene.updateMap( c );
			if (heroFOV[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 2 );
		}
	}

	public void restorePlatforms(){
		if (collapsed.isEmpty()) return;
		for (Map.Entry<Integer, Integer> e : collapsed.entrySet()){
			int c = e.getKey();
			set( c, e.getValue() );
			GameScene.updateMap( c );
			if (heroFOV[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.LIGHT ), 3 );
		}
		collapsed.clear();
		buildFlagMaps();
		Dungeon.observe();
	}

	// ── 장식 ──

	@Override
	public Group addVisuals() {
		super.addVisuals();
		if (legacy){
			for (int i = 0; i < length(); i++){
				if (map[i] == Terrain.CHASM && Random.Int( 5 ) == 0) addStars( i );
			}
			return visuals;
		}
		Random.pushGenerator( Dungeon.seedCurDepth() + 9119 );
		try {
			//균열 발판: 큰 균열 둘씩
			for (int r : rifts){
				visuals.add( new ShatteredDimensionLevel.Rift( r, Random.Int( 6 ), false ) );
				visuals.add( new ShatteredDimensionLevel.Rift( r, Random.Int( 6 ), false ) );
			}
			//바닥 조각 이음매와 곳곳의 균열
			for (int i = width(); i < length() - width(); i++){
				if (zone == null || zone[i] < 0 || map[i] == Terrain.EMPTY_SP) continue;
				boolean seam = false;
				for (int n : PathFinder.NEIGHBOURS4){
					int nc = i + n;
					if (zone[nc] >= 0 && zone[nc] != zone[i]){
						seam = true;
						break;
					}
				}
				if ((seam && Random.Int( 100 ) < 38) || Random.Int( 100 ) < 3){
					visuals.add( new ShatteredDimensionLevel.Rift( i, Random.Int( 6 ), false ) );
				}
			}
		} finally {
			Random.popGenerator();
		}
		for (int i = 0; i < length(); i++){
			if (map[i] == Terrain.CHASM && Random.Int( fenced ? 11 : 3 ) == 0) addStars( i );
		}
		TimeCircle.restore();
		if (locked && !bossDefeated){
			zoomWas = 0;
			widen( opened ? WIDE_OPEN : WIDE_ROOM );
		}
		return visuals;
	}

	//허공에 흐르는 별빛
	private void addStars( int cell ){
		if (visuals == null) return;
		PointF p = DungeonTilemap.tileToWorld( cell );
		Emitter e = new Emitter();
		e.pos( p.x, p.y, DungeonTilemap.SIZE, DungeonTilemap.SIZE );
		e.pour( new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				PixelParticle.Shrinking pp = (PixelParticle.Shrinking) emitter.recycle( PixelParticle.Shrinking.class );
				int c = Random.Int( 4 ) == 0 ? 0xFFFFFF : (Random.Int( 2 ) == 0 ? 0xB08CFF : 0x6A3AC0);
				pp.reset( x, y, c, Random.Float( 1f, 2f ), Random.Float( 0.8f, 1.6f ) );
				pp.speed.set( Random.Float( -2, 2 ), Random.Float( -3, 3 ) );
			}
		}, Random.Float( 0.5f, 1.2f ) );
		visuals.add( e );
	}

	@Override
	public String tileName( int tile ) {
		switch (tile){
			case Terrain.CHASM:      return Messages.get( this, "void_name" );
			case Terrain.EMPTY_SP:   return Messages.get( this, "dais_name" );
			case Terrain.EMPTY_DECO: return legacy ? super.tileName( tile ) : Messages.get( this, "rubble_name" );
			case Terrain.PEDESTAL:   return Messages.get( this, "circle_name" );
			case Terrain.CUSTOM_DECO: return fenced ? Messages.get( this, "fence_name" ) : super.tileName( tile );
			case Terrain.EMPTY:      return legacy ? Messages.get( this, "platform_name" ) : super.tileName( tile );
		}
		return super.tileName( tile );
	}

	@Override
	public String tileDesc( int tile ) {
		switch (tile){
			case Terrain.CHASM:      return Messages.get( this, "void_desc" );
			case Terrain.EMPTY_SP:   return Messages.get( this, "dais_desc" );
			case Terrain.EMPTY_DECO: return legacy ? super.tileDesc( tile ) : Messages.get( this, "rubble_desc" );
			case Terrain.PEDESTAL:   return Messages.get( this, "circle_desc" );
			case Terrain.CUSTOM_DECO: return fenced ? Messages.get( this, "fence_desc" ) : super.tileDesc( tile );
			case Terrain.EMPTY:      return legacy ? Messages.get( this, "platform_desc" ) : super.tileDesc( tile );
		}
		return super.tileDesc( tile );
	}

	// ── 저장 ──

	private static final String LAYOUT = "layout";
	private static final String CENTER = "center";
	private static final String RIFTS = "rifts";
	private static final String PEDESTALS = "pedestals";
	private static final String DOOR = "door";
	private static final String ZONE = "zone";
	private static final String OPENED = "opened";
	private static final String CRUMBLED = "crumbled";
	private static final String DEFEATED = "defeated";
	private static final String COLLAPSED_C = "collapsed_cells";
	private static final String COLLAPSED_T = "collapsed_terrain";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		if (!legacy) bundle.put( LAYOUT, fenced ? 3 : 2 );
		bundle.put( CENTER, center );
		bundle.put( RIFTS, rifts );
		bundle.put( PEDESTALS, pedestals );
		bundle.put( DOOR, door );
		if (zone != null) bundle.put( ZONE, zone );
		bundle.put( OPENED, opened );
		bundle.put( CRUMBLED, crumbled );
		bundle.put( DEFEATED, bossDefeated );
		int[] cs = new int[collapsed.size()], ts = new int[collapsed.size()];
		int i = 0;
		for (Map.Entry<Integer, Integer> e : collapsed.entrySet()){
			cs[i] = e.getKey();
			ts[i] = e.getValue();
			i++;
		}
		bundle.put( COLLAPSED_C, cs );
		bundle.put( COLLAPSED_T, ts );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		legacy = !bundle.contains( LAYOUT );
		fenced = !legacy && bundle.getInt( LAYOUT ) >= 3;
		sx = fenced ? 3 : 0;
		sy = fenced ? 6 : 0;
		center = bundle.getInt( CENTER );
		int[] r = bundle.getIntArray( RIFTS );
		if (r != null) for (int i = 0; i < Math.min( 4, r.length ); i++) rifts[i] = r[i];
		int[] p = bundle.contains( PEDESTALS ) ? bundle.getIntArray( PEDESTALS ) : null;
		if (p != null) for (int i = 0; i < Math.min( 4, p.length ); i++) pedestals[i] = p[i];
		else Arrays.fill( pedestals, -1 );
		door = bundle.contains( DOOR ) ? bundle.getInt( DOOR ) : -1;
		zone = bundle.contains( ZONE ) ? bundle.getIntArray( ZONE ) : null;
		if (zone != null && zone.length != length()) zone = null;
		//예전(허공 발판) 투기장: 처음부터 넓은 방으로 침
		opened = legacy || bundle.getBoolean( OPENED );
		crumbled = legacy ? 3 : bundle.getInt( CRUMBLED );
		bossDefeated = bundle.getBoolean( DEFEATED );
		collapsed.clear();
		int[] cs = bundle.getIntArray( COLLAPSED_C ), ts = bundle.getIntArray( COLLAPSED_T );
		if (cs != null && ts != null){
			for (int i = 0; i < Math.min( cs.length, ts.length ); i++) collapsed.put( cs[i], ts[i] );
		}
	}

	// ══════════ 그림: 드워프 제왕의 방 (city_boss.png, 원작 CityBossLevel과 같은 칸) ══════════

	//방 그림이 덮는 곳: 원작 좌표 x 0~14 · y 24~38 = 이 층 x 7~21 · y 6~20
	private static abstract class ArenaTiles extends CustomTilemap {

		{
			texture = Assets.Environment.CITY_BOSS;
			tileX = OX;
			tileY = 24 + OY;
			tileW = 15;
			tileH = 15;
		}

		protected int[] data;

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			data = new int[tileW * tileH];
			compute( data );
			v.map( data, tileW );
			return v;
		}

		protected abstract void compute( int[] data );

		protected int levelCell( int local ){
			int lx = local % tileW, ly = local / tileW;
			return (tileX + lx) + (tileY + ly) * Dungeon.level.width();
		}

		protected int mapAt( int cell ){
			int[] map = Dungeon.level.map;
			return cell >= 0 && cell < map.length ? map[cell] : Terrain.WALL;
		}

		@Override
		protected boolean updateCell( int cell, int[] data ) {
			compute( data );
			return true;
		}

		@Override
		protected void updateAll( int[] data ) {
			compute( data );
		}
	}

	//소환진 · 옥좌 곁의 석상 · 융단
	public static class ArenaGround extends ArenaTiles {

		@Override
		protected void compute( int[] data ) {
			Arrays.fill( data, -1 );
			if (!(Dungeon.level instanceof DimensionBossLevel) || ((DimensionBossLevel) Dungeon.level).legacy) return;
			int w = Dungeon.level.width();
			for (int l = 0; l < data.length; l++){
				int cell = levelCell( l );
				int t = mapAt( cell );
				int cx = l % tileW, cy = l / tileW + 24;
				if (t == Terrain.PEDESTAL){
					data[l] = 13 * 8 + 4;
				} else if (t == Terrain.STATUE && cy < 32 && l % tileW < tileW - 1){
					if (cx > 7){
						data[l] = 10 * 8 + 7;
						data[++l] = 11 * 8 + 7;
					} else {
						data[l] = 8 * 8 + 7;
						data[++l] = 9 * 8 + 7;
					}
				} else if (t == Terrain.CUSTOM_DECO_EMPTY){
					if (mapAt( cell - w ) != Terrain.CUSTOM_DECO_EMPTY){
						data[l] = 13 * 8;
					} else if (mapAt( cell + w ) != Terrain.CUSTOM_DECO_EMPTY){
						data[l] = 15 * 8;
					} else {
						data[l] = 14 * 8;
					}
				}
			}
		}

		@Override
		public String name( int tileX, int tileY ) {
			int cell = (this.tileX + tileX) + (this.tileY + tileY) * Dungeon.level.width();
			if (mapAt( cell ) == Terrain.CUSTOM_DECO_EMPTY) return Messages.get( DimensionBossLevel.class, "carpet_name" );
			return super.name( tileX, tileY );
		}

		@Override
		public String desc( int tileX, int tileY ) {
			int cell = (this.tileX + tileX) + (this.tileY + tileY) * Dungeon.level.width();
			if (mapAt( cell ) == Terrain.CUSTOM_DECO_EMPTY) return Messages.get( DimensionBossLevel.class, "carpet_desc" );
			return super.desc( tileX, tileY );
		}
	}

	//석상 (위층) · 벽에 걸린 깃발
	public static class ArenaTerrain extends ArenaTiles {

		@Override
		protected void compute( int[] data ) {
			Arrays.fill( data, -1 );
			if (!(Dungeon.level instanceof DimensionBossLevel) || ((DimensionBossLevel) Dungeon.level).legacy) return;
			int w = Dungeon.level.width();
			for (int l = 0; l < data.length; l++){
				int cell = levelCell( l );
				int t = mapAt( cell );
				int cx = l % tileW, cy = l / tileW + 24;
				if (t == Terrain.STATUE && cy < 32 && l % tileW < tileW - 1){
					if (cx > 7){
						data[l] = 10 * 8 + 7;
						data[++l] = 11 * 8 + 7;
					} else {
						data[l] = 8 * 8 + 7;
						data[++l] = 9 * 8 + 7;
					}
				} else if (cy < 32 && t == Terrain.WALL_DECO && mapAt( cell + w ) != Terrain.WALL){
					data[l] = 6 * 8 + 7;
				} else if (cy < 32 && (t == Terrain.EMPTY || t == Terrain.EMPTY_DECO) && mapAt( cell - w ) == Terrain.WALL_DECO){
					data[l] = 7 * 8 + 7;
				}
			}
		}

		@Override
		public Image image( int tileX, int tileY ) {
			return null;
		}
	}

	//오른쪽 석상의 윗부분 (벽 층)
	public static class ArenaWalls extends ArenaTiles {

		@Override
		protected void compute( int[] data ) {
			Arrays.fill( data, -1 );
			if (!(Dungeon.level instanceof DimensionBossLevel) || ((DimensionBossLevel) Dungeon.level).legacy) return;
			for (int l = tileW; l < data.length; l++){
				int cell = levelCell( l );
				int cx = l % tileW;
				if (mapAt( cell ) == Terrain.STATUE && cx > 7){
					data[l - tileW] = 14 * 8 + 4;
				}
			}
		}

		@Override
		public Image image( int tileX, int tileY ) {
			return null;
		}
	}

	// ══════════ 그림: 바닥 끝의 돌 난간 (tools/art-src/fragment/arena.py) ══════════

	public static class RiftFence extends CustomTilemap {

		{
			texture = Assets.Environment.RIFT_FENCE;
			tileW = W;
			tileH = H;
		}

		private int[] data;

		@Override
		public Tilemap create() {
			if (Dungeon.level != null){
				tileW = Dungeon.level.width();
				tileH = Dungeon.level.height();
			}
			Tilemap v = super.create();
			data = new int[tileW * tileH];
			updateAll( data );
			v.map( data, tileW );
			return v;
		}

		private boolean rail( int x, int y ){
			return x >= 0 && y >= 0 && x < tileW && y < tileH && Dungeon.level.map[x + y * tileW] == Terrain.CUSTOM_DECO;
		}

		private int tileFor( int cell ){
			if (!(Dungeon.level instanceof DimensionBossLevel) || !((DimensionBossLevel) Dungeon.level).fenced) return -1;
			int x = cell % tileW, y = cell / tileW;
			if (!rail( x, y )) return -1;
			int mask = (rail( x, y - 1 ) ? 1 : 0) + (rail( x + 1, y ) ? 2 : 0) + (rail( x, y + 1 ) ? 4 : 0) + (rail( x - 1, y ) ? 8 : 0);
			int h = Math.abs( cell * 7919 + 613 ) % 100, kind = (x + y) % 3 == 0 ? 1 : h < 14 ? 2 : 0;
			return mask + kind * 16;
		}

		@Override
		protected boolean updateCell( int cell, int[] data ) {
			updateAll( data );
			return true;
		}

		@Override
		protected void updateAll( int[] data ) {
			for (int i = 0; i < data.length; i++) data[i] = tileFor( i );
		}

		@Override
		public String name( int tileX, int tileY ) {
			return null;
		}

		@Override
		public String desc( int tileX, int tileY ) {
			return null;
		}

		@Override
		public Image image( int tileX, int tileY ) {
			return null;
		}
	}

	// ══════════ 그림: 깨진 차원 바닥 (지역마다 그 지역 바닥 타일) ══════════

	public static class ZoneFloor extends CustomTilemap {

		private int region = Z_CITY;
		private int[] data;

		public void setRegion( int region ){
			this.region = region;
			switch (region){
				case Z_SEWERS: texture = Assets.Environment.TILES_DIM_SEWERS; break;
				case Z_PRISON: texture = Assets.Environment.TILES_DIM_PRISON; break;
				case Z_CAVES:  texture = Assets.Environment.TILES_DIM_CAVES; break;
				case Z_HALLS:  texture = Assets.Environment.TILES_HALLS; break;
				case Z_CITY: default: texture = Assets.Environment.TILES_DIM_CITY; break;
			}
		}

		{
			setRegion( Z_CITY );
			tileX = 0;
			tileY = 0;
			tileW = W;
			tileH = H;
		}

		@Override
		public Tilemap create() {
			if (Dungeon.level != null){
				tileW = Dungeon.level.width();
				tileH = Dungeon.level.height();
			}
			Tilemap v = super.create();
			data = new int[tileW * tileH];
			for (int i = 0; i < data.length; i++) data[i] = tileFor( i );
			v.map( data, tileW );
			return v;
		}

		private int tileFor( int cell ){
			if (!(Dungeon.level instanceof DimensionBossLevel)) return -1;
			DimensionBossLevel lv = (DimensionBossLevel) Dungeon.level;
			if (lv.zone == null || cell < 0 || cell >= lv.zone.length || lv.zone[cell] != region) return -1;
			int t = lv.map[cell];
			if (t == Terrain.EMPTY_SP) return DungeonTileSheet.FLOOR_SP;
			if (t == Terrain.CUSTOM_DECO) return DungeonTileSheet.FLOOR;
			if (t != Terrain.EMPTY && t != Terrain.EMPTY_DECO) return -1;
			int h = (cell * 7349 + 1931) % 100;
			if (t == Terrain.EMPTY_DECO || h < 12) return DungeonTileSheet.FLOOR_DECO;
			return DungeonTileSheet.FLOOR;
		}

		@Override
		protected boolean updateCell( int cell, int[] data ) {
			if (cell < 0 || cell >= data.length) return false;
			int v = tileFor( cell );
			if (data[cell] == v) return false;
			data[cell] = v;
			return true;
		}

		@Override
		protected void updateAll( int[] data ) {
			for (int i = 0; i < data.length; i++) data[i] = tileFor( i );
		}

		@Override
		public String name( int tileX, int tileY ) {
			int cell = tileX + tileY * tileW;
			if (cell >= 0 && data != null && cell < data.length && data[cell] >= 0 && Dungeon.level.map[cell] != Terrain.EMPTY_SP){
				return Messages.get( DimensionBossLevel.class, "zone_" + region );
			}
			return null;
		}

		@Override
		public String desc( int tileX, int tileY ) {
			int cell = tileX + tileY * tileW;
			if (cell >= 0 && data != null && cell < data.length && data[cell] >= 0 && Dungeon.level.map[cell] != Terrain.EMPTY_SP){
				return Messages.get( DimensionBossLevel.class, "zone_desc" );
			}
			return null;
		}

		@Override
		public Image image( int tileX, int tileY ) {
			return null;
		}

		private static final String REGION = "region";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( REGION, region );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			setRegion( bundle.getInt( REGION ) );
		}
	}
}
