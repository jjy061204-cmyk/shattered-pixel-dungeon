/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 놀 제국 15층: 놀 대족장의 원형 방책 투기장
 *
 *   # 바위벽   = 나무 방책(불에 탐)   T 왕좌 단   B 전투 깃발   G 증원 성문   f 모닥불   E 입구
 *   투기장 위쪽 막힌 통로 너머에 아래층 계단이 있고, 대족장을 쓰러뜨리면 열림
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
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.GnollWarlord;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.WarBanner;
import com.shatteredpixel.shatteredpixeldungeon.effects.BlobEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class GnollEmpireBossLevel extends Level implements BossGate.Hall {

	{
		color1 = 0x4b3324;
		color2 = 0xd98c3a;
	}

	private static final int W = 33;

	//'#' 바위, '=' 방책, '.' 바닥, ',' 짓밟힌 흙, '_' 왕좌 단, 'T' 왕좌(대족장 자리), 'B' 깃발,
	//'G' 증원 성문(골방), 'g' 방책의 성문 틈, 'f' 모닥불, 'S' 승리하면 열리는 통로(바위), 'P' 승리하면 열리는 방책,
	//'<' 입구, 'E' 출구 (해골 입으로 내려가는 큰 돌계단, 3x2)
	private static final String[] MAP = {
			"#################################",
			"############f.#EEE#.f############",
			"############..#EEE#..############",
			"############..,...,..############",
			"############%.......%############",
			"###############SSS###############",
			"#####========##PPP##========#####",
			"#####=........__T__........=#####",
			"#####=.,......_____......,.=#####",
			"#####=...R..,.......,..R...=#####",
			"####Gg.....................gG####",
			"#####=.....................=#####",
			"#####=,...................,=#####",
			"#####=..R...............R..=#####",
			"####Gg....,...........,....gG####",
			"#####=..........,..........=#####",
			"#####=.....RR.......RR.....=#####",
			"#####=........,...,........=#####",
			"#####=========#...#=========#####",
			"################.################",
			"################.################",
			"##############.....##############",
			"##############..<..##############",
			"##############.....##############",
			"#################################"
	};

	//투기장 안쪽 (방책 안): 21x11, 'R' 바위 뭉치(시야·공격을 막는 엄폐물)
	public static final int ARENA_L = 6, ARENA_R = 26, ARENA_T = 7, ARENA_B = 17;

	private int throne = -1;
	private int sealCell = -1;
	private final ArrayList<Integer> banners = new ArrayList<>();
	private final ArrayList<Integer> gateAlcoves = new ArrayList<>();
	private final ArrayList<Integer> victoryPath = new ArrayList<>();

	private boolean fightStarted = false;
	private boolean bossDefeated = false;

	@Override
	public String tilesTex() {
		return Assets.Environment.TILES_GNOLL_EMPIRE;
	}

	@Override
	public String waterTex() {
		return Assets.Environment.WATER_CAVES;
	}

	@Override
	public String entryText() {
		return bossDefeated ? null : Messages.get( this, "entry" );
	}

	@Override
	public void playLevelMusic() {
		if (locked){
			if (BossHealthBar.isBleeding()){
				Music.INSTANCE.play( Assets.Music.CAVES_BOSS_FINALE, true );
			} else {
				Music.INSTANCE.play( Assets.Music.CAVES_BOSS, true );
			}
		} else if (!bossDefeated){
			Music.INSTANCE.end();
		} else {
			Music.INSTANCE.playTracks( CavesLevel.CAVES_TRACK_LIST, CavesLevel.CAVES_TRACK_CHANCES, false );
		}
	}

	@Override
	protected boolean build() {
		setSize( W, MAP.length );

		banners.clear();
		gateAlcoves.clear();
		victoryPath.clear();

		int entrance = -1, exit = -1;
		for (int y = 0; y < MAP.length; y++){
			String row = MAP[y];
			for (int x = 0; x < W; x++){
				int cell = x + y * W;
				char ch = row.charAt( x );
				int t;
				switch (ch){
					case '#': case 'R': t = Terrain.WALL; break;
					case '=': t = Terrain.BARRICADE; break;
					case ',': t = Terrain.EMPTY_DECO; break;
					case '_': t = Terrain.EMPTY_SP; break;
					case 'T': t = Terrain.EMPTY_SP; throne = cell; break;
					case 'B': t = Terrain.EMPTY; banners.add( cell ); break;
					case 'G': t = Terrain.EMPTY_DECO; gateAlcoves.add( cell ); break;
					case 'g': t = Terrain.EMPTY; break;
					case 'f': t = Terrain.STATUE_SP; break;
					case '%': t = Terrain.REGION_DECO; break;
					case 'S': t = Terrain.WALL; victoryPath.add( cell ); break;
					case 'P': t = Terrain.BARRICADE; victoryPath.add( cell ); break;
					case '<': t = Terrain.ENTRANCE; entrance = cell; break;
					case '>': case 'E': t = Terrain.EXIT; break;
					case '.': default: t = Terrain.EMPTY; break;
				}
				map[cell] = t;
			}
		}

		//입구 바로 위 통로 칸: 싸움이 시작되면 바위로 막힘
		sealCell = 16 + 19 * W;

		transitions.add( new LevelTransition( this, entrance, LevelTransition.Type.REGULAR_ENTRANCE ) );
		//출구: 3x2 계단 어디를 밟아도 내려감
		exit = 16 + 2 * W;
		LevelTransition down = new LevelTransition( this, exit, LevelTransition.Type.REGULAR_EXIT );
		down.set( 15, 1, 17, 2 );
		transitions.add( down );

		feeling = Feeling.NONE;
		return true;
	}

	//모드: 뒤집힌 던전 — 해골 계단(원래 출구)에서 무너진 왕좌 뒷문을 지나 들어옴. 아래쪽 통로는 대족장을 쓰러뜨려야 열림
	@Override
	protected void flipStairs() {
		super.flipStairs();
		if (!reversed) return;
		for (int c : victoryPath) map[c] = Terrain.EMPTY_DECO;
		map[sealCell] = Terrain.WALL;
		buildFlagMaps();
		cleanWalls();
	}

	public ArrayList<Integer> gateCells(){
		return gateAlcoves;
	}

	public boolean inArena( int cell ){
		int x = cell % width(), y = cell / width();
		return x >= ARENA_L && x <= ARENA_R && y >= ARENA_T && y <= ARENA_B;
	}

	// ── 몹·아이템 ──

	@Override
	protected void createMobs() {
		GnollWarlord boss = new GnollWarlord();
		//모드: 뒤집힌 던전에서는 왕좌를 등지고 투기장 한가운데에서 기다림
		boss.pos = reversed ? 16 + 12 * width() : throne;
		mobs.add( boss );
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
				int pos;
				do {
					pos = randomRespawnCell( null );
				} while (pos == entrance());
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
		for (int i : PathFinder.NEIGHBOURS8){
			int cell = entrance() + i;
			if (passable[cell] && Actor.findChar( cell ) == null){
				candidates.add( cell );
			}
		}
		return candidates.isEmpty() ? -1 : Random.element( candidates );
	}

	// ── 싸움 ──

	@Override
	public void occupyCell( Char ch ) {
		super.occupyCell( ch );
		if (ch instanceof Hero && !bossDefeated && inArena( ch.pos )){
			if (!fightStarted){
				for (Mob m : mobs){
					if (m instanceof GnollWarlord){
						((GnollWarlord) m).awaken();
						break;
					}
				}
			}
			if (fightStarted && !locked){
				seal();
			}
		}
	}

	//대족장이 깨어남 (영웅이 투기장에 들어섰거나, 밖에서 대족장을 공격함)
	public void onFightStart(){
		if (fightStarted) return;
		fightStarted = true;
		if (inArena( Dungeon.hero.pos )){
			seal();
		}
		playLevelMusicLater();
	}

	//보스방에 들어서기 전에는 보스를 때릴 수 없음
	@Override
	public boolean waiting( Char boss ) {
		return boss instanceof GnollWarlord && !fightStarted && !inArena( Dungeon.hero.pos );
	}

	@Override
	public void seal() {
		if (locked) return;
		super.seal();
		Statistics.qualifiedForBossChallengeBadge = true;

		if (reversed){
			//뒤따르던 동료를 안으로 들이고, 들어온 뒷문을 바위로 막음
			int front = 16 + ARENA_T * width();
			Mob.holdAllies( this, front );
			Mob.restoreAllies( this, Dungeon.hero.pos, front );
			for (int c : victoryPath){
				if (c / width() != 5 || Actor.findChar( c ) != null) continue;
				Heap heap = heaps.get( c );
				if (heap != null){
					drop( heap.pickUp(), c + width() ).seen = heap.seen;
				}
				set( c, Terrain.WALL );
				GameScene.updateMap( c );
				CellEmitter.get( c ).start( Speck.factory( Speck.ROCK ), 0.07f, 10 );
			}
			PixelScene.shake( 3, 0.7f );
			Sample.INSTANCE.play( Assets.Sounds.ROCKS );
			Dungeon.observe();

		//입구 통로를 바위로 막음
		} else if (Actor.findChar( sealCell ) == null){
			Heap heap = heaps.get( sealCell );
			if (heap != null){
				drop( heap.pickUp(), sealCell - width() ).seen = heap.seen;
			}
			set( sealCell, Terrain.WALL );
			GameScene.updateMap( sealCell );
			CellEmitter.get( sealCell ).start( Speck.factory( Speck.ROCK ), 0.07f, 10 );
			PixelScene.shake( 3, 0.7f );
			Sample.INSTANCE.play( Assets.Sounds.ROCKS );
			Dungeon.observe();
		}
		playLevelMusicLater();
	}

	@Override
	public void unseal() {
		super.unseal();
		if (map[sealCell] == Terrain.WALL){
			set( sealCell, Terrain.EMPTY );
			GameScene.updateMap( sealCell );
		}
		if (reversed){
			for (int c : victoryPath){
				if (map[c] != Terrain.WALL) continue;
				set( c, Terrain.EMPTY_DECO );
				GameScene.updateMap( c );
			}
		}
		Dungeon.observe();
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				Music.INSTANCE.fadeOut( 5f, new Callback() {
					@Override
					public void call() {
						Music.INSTANCE.end();
					}
				} );
			}
		} );
	}

	private void playLevelMusicLater(){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				playLevelMusic();
			}
		} );
	}

	// ── 고철 더미: 대족장이 집어 던지고, 창병 방진이 밀어 부수고, 땅이 갈라질 때 솟음 ──

	public ArrayList<Integer> heapCells(){
		ArrayList<Integer> out = new ArrayList<>();
		for (int y = ARENA_T; y <= ARENA_B; y++){
			for (int x = ARENA_L; x <= ARENA_R; x++){
				int c = x + y * width();
				if (map[c] == Terrain.REGION_DECO) out.add( c );
			}
		}
		return out;
	}

	//고철 더미를 놓아도 되는 칸 (길목·왕좌 단·성문 앞은 막지 않음)
	public boolean canPlaceHeap( int cell ){
		if (cell < 0 || cell >= length() || !inArena( cell )) return false;
		if (map[cell] != Terrain.EMPTY && map[cell] != Terrain.EMPTY_DECO) return false;
		if (Actor.findChar( cell ) != null || heaps.get( cell ) != null) return false;
		int x = cell % width(), y = cell / width();
		if (y <= ARENA_T + 2 && x >= 13 && x <= 19) return false;      //왕좌 단 앞
		if (y >= ARENA_B - 1 && x >= 14 && x <= 18) return false;      //아래 성문 앞
		if (x <= ARENA_L || x >= ARENA_R) return false;                 //방책에 붙은 줄 (성문 틈)
		return heapCells().size() < 14;
	}

	public void placeHeap( int cell ){
		set( cell, Terrain.REGION_DECO );
		GameScene.updateMap( cell );
		if (heroFOV[cell]) CellEmitter.get( cell ).burst( Speck.factory( Speck.DUST ), 5 );
		Dungeon.observe();
	}

	public void clearHeap( int cell ){
		if (map[cell] != Terrain.REGION_DECO) return;
		set( cell, Terrain.EMPTY_DECO );
		GameScene.updateMap( cell );
		if (heroFOV[cell]){
			CellEmitter.get( cell ).burst( Speck.factory( Speck.ROCK ), 6 );
			CellEmitter.get( cell ).burst( Speck.factory( Speck.DUST ), 4 );
		}
		Dungeon.observe();
	}

	public int throneCell(){
		return throne;
	}

	//대족장이 땅속을 파고드는 동안 머무는 칸 (투기장에서 보이지 않는 깊은 바위 속)
	public int burrowCell(){
		return 1 + 23 * width();
	}

	//방책 전부에 불을 붙임 (최후의 함성)
	public void ignitePalisades(){
		for (int i = 0; i < length(); i++){
			if (map[i] == Terrain.BARRICADE && !victoryPath.contains( i )){
				GameScene.add( Blob.seed( i, 4, Fire.class ) );
			}
		}
	}

	//좁혀 오는 불길: 방책 안쪽 가장자리에서 ring칸까지
	public void spreadFlames( int ring ){
		for (int y = ARENA_T; y <= ARENA_B; y++){
			for (int x = ARENA_L; x <= ARENA_R; x++){
				int cell = x + y * width();
				int d = Math.min( Math.min( x - ARENA_L, ARENA_R - x ), Math.min( y - ARENA_T, ARENA_B - y ) );
				if (d < ring && !solid[cell]){
					GameScene.add( Blob.seed( cell, 1, WarlordFlames.class ) );
				}
			}
		}
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
		PixelScene.shake( 1, 0.5f );
	}

	//다음 불길이 덮칠 자리에 불씨를 튀겨 한 턴 앞서 알림
	public void warnFlames( int ring ){
		for (int y = ARENA_T; y <= ARENA_B; y++){
			for (int x = ARENA_L; x <= ARENA_R; x++){
				int cell = x + y * width();
				int d = Math.min( Math.min( x - ARENA_L, ARENA_R - x ), Math.min( y - ARENA_T, ARENA_B - y ) );
				if (d == ring - 1 && !solid[cell] && heroFOV[cell]){
					CellEmitter.get( cell ).burst( FlameParticle.FACTORY, 2 );
					if (Random.Int( 3 ) == 0) GameScene.targetedCell( cell, GnollWarlord.WARN_COLOR, 1f );
				}
			}
		}
	}

	//투창이 꽂힌 자국: 바닥에 잠깐 남았다가 사라짐
	public void stuckJavelin( int cell ){
		if (visuals == null || cell < 0 || cell >= length() || solid[cell] || !heroFOV[cell]) return;
		int S = com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap.SIZE;
		final com.watabou.noosa.Image img = arenaImage( 128, 144, 16, 16,
				(cell % width()) * S, (cell / width()) * S );
		visuals.add( img );
		visuals.add( new com.watabou.noosa.tweeners.AlphaTweener( img, 0, 4f ){
			@Override
			protected void onComplete() {
				img.killAndErase();
				killAndErase();
			}
		} );
		CellEmitter.get( cell ).burst( Speck.factory( Speck.DUST ), 3 );
	}

	public void onBossDefeated(){
		if (bossDefeated) return;
		bossDefeated = true;

		Blob flames = blobs.get( WarlordFlames.class );
		if (flames != null) flames.fullyClear();
		Blob fire = blobs.get( Fire.class );
		if (fire != null) fire.fullyClear();

		unseal();
		if (!reversed) breakThrone();
		PixelScene.shake( 3, 1.2f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		GLog.h( Messages.get( this, "victory" ) );
		if (reversed){
			CellEmitter.get( sealCell ).start( Speck.factory( Speck.ROCK ), 0.06f, 8 );
			com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.upOpened();
			return;
		}

		//왕좌 뒤 큰 문이 한 줄씩 무너지며 아래층 계단 방이 드러남
		Actor.add( new GateCollapse() );
	}

	//방책 성문 → 바위벽 순서로 한 턴에 한 줄씩 무너뜨림
	private void collapseRow( int row ){
		for (int c : victoryPath){
			if (c / width() != row) continue;
			set( c, Terrain.EMPTY_DECO );
			GameScene.updateMap( c );
			CellEmitter.get( c ).start( Speck.factory( Speck.ROCK ), 0.06f, 8 );
			CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 6 );
		}
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		PixelScene.shake( 2, 0.6f );
		Dungeon.observe();
	}

	public static class GateCollapse extends Actor {
		{
			actPriority = BUFF_PRIO;
		}
		private int step = 0;

		@Override
		protected boolean act() {
			if (!(Dungeon.level instanceof GnollEmpireBossLevel)){
				Actor.remove( this );
				return true;
			}
			GnollEmpireBossLevel l = (GnollEmpireBossLevel) Dungeon.level;
			int lowest = -1, highest = -1;
			for (int c : l.victoryPath){
				int r = c / l.width();
				if (lowest == -1 || r > lowest) lowest = r;
				if (highest == -1 || r < highest) highest = r;
			}
			int row = lowest - step;
			if (step == 0) GLog.w( Messages.get( GnollEmpireBossLevel.class, "gate_cracks" ) );
			if (row >= highest){
				l.collapseRow( row );
				step++;
				spend( 1f );
				return true;
			}
			GLog.p( Messages.get( GnollEmpireBossLevel.class, "path_open" ) );
			Actor.remove( this );
			return true;
		}
	}

	@Override
	public boolean invalidHeroPos( int tile ) {
		if (reversed) return (!bossDefeated && tile / width() > ARENA_B + 1) || (locked && tile / width() <= 5) || super.invalidHeroPos( tile );
		//승리 전에는 출구 쪽 방에 놓이지 않음
		if (!bossDefeated && tile / width() <= 4) return true;
		return super.invalidHeroPos( tile );
	}

	@Override
	public void destroy( int pos ) {
		boolean palisade = map[pos] == Terrain.BARRICADE;
		if (palisade && victoryPath.contains( pos ) && !bossDefeated) return; //출구 쪽 방책은 승리 전엔 타지 않음
		super.destroy( pos );
		if (palisade){
			GnollEmpire.palisadeCollapsed( this, pos );
			for (int anchor : new ArrayList<>( gatePosts.keySet() )){
				if (anchor == pos || anchor - width() == pos){
					com.watabou.noosa.Image post = gatePosts.remove( anchor );
					if (post != null) post.killAndErase();
					CellEmitter.get( anchor ).burst( Speck.factory( Speck.DUST ), 6 );
				}
			}
		}
	}

	// ── 투기장 장식 그림 (gnoll_arena.png) ──
	//  왕좌 단: 아래층(5칸x4줄, 6~9행)은 몹 아래, 위층(5행)은 벽 위에 그려 왕좌가 벽 너머로 솟아 보이게
	//  가운데 전쟁 문장, 바닥 장식, 성문 해골 기둥, 입구 아치

	private static final int THRONE_X = 13, THRONE_Y = 6;
	private static final int[][] DECALS = {
			{7,9,0}, {25,11,1}, {7,16,2}, {25,15,3}, {19,16,4}, {10,11,5}, {13,15,6}, {21,10,0}, {9,17,3}, {23,17,6}
	};
	//성문 틈 (x, y) : 해골 기둥은 그 위 방책 두 칸에 세움
	private static final int[][] GATE_GAPS = { {5,10}, {5,14}, {27,10}, {27,14} };

	private com.watabou.noosa.Image throneLow, throneUp;
	private final java.util.HashMap<Integer, com.watabou.noosa.Image> gatePosts = new java.util.HashMap<>();

	private static com.watabou.noosa.Image arenaImage( int tx, int ty, int w, int h, float x, float y ){
		com.watabou.noosa.Image img = new com.watabou.noosa.Image( Assets.Environment.GNOLL_ARENA, tx, ty, w, h );
		img.x = x;
		img.y = y;
		return img;
	}

	@Override
	public Group addVisuals() {
		super.addVisuals();
		int S = com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap.SIZE;

		//바닥에 칠한 전쟁 문장과 흩어진 뼈·투창·핏자국
		visuals.add( arenaImage( 0, 80, 112, 80, 13*S, 10*S ) );
		for (int[] d : DECALS){
			visuals.add( arenaImage( 112 + 16*d[2], 144, 16, 16, d[0]*S, d[1]*S ) );
		}

		//내려가는 곳의 문턱 (3행, 몹 아래)
		visuals.add( arenaImage( 0, 208, 80, 16, 14*S, 3*S ) );
		//해골 입과 돌계단 (계단 칸 15~17열 0~2행, 양옆 2행)
		visuals.add( arenaImage( 16, 160, 48, 48, 15*S, 0 ) );
		visuals.add( arenaImage( 0, 192, 16, 16, 14*S, 2*S ) );
		visuals.add( arenaImage( 64, 192, 16, 16, 18*S, 2*S ) );

		//왕좌 단 (쓰러뜨린 뒤에는 부서진 왕좌)
		throneLow = arenaImage( bossDefeated || reversed ? 112 : 0, 0, 112, 64, THRONE_X*S, THRONE_Y*S );
		visuals.add( throneLow );

		//성문 해골 기둥: 그 자리 방책이 타 버렸으면 세우지 않음
		gatePosts.clear();
		for (int[] g : GATE_GAPS){
			int anchor = g[0] + (g[1]-1)*width();
			if (map[anchor] != Terrain.BARRICADE) continue;
			com.watabou.noosa.Image post = arenaImage( g[0] < W/2 ? 112 : 128, 80, 16, 32, g[0]*S, (g[1]-2)*S );
			visuals.add( post );
			gatePosts.put( anchor, post );
		}

		GnollEmpire.addFireVisuals( this, visuals );
		return visuals;
	}

	@Override
	public Group addWallVisuals() {
		super.addWallVisuals();
		int S = com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap.SIZE;
		//왕좌 위층: 해골 왕관·창끝·깃대 꼭대기가 뒤 바위벽 위로 솟음
		throneUp = arenaImage( bossDefeated || reversed ? 112 : 0, 64, 112, 16, THRONE_X*S, (THRONE_Y-1)*S );
		wallVisuals.add( throneUp );
		//입구 아치 (지나갈 때 머리 위로 지나가게 벽 위 층)
		wallVisuals.add( arenaImage( 144, 80, 80, 60, 14*S, 19*S - 60 ) );
		//내려가는 곳: 바위에 새긴 거대한 놀 해골, 그 입 안으로 이어진 돌계단
		// 양옆 벽 기둥(0~1행)만 벽 위 층. 계단 칸과 그 위는 캐릭터 아래 층(addVisuals)이라 계단에 선 영웅을 가리지 않음
		wallVisuals.add( arenaImage( 0, 160, 16, 32, 14*S, 0 ) );
		wallVisuals.add( arenaImage( 64, 160, 16, 32, 18*S, 0 ) );
		return wallVisuals;
	}

	//대족장이 쓰러지면 왕좌가 무너짐
	private void breakThrone(){
		if (throneLow != null) throneLow.frame( 112, 0, 112, 64 );
		if (throneUp != null)  throneUp.frame( 112, 64, 112, 16 );
		for (int x = THRONE_X + 1; x <= THRONE_X + 5; x++){
			int c = x + (THRONE_Y + 1) * width();
			CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 4 );
			CellEmitter.get( c - width() ).burst( Speck.factory( Speck.DUST ), 4 );
		}
	}

	@Override
	public String tileName( int tile ) {
		if (tile == Terrain.EMPTY_SP) return Messages.get( this, "throne_name" );
		if (tile == Terrain.EXIT) return Messages.get( this, "exit_name" );
		String n = GnollEmpire.tileName( tile );
		return n != null ? n : super.tileName( tile );
	}

	@Override
	public String tileDesc( int tile ) {
		if (tile == Terrain.EMPTY_SP) return Messages.get( this, "throne_desc" );
		if (tile == Terrain.ENTRANCE) return Messages.get( CavesLevel.class, "entrance_desc" );
		if (tile == Terrain.EXIT) return Messages.get( this, "exit_desc" );
		String d = GnollEmpire.tileDesc( tile );
		return d != null ? d : super.tileDesc( tile );
	}

	// ── 저장 ──

	private static final String THRONE = "throne";
	private static final String SEAL = "seal_cell";
	private static final String BANNERS = "banners";
	private static final String GATES = "gate_alcoves";
	private static final String PATH = "victory_path";
	private static final String FIGHT = "fight_started";
	private static final String DEFEATED = "boss_defeated";

	private static int[] toArray( ArrayList<Integer> list ){
		int[] a = new int[list.size()];
		for (int i = 0; i < a.length; i++) a[i] = list.get( i );
		return a;
	}

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( THRONE, throne );
		bundle.put( SEAL, sealCell );
		bundle.put( BANNERS, toArray( banners ) );
		bundle.put( GATES, toArray( gateAlcoves ) );
		bundle.put( PATH, toArray( victoryPath ) );
		bundle.put( FIGHT, fightStarted );
		bundle.put( DEFEATED, bossDefeated );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		throne = bundle.getInt( THRONE );
		sealCell = bundle.getInt( SEAL );
		banners.clear();
		gateAlcoves.clear();
		victoryPath.clear();
		for (int c : bundle.getIntArray( BANNERS )) banners.add( c );
		for (int c : bundle.getIntArray( GATES )) gateAlcoves.add( c );
		for (int c : bundle.getIntArray( PATH )) victoryPath.add( c );
		fightStarted = bundle.getBoolean( FIGHT );
		bossDefeated = bundle.getBoolean( DEFEATED );
		if (bossDefeated){
			for (int c : victoryPath){
				if (map[c] != Terrain.EMPTY_DECO) map[c] = Terrain.EMPTY_DECO;
			}
			buildFlagMaps();
		}
	}

	//최후의 함성 때 투기장 가장자리부터 좁혀 오는 불길: 그 위에 선 이(대족장 제외)는 불이 붙음
	public static class WarlordFlames extends Blob {

		@Override
		protected void evolve() {
			for (int cell = 0; cell < Dungeon.level.length(); cell++){
				if (!Dungeon.level.insideMap( cell )) continue;
				off[cell] = cur[cell];
				volume += off[cell];
				if (off[cell] > 0){
					Char ch = Actor.findChar( cell );
					if (ch != null && !(ch instanceof GnollWarlord) && !(ch instanceof WarBanner) && !ch.isImmune( Fire.class )){
						Buff.affect( ch, Burning.class ).reignite( ch );
						if (ch == Dungeon.hero){
							Statistics.qualifiedForBossChallengeBadge = false;
							Statistics.bossScores[2] -= 20;
						}
					}
					if (Dungeon.level.flamable[cell]){
						Dungeon.level.destroy( cell );
						GameScene.updateMap( cell );
					}
				}
			}
		}

		@Override
		public void use( BlobEmitter emitter ) {
			super.use( emitter );
			emitter.pour( FlameParticle.FACTORY, 0.05f );
		}

		@Override
		public String tileDesc() {
			return Messages.get( GnollEmpireBossLevel.class, "flames_desc" );
		}
	}
}
