/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 고룡의 둥지 보스 층 (25층): 붉은 고룡의 둥지
 *  - 흰 대리석 큰 방(27x21), 둘레에 용암 수로, 흰 대리석 기둥 넷, 금빛 샘 둘, 네 귀퉁이의 보물 더미
 *  - 가운데 금빛 고리 안에 고룡이 잠들어 있음. 영웅이 방에 들어서면 깨어나고 입구 통로가 무너져 막힘
 *  - 기둥은 브레스를 막아 주는 그늘. 한 번 막을 때마다 금이 가고 두 번째에 무너짐
 *  - 고룡이 쓰러지면 위쪽 금빛 감실에 아래로 내려가는 계단이 열리고 쓰러진 자리에 옌더의 아뮬렛이 생김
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AscensionChallenge;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RedDragon;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Amulet;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class DragonBossLevel extends Level implements DragonNest, BossGate.Hall {

	{
		color1 = 0xe8dcc0;
		color2 = 0xd8a840;
	}

	public static final int W = 31;

	//'#' 벽, '~' 용암 수로, '.' 대리석 바닥, ',' 금줄 박힌 바닥(둥지 고리), '$' 금빛 바닥(보물 더미), '_' 금빛 감실,
	//'P' 흰 대리석 기둥, '=' 금빛 샘, 'X' 고룡을 쓰러뜨리면 열리는 계단, '<' 입구
	private static final String[] MAP = {
			"###############################",
			"##############_X_##############",
			"#############_____#############",
			"#~~~~~~~~~~~~_____~~~~~~~~~~~~#",
			"#~...........................~#",
			"#~.$$.........===.........$$.~#",
			"#~.$..........===..........$.~#",
			"#~...........................~#",
			"#~...........................~#",
			"#~.......P...,,,,,...P.......~#",
			"#~..........,.....,..........~#",
			"#~.........,.......,.........~#",
			"#~........,.........,........~#",
			"#~........,.........,........~#",
			"#~........,.........,........~#",
			"#~........,.........,........~#",
			"#~........,.........,........~#",
			"#~.........,.......,.........~#",
			"#~..........,.....,..........~#",
			"#~.......P...,,,,,...P.......~#",
			"#~...........................~#",
			"#~...........................~#",
			"#~.$..........===..........$.~#",
			"#~.$$.........===.........$$.~#",
			"#~...........................~#",
			"#~~~~~~~~~~~~~...~~~~~~~~~~~~~#",
			"##############...##############",
			"##############...##############",
			"#############.....#############",
			"#############..<..#############",
			"#############.....#############",
			"###############################"
	};

	//방 안 (용암 수로 안쪽)
	public static final int ARENA_L = 2, ARENA_R = 28, ARENA_T = 4, ARENA_B = 24;
	//입구 통로 (싸움이 시작되면 무너져 막힘)
	private static final int SEAL_ROW = 26, SEAL_L = 14, SEAL_R = 16;
	//고룡이 잠든 자리 (둥지 고리 가운데)
	public static final int NEST_X = 15, NEST_Y = 14;
	//브레스를 뿜으려 날아가 앉는 자리 (왼쪽·오른쪽 끝)
	public static final int PERCH_Y = 14, PERCH_L = 4, PERCH_R = 26;

	public boolean[] lava;
	public boolean[] corrupt;
	//기둥: 칸 → 금 간 횟수
	private int[] pillarCells = new int[0];
	private int[] pillarCracks = new int[0];

	private int exitCell = -1;
	private boolean fightStarted = false;
	private boolean bossDefeated = false;

	// ── 횃불 (입장 컷씬에서 차례로 켜지고, 켜지면 방 전체가 보임) ──
	//{x, y, 화로 기둥(1)·벽 횃불(0), 켜지는 차례}: 입구 쪽 양옆 화로 기둥부터 위로, 마지막에 북쪽 벽 횃불이 바깥에서 안으로
	public static final int[][] TORCHES = {
			{1, 23, 1, 0}, {29, 23, 1, 0}, {1, 19, 1, 1}, {29, 19, 1, 1}, {1, 15, 1, 2}, {29, 15, 1, 2},
			{1, 11, 1, 3}, {29, 11, 1, 3}, {1, 7, 1, 4}, {29, 7, 1, 4},
			{3, 2, 0, 5}, {27, 2, 0, 5}, {6, 2, 0, 6}, {24, 2, 0, 6}, {9, 2, 0, 7}, {21, 2, 0, 7}, {12, 2, 0, 8}, {18, 2, 0, 8}
	};
	public static final int TORCH_WAVES = 9;
	private boolean lit = false;
	//컷씬 동안 켜진 횃불 둘레만 보임 (null 이면 방 전체)
	private boolean[] litCells = null;
	private final ArrayList<DragonTorch> torches = new ArrayList<>();

	@Override
	public boolean[] lavaMap() {
		return lava;
	}

	@Override
	public boolean[] corruptMap() {
		return corrupt;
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
	public String entryText() {
		return bossDefeated ? null : Messages.get( this, "entry" );
	}

	@Override
	public void playLevelMusic() {
		if (locked){
			if (BossHealthBar.isBleeding()){
				Music.INSTANCE.play( Assets.Music.HALLS_BOSS_FINALE, true );
			} else {
				Music.INSTANCE.play( Assets.Music.HALLS_BOSS, true );
			}
		} else if (!bossDefeated){
			Music.INSTANCE.end();
		} else {
			Music.INSTANCE.playTracks( HallsLevel.HALLS_TRACK_LIST, HallsLevel.HALLS_TRACK_CHANCES, false );
		}
	}

	public void playLevelMusicLater(){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				playLevelMusic();
			}
		} );
	}

	// ── 만들기 ──

	@Override
	protected boolean build() {
		setSize( W, MAP.length );
		lava = new boolean[length()];
		corrupt = new boolean[length()];
		ArrayList<Integer> pillars = new ArrayList<>();

		int entrance = -1;
		for (int y = 0; y < MAP.length; y++){
			String row = MAP[y];
			for (int x = 0; x < W; x++){
				int cell = x + y * W;
				int t;
				switch (row.charAt( x )){
					case '#': t = Terrain.WALL; break;
					case '~': t = Terrain.CHASM; lava[cell] = true; break;
					case ',': t = Terrain.EMPTY_DECO; break;
					case '$': case '_': t = Terrain.EMPTY_SP; break;
					case 'P': t = Terrain.STATUE; pillars.add( cell ); break;
					case '=': t = Terrain.WATER; break;
					case 'X': t = Terrain.EMPTY_SP; exitCell = cell; break;
					case '<': t = Terrain.ENTRANCE; entrance = cell; break;
					case '.': default:
						//대리석 바닥에 가끔 잿더미 무늬
						t = Random.Int( 14 ) == 0 ? Terrain.EMBERS : Terrain.EMPTY; break;
				}
				map[cell] = t;
			}
		}
		pillarCells = new int[pillars.size()];
		pillarCracks = new int[pillars.size()];
		for (int i = 0; i < pillarCells.length; i++) pillarCells[i] = pillars.get( i );

		transitions.add( new LevelTransition( this, entrance, LevelTransition.Type.REGULAR_ENTRANCE ) );
		feeling = Feeling.NONE;
		return true;
	}

	@Override
	public void create() {
		super.create();
		DragonRuinsLevel.DragonOverlay ov = new DragonRuinsLevel.DragonOverlay();
		ov.setRect( 0, 0, width(), height() );
		customTiles.add( ov );
		DragonRuinsLevel.DragonLavaRim rim = new DragonRuinsLevel.DragonLavaRim();
		rim.setRect( 0, 0, width(), height() );
		customTiles.add( rim );
	}

	@Override
	protected void createMobs() {
		RedDragon boss = new RedDragon();
		boss.pos = NEST_X + NEST_Y * W;
		mobs.add( boss );
		//둘레 24칸은 부위 칸 (맞으면 본체가 다침)
		mobs.addAll( RedDragon.makeParts( boss.pos, W ) );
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
		//싸우는 동안(입구가 막힌 동안)은 방 안의 빈 바닥으로 (순간이동으로 싸움을 벗어나지 않게)
		if (locked){
			ArrayList<Integer> in = new ArrayList<>();
			for (int i = 0; i < length(); i++){
				if (!inArena( i ) || !passable[i] || lava[i] || Actor.findChar( i ) != null) continue;
				in.add( i );
			}
			if (!in.isEmpty()) return Random.element( in );
		}
		ArrayList<Integer> candidates = new ArrayList<>();
		for (int i : PathFinder.NEIGHBOURS8){
			int cell = entrance() + i;
			if (passable[cell] && Actor.findChar( cell ) == null){
				candidates.add( cell );
			}
		}
		return candidates.isEmpty() ? -1 : Random.element( candidates );
	}

	// ── 칸 ──

	public boolean inArena( int cell ){
		int x = cell % width(), y = cell / width();
		return x >= ARENA_L && x <= ARENA_R && y >= ARENA_T && y <= ARENA_B;
	}

	public boolean isPillar( int cell ){
		for (int p : pillarCells) if (p == cell && (map[p] == Terrain.STATUE || map[p] == Terrain.STATUE_SP)) return true;
		return false;
	}

	//브레스를 막은 기둥: 금이 가고, 두 번째(도전 모드는 첫 번째)에 무너짐
	public void crackPillar( int cell, boolean breakNow ){
		for (int i = 0; i < pillarCells.length; i++){
			if (pillarCells[i] != cell) continue;
			if (map[cell] != Terrain.STATUE && map[cell] != Terrain.STATUE_SP) return;
			pillarCracks[i]++;
			boolean visible = heroFOV[cell];
			if (breakNow || pillarCracks[i] >= 2){
				set( cell, Terrain.EMBERS );
				GameScene.updateMap( cell );
				if (visible){
					CellEmitter.get( cell ).burst( Speck.factory( Speck.ROCK ), 12 );
					Sample.INSTANCE.play( Assets.Sounds.ROCKS );
					PixelScene.shake( 2, 0.5f );
					GLog.w( Messages.get( this, "pillar_breaks" ) );
				}
			} else {
				set( cell, Terrain.STATUE_SP );
				GameScene.updateMap( cell );
				if (visible){
					CellEmitter.get( cell ).burst( Speck.factory( Speck.ROCK ), 5 );
					Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.6f );
				}
			}
			Dungeon.observe();
			return;
		}
	}

	//용암이 넘침: 바닥 칸이 용암 수로가 됨
	public void flood( int cell ){
		if (cell < 0 || cell >= length() || lava[cell]) return;
		lava[cell] = true;
		set( cell, Terrain.CHASM );
		if (heroFOV[cell]) CellEmitter.get( cell ).burst( FlameParticle.FACTORY, 6 );
		Heap h = heaps.get( cell );
		if (h != null){
			heaps.remove( cell );
			for (Item it : h.items) drop( it, cell );
			if (h.sprite != null) h.sprite.kill();
		}
	}

	//용암 수로 바로 안쪽 바닥 (넘칠 수 있는 칸)
	public ArrayList<Integer> floodCandidates(){
		ArrayList<Integer> out = new ArrayList<>();
		for (int i = 0; i < length(); i++){
			if (!inArena( i ) || lava[i]) continue;
			if (map[i] != Terrain.EMPTY && map[i] != Terrain.EMPTY_DECO && map[i] != Terrain.EMBERS && map[i] != Terrain.EMPTY_SP) continue;
			int x = i % width(), y = i / width();
			//입구 앞·감실 앞, 브레스 자리는 남김
			if (y >= ARENA_B - 1 && x >= 13 && x <= 17) continue;
			if (y <= ARENA_T + 1 && x >= 12 && x <= 18) continue;
			if (Math.abs( y - PERCH_Y ) <= 2 && (x <= PERCH_L + 2 || x >= PERCH_R - 2)) continue;
			boolean edge = false;
			for (int n : PathFinder.NEIGHBOURS4) if (lava[i + n]) edge = true;
			if (edge) out.add( i );
		}
		return out;
	}

	@Override
	public void occupyCell( Char ch ) {
		if (!ch.flying && lava != null && ch.pos >= 0 && ch.pos < lava.length && lava[ch.pos]){
			DragonRuinsLevel.lavaBurn( this, ch );
			return;
		}
		super.occupyCell( ch );
		if (ch == Dungeon.hero && !bossDefeated && inArena( ch.pos )){
			RedDragon d = dragon();
			if (!fightStarted && d != null) d.awaken();
			if (fightStarted && !locked) seal();
		}
		if (ch == Dungeon.hero && Dungeon.level == this){
			DimensionChapter.ensureAmulet();
		}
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
			if (safe != -1) cell = safe;
		}
		return super.drop( item, cell );
	}

	//횃불이 켜진 뒤로는 방(용암 수로·벽 포함) 안에 있으면 방 전체가 보임
	//  원작 시야 갱신(Dungeon.observe)은 영웅 둘레 시야 거리 안의 안개만 걷으므로, 방 전체를 '가 본 곳'으로 하고 안개도 방 전체를 다시 그림
	@Override
	public void updateFieldOfView( Char c, boolean[] fieldOfView ) {
		super.updateFieldOfView( c, fieldOfView );
		if (lit && c == Dungeon.hero && c.isAlive() && inRoom( c.pos )
				&& c.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness.class ) == null){
			for (int i = 0; i < length() && i < fieldOfView.length; i++){
				if (inRoom( i ) && (litCells == null || litCells[i])) fieldOfView[i] = true;
			}
			if (fieldOfView == heroFOV){
				for (int i = 0; i < length() && i < visited.length; i++){
					if (fieldOfView[i] && inRoom( i )) visited[i] = true;
				}
				GameScene.updateFog( 0, 0, width(), SEAL_ROW );
			}
		}
	}

	private boolean inRoom( int cell ){
		return cell >= 0 && cell / width() < SEAL_ROW;
	}

	// ── 입장 컷씬 ──

	//영웅이 방에 들어서면: 입구가 무너지고, 횃불이 입구 쪽부터 켜지며, 잠든 고룡이 깨어나 포효
	public boolean startIntro( RedDragon d ){
		if (fightStarted || bossDefeated || d == null) return false;
		if (!(Game.scene() instanceof GameScene) || d.sprite == null) return false;
		lit = true;
		litCells = new boolean[length()];
		d.wakeSilently();
		Dungeon.hero.interrupt();
		final RedDragon dr = d;
		com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				GameScene.show( new DragonIntro( DragonBossLevel.this, dr ) );
			}
		} );
		return true;
	}

	//한 차례의 횃불을 켬 (둘레가 밝아짐)
	public void igniteWave( int wave, boolean fx ){
		int w = width();
		boolean any = false;
		for (DragonTorch t : torches){
			if (t.wave == wave && !t.on){
				t.ignite( fx );
				any = true;
			}
		}
		if (litCells != null){
			for (int[] t : TORCHES){
				if (t[3] != wave) continue;
				for (int i = 0; i < length(); i++){
					int dx = i % w - t[0], dy = i / w - t[1];
					if (dx * dx + dy * dy <= 30) litCells[i] = true;
				}
			}
		}
		if (fx && any) Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, Random.Float( 0.9f, 1.1f ) );
		if (wave >= TORCH_WAVES - 1) litCells = null;
		Dungeon.observe();
	}

	//둥지 고리의 금줄이 고룡의 숨결에 달아올라, 잠든 고룡과 둘레가 한꺼번에 드러남 (컷씬에서 카메라가 고룡에게 갈 때)
	public void revealNest( RedDragon d ){
		if (litCells == null || d == null) return;
		int w = width();
		int cx = d.pos % w, cy = d.pos / w;
		for (int i = 0; i < length(); i++){
			int dx = i % w - cx, dy = i / w - cy;
			//고룡 그림이 몸 칸 위로 세 칸쯤 솟아 있어서 위쪽을 넉넉히
			if (Math.abs( dx ) <= 6 && dy >= -7 && dy <= 4) litCells[i] = true;
		}
		Dungeon.observe();
		for (int i = 0; i < length(); i++){
			if (map[i] == Terrain.EMPTY_DECO && heroFOV[i] && Random.Int( 3 ) == 0){
				CellEmitter.get( i ).burst( Speck.factory( Speck.LIGHT ), 2 );
			}
		}
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.4f, 0.7f );
	}

	//모든 횃불을 켜고 방 전체를 밝힘 (컷씬이 끝나거나 건너뛸 때)
	public void finishLighting(){
		lit = true;
		for (DragonTorch t : torches) if (!t.on) t.ignite( false );
		litCells = null;
		Dungeon.observe();
	}

	//포효에 횃불이 크게 일렁임
	public void flareTorches(){
		for (DragonTorch t : torches) t.flare();
	}

	public RedDragon dragon(){
		for (Mob m : mobs){
			if (m instanceof RedDragon) return (RedDragon) m;
		}
		return null;
	}

	// ── 싸움 ──

	public void onFightStart(){
		if (fightStarted) return;
		fightStarted = true;
		if (inArena( Dungeon.hero.pos )) seal();
		playLevelMusicLater();
	}

	public boolean fightStarted(){
		return fightStarted;
	}

	//보스방에 들어서기 전에는 보스를 때릴 수 없음
	@Override
	public boolean waiting( Char boss ) {
		return (boss instanceof RedDragon || boss instanceof RedDragon.Part) && !fightStarted && !inArena( Dungeon.hero.pos );
	}

	@Override
	public void seal() {
		if (locked) return;
		super.seal();
		Statistics.qualifiedForBossChallengeBadge = true;
		for (int x = SEAL_L; x <= SEAL_R; x++){
			int c = x + SEAL_ROW * width();
			if (Actor.findChar( c ) != null) continue;
			Heap heap = heaps.get( c );
			if (heap != null){
				drop( heap.pickUp(), c - width() ).seen = heap.seen;
			}
			set( c, Terrain.WALL );
			GameScene.updateMap( c );
			CellEmitter.get( c ).start( Speck.factory( Speck.ROCK ), 0.07f, 10 );
		}
		PixelScene.shake( 3, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		Dungeon.observe();
		playLevelMusicLater();
	}

	@Override
	public void unseal() {
		super.unseal();
		for (int x = SEAL_L; x <= SEAL_R; x++){
			int c = x + SEAL_ROW * width();
			if (map[c] == Terrain.WALL){
				set( c, Terrain.EMPTY );
				GameScene.updateMap( c );
			}
		}
		Dungeon.observe();
	}

	public boolean bossDefeated(){
		return bossDefeated;
	}

	//아뮬렛이 생기는 자리 (고룡이 쓰러진 자리, 모르면 둥지 가운데)
	private int bossCell = NEST_X + NEST_Y * W;

	public int bossCell(){
		return bossCell;
	}

	public void onBossDefeated( int where ){
		if (bossDefeated) return;
		bossDefeated = true;
		bossCell = where;
		unseal();

		//위쪽 금빛 감실에 아래로 내려가는 계단이 열림
		if (exitCell != -1){
			set( exitCell, Terrain.EXIT );
			GameScene.updateMap( exitCell );
			transitions.add( new LevelTransition( this, exitCell, LevelTransition.Type.REGULAR_EXIT ) );
			CellEmitter.get( exitCell ).burst( Speck.factory( Speck.LIGHT ), 12 );
		}
		//보물 더미에서 금화가 흘러나옴
		for (int i = 0; i < length(); i++){
			if (map[i] == Terrain.EMPTY_SP && inArena( i ) && Random.Int( 3 ) == 0){
				Heap h = drop( new Gold( Random.IntRange( 40, 90 ) ), i );
				if (h != null && h.sprite != null) h.sprite.drop();
			}
		}
		PixelScene.shake( 2, 1f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		GLog.h( Messages.get( this, "victory" ) );
		Dungeon.observe();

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

	@Override
	public boolean activateTransition( Hero hero, LevelTransition transition ) {
		//아뮬렛 없이는 26층 이차원으로 내려갈 수 없음
		if (transition.type == LevelTransition.Type.REGULAR_EXIT && !DimensionChapter.canEnterDimension()){
			return false;
		}
		//역행 시련은 30층 분체를 쓰러뜨린 뒤 25층에서 올라갈 때 시작
		if (transition.type == LevelTransition.Type.REGULAR_ENTRANCE
				&& DimensionChapter.fragmentDefeated
				&& hero.belongings.getItem( Amulet.class ) != null
				&& hero.buff( AscensionChallenge.class ) == null){
			Game.runOnRenderThread( new Callback() {
				@Override
				public void call() {
					GameScene.show( new WndOptions( new ItemSprite( ItemSpriteSheet.AMULET ),
							Messages.get( Amulet.class, "ascent_title" ),
							Messages.get( Amulet.class, "ascent_desc" ),
							Messages.get( Amulet.class, "ascent_yes" ),
							Messages.get( Amulet.class, "ascent_no" ) ){
						@Override
						protected void onSelect( int index ) {
							if (index == 0){
								Buff.affect( hero, AscensionChallenge.class );
								Statistics.highestAscent = 25;
								DragonBossLevel.super.activateTransition( hero, transition );
							}
						}
					} );
				}
			} );
			return false;
		}
		return super.activateTransition( hero, transition );
	}

	// ── 이름·설명 ──

	@Override
	public String tileName( int tile ) {
		switch (tile){
			case Terrain.CHASM: return Messages.get( DragonRuinsLevel.class, "lava_name" );
			case Terrain.WATER: return Messages.get( DragonRuinsLevel.class, "water_name" );
			case Terrain.STATUE: return Messages.get( this, "pillar_name" );
			case Terrain.STATUE_SP: return Messages.get( this, "cracked_pillar_name" );
			case Terrain.EMPTY_SP: return Messages.get( this, "hoard_name" );
			case Terrain.EMPTY_DECO: return Messages.get( this, "nest_name" );
			default: return super.tileName( tile );
		}
	}

	@Override
	public String tileDesc( int tile ) {
		switch (tile){
			case Terrain.CHASM: return Messages.get( DragonRuinsLevel.class, "lava_desc" );
			case Terrain.WATER: return Messages.get( this, "spring_desc" );
			case Terrain.STATUE: return Messages.get( this, "pillar_desc" );
			case Terrain.STATUE_SP: return Messages.get( this, "cracked_pillar_desc" );
			case Terrain.EMPTY_SP: return Messages.get( this, "hoard_desc" );
			case Terrain.EMPTY_DECO: return Messages.get( this, "nest_desc" );
			case Terrain.EMPTY: return Messages.get( DragonRuinsLevel.class, "floor_desc" );
			case Terrain.EXIT: return Messages.get( this, "exit_desc" );
			default: return super.tileDesc( tile );
		}
	}

	@Override
	public Group addVisuals() {
		super.addVisuals();
		torches.clear();
		for (int[] t : TORCHES){
			DragonTorch d = new DragonTorch( t[0], t[1], t[2] == 1, t[3], width(), lit );
			torches.add( d );
			visuals.add( d );
		}
		return visuals;
	}

	//횃불 하나: 그림(꺼짐·켜짐) + 불꽃 입자 + 불빛 (원작 감옥 횃불처럼)
	public static class DragonTorch extends Group {

		public final int cell, wave;
		private final boolean post;
		private final com.watabou.noosa.Image img;
		private final com.watabou.noosa.particles.Emitter flame;
		private final com.watabou.noosa.Halo halo;
		public boolean on = false;

		public DragonTorch( int x, int y, boolean post, int wave, int w, boolean lit ){
			this.cell = x + y * w;
			this.wave = wave;
			this.post = post;
			img = new com.watabou.noosa.Image( Assets.Environment.DRAGON_TORCH, post ? 32 : 0, 0, 16, 32 );
			img.x = x * 16;
			img.y = y * 16 - 16;
			add( img );
			flame = new com.watabou.noosa.particles.Emitter();
			if (post) flame.pos( x * 16 + 4, y * 16 - 12, 8, 1 );
			else flame.pos( x * 16 + 6, y * 16 + 2, 4, 1 );
			flame.autoKill = false;
			add( flame );
			halo = new com.watabou.noosa.Halo( post ? 20 : 15, 0xFFC880, 0.45f ).point( x * 16 + 8, post ? y * 16 - 10 : y * 16 + 4 );
			halo.visible = false;
			add( halo );
			if (lit) ignite( false );
		}

		public void ignite( boolean burst ){
			on = true;
			img.frame( post ? 48 : 16, 0, 16, 32 );
			flame.pour( FlameParticle.FACTORY, post ? 0.07f : 0.12f );
			halo.visible = true;
			if (burst) flame.burst( FlameParticle.FACTORY, post ? 12 : 8 );
		}

		public void flare(){
			if (on) flame.burst( FlameParticle.FACTORY, post ? 10 : 6 );
		}

		@Override
		public void update() {
			boolean[] fov = Dungeon.level.heroFOV;
			if (visible = (cell < fov.length && fov[cell])){
				super.update();
			}
		}
	}

	// ── 저장 ──

	private static final String LAVA = "dn_lava";
	private static final String CORRUPT = "dn_corrupt";
	private static final String PILLARS = "pillars";
	private static final String CRACKS = "cracks";
	private static final String EXIT_CELL = "exit_cell";
	private static final String FIGHT = "fight";
	private static final String DEFEATED = "defeated";
	private static final String BOSS_CELL = "boss_cell";
	private static final String LIT = "torches_lit";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( LAVA, lava );
		bundle.put( CORRUPT, corrupt );
		bundle.put( PILLARS, pillarCells );
		bundle.put( CRACKS, pillarCracks );
		bundle.put( EXIT_CELL, exitCell );
		bundle.put( FIGHT, fightStarted );
		bundle.put( DEFEATED, bossDefeated );
		bundle.put( BOSS_CELL, bossCell );
		bundle.put( LIT, lit );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		lava = bundle.getBooleanArray( LAVA );
		corrupt = bundle.getBooleanArray( CORRUPT );
		if (lava == null) lava = new boolean[length()];
		if (corrupt == null) corrupt = new boolean[length()];
		pillarCells = bundle.getIntArray( PILLARS );
		pillarCracks = bundle.getIntArray( CRACKS );
		if (pillarCells == null) pillarCells = new int[0];
		if (pillarCracks == null || pillarCracks.length != pillarCells.length) pillarCracks = new int[pillarCells.length];
		exitCell = bundle.getInt( EXIT_CELL );
		fightStarted = bundle.getBoolean( FIGHT );
		bossDefeated = bundle.getBoolean( DEFEATED );
		if (bundle.contains( BOSS_CELL )) bossCell = bundle.getInt( BOSS_CELL );
		//예전 저장: 싸움이 시작됐으면 횃불이 켜진 채로
		lit = bundle.contains( LIT ) ? bundle.getBoolean( LIT ) : (fightStarted || bossDefeated);
		litCells = null;
	}
}
