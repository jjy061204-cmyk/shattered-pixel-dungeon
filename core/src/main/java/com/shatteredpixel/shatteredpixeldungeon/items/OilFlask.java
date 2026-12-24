/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 상인이 자객에게 파는 기름 (짐승·식물, 세 번 분량씩). 사면 바로 기름 추출 세트에 담기고, 자리가 모자라 남은 것만 가방에 듦
 *  - 상점마다 한 번만 놓음: 층에 들어설 때(Dungeon.switchLevel), 그 층에서 전직하거나 상점이 나중에 열리면 상인의 턴(Shopkeeper.act)에
 *    (전직하기 전에 지나온 상점·임프·수수께끼의 무언가도 같음)
 */
package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.Shopkeeper;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import java.util.ArrayList;

public abstract class OilFlask extends Item {

	public static final String AC_POUR = "POUR";
	public static final int SET = 3;

	{
		stackable = true;
		defaultAction = AC_POUR;
		bones = false;
	}

	public abstract boolean ofPlant();

	public static class Animal extends OilFlask {
		{ image = ItemSpriteSheet.ANIMAL_OIL; }
		@Override
		public boolean ofPlant() { return false; }
	}

	public static class Plant extends OilFlask {
		{ image = ItemSpriteSheet.PLANT_OIL; }
		@Override
		public boolean ofPlant() { return true; }
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	//한 번 분량은 고기나 씨앗보다 쌈
	@Override
	public int value() { return 3 * quantity; }

	//세트에 담을 수 있는 만큼 담고, 담은 양을 돌려줌
	private int pour( Hero hero ){
		OilKit kit = hero.belongings.getItem( OilKit.class );
		int n = kit == null ? 0 : Math.min( quantity, OilKit.MAX - kit.amount( ofPlant() ) );
		if (n <= 0) return 0;
		if (ofPlant()) kit.plant += n;
		else kit.animal += n;
		updateQuickslot();
		return n;
	}

	@Override
	public boolean doPickUp( Hero hero, int pos ) {
		int n = pour( hero );
		if (n > 0) GLog.p( Messages.get( OilFlask.class, "poured", name(), n ) );
		if (n < quantity){
			quantity -= n;
			return super.doPickUp( hero, pos );
		}
		GameScene.pickUp( this, pos );
		Sample.INSTANCE.play( Assets.Sounds.ITEM );
		hero.spendAndNext( pickupDelay() );
		return true;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		if (OilKit.isCutthroat( hero )) actions.add( AC_POUR );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ) {
		return action.equals( AC_POUR ) ? Messages.get( OilFlask.class, "ac_pour" ) : super.actionName( action, hero );
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (!action.equals( AC_POUR )) return;
		int n = pour( hero );
		if (n == 0){
			GLog.w( Messages.get( OilKit.class, ofPlant() ? "full_plant" : "full_animal", OilKit.MAX ) );
			return;
		}
		GLog.p( Messages.get( OilFlask.class, "poured", name(), n ) );
		if (n == quantity) detachAll( hero.belongings.backpack );
		else quantity -= n;
		updateQuickslot();
		Sample.INSTANCE.play( Assets.Sounds.DRINK, 0.6f, 0.8f );
		hero.sprite.operate( hero.pos );
		hero.busy();
		hero.spend( 1f );
	}

	@Override
	public String desc() { return Messages.get( this, "desc" ) + "\n\n" + Messages.get( OilFlask.class, "how", quantity ); }

	// ── 상점 ──

	public static void stockLevel( Level level ){
		if (!OilKit.isCutthroat( Dungeon.hero )) return;
		for (Mob m : level.mobs.toArray( new Mob[0] )) if (m instanceof Shopkeeper) offer( (Shopkeeper) m );
	}

	public static void offer( Shopkeeper keeper ){
		if (!keeper.oilStocked && keeper.sellsOil() && OilKit.isCutthroat( Dungeon.hero )) keeper.oilStocked = stock( keeper );
	}

	//파는 물건 곁의 빈자리에 두 가지를 한 세트씩 놓음. 자리가 없으면 false (다음 턴에 다시 봄)
	public static boolean stock( Shopkeeper keeper ){
		Level level = Dungeon.level;
		OilFlask[] flasks = { new Animal(), new Plant() };
		int[] cells = new int[flasks.length];
		for (int i = 0; i < cells.length; i++){
			cells[i] = freeCell( level, keeper.pos, i > 0 ? cells[0] : -1 );
			if (cells[i] == -1) return false;
		}
		for (int i = 0; i < cells.length; i++){
			level.drop( flasks[i].quantity( SET ), cells[i] ).type = Heap.Type.FOR_SALE;
			if (ShatteredPixelDungeon.scene() instanceof GameScene && level.heroFOV[cells[i]]) CellEmitter.get( cells[i] ).burst( Speck.factory( Speck.LIGHT ), 3 );
		}
		return true;
	}

	private static int freeCell( Level level, int keeper, int taken ){
		//문을 넘지 않고 상인에게서 닿는 자리만
		boolean[] open = level.passable.clone();
		for (int i = 0; i < open.length; i++){
			int t = level.map[i];
			if (t == Terrain.DOOR || t == Terrain.OPEN_DOOR || t == Terrain.LOCKED_DOOR || level.avoid[i]) open[i] = false;
		}
		PathFinder.buildDistanceMap( keeper, open, 6 );
		int best = -1, bestScore = Integer.MAX_VALUE;
		for (int i = 0; i < open.length; i++){
			if (PathFinder.distance[i] > 6 || i == keeper || i == taken || level.heaps.get( i ) != null || Actor.findChar( i ) != null) continue;
			if (level.map[i] != Terrain.EMPTY && level.map[i] != Terrain.EMPTY_SP) continue;
			int near = 99;
			boolean door = false;
			for (Heap h : level.heaps.valueList()) if (h.type == Heap.Type.FOR_SALE) near = Math.min( near, level.distance( h.pos, i ) );
			for (int n : PathFinder.NEIGHBOURS4) if (level.map[i + n] == Terrain.DOOR || level.map[i + n] == Terrain.OPEN_DOOR) door = true;
			//물건들 바로 곁, 상인에게 말 걸 자리와 문 앞은 되도록 비움
			int score = near * 10 + (level.adjacent( keeper, i ) ? 15 : 0) + (door ? 40 : 0) + PathFinder.distance[i];
			if (score < bestScore){
				best = i;
				bestScore = score;
			}
		}
		return best;
	}
}
