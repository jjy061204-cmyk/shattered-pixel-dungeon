/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕도: 뒤집힌 던전의 1층 계단 위, 던전을 품은 중세 도시. 두 구역의 공통 (글자 지도 읽기, 지붕이 보이는 시야, 굴뚝 연기, 기사 처분 기록)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.InterlevelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.Tilemap;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;

import java.util.ArrayList;

public abstract class CitadelLevel extends Level {

	{
		color1 = 0x4a6a3a;
		color2 = 0xb9c4a0;
		//바깥이라 더 멀리 보임 (어둠 도전은 그대로)
		if (viewDistance >= 8) viewDistance = 10;
	}

	public static final int DEPTH = InvertedDungeon.FLOORS;

	public static boolean here(){
		return Dungeon.level instanceof CitadelLevel || Dungeon.branch == CitadelStreetLevel.BRANCH || Dungeon.branch == CitadelSquareLevel.BRANCH;
	}

	// ───── 기사단을 어떻게 했는지 (결말 문구에 씀) ─────

	public static int slain = 0, spared = 0;
	public static boolean judged = false;   //광장의 보스를 이미 처분함 (앙크로 광장이 새로 만들어져도 다시 나오지 않게)

	private static Class<? extends Champion> friend = null;   //살려 보낸 보스 (그림자와의 싸움을 돕고, 결말 화면에도 함께 섬)
	private static boolean unsure = false;   //누구를 살렸는지 적지 않던 예전 저장

	public static void setFriend( Class<? extends Champion> cls ){ friend = cls; unsure = false; }

	public static Class<? extends Champion> friend(){
		//예전 저장: 아무도 죽이지 않았으면 보스도 살려 보낸 것
		if (friend == null && unsure && judged && slain == 0 && Dungeon.hero != null) return Champion.forHero( Dungeon.hero );
		return friend;
	}

	public static boolean served = false;   //'그의 목적을 위해' 나감: 결말 화면이 검은 하늘 아래 홀로 선 모습이 됨 (12-27, 사용자 요청)

	public static void clearRecord(){ slain = spared = 0; judged = served = false; setFriend( null ); }

	public static void store( Bundle b ){
		b.put( "citadel_slain", slain );
		b.put( "citadel_spared", spared );
		b.put( "citadel_judged", judged );
		if (friend() != null) b.put( "citadel_friend", friend() );
		b.put( "citadel_sure", true );
	}

	public static void restore( Bundle b ){
		served = false;
		slain = b.getInt( "citadel_slain" );
		spared = b.getInt( "citadel_spared" );
		judged = b.getBoolean( "citadel_judged" );
		friend = b.contains( "citadel_friend" ) ? (Class<? extends Champion>) b.getClass( "citadel_friend" ) : null;
		unsure = !b.getBoolean( "citadel_sure" );
	}

	// ───── 오가기 ─────

	//던전 1층 계단에서 거리로
	public static void enter( int stairs ){
		Level.beforeTransition();
		InterlevelScene.curTransition = new LevelTransition( Dungeon.level, stairs, LevelTransition.Type.REGULAR_EXIT,
				DEPTH, CitadelStreetLevel.BRANCH, LevelTransition.Type.REGULAR_ENTRANCE );
		InterlevelScene.mode = InterlevelScene.Mode.DESCEND;
		Game.switchScene( InterlevelScene.class );
	}

	//테스터 도구: 새로 만들어 이동
	public static void travelFresh( int branch ){
		Dungeon.generatedLevels.remove( (Integer) (DEPTH + 1000 * branch) );
		judged = false;
		setFriend( null );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		Level.beforeTransition();
		Invisibility.dispel();
		InterlevelScene.mode = InterlevelScene.Mode.RETURN;
		InterlevelScene.returnDepth = DEPTH;
		InterlevelScene.returnBranch = branch;
		InterlevelScene.returnPos = -1;
		Game.switchScene( InterlevelScene.class );
	}

	// ───── 지도 ─────

	protected final ArrayList<int[]> marks = new ArrayList<>();   //{ 글자, 칸 } : 기사·상자·물건 자리

	protected abstract String[] plan();
	protected abstract void place( char ch, int cell );

	@Override
	protected boolean build() {
		String[] rows = plan();
		int w = rows[0].length();
		setSize( w, rows.length );
		marks.clear();
		for (int y = 0; y < rows.length; y++){
			for (int x = 0; x < w; x++){
				int c = x + y * w;
				char ch = rows[y].charAt( x );
				boolean planks = false;
				for (int n : new int[]{ x - 1 + y * w, x + 1 + y * w, x + (y - 1) * w, x + (y + 1) * w }){
					if (n >= 0 && n < w * rows.length && rows[n / w].charAt( n % w ) == '_') planks = true;
				}
				int t = Terrain.EMPTY;
				switch (ch){
					case '#': t = Terrain.WALL; break;
					case 'S': case 'W': t = Terrain.WALL_DECO; break;
					case 'D': t = Terrain.DOOR; break;
					case ',': t = Terrain.EMPTY_DECO; break;
					case '_': t = Terrain.EMPTY_SP; break;
					case '"': t = Terrain.GRASS; break;
					case 'h': t = Terrain.HIGH_GRASS; break;
					case '~': case 'T': t = Terrain.WATER; break;
					case 'O': t = Terrain.STATUE; break;
					case 'b': t = planks ? Terrain.REGION_DECO_ALT : Terrain.REGION_DECO; break;
					case 'x': t = Terrain.BARRICADE; break;
					case 'B': t = Terrain.BOOKSHELF; break;
					case '<': t = Terrain.ENTRANCE; break;
					case 'E': t = Terrain.UNLOCKED_EXIT; break;
					case 'L': t = Terrain.LOCKED_EXIT; break;
					case '1': case '2': case '3': case 'c': case 'i': t = planks ? Terrain.EMPTY_SP : Terrain.EMPTY; marks.add( new int[]{ ch, c } ); break;
				}
				map[c] = t;
				place( ch, c );
			}
		}
		feeling = Feeling.NONE;
		return true;
	}

	@Override
	public String tilesTex() { return Assets.Environment.TILES_CITADEL; }

	@Override
	public String waterTex() { return Assets.Environment.WATER_MODERN; }

	@Override
	public Actor addRespawner() { return null; }

	@Override
	public String tileName( int tile ) {
		String k = key( tile );
		return k == null ? super.tileName( tile ) : Messages.get( CitadelLevel.class, k + "_name" );
	}

	@Override
	public String tileDesc( int tile ) {
		String k = key( tile );
		return k == null ? super.tileDesc( tile ) : Messages.get( CitadelLevel.class, k + "_desc" );
	}

	protected String key( int tile ){
		switch (tile){
			case Terrain.WATER:           return "water";
			case Terrain.HIGH_GRASS: case Terrain.FURROWED_GRASS: return "flowers";
			case Terrain.STATUE:          return "statue";
			case Terrain.REGION_DECO: case Terrain.REGION_DECO_ALT: return "barrel";
			case Terrain.BARRICADE:       return "crates";
			case Terrain.WALL: case Terrain.WALL_DECO: return "house";
			case Terrain.EMPTY: case Terrain.EMPTY_DECO: return "road";
			case Terrain.UNLOCKED_EXIT: case Terrain.LOCKED_EXIT: return "gate";
			default: return null;
		}
	}

	// ───── 지붕이 보이는 시야 (바깥이라 벽에 막힌 안쪽 지붕도 이어서 보임) ─────

	private static final int ROOF = 7;

	@Override
	public void cleanWalls() {
		super.cleanWalls();
		for (int i = 0; i < length(); i++) discoverable[i] = true;
	}

	private int[] roofStep, roofQueue;

	private boolean built( int c ){ return map[c] == Terrain.WALL || map[c] == Terrain.WALL_DECO; }

	@Override
	public void updateFieldOfView( Char c, boolean[] fieldOfView ) {
		super.updateFieldOfView( c, fieldOfView );
		if (c != Dungeon.hero || !c.isAlive()) return;
		if (roofStep == null || roofStep.length != length()){
			roofStep = new int[length()];
			roofQueue = new int[length()];
		}
		int head = 0, tail = 0;
		for (int i = 0; i < length(); i++){
			roofStep[i] = -1;
			if (fieldOfView[i] && built( i )){
				roofStep[i] = 0;
				roofQueue[tail++] = i;
			}
		}
		while (head < tail){
			int i = roofQueue[head++];
			if (roofStep[i] >= ROOF) continue;
			int x = i % width();
			for (int n : PathFinder.NEIGHBOURS8){
				int j = i + n;
				if (j < 0 || j >= length() || Math.abs( j % width() - x ) > 1 || roofStep[j] != -1 || !built( j )) continue;
				roofStep[j] = roofStep[i] + 1;
				fieldOfView[j] = true;
				roofQueue[tail++] = j;
			}
		}
	}

	// ───── 덧그림: 구역 하나를 통째로 덮는 그림 ─────

	protected void overlay( CustomTilemap low, CustomTilemap high ){
		low.pos( 0, this );
		customTiles.add( low );
		high.pos( 0, this );
		customWalls.add( high );
	}

	public static abstract class Overlay extends CustomTilemap {
		protected int tx = 0, ty = 0, sheet = 0;   //그림 안의 자리(칸), 그림 너비(칸)

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			v.map( mapSimpleImage( tx, ty, sheet * SIZE ), tileW );
			return v;
		}

		@Override
		public Image image( int tileX, int tileY ) { return null; }
	}

	//굴뚝 연기. 집 네모 { x, y, 너비, 높이 }와 굴뚝 자리 셈은 tools/art-src/citadel/decor.py 와 같음
	protected static void chimneys( Group visuals, int[][] houses, int a, int b, int width ){
		for (int i = 0; i < houses.length; i++){
			int[] h = houses[i];
			int px = h[0] * 16 + 20 + (i * a + b) * 13 % Math.max( 1, h[2] * 16 - 60 ), py = (h[1] * 2 + h[3]) * 8 - 14;
			visuals.add( new Chimney( px + 4, py, px / 16 + (py + 8) / 16 * width ) );
		}
	}

	public static class Chimney extends Emitter {
		private final int cell;

		private static final Emitter.Factory SMOKE = new Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				((SmokeParticle) emitter.recycle( SmokeParticle.class )).reset( x, y );
			}
		};

		public Chimney( float x, float y, int cell ){
			this.cell = cell;
			pos( x - 2, y, 4, 2 );
			pour( SMOKE, 0.3f );
		}

		@Override
		public void update() {
			if (visible = cell < Dungeon.level.heroFOV.length && Dungeon.level.heroFOV[cell]) super.update();
		}
	}
}
