/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 지옥 갈림길 테마: 고룡의 둥지 (설계서의 '용의 유적'을 흰 대리석·금빛으로)
 *  성소를 세운 고대인들의 신전 깊은 곳, 요그제바가 잠든 고룡의 꿈을 붙잡은 둥지.
 *
 *  - 타일: 흰 대리석 벽과 금빛 룬 창, 용 비늘 돌바닥, 높은 풀 대신 잿더미 (tools/art-src/dragon/tiles.py)
 *  - 용암 수로: 지나갈 수 없음(낭떠러지 칸을 씀). 밀려 들어가면 큰 불 피해와 화상을 입고 가까운 바닥으로 튕겨 나옴.
 *    몹도 같음. 날아다니는 몹은 위를 지남. 21층은 층을 가로지르는 큰 수로(돌다리로 건넘), 그 아래층은 작은 웅덩이
 *  - 요그의 타락: 검보라 촉수가 뒤덮은 바닥. 그 위에서는 누구든 자연 회복과 치유가 멈춤. 깊을수록 넓음
 *  - 벽화: 층마다 3개. 살펴보면 맹약·잠·봉인·타락의 이야기를 차례로 보여 줌 (수치 효과 없음)
 *  - 악마 소환진 방 대신 알 둥지 방
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.Room;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.DemonSpawnerRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.DragonEggRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.standard.StandardRoom;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.Tilemap;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Arrays;

public class DragonRuinsLevel extends HallsLevel implements DragonNest {

	@Override
	public boolean[] lavaMap() {
		return lava;
	}

	@Override
	public boolean[] corruptMap() {
		return corrupt;
	}

	private static boolean flag( boolean[] m, int cell ){
		return m != null && cell >= 0 && cell < m.length && m[cell];
	}

	{
		color1 = 0xe8dcc0;
		color2 = 0xd8a840;
	}

	//이 층의 칸 표시 (저장됨)
	public boolean[] lava;
	public boolean[] corrupt;
	//벽화 칸과 그 벽화 번호 (층마다 3개)
	public int[] muralCells = new int[0];
	public int[] muralIds = new int[0];

	public static boolean active(){
		return Dungeon.level instanceof DragonRuinsLevel;
	}

	public static boolean isLava( int cell ){
		Level l = Dungeon.level;
		return l instanceof DragonNest && flag( ((DragonNest) l).lavaMap(), cell );
	}

	//요그의 타락 칸 위에 있거나, 타락한 고룡에게 맞아 '요그의 타락' 상태이면 회복이 멈춤
	public static boolean noHeal( Char ch ){
		return ch != null && (isCorrupt( ch.pos )
				|| ch.buff( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RedDragon.Blight.class ) != null);
	}

	public static boolean isCorrupt( int cell ){
		Level l = Dungeon.level;
		return l instanceof DragonNest && flag( ((DragonNest) l).corruptMap(), cell );
	}

	@Override
	public String tilesTex() {
		return Assets.Environment.TILES_DRAGON_NEST;
	}

	@Override
	public String waterTex() {
		return Assets.Environment.WATER_DRAGON_NEST;
	}

	@Override
	protected ArrayList<Room> initRooms() {
		ArrayList<Room> rooms = super.initRooms();
		//악마 소환진 방 대신 알 둥지 방
		for (int i = 0; i < rooms.size(); i++){
			if (rooms.get( i ) instanceof DemonSpawnerRoom) rooms.set( i, new DragonEggRoom() );
		}
		return rooms;
	}

	@Override
	protected boolean build() {
		if (!super.build()) return false;
		lava = new boolean[length()];
		corrupt = new boolean[length()];
		placeLava();
		placeCorruption();
		placeMurals();
		return true;
	}

	// ==================== 만들기 ====================

	//바닥 칸 중 용암·타락을 놓아도 되는 곳 (보통 방의 빈 바닥)
	private boolean openFloor( int c ){
		int t = map[c];
		if (t != Terrain.EMPTY && t != Terrain.EMPTY_DECO && t != Terrain.GRASS && t != Terrain.HIGH_GRASS && t != Terrain.EMBERS) return false;
		if (heaps.get( c ) != null || traps.get( c ) != null) return false;
		Room r = room( c );
		return r instanceof StandardRoom;
	}

	private boolean nearTransition( int c, int dist ){
		for (com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition t : transitions){
			if (distance( c, t.cell() ) <= dist) return true;
		}
		return false;
	}

	private boolean nearDoor( int c ){
		for (int n : PathFinder.NEIGHBOURS8){
			int t = map[c + n];
			if (t == Terrain.DOOR || t == Terrain.OPEN_DOOR || t == Terrain.LOCKED_DOOR || t == Terrain.SECRET_DOOR
					|| t == Terrain.CRYSTAL_DOOR || t == Terrain.HERO_LKD_DR) return true;
		}
		return false;
	}

	//지나갈 수 있는 칸 (비밀문·잠긴 문 포함, 용암 제외)
	private boolean walkable( int c ){
		int t = map[c];
		if (lava != null && lava[c]) return false;
		if (t == Terrain.SECRET_DOOR || t == Terrain.LOCKED_DOOR || t == Terrain.CRYSTAL_DOOR || t == Terrain.HERO_LKD_DR) return true;
		return (Terrain.flags[t] & Terrain.PASSABLE) != 0;
	}

	//c 를 막아도 원래 이어져 있던 칸들이 그대로 이어지는지
	private boolean staysConnected( int c ){
		int start = -1;
		for (int n : PathFinder.NEIGHBOURS8){
			if (walkable( c + n )){ start = c + n; break; }
		}
		if (start == -1) return true;
		boolean[] seen = new boolean[length()];
		seen[c] = true;
		int[] queue = new int[length()]; int head = 0, tail = 0;
		queue[tail++] = start; seen[start] = true;
		while (head < tail){
			int p = queue[head++];
			for (int n : PathFinder.NEIGHBOURS8){
				int q = p + n;
				if (q < 0 || q >= length() || seen[q] || !walkable( q )) continue;
				//대각선은 양옆 중 하나라도 막혔으면 못 지나가는 것으로 (원작 길찾기는 대각선도 되지만 보수적으로)
				seen[q] = true; queue[tail++] = q;
			}
		}
		for (int i = 0; i < length(); i++){
			if (i != c && walkable( i ) && !seen[i]) return false;
		}
		return true;
	}

	private void setLava( int c ){
		lava[c] = true;
		map[c] = Terrain.CHASM;
	}

	private void placeLava(){
		int w = width();
		if (Dungeon.depth == 21){
			//층을 가로지르는 큰 수로: 굽이치는 띠, 끊으면 길이 막히는 칸은 남아 돌다리가 됨
			boolean horizontal = Random.Int( 2 ) == 0;
			int len = horizontal ? w : height();
			int across = horizontal ? height() : w;
			float mid = across * Random.Float( 0.35f, 0.65f );
			float phase = Random.Float( 6.28f ), amp = Random.Float( 2f, 4f );
			ArrayList<Integer> band = new ArrayList<>();
			for (int i = 1; i < len - 1; i++){
				float m = mid + (float) Math.sin( i * 0.25f + phase ) * amp;
				for (int k = -1; k <= 1; k++){
					int j = Math.round( m ) + k;
					if (j <= 0 || j >= across - 1) continue;
					band.add( horizontal ? i + j * w : j + i * w );
				}
			}
			for (int c : band){
				if (openFloor( c ) && !nearTransition( c, 2 ) && !nearDoor( c ) && staysConnected( c )) setLava( c );
			}
		}
		//웅덩이: 보통 방 몇 곳에 작은 용암 웅덩이
		int pools = Dungeon.depth == 21 ? 1 : 3 + Random.Int( 2 );
		ArrayList<Room> std = new ArrayList<>();
		for (Room r : rooms) if (r instanceof StandardRoom && r.width() >= 6 && r.height() >= 6) std.add( r );
		Random.shuffle( std );
		for (int k = 0; k < Math.min( pools, std.size() ); k++){
			Room r = std.get( k );
			int cx = (r.left + r.right) / 2 + Random.IntRange( -1, 1 ), cy = (r.top + r.bottom) / 2 + Random.IntRange( -1, 1 );
			float rx = Random.Float( 1.2f, 2.4f ), ry = Random.Float( 1.0f, 2.0f );
			for (int y = r.top + 2; y <= r.bottom - 2; y++){
				for (int x = r.left + 2; x <= r.right - 2; x++){
					float dx = (x - cx) / rx, dy = (y - cy) / ry;
					if (dx * dx + dy * dy > 1f) continue;
					int c = x + y * w;
					if (openFloor( c ) && !nearTransition( c, 2 ) && !nearDoor( c ) && staysConnected( c )) setLava( c );
				}
			}
		}
	}

	private void placeCorruption(){
		//깊이마다 넓어짐: 21층 약 3% → 24층 약 10%
		float frac = 0.03f + 0.023f * Math.max( 0, Dungeon.depth - 21 );
		int floor = 0;
		for (int i = 0; i < length(); i++) if (openFloor( i )) floor++;
		int target = Math.round( floor * frac );
		int placed = 0, tries = 0;
		while (placed < target && tries++ < 200){
			int seed = Random.Int( length() );
			if (!openFloor( seed ) || nearTransition( seed, 3 )) continue;
			//번지는 얼룩
			ArrayList<Integer> blob = new ArrayList<>();
			blob.add( seed );
			int size = Random.IntRange( 4, 10 );
			for (int s = 0; s < size * 3 && blob.size() < size; s++){
				int from = Random.element( blob );
				int to = from + PathFinder.NEIGHBOURS4[Random.Int( 4 )];
				if (to >= 0 && to < length() && openFloor( to ) && !blob.contains( to )) blob.add( to );
			}
			for (int c : blob){
				if (!corrupt[c] && !lava[c]){ corrupt[c] = true; placed++; }
			}
		}
	}

	private void placeMurals(){
		//보통 방의 벽 가운데, 바로 아래가 바닥인 벽(앞면이 보이는 벽)
		ArrayList<Integer> cand = new ArrayList<>();
		int w = width();
		for (int c = w; c < length() - w; c++){
			if (map[c] != Terrain.WALL) continue;
			int below = c + w;
			if (map[below] != Terrain.EMPTY && map[below] != Terrain.EMPTY_DECO) continue;
			if (!(room( below ) instanceof StandardRoom)) continue;
			if (map[c - 1] != Terrain.WALL || map[c + 1] != Terrain.WALL) continue;
			cand.add( c );
		}
		Random.shuffle( cand );
		ArrayList<Integer> chosen = new ArrayList<>();
		for (int c : cand){
			boolean far = true;
			for (int o : chosen) if (distance( o, c ) < 8) far = false;
			if (far) chosen.add( c );
			if (chosen.size() >= 3) break;
		}
		muralCells = new int[chosen.size()];
		muralIds = new int[chosen.size()];
		//층마다 이야기 세 토막: 21층 1~3, 22층 4~6, 23층 7~9, 24층 10~12
		int base = Math.max( 0, Math.min( 3, Dungeon.depth - 21 ) ) * 3;
		for (int i = 0; i < chosen.size(); i++){
			muralCells[i] = chosen.get( i );
			muralIds[i] = base + i;
			map[chosen.get( i )] = Terrain.WALL_DECO;
		}
	}

	@Override
	public void create() {
		super.create();
		//그림 덧칠 (바닥·벽 위)
		DragonOverlay ov = new DragonOverlay();
		ov.setRect( 0, 0, width(), height() );
		customTiles.add( ov );
		DragonMurals mu = new DragonMurals();
		mu.setRect( 0, 0, width(), height() );
		customTiles.add( mu );
		addLavaRim();
	}

	//용암 테두리 (12-15): 예전 저장에도 붙음
	private void addLavaRim(){
		for (CustomTilemap c : customTiles) if (c instanceof DragonLavaRim) return;
		DragonLavaRim rim = new DragonLavaRim();
		rim.setRect( 0, 0, width(), height() );
		customTiles.add( rim );
	}

	// ==================== 용암에 빠짐 ====================

	public static class LavaBurn {}

	//용암 칸에 들어간(밀려 들어간) 캐릭터: 큰 불 피해 + 화상, 가까운 바닥으로 튕겨 나옴
	public void lavaBurn( Char ch ){
		lavaBurn( this, ch );
	}

	public static void lavaBurn( Level lv, Char ch ){
		if (ch == null || !ch.isAlive()) return;
		int from = ch.pos;
		int safe = nearestFloor( lv, from );
		if (lv.heroFOV[from]){
			CellEmitter.center( from ).burst( FlameParticle.FACTORY, 14 );
			Sample.INSTANCE.play( Assets.Sounds.BURNING );
		}
		boolean moved = false;
		if (safe != -1){
			if (ch.sprite != null && ch.sprite.parent != null){
				ScrollOfTeleportation.appear( ch, safe );     //옮긴 칸을 밟는 처리까지 함
				moved = true;
			} else {
				ch.pos = safe;
			}
		}
		int dmg = Math.max( 1, Math.round( ch.HT * 0.15f ) ) + Random.NormalIntRange( Dungeon.scalingDepth() / 2, Dungeon.scalingDepth() );
		ch.damage( dmg, new LavaBurn() );
		if (ch.isAlive()){
			if (!ch.isImmune( Burning.class )) Buff.affect( ch, Burning.class ).reignite( ch, 6f );
			if (safe != -1 && !moved) lv.occupyCell( ch );
		}
		if (ch == Dungeon.hero){
			Dungeon.hero.interrupt();
			if (ch.isAlive()){
				GLog.n( Messages.get( DragonRuinsLevel.class, "lava_burn" ) );
			} else {
				Dungeon.fail( LavaBurn.class );
				GLog.n( Messages.get( DragonRuinsLevel.class, "lava_kill" ) );
			}
			Dungeon.observe();
			GameScene.updateFog();
		}
	}

	private int nearestFloor( int from ){
		return nearestFloor( this, from );
	}

	private static int nearestFloor( Level lv, int from ){
		int best = -1; int bd = Integer.MAX_VALUE;
		for (int r = 1; r <= 4 && best == -1; r++){
			for (int i = 0; i < lv.length(); i++){
				if (lv.distance( i, from ) != r) continue;
				if (!lv.passable[i] || lv.pit[i] || lv.solid[i] || Actor.findChar( i ) != null) continue;
				int d = lv.distance( i, from );
				if (d < bd){ bd = d; best = i; }
			}
		}
		return best;
	}

	@Override
	public void occupyCell( Char ch ) {
		if (!ch.flying && lava != null && ch.pos >= 0 && ch.pos < lava.length && lava[ch.pos]){
			lavaBurn( ch );
			return;
		}
		super.occupyCell( ch );
	}

	@Override
	public Heap drop( Item item, int cell ) {
		//용암에 떨어진 물건은 가장자리로 밀려 나옴
		if (lava != null && cell >= 0 && cell < lava.length && lava[cell]){
			int safe = -1;
			for (int n : PathFinder.NEIGHBOURS8){
				int c = cell + n;
				if (c >= 0 && c < length() && !lava[c] && passable[c]){ safe = c; break; }
			}
			if (safe == -1) safe = nearestFloor( cell );
			if (safe != -1) cell = safe;
		}
		return super.drop( item, cell );
	}

	// ==================== 이름·설명 ====================

	@Override
	public String tileName( int tile ) {
		switch (tile){
			case Terrain.CHASM: return Messages.get( DragonRuinsLevel.class, "lava_name" );
			case Terrain.WATER: return Messages.get( DragonRuinsLevel.class, "water_name" );
			case Terrain.GRASS: return Messages.get( DragonRuinsLevel.class, "grass_name" );
			case Terrain.HIGH_GRASS: case Terrain.FURROWED_GRASS: return Messages.get( DragonRuinsLevel.class, "high_grass_name" );
			case Terrain.STATUE: case Terrain.STATUE_SP: return Messages.get( DragonRuinsLevel.class, "statue_name" );
			case Terrain.WALL_DECO: return Messages.get( DragonRuinsLevel.class, "wall_deco_name" );
			default: return super.tileName( tile );
		}
	}

	@Override
	public String tileDesc( int tile ) {
		switch (tile){
			case Terrain.CHASM: return Messages.get( DragonRuinsLevel.class, "lava_desc" );
			case Terrain.WATER: return Messages.get( DragonRuinsLevel.class, "water_desc" );
			case Terrain.EMPTY: case Terrain.EMPTY_DECO: return Messages.get( DragonRuinsLevel.class, "floor_desc" );
			case Terrain.HIGH_GRASS: case Terrain.FURROWED_GRASS: return Messages.get( DragonRuinsLevel.class, "high_grass_desc" );
			case Terrain.STATUE: case Terrain.STATUE_SP: return Messages.get( DragonRuinsLevel.class, "statue_desc" );
			case Terrain.WALL_DECO: return Messages.get( DragonRuinsLevel.class, "wall_deco_desc" );
			default: return super.tileDesc( tile );
		}
	}

	// ==================== 꾸밈 ====================

	@Override
	public Group addVisuals() {
		super.addVisuals();
		//악마의 전당 물(차가운 용암) 불씨는 금빛 샘에는 어울리지 않으므로 뺌
		for (int i = visuals.length - 1; i >= 0; i--){
			com.watabou.noosa.Gizmo g = visuals.member( i );
			if (g != null && g.getClass().getName().endsWith( "HallsLevel$Stream" )) visuals.remove( g );
		}
		if (lava != null){
			for (int i = 0; i < length(); i++){
				if (lava[i]) visuals.add( new LavaSpark( i ) );
			}
		}
		return visuals;
	}

	//용암 위로 금빛 불씨가 피어오름
	private static class LavaSpark extends Group {
		private final int pos;
		private float delay;
		LavaSpark( int pos ){ this.pos = pos; delay = Random.Float( 2 ); }
		@Override
		public void update() {
			if (visible = (pos < Dungeon.level.heroFOV.length && Dungeon.level.heroFOV[pos])){
				super.update();
				if ((delay -= Game.elapsed) <= 0){
					delay = Random.Float( 1.5f );
					PointF p = DungeonTilemap.tileToWorld( pos );
					((FireParticle) recycle( FireParticle.class )).reset(
							p.x + Random.Float( DungeonTilemap.SIZE ), p.y + Random.Float( DungeonTilemap.SIZE ) );
				}
			}
		}
		@Override
		public void draw() {
			com.watabou.glwrap.Blending.setLightMode();
			super.draw();
			com.watabou.glwrap.Blending.setNormalMode();
		}
	}

	//용암(0~3)·타락(4~7) 덧그림: 바닥 위
	public static class DragonOverlay extends CustomTilemap {
		{
			texture = Assets.Environment.DRAGON_NEST_OVERLAY;
		}

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			int[] data = new int[tileW * tileH];
			fill( data );
			v.map( data, tileW );
			return v;
		}

		private void fill( int[] data ){
			Arrays.fill( data, -1 );
			Level l = Dungeon.level;
			if (l instanceof DragonNest){
				boolean[] lava = ((DragonNest) l).lavaMap(), corrupt = ((DragonNest) l).corruptMap();
				for (int i = 0; i < data.length && i < l.length(); i++){
					int var = (i * 7 + (i / l.width()) * 3) & 3;
					if (lava != null && lava[i]) data[i] = var;
					else if (corrupt != null && corrupt[i]) data[i] = 4 + var;
				}
			}
		}

		//보스 방에서 용암이 넘칠 때 다시 그림
		@Override
		protected void updateAll( int[] data ) {
			fill( data );
		}

		@Override
		protected boolean updateCell( int cell, int[] data ) {
			fill( data );
			return true;
		}

		@Override
		public Image image( int tileX, int tileY ) {
			return null;
		}

		@Override
		public String name( int tileX, int tileY ) {
			int i = tileX + tileY * tileW;
			if (isCorrupt( i ) && !isLava( i )) return Messages.get( DragonRuinsLevel.class, "corrupt_name" );
			return null;
		}

		@Override
		public String desc( int tileX, int tileY ) {
			int i = tileX + tileY * tileW;
			if (isCorrupt( i ) && !isLava( i )) return Messages.get( DragonRuinsLevel.class, "corrupt_desc" );
			return null;
		}
	}

	//용암 테두리 (16~31번 그림): 용암이 아닌 이웃 쪽에 식은 껍질과 달아오른 금빛 줄
	public static class DragonLavaRim extends CustomTilemap {
		{
			texture = Assets.Environment.DRAGON_NEST_OVERLAY;
		}

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			int[] data = new int[tileW * tileH];
			fill( data );
			v.map( data, tileW );
			return v;
		}

		@Override
		protected void updateAll( int[] data ) {
			fill( data );
		}

		@Override
		protected boolean updateCell( int cell, int[] data ) {
			fill( data );
			return true;
		}

		private void fill( int[] data ){
			Arrays.fill( data, -1 );
			Level l = Dungeon.level;
			if (l instanceof DragonNest && ((DragonNest) l).lavaMap() != null){
				boolean[] lava = ((DragonNest) l).lavaMap();
				int w = l.width();
				for (int i = 0; i < data.length && i < l.length(); i++){
					if (!lava[i]) continue;
					int x = i % w, y = i / w, m = 0;
					if (y == 0        || !lava[i - w]) m |= 1;
					if (x == w - 1    || !lava[i + 1]) m |= 2;
					if (i + w >= l.length() || !lava[i + w]) m |= 4;
					if (x == 0        || !lava[i - 1]) m |= 8;
					if (m != 0) data[i] = 16 + m;
				}
			}
		}

		@Override
		public Image image( int tileX, int tileY ) {
			return null;
		}
	}

	//벽화 (벽 앞면 위, 8~11번 그림): 살펴보면 이야기
	public static class DragonMurals extends CustomTilemap {
		{
			texture = Assets.Environment.DRAGON_NEST_OVERLAY;
		}

		private int muralAt( int i ){
			Level l = Dungeon.level;
			if (!(l instanceof DragonRuinsLevel)) return -1;
			DragonRuinsLevel d = (DragonRuinsLevel) l;
			for (int k = 0; k < d.muralCells.length; k++) if (d.muralCells[k] == i) return d.muralIds[k];
			return -1;
		}

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			int[] data = new int[tileW * tileH];
			Arrays.fill( data, -1 );
			Level l = Dungeon.level;
			if (l instanceof DragonRuinsLevel){
				DragonRuinsLevel d = (DragonRuinsLevel) l;
				for (int k = 0; k < d.muralCells.length; k++){
					//그림은 맹약(0)·잠(1)·봉인(2)·타락(3) 넷을 이야기 차례에 맞춰 씀
					data[d.muralCells[k]] = 8 + Math.min( 3, d.muralIds[k] / 3 );
				}
			}
			v.map( data, tileW );
			return v;
		}

		@Override
		public Image image( int tileX, int tileY ) {
			int i = tileX + tileY * tileW;
			int m = muralAt( i );
			if (m < 0) return null;
			return new Image( texture, (8 + Math.min( 3, m / 3 )) * 16, 0, 16, 16 );
		}

		@Override
		public String name( int tileX, int tileY ) {
			int m = muralAt( tileX + tileY * tileW );
			return m < 0 ? null : Messages.get( DragonRuinsLevel.class, "mural_name" );
		}

		@Override
		public String desc( int tileX, int tileY ) {
			int m = muralAt( tileX + tileY * tileW );
			return m < 0 ? null : Messages.get( DragonRuinsLevel.class, "mural_" + m );
		}
	}

	// ==================== 저장 ====================

	private static final String LAVA = "dn_lava";
	private static final String CORRUPT = "dn_corrupt";
	private static final String MURAL_CELLS = "dn_mural_cells";
	private static final String MURAL_IDS = "dn_mural_ids";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		if (lava != null) bundle.put( LAVA, lava );
		if (corrupt != null) bundle.put( CORRUPT, corrupt );
		bundle.put( MURAL_CELLS, muralCells );
		bundle.put( MURAL_IDS, muralIds );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		lava = bundle.contains( LAVA ) ? bundle.getBooleanArray( LAVA ) : new boolean[length()];
		corrupt = bundle.contains( CORRUPT ) ? bundle.getBooleanArray( CORRUPT ) : new boolean[length()];
		muralCells = bundle.contains( MURAL_CELLS ) ? bundle.getIntArray( MURAL_CELLS ) : new int[0];
		muralIds = bundle.contains( MURAL_IDS ) ? bundle.getIntArray( MURAL_IDS ) : new int[0];
		addLavaRim();
	}
}
