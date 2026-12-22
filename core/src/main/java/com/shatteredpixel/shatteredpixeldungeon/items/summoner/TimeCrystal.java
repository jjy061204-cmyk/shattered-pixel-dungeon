/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 시공의 결정: 소환수를 역소환하면 그 별의 결정 하나가 남음 (1~4성)
 *  - 소환서(SummonTome.crystals) 속에 보관됨 — 가방 칸을 쓰지 않음 (12-22 밤). 이 아이템은 소환서가 없을 때·바닥에 떨어진 것만
 *  - 소환수 승급의 재료로 같은 별 소환수 대신 쓸 수 있음 (WndTamer.ascendMenu)
 *  - 같은 별끼리 합쳐 한 단계 높은 결정으로 (1·2성은 2개, 3성은 3개 → 최대 4성)
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

public class TimeCrystal extends Item {

	public static final String AC_MERGE = "MERGE";
	public static final int MAX_STARS = 4;

	public int stars = 1;

	{
		image = ItemSpriteSheet.TIME_CRYSTAL;
		stackable = true;
		bones = false;
	}

	public TimeCrystal(){
		this( 1 );
	}

	public TimeCrystal( int stars ){
		super();
		setStars( stars );
	}

	public TimeCrystal setStars( int s ){
		stars = Math.max( 1, Math.min( MAX_STARS, s ) );
		image = ItemSpriteSheet.TIME_CRYSTAL + stars - 1;
		return this;
	}

	//합치는 데 드는 개수 (소환수 승급과 같음)
	public static int mergeCost( int stars ){
		return Summoning.copiesNeeded( stars );
	}

	@Override
	public boolean isSimilar( Item item ){
		return item instanceof TimeCrystal && ((TimeCrystal) item).stars == stars;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		if (stars < MAX_STARS) actions.add( AC_MERGE );
		return actions;
	}

	//주우면 가방이 아니라 『이차원 소환서』 속에 담김
	@Override
	public boolean doPickUp( Hero hero, int pos ){
		SummonTome t = SummonTome.held( hero );
		if (t == null) return super.doPickUp( hero, pos );
		t.addCrystals( stars, quantity() );
		com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.pickUp( this, pos );
		Sample.INSTANCE.play( Assets.Sounds.ITEM );
		hero.spendAndNext( pickupDelay() );
		return true;
	}

	//얻은 결정을 넣음: 소환서가 있으면 그 속에, 없으면 가방에
	public static void give( Hero hero, int stars, int n ){
		if (n <= 0) return;
		SummonTome t = SummonTome.held( hero );
		if (t != null){ t.addCrystals( stars, n ); return; }
		TimeCrystal c = new TimeCrystal( stars );
		c.quantity( n );
		if (!c.collect( hero.belongings.backpack )) Dungeon.level.drop( c, hero.pos ).sprite.drop();
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_MERGE )){
			if (stars >= MAX_STARS) return;
			SummonTome t = SummonTome.held( hero );
			if (t != null) t.absorbCrystals( hero );
			if (count( hero, stars ) < mergeCost( stars )){
				GLog.w( Messages.get( this, "merge_need", mergeCost( stars ), stars ) );
				return;
			}
			com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndCrystalMerge( stars, null ) );
		}
	}

	//stars성 결정을 times번 합침. cascade면 만든 결정을 위 별까지 모두 이어서 합침. 모두 1턴
	public static void merge( Hero hero, int stars, int times, boolean cascade ){
		if (stars < 1 || stars >= MAX_STARS || !hero.ready || !hero.isAlive()) return;
		times = Math.min( times, count( hero, stars ) / mergeCost( stars ) );
		if (times <= 0) return;
		int top = stars;
		for (int s = stars; s < MAX_STARS; s++){
			int n = s == stars ? times : count( hero, s ) / mergeCost( s );
			if (n <= 0 || !consume( hero, s, n * mergeCost( s ) )) break;
			give( hero, s + 1, n );
			GLog.p( Messages.get( TimeCrystal.class, "merged_n", n * mergeCost( s ), s, n, s + 1 ) );
			top = s + 1;
			if (!cascade) break;
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 0.9f + 0.1f * top );
		if (hero.sprite != null){
			hero.sprite.operate( hero.pos );
			hero.sprite.emitter().burst( Speck.factory( Speck.STAR ), Math.min( 20, 4 + 2 * top + times ) );
		}
		hero.spendAndNext( 1f );
		updateQuickslot();
	}

	@Override
	public String name(){
		return Messages.get( this, "name", stars );
	}

	@Override
	public String desc(){
		String d = Messages.get( this, "desc", stars );
		if (stars < MAX_STARS) d += "\n\n" + Messages.get( this, "desc_merge", mergeCost( stars ), stars + 1 );
		return d;
	}

	//소환서 속(과 가방에 남은) n성 결정 몇 개인지
	public static int count( Hero hero, int stars ){
		SummonTome t = SummonTome.held( hero );
		int n = t == null ? 0 : t.crystals( stars );
		for (Item it : hero.belongings.backpack){
			if (it instanceof TimeCrystal && ((TimeCrystal) it).stars == stars) n += it.quantity();
		}
		return n;
	}

	//n성 결정을 k개 씀 (소환서 속 것부터)
	public static boolean consume( Hero hero, int stars, int k ){
		if (count( hero, stars ) < k) return false;
		SummonTome t = SummonTome.held( hero );
		if (t != null){
			int take = Math.min( k, t.crystals( stars ) );
			t.addCrystals( stars, -take );
			k -= take;
		}
		ArrayList<Item> all = new ArrayList<>();
		for (Item it : hero.belongings.backpack) all.add( it );
		for (Item it : all){
			if (k <= 0) break;
			if (it instanceof TimeCrystal && ((TimeCrystal) it).stars == stars){
				int take = Math.min( k, it.quantity() );
				if (take >= it.quantity()) it.detachAll( hero.belongings.backpack ); else it.quantity( it.quantity() - take );
				k -= take;
			}
		}
		return true;
	}

	@Override
	public boolean isUpgradable(){
		return false;
	}

	@Override
	public boolean isIdentified(){
		return true;
	}

	@Override
	public int value(){
		return 20 * stars * quantity;
	}

	private static final String STARS = "stars";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( STARS, stars );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		setStars( bundle.getInt( STARS ) );
	}
}
