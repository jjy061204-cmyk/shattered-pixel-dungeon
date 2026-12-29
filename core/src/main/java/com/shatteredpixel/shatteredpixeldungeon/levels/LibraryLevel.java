/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 지옥 갈림길 '거대한 도서관' (21~24층, 12-29)
 *  - 방 모양은 드워프 도시의 서고 방(도서관 홀·고리 서고·칸막이 서고)을 바탕으로, 벽마다 책장을 더 세움
 *  - 화기엄금(FireBan): 책장도 주문서도 불에 타지 않고, 불타는 강화 개체와 영원의 불길 방이 나오지 않음
 *  - 푸른 마력등이 켜져 있어 다른 지옥처럼 어둡지 않음 (횃불도 놓이지 않음)
 *  - 타일은 원작 드워프 도시 시트를 다시 칠한 것 (tools/art-src/library/tiles.py), 덧그림은 props.py
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.LibraryMobs;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ElmoParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.Painter;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.RegularPainter;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.Room;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.DemonSpawnerRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.LibraryRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.MagicalFireRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special.WormNestRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.standard.BurnedRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.standard.LibraryHallRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.standard.StandardRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.ConfusionTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.CorrosionTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.CursingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.DisarmingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.DisintegrationTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.DistortionTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.FlashingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.FrostTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.GrimTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.GuardianTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.PitfallTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.RockfallTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.StormTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.SummoningTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.WarpingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.WeakeningTrap;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.LibrarySprites;
import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Group;
import com.watabou.noosa.Halo;
import com.watabou.noosa.Image;
import com.watabou.noosa.Tilemap;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Arrays;

public class LibraryLevel extends HallsLevel implements FireBan {

	{
		color1 = 0x4a5472;
		color2 = 0xe0c890;

		//마력등이 켜져 있어 어둡지 않음
		viewDistance = Dungeon.isChallenged( Challenges.DARKNESS ) ? 2 : 8;
	}

	//덧그림 번호 (library_props.png의 칸 차례)
	public static final int LAMP = 0, SIGN = 1, LADDER = 2, TENDRIL = 3, PILE = 7, LURK = 8;

	public int[] props = new int[0];   //칸마다 덧그림 번호 (없으면 -1)

	public static boolean active(){ return Dungeon.level instanceof LibraryLevel; }

	@Override
	public String tilesTex() { return Assets.Environment.TILES_LIBRARY; }

	@Override
	public String waterTex() { return Assets.Environment.WATER_LIBRARY; }

	@Override
	public String entryText() {
		return Dungeon.depth == 21 ? Messages.get( LibraryLevel.class, "entry" ) : null;
	}

	// ───── 만들기 ─────

	@Override
	protected boolean build() {
		//방·입구·통로 모양은 드워프 도시의 것
		StandardRoom.depthOverride = 17;
		StandardRoom.structureOverride = 17;
		try {
			if (!super.build()) return false;
		} finally {
			StandardRoom.depthOverride = 0;
			StandardRoom.structureOverride = 0;
		}
		placeShelves();
		placeProps();
		return true;
	}

	@Override
	protected ArrayList<Room> initRooms() {
		ArrayList<Room> rooms = super.initRooms();
		for (int i = 0; i < rooms.size(); i++){
			Room r = rooms.get( i );
			if (r instanceof DemonSpawnerRoom) rooms.set( i, new WormNestRoom() );
			else if (r instanceof MagicalFireRoom) rooms.set( i, new LibraryRoom() );
			else if (r instanceof BurnedRoom) rooms.set( i, new LibraryHallRoom() );
		}
		return rooms;
	}

	@Override
	protected Painter painter() {
		return new LibraryPainter()
				.setWater( feeling == Feeling.WATER ? 0.70f : 0.10f, 5 )
				.setGrass( feeling == Feeling.GRASS ? 0.65f : 0.15f, 3 )
				.setTraps( nTraps(), trapClasses(), trapChances() );
	}

	public static class LibraryPainter extends RegularPainter {
		@Override
		protected void decorate( Level level, ArrayList<Room> rooms ) {
			int[] map = level.map;
			int w = level.width();
			for (int i = 0; i < level.length() - w; i++){
				if (map[i] == Terrain.EMPTY && Random.Int( 12 ) == 0) map[i] = Terrain.EMPTY_DECO;
				else if (map[i] == Terrain.WALL && frontWall( level, i ) && Random.Int( 24 ) == 0) map[i] = Terrain.WALL_DECO;
			}
		}
	}

	//불을 뿜는 함정은 없음
	@Override
	protected Class<?>[] trapClasses() {
		return new Class[]{
				FrostTrap.class, StormTrap.class, CorrosionTrap.class, ConfusionTrap.class, DisintegrationTrap.class,
				RockfallTrap.class, FlashingTrap.class, GuardianTrap.class, WeakeningTrap.class,
				DisarmingTrap.class, SummoningTrap.class, WarpingTrap.class, CursingTrap.class, GrimTrap.class, PitfallTrap.class, DistortionTrap.class };
	}

	@Override
	protected float[] trapChances() {
		return new float[]{
				4, 4, 4, 4, 4,
				2, 2, 2, 2,
				1, 1, 1, 1, 1, 1, 1 };
	}

	//아래 칸이 바닥이라 앞면이 보이는 벽
	private static boolean frontWall( Level l, int c ){
		int below = c + l.width();
		if (below >= l.length()) return false;
		int t = l.map[below];
		return (Terrain.flags[t] & Terrain.PASSABLE) != 0 && !door( t );
	}

	private static boolean door( int t ){
		return t == Terrain.DOOR || t == Terrain.OPEN_DOOR || t == Terrain.LOCKED_DOOR || t == Terrain.SECRET_DOOR
				|| t == Terrain.CRYSTAL_DOOR || t == Terrain.HERO_LKD_DR || t == Terrain.UNLOCKED_EXIT;
	}

	private boolean plain( int c ){
		int t = map[c];
		return (t == Terrain.EMPTY || t == Terrain.EMPTY_DECO || t == Terrain.EMPTY_SP || t == Terrain.GRASS) && traps.get( c ) == null && plants.get( c ) == null && heaps.get( c ) == null && findMob( c ) == null;
	}

	//이 칸을 막아도 둘레의 길이 끊기지 않는지: 둘레 여덟 칸의 걸을 수 있는 칸이 한 덩어리로 이어져 있어야 함
	private boolean spare( int c ){
		int turns = 0, open = 0;
		boolean last = walk( c + PathFinder.CIRCLE8[7] );
		for (int n : PathFinder.CIRCLE8){
			boolean now = walk( c + n );
			if (now != last) turns++;
			if (now) open++;
			last = now;
		}
		return turns <= 2 && open >= 3;
	}

	private boolean walk( int c ){
		int t = map[c];
		return (Terrain.flags[t] & Terrain.PASSABLE) != 0 || t == Terrain.SECRET_DOOR || t == Terrain.LOCKED_DOOR || t == Terrain.CRYSTAL_DOOR || t == Terrain.HERO_LKD_DR || t == Terrain.BARRICADE;
	}

	//벽을 따라 책장을 더 세움 (길은 막지 않음)
	private void placeShelves(){
		int w = width();
		for (Room r : rooms){
			if (!(r instanceof StandardRoom) || r.width() < 6 || r.height() < 6) continue;
			for (int y = r.top + 1; y < r.bottom; y++){
				int run = 0;
				boolean put = Random.Int( 2 ) == 0;
				for (int x = r.left + 1; x < r.right; x++){
					int c = x + y * w;
					if (map[c - w] != Terrain.WALL && map[c - w] != Terrain.WALL_DECO) continue;
					if (run-- <= 0){   //책장 둘~다섯, 빈 벽 하나~셋을 번갈아
						put = !put;
						run = (put ? Random.IntRange( 2, 5 ) : Random.IntRange( 1, 3 )) - 1;
					}
					if (!put) continue;
					if (!plain( c ) || !plain( c + w ) || !spare( c )) continue;
					boolean near = false;
					for (int n : PathFinder.NEIGHBOURS8){
						if (door( map[c + n] )) near = true;
					}
					for (com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition t : transitions) if (distance( c, t.cell() ) <= 2) near = true;
					if (!near) map[c] = Terrain.BOOKSHELF;
				}
			}
		}
	}

	//마력등·팻말·사다리·잠식된 자국·책 더미
	private void placeProps(){
		props = new int[length()];
		Arrays.fill( props, -1 );
		int w = width();

		//입구에서 가장 가까운 앞면 벽에 '관내 화기엄금' 팻말
		int in = entrance(), best = -1;
		if (in >= 0) for (int c = w; c < length() - w; c++){
			if (map[c] != Terrain.WALL || !frontWall( this, c )) continue;
			if (best == -1 || trueDistance( c + w, in ) < trueDistance( best + w, in )) best = c;
		}
		if (best != -1) props[best] = SIGN;

		ArrayList<Integer> lamps = new ArrayList<>();
		float dark = 0.02f + 0.02f * Math.max( 0, Dungeon.depth - 21 );   //깊을수록 잠식된 자국이 많음
		for (int c = w; c < length() - w; c++){
			if (props[c] != -1) continue;
			if (map[c] == Terrain.WALL && frontWall( this, c )){
				boolean far = true;
				for (int l : lamps) if (distance( c, l ) < 5) far = false;
				if (far && Random.Int( 3 ) == 0){
					props[c] = LAMP;
					lamps.add( c );
				}
			} else if (map[c] == Terrain.BOOKSHELF && (Terrain.flags[map[c + w]] & Terrain.PASSABLE) != 0){
				if (Random.Int( 14 ) == 0) props[c] = LADDER;
			} else if (map[c] == Terrain.EMPTY || map[c] == Terrain.EMPTY_SP){
				if (traps.get( c ) != null) continue;
				boolean shelf = map[c - 1] == Terrain.BOOKSHELF || map[c + 1] == Terrain.BOOKSHELF || map[c - w] == Terrain.BOOKSHELF;
				if (shelf && Random.Int( 9 ) == 0) props[c] = PILE;
				else if (map[c] == Terrain.EMPTY && Random.Float() < dark) props[c] = TENDRIL + Random.Int( 4 );
			}
		}
	}

	// ───── 몹 자리 ─────

	//바로 앞이 빈 바닥인 책장 (방 안의 것만, 입구와 문 곁은 빼고)
	private ArrayList<Integer> frontShelves(){
		ArrayList<Integer> out = new ArrayList<>();
		int in = entrance(), w = width();
		for (Room r : rooms){
			if (!(r instanceof StandardRoom)) continue;
			for (int y = r.top + 1; y < r.bottom - 1; y++) for (int x = r.left + 1; x < r.right; x++){
				int c = x + y * w, f = c + w;
				if (map[c] != Terrain.BOOKSHELF || !passable[f] || avoid[f] || door( map[f] ) || traps.get( f ) != null || in >= 0 && distance( f, in ) <= 8) continue;
				boolean near = false;
				for (int n : PathFinder.NEIGHBOURS8) if (door( map[f + n] )) near = true;
				if (!near) out.add( c );
			}
		}
		Random.shuffle( out );
		return out;
	}

	@Override
	protected void createMobs() {
		super.createMobs();
		ArrayList<Integer> shelves = frontShelves();
		ArrayList<Integer> taken = new ArrayList<>();
		//마도서는 자기가 꽂혀 있던 서가 앞에 (서로 다섯 칸 넘게 떨어져서)
		for (Mob m : mobs){
			if (!(m instanceof LibraryMobs.Grimoire)) continue;
			for (int c : shelves){
				boolean far = true;
				for (int t : taken) if (distance( t, c ) <= 5) far = false;
				Mob there = findMob( c + width() );
				if (!far || there != null && there != m || Char.hasProp( m, Char.Property.LARGE ) && !openSpace[c + width()]) continue;
				m.pos = c + width();
				((LibraryMobs.Grimoire) m).settle( m.pos, c );
				taken.add( c );
				break;
			}
		}
		//22층부터 셋에 한 층은 책장 하나가 거니는 서가 (발이 살짝 보임)
		if (Dungeon.depth >= 22 && Random.Int( 3 ) == 0){
			for (int c : shelves){
				boolean far = true;
				for (int t : taken) if (distance( t, c ) <= 2) far = false;
				if (!far || props[c] == SIGN) continue;
				props[c] = LURK;
				break;
			}
		}
	}

	@Override
	public void occupyCell( Char ch ) {
		super.occupyCell( ch );
		if (ch == Dungeon.hero && Dungeon.level == this && ch.sprite != null && ch.sprite.parent != null) stir( ch.pos );
	}

	//숨어 있던 서가가 곁을 지나는 영웅에게 다리를 펴고 일어남
	private void stir( int cell ){
		for (int n : PathFinder.NEIGHBOURS8){
			int c = cell + n;
			if (c < 0 || c >= props.length || props[c] != LURK) continue;
			if (map[c] != Terrain.BOOKSHELF || Actor.findChar( c ) != null) continue;
			set( c, Terrain.EMPTY );
			GameScene.updateMap( c );   //삐져나온 발 그림도 이때 함께 지워지므로 표시는 그 뒤에 거둠
			props[c] = -1;
			LibraryMobs.WalkingShelf w = new LibraryMobs.WalkingShelf();
			w.pos = c;
			w.state = w.HUNTING;
			GameScene.add( w, 1f );
			w.aggro( Dungeon.hero );
			if (w.sprite != null) w.sprite.turnTo( c, cell );
			LibrarySprites.pages( c, 8 );
			CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 6 );
			Sample.INSTANCE.play( Assets.Sounds.MIMIC, 1f, 0.7f );
			GLog.n( Messages.get( LibraryLevel.class, "lurk_wake" ) );
			Dungeon.observe();
			Dungeon.hero.interrupt();
			return;
		}
	}

	@Override
	public void create() {
		super.create();
		LibraryProps p = new LibraryProps();
		p.setRect( 0, 0, width(), height() );
		customTiles.add( p );
	}

	// ───── 덧그림 ─────

	//덧그림을 얹는 층 (보스 층도 씀)
	public interface Decorated { int[] props(); }

	public static int propAt( int cell ){
		Level l = Dungeon.level;
		int[] p = l instanceof LibraryLevel ? ((LibraryLevel) l).props : l instanceof Decorated ? ((Decorated) l).props() : null;
		return p == null || cell < 0 || cell >= p.length ? -1 : p[cell];
	}

	public static class LibraryProps extends CustomTilemap {
		{
			texture = Assets.Environment.LIBRARY_PROPS;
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
			for (int i = 0; i < data.length; i++) data[i] = shown( i );
		}

		//사다리는 책장에만, 등과 팻말은 벽에만 (지형이 바뀌면 사라짐)
		private int shown( int i ){
			int p = propAt( i );
			if (p < 0) return -1;
			int t = Dungeon.level.map[i];
			if (p == LADDER || p == LURK) return t == Terrain.BOOKSHELF ? p : -1;
			if (p == LAMP || p == SIGN) return t == Terrain.WALL ? p : -1;
			return (Terrain.flags[t] & Terrain.PASSABLE) != 0 && t != Terrain.WATER && t != Terrain.HIGH_GRASS && t != Terrain.FURROWED_GRASS ? p : -1;
		}

		@Override
		protected void updateAll( int[] data ) { fill( data ); }

		@Override
		protected boolean updateCell( int cell, int[] data ) {
			if (cell < 0 || cell >= data.length || propAt( cell ) < 0) return false;
			data[cell] = shown( cell );
			return true;
		}

		@Override
		public boolean allowWater( int tileX, int tileY ) { return true; }

		@Override
		public Image image( int tileX, int tileY ) {
			int p = shown( tileX + tileY * tileW );
			return p == SIGN || p == LAMP || p == PILE ? new Image( texture, p * 16, 0, 16, 16 ) : null;
		}

		private String key( int i ){
			int p = shown( i );
			return p == SIGN ? "sign" : p == LAMP ? "lamp" : p == PILE ? "pile" : p == LADDER ? "ladder" : p == LURK ? "lurk" : p >= TENDRIL ? "tendril" : null;
		}

		@Override
		public String name( int tileX, int tileY ) {
			String k = key( tileX + tileY * tileW );
			return k == null ? null : Messages.get( LibraryLevel.class, k + "_name" );
		}

		@Override
		public String desc( int tileX, int tileY ) {
			int i = tileX + tileY * tileW;
			String k = key( i );
			if (k == null) return null;
			//책 더미에는 저마다 다른 책 제목
			if (k.equals( "pile" )) return Messages.get( LibraryLevel.class, "pile_desc", Messages.get( LibraryLevel.class, "book_" + (i * 7 + Dungeon.depth) % 10 ) );
			return Messages.get( LibraryLevel.class, k + "_desc" );
		}
	}

	// ───── 이름·설명 ─────

	@Override
	public String tileName( int tile ) {
		String s = name( tile );
		return s != null ? s : super.tileName( tile );
	}

	@Override
	public String tileDesc( int tile ) {
		String s = desc( tile );
		return s != null ? s : super.tileDesc( tile );
	}

	public static String name( int tile ){
		switch (tile){
			case Terrain.WATER:        return Messages.get( LibraryLevel.class, "water_name" );
			case Terrain.GRASS:        return Messages.get( LibraryLevel.class, "grass_name" );
			case Terrain.HIGH_GRASS:   return Messages.get( LibraryLevel.class, "high_grass_name" );
			case Terrain.FURROWED_GRASS: return Messages.get( LibraryLevel.class, "furrowed_grass_name" );
			case Terrain.EMBERS:       return Messages.get( LibraryLevel.class, "embers_name" );
			case Terrain.STATUE: case Terrain.STATUE_SP:             return Messages.get( LibraryLevel.class, "statue_name" );
			case Terrain.REGION_DECO: case Terrain.REGION_DECO_ALT:  return Messages.get( LibraryLevel.class, "region_deco_name" );
			default: return null;
		}
	}

	public static String desc( int tile ){
		switch (tile){
			case Terrain.WATER:        return Messages.get( LibraryLevel.class, "water_desc" );
			case Terrain.GRASS:        return Messages.get( LibraryLevel.class, "grass_desc" );
			case Terrain.HIGH_GRASS: case Terrain.FURROWED_GRASS: return Messages.get( LibraryLevel.class, "high_grass_desc" );
			case Terrain.EMBERS:       return Messages.get( LibraryLevel.class, "embers_desc" );
			case Terrain.BOOKSHELF:    return Messages.get( LibraryLevel.class, "bookshelf_desc" );
			case Terrain.WALL_DECO: case Terrain.EMPTY_DECO:         return Messages.get( LibraryLevel.class, "deco_desc" );
			case Terrain.STATUE: case Terrain.STATUE_SP:             return Messages.get( LibraryLevel.class, "statue_desc" );
			case Terrain.REGION_DECO: case Terrain.REGION_DECO_ALT:  return Messages.get( LibraryLevel.class, "region_deco_desc" );
			default: return null;
		}
	}

	// ───── 불빛 ─────

	@Override
	public Group addVisuals() {
		super.addVisuals();
		addLibraryVisuals( this, props, visuals );
		return visuals;
	}

	@Override
	public Group addWallVisuals() {
		super.addWallVisuals();
		addLibraryWallVisuals( this, wallVisuals );
		return wallVisuals;
	}

	public static void addLibraryVisuals( Level level, int[] props, Group group ){
		for (int i = 0; i < props.length; i++) if (props[i] == LAMP) group.add( new Lamp( i ) );
	}

	public static void addLibraryWallVisuals( Level level, Group group ){
		for (int i = 0; i < level.length(); i++){
			if (level.map[i] == Terrain.REGION_DECO || level.map[i] == Terrain.REGION_DECO_ALT) group.add( new BlueFlame( i ) );
		}
	}

	//벽의 마력등: 푸른 빛무리와 가끔 피어오르는 빛 알갱이
	public static class Lamp extends Group {
		private final int pos;

		public Lamp( int pos ){
			this.pos = pos;
			PointF p = DungeonTilemap.tileCenterToWorld( pos );
			add( new Halo( 13, 0x6AB4FF, 0.35f ).point( p.x, p.y - 1 ) );
			Emitter e = new Emitter();
			e.pos( p.x - 2, p.y - 4, 4, 2 );
			e.pour( BlueFlame.MOTE, 0.8f );
			add( e );
		}

		@Override
		public void update() {
			if (visible = pos < Dungeon.level.heroFOV.length && Dungeon.level.heroFOV[pos]) super.update();
		}
	}

	//받침대 위의 열기 없는 푸른 불꽃
	public static class BlueFlame extends Emitter {

		public static class Mote extends ElmoParticle {
			public Mote(){
				super();
				color( 0x4AA0FF );
				acc.set( 0, -40 );
			}
		}

		public static final Emitter.Factory MOTE = new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				((Mote) emitter.recycle( Mote.class )).reset( x, y );
			}
			@Override
			public boolean lightMode() { return true; }
		};

		private final int pos;

		public BlueFlame( int pos ){
			super();
			this.pos = pos;
			PointF p = DungeonTilemap.raisedTileCenterToWorld( pos );
			pos( p.x - 2, p.y - 5, 4, 4 );
			pour( MOTE, 0.1f );
		}

		@Override
		public void update() {
			if (visible = pos < Dungeon.level.heroFOV.length && Dungeon.level.heroFOV[pos]) super.update();
		}
	}

	// ───── 저장 ─────

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "lib_props", props );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		props = bundle.getIntArray( "lib_props" );
		if (props == null || props.length != length()){
			props = new int[length()];
			Arrays.fill( props, -1 );
		}
	}
}
