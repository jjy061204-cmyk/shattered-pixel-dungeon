/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층: 요그제바 분체의 허공 발판 투기장 (깨어진 이차원의 끝)
 *
 *  허공 위에 떠 있는 발판들. 가운데 발판(X)에 분체가 떠 있고, 네 균열 발판(a~d)에서
 *  힘의 가지가 분체로 이어짐. 입구(E)에서 가운데 발판으로 올라서면 싸움이 시작됨
 *
 *  - 허공(CHASM)은 못 들어감. 아래층이 없으므로 떨어지면 발판으로 튕겨 나오며 다침
 *    (밀쳐지기·공중 부양이 끝날 때 등). 허공에 떨어진 물건은 가까운 발판에 놓임
 *  - 3단계에서 가장자리 발판이 무너지며(1턴 전 표시), 분체가 쓰러지면 다시 이어짐
 *  - 가운데 발판과 입구로 가는 길은 끝까지 남음
 *
 *  그림은 아직 원작 지옥 타일 (깨어진 이차원 타일은 GPT 그림이 오면 바꿈)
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
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.Chasm;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashMap;

public class DimensionBossLevel extends Level {

	{
		color1 = 0x5A2A9A;
		color2 = 0xB08CFF;
	}

	// : 허공  . 발판  X 가운데 발판(분체)  a~d 균열 발판(가지가 뻗은 곳)  E 입구  # 바깥
	private static final String[] MAP = {
			"#######################",
			"#:::::::::::::::::::::#",
			"#:::...:::::::::...:::#",
			"#:::.a.:::::::::.b.:::#",
			"#:::...:::::::::...:::#",
			"#::::::.:::::::.::::::#",
			"#:::::::.......:::::::#",
			"#:::::::...X...:::::::#",
			"#:::::::.......:::::::#",
			"#::::::.:::.:::.::::::#",
			"#:::...::::.::::...:::#",
			"#:::.c.::::.::::.d.:::#",
			"#:::...::::.::::...:::#",
			"#::::::::::E::::::::::#",
			"#######################",
	};

	private static final int W = 23;

	//가운데 발판 (rows 6~8, cols 8~14)
	private static final int MID_L = 8, MID_R = 14, MID_T = 6, MID_B = 8;
	//입구로 가는 길 (x = 11, y >= 9)
	private static final int PATH_X = 11, PATH_T = 9;

	private int center = -1;
	private final int[] rifts = new int[4];

	private boolean bossDefeated = false;

	//무너진 발판 칸 → 원래 지형 (분체가 쓰러지면 되돌림)
	private final HashMap<Integer, Integer> collapsed = new HashMap<>();

	@Override
	public String tilesTex() {
		return Assets.Environment.TILES_HALLS;
	}

	@Override
	public String waterTex() {
		return Assets.Environment.WATER_HALLS;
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

	public void playLevelMusicLater(){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				playLevelMusic();
			}
		} );
	}

	@Override
	protected boolean build() {
		setSize( W, MAP.length );

		int entrance = -1;
		int r = 0;
		for (int y = 0; y < MAP.length; y++){
			String row = MAP[y];
			for (int x = 0; x < W; x++){
				int cell = x + y * W;
				int t;
				char ch = row.charAt( x );
				switch (ch){
					case '#': t = Terrain.WALL; break;
					case ':': t = Terrain.CHASM; break;
					case 'X': t = Terrain.EMPTY_SP; center = cell; break;
					case 'a': case 'b': case 'c': case 'd':
						t = Terrain.EMPTY_SP;
						rifts[ch - 'a'] = cell;
						r++;
						break;
					case 'E': t = Terrain.ENTRANCE; entrance = cell; break;
					case '.': default: t = Terrain.EMPTY; break;
				}
				map[cell] = t;
			}
		}

		transitions.add( new LevelTransition( this, entrance, LevelTransition.Type.REGULAR_ENTRANCE ) );
		feeling = Feeling.NONE;
		return entrance != -1 && center != -1 && r == 4;
	}

	// ── 자리 ──

	public int centerCell(){
		return center;
	}

	public int[] riftCells(){
		return rifts.clone();
	}

	public boolean inMiddle( int cell ){
		int x = cell % width(), y = cell / width();
		return x >= MID_L && x <= MID_R && y >= MID_T && y <= MID_B;
	}

	private boolean onPath( int cell ){
		int x = cell % width(), y = cell / width();
		return x == PATH_X && y >= PATH_T;
	}

	public boolean isPlatform( int cell ){
		if (cell < 0 || cell >= length()) return false;
		return !solid[cell] && !pit[cell] && map[cell] != Terrain.CHASM;
	}

	//무너질 수 있는 발판 (가운데 발판·입구 길은 끝까지 남음)
	public ArrayList<Integer> collapsibleCells(){
		ArrayList<Integer> out = new ArrayList<>();
		for (int i = 0; i < length(); i++){
			if (!isPlatform( i )) continue;
			if (map[i] == Terrain.ENTRANCE) continue;
			if (inMiddle( i ) || onPath( i )) continue;
			out.add( i );
		}
		return out;
	}

	//가운데 발판에서 걸어서 닿는 발판 (removed 칸은 없는 셈 침)
	public boolean[] reachableFromCenter( java.util.Set<Integer> removed ){
		boolean[] seen = new boolean[length()];
		if (center < 0 || !isPlatform( center )) return seen;
		java.util.ArrayDeque<Integer> q = new java.util.ArrayDeque<>();
		q.add( center );
		seen[center] = true;
		while (!q.isEmpty()){
			int c = q.poll();
			for (int n : PathFinder.NEIGHBOURS8){
				int nc = c + n;
				if (nc < 0 || nc >= length() || seen[nc]) continue;
				if (!isPlatform( nc )) continue;
				if (removed != null && removed.contains( nc )) continue;
				seen[nc] = true;
				q.add( nc );
			}
		}
		return seen;
	}

	//무너뜨릴 발판 고르기: 가운데에서 먼 칸부터, 영웅이 가운데로 돌아올 길은 끊지 않음
	public int[] pickCollapse( int n ){
		ArrayList<Integer> cells = collapsibleCells();
		if (cells.isEmpty()) return new int[0];
		final int mid = center;
		java.util.Collections.sort( cells, new java.util.Comparator<Integer>() {
			@Override
			public int compare( Integer a, Integer b ) {
				return Float.compare( trueDistance( b, mid ), trueDistance( a, mid ) );
			}
		} );
		ArrayList<Integer> top = new ArrayList<>( cells.subList( 0, Math.min( cells.size(), 12 ) ) );
		java.util.Collections.shuffle( top, new java.util.Random( Random.Long() ) );

		java.util.HashSet<Integer> removed = new java.util.HashSet<>();
		ArrayList<Integer> out = new ArrayList<>();
		int hero = Dungeon.hero != null ? Dungeon.hero.pos : -1;
		for (int c : top){
			if (out.size() >= n) break;
			removed.add( c );
			boolean ok = true;
			if (hero >= 0 && !removed.contains( hero ) && isPlatform( hero )){
				ok = reachableFromCenter( removed )[hero];
			}
			if (!ok){
				removed.remove( c );
				continue;
			}
			out.add( c );
		}
		int[] r = new int[out.size()];
		for (int i = 0; i < r.length; i++) r[i] = out.get( i );
		return r;
	}

	//가장 가까운 발판 (가운데 발판에서 걸어서 닿는 곳, 가운데를 조금 더 좋아함)
	public int nearestPlatform( int from ){
		int best = nearestPlatform( from, reachableFromCenter( null ) );
		return best != -1 ? best : nearestPlatform( from, null );
	}

	private int nearestPlatform( int from, boolean[] only ){
		int best = -1;
		float bestD = Float.MAX_VALUE;
		for (int i = 0; i < length(); i++){
			if (!isPlatform( i ) || map[i] == Terrain.ENTRANCE) continue;
			if (only != null && !only[i]) continue;
			if (Actor.findChar( i ) != null) continue;
			float d = from >= 0 && from < length() ? trueDistance( from, i ) : 0;
			if (inMiddle( i )) d -= 0.5f;
			if (d < bestD){
				bestD = d;
				best = i;
			}
		}
		return best;
	}

	// ── 몹·물건 ──

	@Override
	protected void createMobs() {
		//분체는 가운데 발판에 올라설 때 나타남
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
				if (onPath( i ) && passable[i] && !pit[i] && Actor.findChar( i ) == null) candidates.add( i );
			}
		}
		return candidates.isEmpty() ? -1 : Random.element( candidates );
	}

	//허공에 떨어진 물건은 아래층(31층)이 없으므로 가까운 발판에 놓음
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
		if (ch instanceof Hero && ch.isAlive() && !bossDefeated
				&& !locked && inMiddle( ch.pos )){
			seal();
		}
	}

	@Override
	public void seal() {
		if (locked || bossDefeated) return;
		super.seal();
		Statistics.qualifiedForBossChallengeBadge = true;

		int e = entrance();
		set( e, Terrain.EMPTY_SP );
		GameScene.updateMap( e );
		CellEmitter.get( e ).start( ShadowParticle.UP, 0.1f, 10 );

		YogFragment f = fragment();
		if (f == null){
			f = new YogFragment();
			f.pos = center;
			Char occupant = Actor.findChar( center );
			if (occupant != null){
				int to = -1;
				for (int i : PathFinder.NEIGHBOURS8){
					int c = center + i;
					if (isPlatform( c ) && Actor.findChar( c ) == null){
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
		Dungeon.observe();
	}

	public void onFragmentDefeated(){
		if (bossDefeated) return;
		bossDefeated = true;

		restorePlatforms();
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

	//허공에 떨어질 뻔한 캐릭터를 가까운 발판으로 내던짐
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

	//발판을 허공으로 무너뜨림 (분체 3단계)
	public void collapse( int[] cells ){
		boolean any = false;
		//표시한 뒤 영웅이 움직였을 수 있으므로, 지금 자리에서 가운데로 돌아올 길을 끊는 칸은 남김
		java.util.HashSet<Integer> removed = new java.util.HashSet<>();
		int hero = Dungeon.hero != null ? Dungeon.hero.pos : -1;
		for (int c : cells){
			if (!isPlatform( c ) || inMiddle( c ) || onPath( c ) || map[c] == Terrain.ENTRANCE) continue;
			removed.add( c );
			if (hero >= 0 && !removed.contains( hero ) && isPlatform( hero ) && !reachableFromCenter( removed )[hero]){
				removed.remove( c );
				continue;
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

			//그 칸에 있던 물건은 가까운 발판으로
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
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.8f, 0.8f );
		PixelScene.shake( 1, 0.4f );
		buildFlagMaps();
		Dungeon.observe();

		//무너진 칸 위에 있던 캐릭터
		for (int c : cells){
			if (!pit[c]) continue;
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

	public void restorePlatforms(){
		if (collapsed.isEmpty()) return;
		for (java.util.Map.Entry<Integer, Integer> e : collapsed.entrySet()){
			int c = e.getKey();
			set( c, e.getValue() );
			GameScene.updateMap( c );
			if (heroFOV[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.LIGHT ), 3 );
		}
		collapsed.clear();
		buildFlagMaps();
		Dungeon.observe();
	}

	// ── 장식: 허공에 흐르는 별빛 ──

	@Override
	public Group addVisuals() {
		super.addVisuals();
		for (int i = 0; i < length(); i++){
			if (map[i] != Terrain.CHASM || Random.Int( 5 ) != 0) continue;
			PointF p = DungeonTilemap.tileToWorld( i );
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
		return visuals;
	}

	@Override
	public String tileName( int tile ) {
		switch (tile){
			case Terrain.CHASM:    return Messages.get( this, "void_name" );
			case Terrain.EMPTY_SP: return Messages.get( this, "dais_name" );
			case Terrain.EMPTY:    return Messages.get( this, "platform_name" );
		}
		return super.tileName( tile );
	}

	@Override
	public String tileDesc( int tile ) {
		switch (tile){
			case Terrain.CHASM:    return Messages.get( this, "void_desc" );
			case Terrain.EMPTY_SP: return Messages.get( this, "dais_desc" );
			case Terrain.EMPTY:    return Messages.get( this, "platform_desc" );
		}
		return super.tileDesc( tile );
	}

	private static final String CENTER = "center";
	private static final String RIFTS = "rifts";
	private static final String DEFEATED = "defeated";
	private static final String COLLAPSED_C = "collapsed_cells";
	private static final String COLLAPSED_T = "collapsed_terrain";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( CENTER, center );
		bundle.put( RIFTS, rifts );
		bundle.put( DEFEATED, bossDefeated );
		int[] cs = new int[collapsed.size()], ts = new int[collapsed.size()];
		int i = 0;
		for (java.util.Map.Entry<Integer, Integer> e : collapsed.entrySet()){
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
		center = bundle.getInt( CENTER );
		int[] r = bundle.getIntArray( RIFTS );
		if (r != null) for (int i = 0; i < Math.min( 4, r.length ); i++) rifts[i] = r[i];
		bossDefeated = bundle.getBoolean( DEFEATED );
		collapsed.clear();
		int[] cs = bundle.getIntArray( COLLAPSED_C ), ts = bundle.getIntArray( COLLAPSED_T );
		if (cs != null && ts != null){
			for (int i = 0; i < Math.min( cs.length, ts.length ); i++) collapsed.put( cs[i], ts[i] );
		}
	}
}
