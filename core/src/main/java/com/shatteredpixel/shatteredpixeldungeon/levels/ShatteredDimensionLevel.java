/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 26~29층 깨어진 이차원: 아뮬렛의 빛이 비춘 요그제바의 힘의 가지가 지나온 지역들을 찢어 이어 붙인 곳
 *
 *  - 26층 하수도 · 27층 감옥 · 28층 광산 · 29층 드워프 도시
 *    그 지역의 방 모양·꾸밈(페인터)·함정·물·풀·장식 효과를 그대로 가져옴
 *  - 그림: 원작 지역 타일을 살짝 보랏빛·진파랑으로 물들이고, 바닥 군데군데(약 5%)에 가는 균열.
 *    그 위에 차원 균열 단검·현대 세계 균열과 같은 빛깔(어두운 허공 + 보랏빛 테두리 + 반투명 진파랑 번짐 +
 *    하늘빛 반짝임)의 균열이 바닥과 벽 곳곳에 일렁임 (dimension_cracks.png)
 *  - 몹은 21~24층 지옥과 같은 자리 비율, 악마 소환진도 그대로
 *  - 아직 없음: 균열 문, 시간 왜곡 방, 보스의 잔상, 메아리 몹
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
import com.shatteredpixel.shatteredpixeldungeon.items.Torch;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.CavesPainter;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.CityPainter;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.Painter;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.PrisonPainter;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.RegularPainter;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.SewerPainter;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.Room;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.standard.StandardRoom;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.AlarmTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.BlazingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.BurningTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.ChillingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.ConfusionTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.CorrosionTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.CursingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.DisarmingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.DisintegrationTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.DistortionTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.FlashingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.FlockTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.FrostTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.GatewayTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.GeyserTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.GrippingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.GuardianTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.OozeTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.PoisonDartTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.RockfallTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.ShockingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.StormTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.SummoningTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.TeleportationTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.ToxicTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.WarpingTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.WeakeningTrap;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.WornDartTrap;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Bundle;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.HashMap;

public class ShatteredDimensionLevel extends RegularLevel {

	//이 층이 가져온 지역 (원작 그 지역의 대표 깊이 = 방 모양 표에 씀)
	public enum Region {
		SEWERS( 3, SewerLevel.class, Assets.Environment.TILES_DIM_SEWERS, Assets.Environment.WATER_DIM_SEWERS, Assets.Music.SEWERS_TENSE ),
		PRISON( 8, PrisonLevel.class, Assets.Environment.TILES_DIM_PRISON, Assets.Environment.WATER_DIM_PRISON, Assets.Music.PRISON_TENSE ),
		CAVES( 13, CavesLevel.class, Assets.Environment.TILES_DIM_CAVES, Assets.Environment.WATER_DIM_CAVES, Assets.Music.CAVES_TENSE ),
		CITY( 18, CityLevel.class, Assets.Environment.TILES_DIM_CITY, Assets.Environment.WATER_DIM_CITY, Assets.Music.CITY_TENSE );

		public final int roomDepth;
		public final Class<? extends Level> source;
		public final String tiles, water, music;

		Region( int roomDepth, Class<? extends Level> source, String tiles, String water, String music ){
			this.roomDepth = roomDepth;
			this.source = source;
			this.tiles = tiles;
			this.water = water;
			this.music = music;
		}

		//지역 번호 (0 하수도 ~ 3 드워프 도시): 풀·높은 지형 그림에 씀
		public int stage(){
			return ordinal();
		}

		public static Region forDepth( int depth ){
			switch (depth){
				case 26: return SEWERS;
				case 27: return PRISON;
				case 28: return CAVES;
				case 29: default: return CITY;
			}
		}
	}

	{
		//원작 지옥은 깊어질수록 시야가 줄지만, 이차원은 지나온 지역의 모습이라 조금 어두운 정도
		viewDistance = Dungeon.isChallenged( Challenges.DARKNESS ) ? 2 : 6;

		color1 = 0x5A2A9A;
		color2 = 0xB08CFF;
	}

	private Region region = Region.forDepth( Dungeon.depth );

	public Region region(){
		return region;
	}

	//풀·높은 지형 그림의 지역 번호 (이차원 층이면 가져온 지역, 아니면 원작 깊이)
	public static int visualStage( int fallback ){
		if (Dungeon.level instanceof ShatteredDimensionLevel){
			return ((ShatteredDimensionLevel) Dungeon.level).region.stage();
		}
		return fallback;
	}

	//지역마다 다른 그림(융단·낭떠러지 가장자리·먼 우물 등)을 고를 때 쓰는 층 번호: 이차원 층이면 가져온 지역의 대표 층
	public static int visualDepth(){
		if (Dungeon.level instanceof ShatteredDimensionLevel){
			return ((ShatteredDimensionLevel) Dungeon.level).region.roomDepth;
		}
		if (Dungeon.level instanceof FireBan) return 17;   //거대한 도서관은 드워프 도시의 모양을 씀
		return com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.eq();
	}

	@Override
	public String tilesTex() {
		return region.tiles;
	}

	@Override
	public String waterTex() {
		return region.water;
	}

	@Override
	public void playLevelMusic() {
		//지나온 지역의 긴장된 곡 (아뮬렛을 들고 역행할 때와 같은 곡)
		Music.INSTANCE.play( region.music, true );
	}

	@Override
	public String entryText() {
		return Messages.get( this, "entry_" + region.name().toLowerCase( java.util.Locale.ENGLISH ) );
	}

	// ── 생성: 그 지역의 방 모양과 꾸밈 ──

	@Override
	protected boolean build() {
		//입구·출구·통로·보통 방 모양을 그 지역 것으로 (StandardRoom·EntranceRoom·ExitRoom·ConnectionRoom)
		StandardRoom.depthOverride = region.roomDepth;
		StandardRoom.structureOverride = region.roomDepth;
		try {
			return super.build();
		} finally {
			StandardRoom.depthOverride = 0;
			StandardRoom.structureOverride = 0;
		}
	}

	@Override
	protected ArrayList<Room> initRooms() {
		//12-20 밤: 악마 소환진은 없앰 (층마다 그 지역 몹만)
		return super.initRooms();
	}


	@Override
	protected int standardRooms( boolean forceMax ) {
		switch (region){
			case SEWERS: return forceMax ? 6 : 4 + Random.chances( new float[]{1, 3, 1} );
			case PRISON: return forceMax ? 6 : 5 + Random.chances( new float[]{1, 1} );
			case CAVES:  return forceMax ? 7 : 6 + Random.chances( new float[]{2, 1} );
			case CITY: default: return forceMax ? 8 : 6 + Random.chances( new float[]{1, 3, 1} );
		}
	}

	@Override
	protected int specialRooms( boolean forceMax ) {
		switch (region){
			case SEWERS: return forceMax ? 2 : 1 + Random.chances( new float[]{1, 4} );
			case PRISON: return forceMax ? 3 : 1 + Random.chances( new float[]{1, 3, 1} );
			case CAVES:  return forceMax ? 3 : 2 + Random.chances( new float[]{4, 1} );
			case CITY: default: return forceMax ? 3 : 2 + Random.chances( new float[]{2, 1} );
		}
	}

	@Override
	protected Painter painter() {
		RegularPainter p;
		switch (region){
			case SEWERS:
				p = new SewerPainter()
						.setWater( feeling == Feeling.WATER ? 0.85f : 0.30f, 5 )
						.setGrass( feeling == Feeling.GRASS ? 0.80f : 0.20f, 4 );
				break;
			case PRISON:
				p = new PrisonPainter()
						.setWater( feeling == Feeling.WATER ? 0.90f : 0.30f, 4 )
						.setGrass( feeling == Feeling.GRASS ? 0.80f : 0.20f, 3 );
				break;
			case CAVES:
				p = new CavesPainter()
						.setWater( feeling == Feeling.WATER ? 0.85f : 0.30f, 6 )
						.setGrass( feeling == Feeling.GRASS ? 0.65f : 0.15f, 3 );
				break;
			case CITY: default:
				p = new DimensionCityPainter()
						.setWater( feeling == Feeling.WATER ? 0.90f : 0.30f, 4 )
						.setGrass( feeling == Feeling.GRASS ? 0.80f : 0.20f, 3 );
				break;
		}
		return p.setTraps( nTraps(), trapClasses(), trapChances() );
	}

	//원작 드워프 도시의 벽 장식 빈도는 깊이에 따라 정해지므로(16~19층), 이차원에서는 18층 기준으로 고정
	public static class DimensionCityPainter extends CityPainter {
		@Override
		protected void decorate( Level level, ArrayList<Room> rooms ) {
			int[] map = level.map;
			int w = level.width();
			int l = level.length();
			for (int i = 0; i < l - w; i++){
				if (map[i] == Terrain.EMPTY && Random.Int( 10 ) == 0){
					map[i] = Terrain.EMPTY_DECO;
				} else if (map[i] == Terrain.WALL
						&& !com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTileSheet.wallStitcheable( map[i + w] )
						&& Random.Int( 21 - 18 ) == 0){
					map[i] = Terrain.WALL_DECO;
				}
			}
		}
	}

	@Override
	protected Class<?>[] trapClasses() {
		switch (region){
			case SEWERS:
				return new Class<?>[]{
						ChillingTrap.class, ShockingTrap.class, ToxicTrap.class, WornDartTrap.class,
						AlarmTrap.class, OozeTrap.class,
						ConfusionTrap.class, FlockTrap.class, SummoningTrap.class, TeleportationTrap.class, GatewayTrap.class };
			case PRISON:
				return new Class<?>[]{
						ChillingTrap.class, ShockingTrap.class, ToxicTrap.class, BurningTrap.class, PoisonDartTrap.class,
						AlarmTrap.class, OozeTrap.class, GrippingTrap.class,
						ConfusionTrap.class, FlockTrap.class, SummoningTrap.class, TeleportationTrap.class, GatewayTrap.class, GeyserTrap.class };
			case CAVES:
				return new Class<?>[]{
						BurningTrap.class, PoisonDartTrap.class, FrostTrap.class, StormTrap.class, CorrosionTrap.class,
						GrippingTrap.class, RockfallTrap.class, GuardianTrap.class,
						ConfusionTrap.class, SummoningTrap.class, WarpingTrap.class, GatewayTrap.class, GeyserTrap.class };
			case CITY: default:
				return new Class<?>[]{
						FrostTrap.class, StormTrap.class, CorrosionTrap.class, BlazingTrap.class, DisintegrationTrap.class,
						RockfallTrap.class, FlashingTrap.class, GuardianTrap.class, WeakeningTrap.class,
						DisarmingTrap.class, SummoningTrap.class, WarpingTrap.class, CursingTrap.class, DistortionTrap.class, GatewayTrap.class, GeyserTrap.class };
		}
	}

	@Override
	protected float[] trapChances() {
		switch (region){
			case SEWERS:
				return new float[]{ 4, 4, 4, 4,  2, 2,  1, 1, 1, 1, 1 };
			case PRISON:
				return new float[]{ 4, 4, 4, 4, 4,  2, 2, 2,  1, 1, 1, 1, 1, 1 };
			case CAVES:
				return new float[]{ 4, 4, 4, 4, 4,  2, 2, 2,  1, 1, 1, 1, 1 };
			case CITY: default:
				return new float[]{ 4, 4, 4, 4, 4,  2, 2, 2, 2,  1, 1, 1, 1, 1, 1, 1 };
		}
	}

	@Override
	public void create() {
		//원작 지옥처럼 횃불 둘 (조금 어두우므로)
		addItemToSpawn( new Torch() );
		addItemToSpawn( new Torch() );
		super.create();
	}

	// ── 그림: 지역 장식 효과 + 곳곳의 균열 ──

	@Override
	public Group addVisuals() {
		super.addVisuals();
		switch (region){
			case SEWERS: SewerLevel.addSewerVisuals( this, visuals ); break;
			case PRISON: PrisonLevel.addPrisonVisuals( this, visuals ); break;
			case CAVES:  CavesLevel.addCavesVisuals( this, visuals ); break;
			case CITY:   CityLevel.addCityVisuals( this, visuals ); break;
		}
		addRifts( this, visuals );
		return visuals;
	}

	@Override
	public Group addWallVisuals() {
		super.addWallVisuals();
		if (region == Region.CITY) CityLevel.addCityWallVisuals( this, wallVisuals );
		return wallVisuals;
	}

	//바닥과 벽 곳곳의 균열 (층마다 같은 자리)
	public static void addRifts( Level level, Group group ){
		int w = level.width();
		Random.pushGenerator( Dungeon.seedCurDepth() + 7771 );
		try {
			for (int i = w; i < level.length() - w; i++){
				int t = level.map[i];
				boolean floor = (t == Terrain.EMPTY || t == Terrain.EMPTY_DECO || t == Terrain.GRASS);
				//벽 앞면이 보이는 벽 (아래가 벽이 아닌 벽)
				boolean wall = (t == Terrain.WALL)
						&& !com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTileSheet.wallStitcheable( level.map[i + w] );
				if (floor && Random.Int( 100 ) < 3){
					group.add( new Rift( i, Random.Int( 6 ), false ) );
				} else if (wall && Random.Int( 100 ) < 6){
					group.add( new Rift( i, 6 + Random.Int( 4 ), true ) );
				}
			}
		} finally {
			Random.popGenerator();
		}
	}

	//살아 움직이는 균열 하나: 보랏빛 테두리와 반투명 진파랑 번짐이 천천히 일렁이고, 가끔 빛 조각이 새어 나옴
	public static class Rift extends Group {

		private final Image img;
		private final Emitter sparks;
		private float time;
		private final float phase;

		public Rift( int cell, int frame, boolean wall ){
			PointF p = DungeonTilemap.tileToWorld( cell );
			img = new Image( Assets.Environment.DIMENSION_CRACKS, frame * 32, 0, 32, 32 );
			img.x = p.x - 8;
			img.y = p.y - 8 + (wall ? -2 : 0);
			add( img );

			sparks = new Emitter();
			sparks.pos( p.x + 4, p.y + 4, 8, 8 );
			sparks.pour( new Emitter.Factory() {
				@Override
				public void emit( Emitter emitter, int index, float x, float y ) {
					PixelParticle.Shrinking pp = (PixelParticle.Shrinking) emitter.recycle( PixelParticle.Shrinking.class );
					int c = Random.Int( 3 ) == 0 ? 0x8CECFF : (Random.Int( 2 ) == 0 ? 0xD684FF : 0x3A4CC0);
					pp.reset( x, y, c, Random.Float( 1f, 2f ), Random.Float( 0.6f, 1.2f ) );
					pp.speed.set( Random.Float( -3, 3 ), Random.Float( -8, -2 ) );
				}
			}, Random.Float( 0.9f, 1.6f ) );
			add( sparks );

			phase = Random.Float( 6.283f );
		}

		@Override
		public void update() {
			super.update();
			time += Game.elapsed;
			img.alpha( 0.72f + 0.22f * (float) Math.sin( time * 1.6f + phase ) );
			sparks.visible = img.visible = visible;
		}
	}

	// ── 이름·설명: 가져온 지역 것 ──

	private static final HashMap<Region, Level> SOURCES = new HashMap<>();

	private Level source(){
		Level l = SOURCES.get( region );
		if (l == null){
			try {
				l = Reflection.newInstance( region.source );
			} catch (Exception e){
				l = null;
			}
			if (l != null) SOURCES.put( region, l );
		}
		return l;
	}

	@Override
	public String tileName( int tile ) {
		Level s = source();
		return s != null ? s.tileName( tile ) : super.tileName( tile );
	}

	@Override
	public String tileDesc( int tile ) {
		Level s = source();
		return s != null ? s.tileDesc( tile ) : super.tileDesc( tile );
	}

	private static final String REGION = "dimension_region";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( REGION, region.name() );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		try {
			region = bundle.contains( REGION ) ? Region.valueOf( bundle.getString( REGION ) ) : Region.forDepth( Dungeon.depth );
		} catch (Exception e){
			region = Region.forDepth( Dungeon.depth );
		}
		//12-20 밤: 예전 저장에 남은 악마 소환진도 치움
		for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob m : mobs.toArray( new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob[0] )){
			if (m instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DemonSpawner) mobs.remove( m );
		}
	}

	//층 번호 (26~29)
	public int chapterFloor(){
		return Dungeon.depth - DimensionChapter.FIRST_DEPTH + 1;
	}
}
