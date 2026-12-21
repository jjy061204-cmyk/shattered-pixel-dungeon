/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 시공의 결정: 소환수를 역소환하면 그 별의 결정 하나가 남음 (1~4성)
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

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_MERGE )){
			int need = mergeCost( stars );
			if (stars >= MAX_STARS) return;
			if (quantity() < need){
				GLog.w( Messages.get( this, "merge_need", need, stars ) );
				return;
			}
			//두 번 이상 합칠 수 있으면 막대로 몇 번 합칠지 고름
			if (quantity() >= 2 * need || canCascade( hero )){
				com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndCrystalMerge( this ) );
			} else {
				merge( hero, 1, false );
			}
		}
	}

	//위 단계로 이어서 합칠 수 있는지 (한 번 합친 뒤 위 별 결정이 합칠 만큼 모이는지)
	private boolean canCascade( Hero hero ){
		if (stars + 1 >= MAX_STARS) return false;
		TimeCrystal up = find( hero, stars + 1 );
		int have = (up == null ? 0 : up.quantity()) + quantity() / mergeCost( stars );
		return have >= mergeCost( stars + 1 );
	}

	public static TimeCrystal find( Hero hero, int stars ){
		for (Item it : hero.belongings.backpack){
			if (it instanceof TimeCrystal && ((TimeCrystal) it).stars == stars) return (TimeCrystal) it;
		}
		return null;
	}

	//times번 합침. cascade면 만든 결정을 위 별까지 모두 이어서 합침. 모두 1턴
	public void merge( Hero hero, int times, boolean cascade ){
		int need = mergeCost( stars );
		times = Math.max( 0, Math.min( times, quantity() / need ) );
		if (times <= 0 || stars >= MAX_STARS) return;
		int used = times * need;
		if (quantity() == used) detachAll( hero.belongings.backpack ); else quantity( quantity() - used );
		TimeCrystal up = new TimeCrystal( stars + 1 );
		up.quantity( times );
		if (!up.collect( hero.belongings.backpack )) Dungeon.level.drop( up, hero.pos ).sprite.drop();
		GLog.p( Messages.get( this, "merged_n", used, stars, times, stars + 1 ) );
		int top = stars + 1;
		if (cascade){
			for (int s = stars + 1; s < MAX_STARS; s++){
				TimeCrystal c = find( hero, s );
				if (c == null) break;
				int n = c.quantity() / mergeCost( s );
				if (n <= 0) break;
				int u = n * mergeCost( s );
				if (c.quantity() == u) c.detachAll( hero.belongings.backpack ); else c.quantity( c.quantity() - u );
				TimeCrystal nx = new TimeCrystal( s + 1 );
				nx.quantity( n );
				if (!nx.collect( hero.belongings.backpack )) Dungeon.level.drop( nx, hero.pos ).sprite.drop();
				GLog.p( Messages.get( this, "merged_n", u, s, n, s + 1 ) );
				top = s + 1;
			}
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

	//가방에서 n성 결정 몇 개인지
	public static int count( Hero hero, int stars ){
		int n = 0;
		for (Item it : hero.belongings.backpack){
			if (it instanceof TimeCrystal && ((TimeCrystal) it).stars == stars) n += it.quantity();
		}
		return n;
	}

	//가방에서 n성 결정을 k개 씀
	public static boolean consume( Hero hero, int stars, int k ){
		if (count( hero, stars ) < k) return false;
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
