/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대한 도서관 보스 층 (25층): 잠식된 도서관장의 대서고 (12-29)
 *  - 둘레가 모두 책장인 큰 방(23x18). 가운데에서 도서관장이 마도서를 읽고 있음
 *  - 방 안에는 책장 여러 칸이 이어진 '서가'들이 레일을 타고 움직임: 도서관장이 부려서 휩쓸고, 국면이 바뀔 때마다 모두 새로 늘어섬
 *    서가는 실제 책장 지형이라 마법을 막아 주는 그늘이 됨. 어떻게 움직여도 방 안의 바닥은 언제나 하나로 이어져 있음
 *  - 들어서면 입구가 서가로 막히고, 도서관장이 쓰러지면 입구와 위쪽 서가가 비켜나며 아래로 내려가는 계단이 드러남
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AscensionChallenge;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.HeadLibrarian;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.ShelfFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Amulet;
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
import java.util.Arrays;
import java.util.Collection;
import java.util.HashSet;

public class LibraryBossLevel extends Level implements FireBan, LibraryLevel.Decorated, BossGate.Hall {

	{
		color1 = 0x4a5472;
		color2 = 0xe0c890;

		//서가가 어디서 밀려오는지 보이게 넓은 서고 전체를 비춤
		viewDistance = Dungeon.isChallenged( com.shatteredpixel.shatteredpixeldungeon.Challenges.DARKNESS ) ? 4 : 14;
	}

	public static final int W = 31;

	//'#' 벽, 'b' 둘레 책장, 'o' 쓰러뜨리면 비켜나는 책장, 'F' 푸른 불꽃 받침대, '.' 마루, ',' 융단, 'l' 마력등이 걸린 벽, 's' 팻말, 'X' 나타나는 계단, '<' 입구
	private static final String[] MAP = {
			"###############################",
			"############l##,X,##l##########",
			"#############,,,,,#############",
			"###bbbbbbbbbbooooobbbbbbbbbb###",
			"###bF.........,,,.........Fb###",
			"###b..........,,,..........b###",
			"###b..........,,,..........b###",
			"###b..........,,,..........b###",
			"###b..........,,,..........b###",
			"###b........,,,,,,,........b###",
			"###b.......,,,,,,,,,.......b###",
			"###b.......,,,...,,,.......b###",
			"###b,,,,,,,,,.....,,,,,,,,,b###",
			"###b.......,,,...,,,.......b###",
			"###b.......,,,,,,,,,.......b###",
			"###b........,,,,,,,........b###",
			"###b..........,,,..........b###",
			"###b..........,,,..........b###",
			"###b..........,,,..........b###",
			"###b..........,,,..........b###",
			"###b..........,,,..........b###",
			"###bF.........,,,.........Fb###",
			"###bbbbbbbbbbb,,,bbbbbbbbbbb###",
			"##############,,,##############",
			"###########l#s,,,##l###########",
			"#############.,,,.#############",
			"#############..<..#############",
			"#############.....#############",
			"###############################"
	};

	public static final int ARENA_L = 4, ARENA_R = 26, ARENA_T = 4, ARENA_B = 21;
	private static final int SEAL_ROW = 22, SEAL_L = 14, SEAL_R = 16;
	public static final int CENTER = 15 + 12 * W;

	//서가 하나: {x, y, 칸 수, 가로면 1}. 국면마다 늘어서는 모양 (겹치지 않고, 가운데를 비우고, 길을 막지 않는 것을 확인함)
	private static final int[][][] LAYOUTS = {
			{ {6,8,5,1}, {20,8,5,1}, {6,17,5,1}, {20,17,5,1}, {10,11,3,0}, {20,11,3,0} },
			{ {13,7,5,1}, {13,18,5,1}, {8,9,4,0}, {22,9,4,0}, {8,15,4,0}, {22,15,4,0}, {5,13,3,1}, {23,13,3,1} },
			{ {8,8,5,1}, {19,6,5,0}, {18,16,5,1}, {11,14,5,0}, {23,12,3,1}, {5,12,3,1}, {15,5,3,0}, {15,18,3,0} }
	};

	private int[] rows = new int[0];      //지금 서가들 (넷씩)
	private int[] props = new int[0];
	private int exitCell = -1;
	private int bossCell = CENTER;
	private boolean fightStarted = false, bossDefeated = false;

	@Override
	public int[] props() { return props; }

	@Override
	public String tilesTex() { return Assets.Environment.TILES_LIBRARY; }

	@Override
	public String waterTex() { return Assets.Environment.WATER_LIBRARY; }

	@Override
	public String entryText() { return bossDefeated ? null : Messages.get( this, "entry" ); }

	@Override
	public void playLevelMusic() {
		if (locked) Music.INSTANCE.play( BossHealthBar.isBleeding() ? Assets.Music.HALLS_BOSS_FINALE : Assets.Music.HALLS_BOSS, true );
		else if (!bossDefeated) Music.INSTANCE.end();
		else Music.INSTANCE.playTracks( HallsLevel.HALLS_TRACK_LIST, HallsLevel.HALLS_TRACK_CHANCES, false );
	}

	public void musicLater(){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() { playLevelMusic(); }
		} );
	}

	// ───── 만들기 ─────

	@Override
	protected boolean build() {
		setSize( W, MAP.length );
		props = new int[length()];
		Arrays.fill( props, -1 );
		int entrance = -1;
		for (int y = 0; y < MAP.length; y++) for (int x = 0; x < W; x++){
			int cell = x + y * W;
			switch (MAP[y].charAt( x )){
				case '#': map[cell] = Terrain.WALL; break;
				case 'l': map[cell] = Terrain.WALL; props[cell] = LibraryLevel.LAMP; break;
				case 's': map[cell] = Terrain.WALL; props[cell] = LibraryLevel.SIGN; break;
				case 'b':
					map[cell] = Terrain.BOOKSHELF;
					if (y == ARENA_T - 1 && x % 5 == 1) props[cell] = LibraryLevel.LADDER;
					break;
				case 'o': map[cell] = Terrain.BOOKSHELF; break;
				case 'F': map[cell] = Terrain.REGION_DECO; break;
				case 'X': map[cell] = Terrain.EMPTY_SP; exitCell = cell; break;
				case '<': map[cell] = Terrain.ENTRANCE; entrance = cell; break;
				default:
					map[cell] = floorAt( cell );
					if (inArena( cell ) && map[cell] == Terrain.EMPTY && Random.Int( 14 ) == 0) props[cell] = LibraryLevel.TENDRIL + Random.Int( 4 );
					break;
			}
		}
		//가운데 둘레는 잠식된 자국이 짙음
		for (int n : PathFinder.NEIGHBOURS9) if (map[CENTER + n] == Terrain.EMPTY) props[CENTER + n] = LibraryLevel.TENDRIL + Random.Int( 4 );
		rows = flat( 0 );
		for (int i = 0; i < count(); i++) for (int c : cells( i )) map[c] = Terrain.BOOKSHELF;

		transitions.add( new LevelTransition( this, entrance, LevelTransition.Type.REGULAR_ENTRANCE ) );
		feeling = Feeling.NONE;
		return true;
	}

	private static int floorAt( int cell ){
		return MAP[cell / W].charAt( cell % W ) == ',' ? Terrain.EMPTY_SP : Terrain.EMPTY;
	}

	@Override
	public void create() {
		super.create();
		LibraryLevel.LibraryProps p = new LibraryLevel.LibraryProps();
		p.setRect( 0, 0, width(), height() );
		customTiles.add( p );
	}

	@Override
	protected void createMobs() {
		HeadLibrarian boss = new HeadLibrarian();
		boss.pos = CENTER;
		mobs.add( boss );
	}

	@Override
	public Actor addRespawner() { return null; }

	@Override
	protected void createItems() {
		Random.pushGenerator( Random.Long() );
			ArrayList<Item> bonesItems = Bones.get();
			if (bonesItems != null){
				int pos = -1;
				for (int tries = 0; tries < 50 && (pos == -1 || pos == entrance()); tries++) pos = randomRespawnCell( null );
				if (pos != -1) for (Item i : bonesItems) drop( i, pos ).setHauntedIfCursed().type = Heap.Type.REMAINS;
			}
		Random.popGenerator();
	}

	@Override
	public int randomRespawnCell( Char ch ) {
		ArrayList<Integer> out = new ArrayList<>();
		//싸우는 동안은 방 안의 빈 바닥으로 (순간이동으로 싸움을 벗어나지 않게)
		if (locked){
			for (int i = 0; i < length(); i++) if (inArena( i ) && passable[i] && Actor.findChar( i ) == null) out.add( i );
			if (!out.isEmpty()) return Random.element( out );
		}
		for (int n : PathFinder.NEIGHBOURS8) if (passable[entrance() + n] && Actor.findChar( entrance() + n ) == null) out.add( entrance() + n );
		return out.isEmpty() ? -1 : Random.element( out );
	}

	public boolean inArena( int cell ){
		int x = cell % width(), y = cell / width();
		return x >= ARENA_L && x <= ARENA_R && y >= ARENA_T && y <= ARENA_B;
	}

	// ───── 서가 ─────

	private static int[] flat( int layout ){
		int[][] l = LAYOUTS[Math.min( layout, LAYOUTS.length - 1 )];
		int[] out = new int[l.length * 4];
		for (int i = 0; i < l.length; i++) System.arraycopy( l[i], 0, out, i * 4, 4 );
		return out;
	}

	private int count(){ return rows.length / 4; }

	private static int[] cells( int[] rows, int i ){
		int[] out = new int[rows[i * 4 + 2]];
		int start = rows[i * 4] + rows[i * 4 + 1] * W, step = rows[i * 4 + 3] == 1 ? 1 : W;
		for (int k = 0; k < out.length; k++) out[k] = start + k * step;
		return out;
	}

	private int[] cells( int i ){ return cells( rows, i ); }

	//서가 하나를 한 방향으로 미는 수
	public static class Move {
		public int row, step, dist;
		public HashSet<Integer> swept = new HashSet<>();   //지나가는 칸 (멈추는 칸까지)
		public int[] end;                                  //멈추는 칸
	}

	//지금 할 수 있는 수. keep: 서가가 지나갈 수 없는 칸 (도서관장 자리)
	public ArrayList<Move> moves( int keep ){
		ArrayList<Move> out = new ArrayList<>();
		for (int i = 0; i < count(); i++){
			int[] from = cells( i );
			HashSet<Integer> own = new HashSet<>();
			for (int c : from) own.add( c );
			for (int step : PathFinder.NEIGHBOURS4){
				for (int d = 1; d <= 8; d++){
					int[] end = new int[from.length];
					boolean ok = true;
					for (int k = 0; k < end.length && ok; k++){
						int c = from[k] + step * d;
						end[k] = c;
						ok = inArena( c ) && c != keep && (own.contains( c ) || !solid[c]) && !stuck( c );
					}
					if (!ok) break;
					Move m = new Move();
					m.row = i;
					m.step = step;
					m.dist = d;
					m.end = end;
					for (int c : from) for (int k = 1; k <= d; k++) if (!own.contains( c + step * k )) m.swept.add( c + step * k );
					out.add( m );
				}
			}
		}
		return out;
	}

	//밀어낼 수 없는 것이 서 있는 칸
	private boolean stuck( int c ){
		Char ch = Actor.findChar( c );
		return ch != null && ch.properties().contains( Char.Property.IMMOVABLE );
	}

	//이 수들대로 옮겨도 방 안의 바닥이 하나로 이어지는지
	public boolean keepsOpen( Collection<Move> moves ){
		boolean[] shut = new boolean[length()];
		for (int i = 0; i < length(); i++) shut[i] = !inArena( i ) || solid[i];
		for (Move m : moves) for (int c : cells( m.row )) shut[c] = false;
		for (Move m : moves) for (int c : m.end) shut[c] = true;
		int start = -1, open = 0;
		for (int i = 0; i < length(); i++) if (!shut[i]){ start = i; open++; }
		if (start == -1) return false;
		int[] queue = new int[length()];
		int head = 0, tail = 0;
		queue[tail++] = start;
		shut[start] = true;
		while (head < tail){
			int p = queue[head++];
			for (int n : PathFinder.NEIGHBOURS8) if (!shut[p + n]){
				shut[p + n] = true;
				queue[tail++] = p + n;
			}
		}
		return tail == open;
	}

	//서가들을 밀어 옮김. plan: 넷씩 {서가 번호, 방향, 거리, 0}
	public void slide( int[] plan ){
		HashSet<Integer> now = new HashSet<>();
		ArrayList<HashSet<Integer>> paths = new ArrayList<>();
		ArrayList<int[]> trips = new ArrayList<>();
		for (int p = 0; p + 3 < plan.length; p += 4){
			int row = plan[p], step = plan[p + 1], dist = plan[p + 2];
			HashSet<Integer> lanes = new HashSet<>();
			paths.add( lanes );
			if (row < 0 || row >= count()) continue;
			for (int c : cells( row )){
				trips.add( new int[]{ c, c + step * dist } );
				now.add( c + step * dist );
				for (int k = 1; k <= dist; k++) lanes.add( c + step * k );
			}
			rows[row * 4] += (step % W) * dist;
			rows[row * 4 + 1] += (step / W) * dist;
		}
		if (trips.isEmpty()) return;
		for (int[] t : trips) if (!now.contains( t[0] )) lift( t[0] );
		//길에 선 이들은 서가 앞으로 밀려남
		for (int p = 0; p < paths.size(); p++) clear( paths.get( p ), now, plan[p * 4 + 1] );
		clear( now, now, 0 );
		for (int c : now) lay( c );
		ShelfFX.slide( trips );
		Dungeon.observe();
	}

	//움직일 서가가 갈 쪽으로 덜컹거림 (예고가 끝날 때까지). plan이 없으면 모든 서가
	public void brace( int[] plan, ChampionStrike until ){
		ArrayList<int[]> all = new ArrayList<>();
		if (plan == null) for (int i = 0; i < count(); i++) for (int c : cells( i )) all.add( new int[]{ c, 0 } );
		else for (int p = 0; p + 3 < plan.length; p += 4) for (int c : cells( plan[p] )) all.add( new int[]{ c, plan[p + 1] } );
		ShelfFX.brace( all, until );
	}

	//국면이 바뀔 때 새로 늘어설 모양
	public static HashSet<Integer> layoutCells( int layout ){
		int[] r = flat( layout );
		HashSet<Integer> out = new HashSet<>();
		for (int i = 0; i < r.length / 4; i++) for (int c : cells( r, i )) out.add( c );
		return out;
	}

	public void rearrange( int layout ){
		HashSet<Integer> old = new HashSet<>();
		for (int i = 0; i < count(); i++) for (int c : cells( i )) old.add( c );
		HashSet<Integer> now = layoutCells( layout );
		rows = flat( layout );
		for (int c : old) if (!now.contains( c )) lift( c );
		clear( now, now, 0 );
		for (int c : now) lay( c );
		ArrayList<Integer> fresh = new ArrayList<>( now );
		fresh.removeAll( old );
		ShelfFX.land( fresh );
		Dungeon.observe();
	}

	//책장이 떠난 자리는 원래 바닥으로
	private void lift( int c ){
		set( c, floorAt( c ) );
		GameScene.updateMap( c );
	}

	//책장이 들어선 자리 (그림은 ShelfFX가 다 움직인 뒤에 바꿈)
	private void lay( int c ){
		uproot( c );
		Heap h = heaps.get( c );
		if (h != null){
			int to = spot( c, 0, null );
			if (to != -1){
				heaps.remove( c );
				for (Item it : h.items) drop( it, to );
				if (h.sprite != null) h.sprite.kill();
			}
		}
		set( c, Terrain.BOOKSHELF );
	}

	//cells에 선 이들을 step 쪽으로, 안 되면 가까운 빈칸으로 밀어냄. ban: 책장이 들어설 칸
	private void clear( HashSet<Integer> cells, HashSet<Integer> ban, int step ){
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (ch == null || step != 0 && !ban.contains( c ) && ch.flying && ch.alignment == Char.Alignment.ENEMY) continue;
			int to = spot( c, step, ban );
			if (to == -1 || to == c) continue;
			Actor.add( new Pushing( ch, c, to ) );
			ch.pos = to;
			occupyCell( ch );
			if (ch == Dungeon.hero) Dungeon.hero.interrupt();
		}
	}

	private boolean open( int c, HashSet<Integer> ban ){
		return inArena( c ) && !solid[c] && Actor.findChar( c ) == null && (ban == null || !ban.contains( c ));
	}

	private int spot( int c, int step, HashSet<Integer> ban ){
		if (step != 0) for (int k = c + step; inArena( k ); k += step){
			if (ban != null && ban.contains( k )) continue;
			if (open( k, ban )) return k;
			if (solid[k]) break;
		}
		int best = -1;
		for (int i = 0; i < length(); i++) if (i != c && open( i, ban ) && (best == -1 || trueDistance( i, c ) < trueDistance( best, c ))) best = i;
		return best;
	}

	// ───── 싸움 ─────

	@Override
	public void occupyCell( Char ch ) {
		super.occupyCell( ch );
		if (ch != Dungeon.hero || Dungeon.level != this) return;
		if (!bossDefeated && !fightStarted && inArena( ch.pos ) && ch.pos / width() <= ARENA_B - 1){
			for (Mob m : mobs.toArray( new Mob[0] )) if (m instanceof HeadLibrarian) ((HeadLibrarian) m).awaken();
		}
		if (fightStarted && !locked && !bossDefeated && inArena( ch.pos )) seal();
		DimensionChapter.ensureAmulet();
	}

	public void onFightStart(){
		if (fightStarted) return;
		fightStarted = true;
		if (inArena( Dungeon.hero.pos )) seal();
		musicLater();
	}

	//보스방에 들어서기 전에는 보스를 때릴 수 없음
	@Override
	public boolean waiting( Char boss ) {
		return boss instanceof HeadLibrarian && !fightStarted && !inArena( Dungeon.hero.pos );
	}

	@Override
	public void seal() {
		if (locked) return;
		super.seal();
		Statistics.qualifiedForBossChallengeBadge = true;
		ArrayList<int[]> trips = new ArrayList<>();
		for (int x = SEAL_L; x <= SEAL_R; x++){
			int c = x + SEAL_ROW * width();
			Char ch = Actor.findChar( c );
			if (ch != null){
				int to = spot( c, 0, null );
				if (to == -1) continue;
				Actor.add( new Pushing( ch, c, to ) );
				ch.pos = to;
				occupyCell( ch );
			}
			Heap heap = heaps.get( c );
			if (heap != null) drop( heap.pickUp(), c - width() ).seen = heap.seen;
			set( c, Terrain.BOOKSHELF );
			trips.add( new int[]{ c - 3, c } );
		}
		ShelfFX.slide( trips );
		Dungeon.observe();
		musicLater();
	}

	@Override
	public void unseal() {
		super.unseal();
		for (int x = SEAL_L; x <= SEAL_R; x++) lift( x + SEAL_ROW * width() );
		Dungeon.observe();
	}

	public boolean bossDefeated(){ return bossDefeated; }

	public int bossCell(){ return bossCell; }

	public void onBossDefeated( int where ){
		if (bossDefeated) return;
		bossDefeated = true;
		bossCell = where;
		unseal();
		//위쪽 서가가 비켜나며 계단이 드러남
		for (int i = 0; i < length(); i++) if (MAP[i / W].charAt( i % W ) == 'o'){
			set( i, Terrain.EMPTY_SP );
			GameScene.updateMap( i );
			if (heroFOV[i]) CellEmitter.get( i ).burst( Speck.factory( Speck.DUST ), 4 );
		}
		if (exitCell != -1){
			set( exitCell, Terrain.EXIT );
			GameScene.updateMap( exitCell );
			transitions.add( new LevelTransition( this, exitCell, LevelTransition.Type.REGULAR_EXIT ) );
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
					public void call() { Music.INSTANCE.play( Assets.Music.THEME_FINALE, true ); }
				} );
			}
		} );
	}

	@Override
	public boolean activateTransition( final Hero hero, final LevelTransition transition ) {
		//아뮬렛 없이는 26층 이차원으로 내려갈 수 없음
		if (transition.type == LevelTransition.Type.REGULAR_EXIT && !DimensionChapter.canEnterDimension()) return false;
		//역행 시련은 30층 분체를 쓰러뜨린 뒤 25층에서 올라갈 때 시작
		if (transition.type == LevelTransition.Type.REGULAR_ENTRANCE && DimensionChapter.fragmentDefeated
				&& hero.belongings.getItem( Amulet.class ) != null && hero.buff( AscensionChallenge.class ) == null){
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
								LibraryBossLevel.super.activateTransition( hero, transition );
							}
						}
					} );
				}
			} );
			return false;
		}
		return super.activateTransition( hero, transition );
	}

	// ───── 이름·설명 ─────

	@Override
	public String tileName( int tile ) {
		String s = LibraryLevel.name( tile );
		return s != null ? s : super.tileName( tile );
	}

	@Override
	public String tileDesc( int tile ) {
		if (tile == Terrain.BOOKSHELF) return Messages.get( this, "shelf_desc" );
		if (tile == Terrain.EXIT) return Messages.get( this, "exit_desc" );
		String s = LibraryLevel.desc( tile );
		return s != null ? s : super.tileDesc( tile );
	}

	@Override
	public Group addVisuals() {
		super.addVisuals();
		LibraryLevel.addLibraryVisuals( this, props, visuals );
		return visuals;
	}

	@Override
	public Group addWallVisuals() {
		super.addWallVisuals();
		LibraryLevel.addLibraryWallVisuals( this, wallVisuals );
		return wallVisuals;
	}

	// ───── 저장 ─────

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "shelf_rows", rows );
		bundle.put( "lib_props", props );
		bundle.put( "exit_cell", exitCell );
		bundle.put( "boss_cell", bossCell );
		bundle.put( "fight", fightStarted );
		bundle.put( "defeated", bossDefeated );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		rows = bundle.getIntArray( "shelf_rows" );
		props = bundle.getIntArray( "lib_props" );
		exitCell = bundle.getInt( "exit_cell" );
		bossCell = bundle.getInt( "boss_cell" );
		fightStarted = bundle.getBoolean( "fight" );
		bossDefeated = bundle.getBoolean( "defeated" );
	}
}
