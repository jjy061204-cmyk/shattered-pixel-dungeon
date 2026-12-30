/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 26~30층 '깨어진 이차원' 챕터의 진행 상태와 옌더의 아뮬렛 관리
 *
 *  - 아뮬렛은 25층에서 요그제바가 쓰러진 자리에 생김 (원작 26층 아뮬렛 층 대신)
 *  - 아뮬렛을 지녀야 26층(이차원)으로 내려갈 수 있음
 *  - 30층 요그제바 분체를 쓰러뜨리기 전에는 1층 지상 계단에 '이차원 봉인'이 걸려 나갈 수 없음
 *  - 분체를 쓰러뜨리면 원작처럼 아뮬렛을 들고 올라가는 역행으로 엔딩. 역행을 고르면 20층 임프의 상점에서 시작
 *    (고르지 않고 걸어 올라가면 25층부터 역행 시련)
 *
 * 아뮬렛이 생기지 않거나 사라지는 일이 없도록 여러 겹으로 지킴:
 *  1) 요그제바가 쓰러지는 순간(die 맨 앞)에 놓고, 끝난 뒤에 한 번 더 확인
 *  2) 25층에 들어올 때와 25층에서 영웅이 한 칸 움직일 때마다, 요그제바가 쓰러졌는데
 *     아뮬렛이 영웅에게도 바닥에도 없으면(그리고 아직 한 번도 줍지 않았으면) 다시 놓음
 *  3) 25층 출구에서 아뮬렛 없이 내려가려 하면 막고, 그때도 없으면 다시 놓음
 *  4) 아뮬렛은 버리거나 던질 수 없고, 축복받지 않은 앙크로 되살아나도 잃지 않음
 *  5) 30층 허공에 떨어진 물건은 31층으로 가지 않고 가까운 발판에 놓임
 *  6) 놓을 자리를 못 찾으면 영웅 발밑, 그래도 안 되면 요그제바 자리에 그대로 놓음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogDzewa;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Amulet;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.InterlevelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage;
import com.watabou.noosa.Game;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class DimensionChapter {

	public static final int AMULET_DEPTH = 25;
	public static final int FIRST_DEPTH = 26;
	public static final int BOSS_DEPTH = 30;

	//요그제바 자리에 아뮬렛을 놓은 적이 있는지
	public static boolean amuletSpawned = false;
	//아뮬렛을 한 번이라도 주웠는지 (그 뒤로는 영웅이 지니고 다님)
	public static boolean amuletPickedUp = false;
	//30층 요그제바 분체를 쓰러뜨렸는지 (이차원 봉인이 풀림, 역행 시작)
	public static boolean fragmentDefeated = false;
	//아뮬렛을 처음 주웠을 때 이야기 창을 보였는지
	public static boolean introShown = false;

	public static void reset(){
		amuletSpawned = false;
		amuletPickedUp = false;
		fragmentDefeated = false;
		introShown = false;
	}

	private static final String NODE = "dimension_chapter";

	public static void storeInBundle( Bundle bundle ){
		Bundle node = new Bundle();
		node.put( "spawned", amuletSpawned );
		node.put( "picked", amuletPickedUp );
		node.put( "fragment", fragmentDefeated );
		node.put( "intro", introShown );
		bundle.put( NODE, node );
	}

	//Statistics 를 먼저 불러온 뒤에 불러야 함 (예전 세이브 판단에 씀)
	public static void restoreFromBundle( Bundle bundle ){
		reset();
		Bundle node = bundle.getBundle( NODE );
		if (node.isNull()){
			legacy();
			return;
		}
		amuletSpawned = node.getBoolean( "spawned" );
		amuletPickedUp = node.getBoolean( "picked" );
		fragmentDefeated = node.getBoolean( "fragment" );
		introShown = node.getBoolean( "intro" );
	}

	//이 챕터가 생기기 전의 세이브: 원작 흐름(26층 아뮬렛 층)을 그대로 따르게 함
	public static void legacy(){
		boolean old = Statistics.amuletObtained || Statistics.deepestFloor >= FIRST_DEPTH;
		amuletSpawned = old;
		amuletPickedUp = Statistics.amuletObtained;
		fragmentDefeated = old;
		introShown = old;
	}

	// ───────────────────────── 이차원 봉인 ─────────────────────────

	//1층 지상 계단이 봉인되어 있는지 (아뮬렛을 손에 넣은 뒤, 분체를 쓰러뜨리기 전)
	public static boolean sealActive(){
		return amuletPickedUp && !fragmentDefeated;
	}

	//1층 지상 계단 위에서 일렁이는 봉인 (보랏빛 균열 조각)
	public static Emitter sealEmitter( int cell ){
		PointF p = DungeonTilemap.tileToWorld( cell );
		Emitter e = new Emitter();
		e.pos( p.x + 2, p.y + 2, DungeonTilemap.SIZE - 4, DungeonTilemap.SIZE - 4 );
		e.pour( new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				PixelParticle.Shrinking p = (PixelParticle.Shrinking) emitter.recycle( PixelParticle.Shrinking.class );
				int c = Random.Int( 3 ) == 0 ? 0xE8D8FF : (Random.Int( 2 ) == 0 ? 0x9A4DFF : 0x5A2A9A);
				p.reset( x, y, c, Random.Float( 1.5f, 3f ), Random.Float( 0.6f, 1.2f ) );
				p.speed.set( Random.Float( -4, 4 ), Random.Float( -14, -6 ) );
			}
		}, 0.06f );
		return e;
	}

	// ───────────────────────── 아뮬렛 ─────────────────────────

	//영웅이 아뮬렛을 지니고 있는지 (앙크로 잃은 소지품 상태여도 지닌 것으로 봄)
	public static boolean heroHasAmulet(){
		if (Dungeon.hero == null || Dungeon.hero.belongings == null) return false;
		for (Item i : Dungeon.hero.belongings){
			if (i instanceof Amulet) return true;
		}
		return false;
	}

	public static boolean levelHasAmulet( Level level ){
		if (level == null) return false;
		for (Heap h : level.heaps.valueList()){
			for (Item i : h.items){
				if (i instanceof Amulet) return true;
			}
		}
		return false;
	}

	//25층 요그제바가 쓰러졌는지
	public static boolean yogDefeated( Level level ){
		//모드: 고룡의 둥지 루트는 붉은 고룡
		if (level instanceof DragonBossLevel) return ((DragonBossLevel) level).bossDefeated();
		if (level instanceof LibraryBossLevel) return ((LibraryBossLevel) level).bossDefeated();
		if (!(level instanceof HallsBossLevel)) return false;
		for (Mob m : level.mobs){
			if (m instanceof YogDzewa && m.isAlive()) return false;
		}
		int exit = level.exit();
		return exit >= 0 && exit < level.length() && level.map[exit] == Terrain.EXIT;
	}

	private static boolean onAmuletFloor(){
		return Dungeon.branch == 0 && Dungeon.depth == AMULET_DEPTH
				&& (Dungeon.level instanceof HallsBossLevel || Dungeon.level instanceof DragonBossLevel || Dungeon.level instanceof LibraryBossLevel);
	}

	//보스의 전리품 하나를 쓰러진 자리(아뮬렛) 곁의 빈칸에 떨어뜨림
	public static void dropBeside( com.shatteredpixel.shatteredpixeldungeon.items.Item item, int where ){
		int cell = where;
		for (int i : com.watabou.utils.PathFinder.NEIGHBOURS8){
			int c = where + i;
			if (Dungeon.level.insideMap( c ) && Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Dungeon.level.heaps.get( c ) == null){
				cell = c;
				break;
			}
		}
		Dungeon.level.drop( item, cell ).sprite.drop( where );
	}

	//요그제바가 쓰러지는 순간 (YogDzewa.die 맨 앞)
	public static void onYogDefeated( int pos ){
		try {
			if (!onAmuletFloor()) return;
			spawnAmulet( Dungeon.level, pos );
		} catch (Exception e){
			ShatteredPixelDungeon.reportException( e );
		}
	}

	//안전장치: 25층에서 요그제바가 쓰러졌는데 아뮬렛이 어디에도 없으면 다시 놓음
	public static void ensureAmulet(){
		try {
			if (!onAmuletFloor() || Dungeon.hero == null) return;
			//한 번 주운 뒤에는 영웅이 지니고 다님 (버릴 수 없음)
			if (amuletPickedUp) return;
			//예전 세이브: 원작 26층 아뮬렛 층이 이미 만들어져 그곳에 아뮬렛이 있음
			if (Statistics.deepestFloor >= FIRST_DEPTH && fragmentDefeated) return;
			if (!yogDefeated( Dungeon.level )) return;
			if (heroHasAmulet() || levelHasAmulet( Dungeon.level )){
				amuletSpawned = true;
				return;
			}
			int cell = Dungeon.level instanceof LibraryBossLevel ? ((LibraryBossLevel) Dungeon.level).bossCell()
					: Dungeon.level instanceof DragonBossLevel
					? ((DragonBossLevel) Dungeon.level).bossCell()
					: ((HallsBossLevel) Dungeon.level).bossCell();
			spawnAmulet( Dungeon.level, cell );
		} catch (Exception e){
			ShatteredPixelDungeon.reportException( e );
		}
	}

	public static void spawnAmulet( Level level, int preferred ){
		if (level == null) return;
		if (amuletPickedUp || heroHasAmulet() || levelHasAmulet( level )){
			amuletSpawned = true;
			return;
		}

		int cell = safeCell( level, preferred );
		Heap heap = level.drop( new Amulet(), cell );
		//혹시 다른 칸에 놓였으면 (상자 칸 등) 그 칸으로 셈
		if (heap != null && heap.pos >= 0) cell = heap.pos;
		amuletSpawned = true;

		if (heap != null && heap.sprite != null && level == Dungeon.level){
			heap.sprite.drop( cell );
		}
		if (level == Dungeon.level && ShatteredPixelDungeon.scene() instanceof GameScene){
			CellEmitter.center( cell ).burst( Speck.factory( Speck.LIGHT ), 14 );
			CellEmitter.get( cell ).burst( Speck.factory( Speck.DISCOVER ), 6 );
		}
		GLog.p( Messages.get( DimensionChapter.class, "amulet_appears" ) );

		//마지막 확인: 그래도 바닥에 없으면 영웅에게 바로 줌
		if (!levelHasAmulet( level ) && !heroHasAmulet() && Dungeon.hero != null && level == Dungeon.level){
			Amulet a = new Amulet();
			if (!a.collect( Dungeon.hero.belongings.backpack )){
				Dungeon.hero.belongings.backpack.items.add( a );
			}
			onAmuletPickedUp();
		}
	}

	//아뮬렛을 놓을 안전한 칸: 원하는 칸이 안 되면 가장 가까운 걸을 수 있는 빈 칸
	public static int safeCell( Level level, int preferred ){
		if (goodCell( level, preferred )) return preferred;
		int best = -1, bestD = Integer.MAX_VALUE;
		for (int c = 0; c < level.length(); c++){
			if (!goodCell( level, c )) continue;
			int d = preferred >= 0 && preferred < level.length() ? level.distance( c, preferred ) : 0;
			if (d < bestD){
				bestD = d;
				best = c;
			}
		}
		if (best != -1) return best;
		if (Dungeon.hero != null && Dungeon.level == level && Dungeon.hero.pos >= 0 && Dungeon.hero.pos < level.length()){
			return Dungeon.hero.pos;
		}
		return preferred;
	}

	private static boolean goodCell( Level level, int c ){
		if (c < 0 || c >= level.length()) return false;
		if (!level.passable[c] || level.pit[c] || level.solid[c]) return false;
		if (level.map[c] == Terrain.CHASM || level.map[c] == Terrain.ENTRANCE || level.map[c] == Terrain.EXIT) return false;
		if (level.traps.get( c ) != null) return false;
		Heap h = level.heaps.get( c );
		return h == null;
	}

	//25층 출구: 아뮬렛 없이 이차원으로 내려갈 수 없음 (분체를 쓰러뜨린 뒤·예전 세이브는 자유)
	public static boolean canEnterDimension(){
		if (fragmentDefeated || heroHasAmulet()) return true;
		if (recallAmulet()) return true;
		ensureAmulet();
		GLog.w( Messages.get( DimensionChapter.class, "need_amulet" ) );
		return false;
	}

	//부적은 손에서 떨어지지 않음: 주운 적이 있는데 지니고 있지 않으면(만일의 경우) 손으로 되돌아옴.
	//이 층 바닥에 놓여 있으면 그것을 주우면 되므로 새로 만들지 않음
	public static boolean recallAmulet(){
		if (Dungeon.hero == null) return false;
		if (heroHasAmulet()) return true;
		if (!amuletPickedUp) return false;
		if (Dungeon.level != null && levelHasAmulet( Dungeon.level )) return false;
		try {
			Amulet a = new Amulet();
			if (!a.collect( Dungeon.hero.belongings.backpack )){
				Dungeon.hero.belongings.backpack.items.add( a );
			}
			GLog.p( Messages.get( DimensionChapter.class, "amulet_returns" ) );
			return true;
		} catch (Exception e){
			ShatteredPixelDungeon.reportException( e );
			return false;
		}
	}

	//아뮬렛을 주웠을 때 (Amulet.doPickUp)
	public static void onAmuletPickedUp(){
		amuletPickedUp = true;
		amuletSpawned = true;

		if (fragmentDefeated){
			//분체를 쓰러뜨린 뒤 (또는 예전 세이브): 원작처럼 '여기서 끝내기'와 '역행' 중 고름
			if (!Statistics.amuletObtained){
				Statistics.amuletObtained = true;
				GLog.p( Messages.get( DimensionChapter.class, "ascend_now" ) );
				showAmuletSceneLater();
			}
			return;
		}

		if (!introShown){
			introShown = true;
			GLog.p( Messages.get( DimensionChapter.class, "intro_log" ) );
			showWindow( "intro_title", "intro_text" );
		}
	}

	//30층 요그제바 분체를 쓰러뜨렸을 때
	public static void onFragmentDefeated(){
		if (fragmentDefeated) return;
		fragmentDefeated = true;
		//여기서부터 원작에서 아뮬렛을 손에 넣은 뒤와 같은 상태
		Statistics.amuletObtained = true;
		amuletSpawned = true;

		GLog.p( Messages.get( DimensionChapter.class, "freed_log" ) );

		if (heroHasAmulet()){
			//원작처럼 '여기서 끝내기'와 '역행(아직 할 일이 남았다)' 중 고르는 장면 (배지·저장은 장면에서)
			showAmuletSceneLater();
		} else {
			try {
				Badges.validateVictory();
				Badges.validateChampion( Challenges.activeChallenges() );
				Badges.saveGlobal();
			} catch (Exception e){
				ShatteredPixelDungeon.reportException( e );
			}
			showWindow( "freed_title", "freed_text_no_amulet" );
		}
	}

	// ───────────────────────── 역행 ─────────────────────────

	//역행을 고르면 20층 임프의 상점으로 옮겨져 그곳부터 역행 시련이 시작됨 (12-31, 사용자 요청)
	public static final int ASCENT_DEPTH = 20;
	private static boolean leaping = false;
	private static boolean landed = false;

	public static boolean canLeap(){
		return fragmentDefeated && Dungeon.hero != null && Dungeon.hero.isAlive() && Dungeon.branch == 0 && Dungeon.depth > ASCENT_DEPTH
				&& !com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.on() && heroHasAmulet()
				&& Dungeon.hero.buff( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AscensionChallenge.class ) == null;
	}

	//아뮬렛 장면에서 부름 (장면이 열릴 때 저장했으므로, 층을 옮길 때 그 저장을 다시 불러온 뒤 옮김)
	public static void leap(){
		leaping = true;
		InterlevelScene.mode = InterlevelScene.Mode.RETURN;
		InterlevelScene.returnDepth = ASCENT_DEPTH;
		InterlevelScene.returnBranch = 0;
		InterlevelScene.returnPos = -1;
		Game.switchScene( InterlevelScene.class );
	}

	public static boolean takeLeap(){
		boolean l = leaping;
		leaping = false;
		return l;
	}

	//20층을 불러온 뒤: 시련을 시작하고 도착할 칸을 돌려줌
	public static int beginAscent( Level level ){
		com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect( Dungeon.hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AscensionChallenge.class );
		//층에 들어서면서 20으로 바뀌고, 보스 층에 처음 올라온 것과 같이 배고픔과 체력이 회복됨
		Statistics.highestAscent = ASCENT_DEPTH + 1;
		landed = true;
		return level instanceof CityBossLevel ? ((CityBossLevel) level).ascentCell() : -1;
	}

	public static void sayLanded(){
		if (landed) GLog.p( Messages.get( DimensionChapter.class, "landed" ) );
		landed = false;
	}

	//지금 행동이 다 끝난 뒤 아뮬렛 장면으로 (원작 아뮬렛을 주울 때와 같은 방식)
	private static void showAmuletSceneLater(){
		com.shatteredpixel.shatteredpixeldungeon.actors.Actor.add( new com.shatteredpixel.shatteredpixeldungeon.actors.Actor() {
			{
				actPriority = VFX_PRIO;
			}

			@Override
			protected boolean act() {
				com.shatteredpixel.shatteredpixeldungeon.actors.Actor.remove( this );
				Amulet.showScene( true );
				return false;
			}
		} );
	}

	private static void showWindow( final String titleKey, final String textKey ){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				GameScene.show( new WndTitledMessage(
						new ItemSprite( ItemSpriteSheet.AMULET ),
						Messages.get( DimensionChapter.class, titleKey ),
						Messages.get( DimensionChapter.class, textKey ) ) );
			}
		} );
	}

	//지금 이 층이 이차원 챕터인지
	public static boolean inDimension(){
		return Dungeon.branch == 0 && Dungeon.depth >= FIRST_DEPTH && Dungeon.depth <= BOSS_DEPTH;
	}
}
