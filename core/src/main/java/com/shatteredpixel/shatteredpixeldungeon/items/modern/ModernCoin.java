/*
 * Shattered Pixel Dungeon 모드: 현대 세계 돈
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Bundle;

//현대 세계에서 쓰는 돈. 금은방에서 금화 1개를 코인 1개로 바꿔 줌 (반대로도 가능)
//가방 안에 한 칸을 차지하며 개수만큼 쌓임
public class ModernCoin extends Item {

	{
		image = ItemSpriteSheet.MODERN_COIN;
		stackable = true;
		bones = false;
	}

	//현대 세계에 처음 들어올 때 한 번(한 판에 한 번) 받는 전용 코인 (12-31, 사용자 요청). 먼저 쓰이고, 금화로 바꾸거나 던전에서 팔 수 없음
	public static final int WELCOME = 1500;

	//현대 세계의 물가: 상품의 값에 곱함 (12-31, 사용자 요청으로 낮춤 — 예전에는 던전 상점과 같은 5 x 지역이라 10층 15배, 25층 30배였음.
	// 지금은 10층 6배, 15층 7배, 20층 8배, 25층 9배). 던전에서 되파는 값(1배)보다는 언제나 비쌈
	public static int rate(){ return rate( Dungeon.depth / 5 + 1 ); }
	public static int rate( int tier ){ return 3 + tier; }

	private int bonus = 0;

	//이번 판에서 이미 받았는지 (Dungeon에 저장)
	public static boolean welcomed = false;

	private static final String WELCOMED = "modern_welcomed";

	public static void store( Bundle bundle ){ bundle.put( WELCOMED, welcomed ); }

	//기록이 없는 예전 저장: 현대 세계에 다녀온 적이 있으면 받은 것으로 침
	public static void restore( Bundle bundle ){
		welcomed = bundle.getBoolean( WELCOMED );
		if (!bundle.contains( WELCOMED )){
			for (int i : Dungeon.generatedLevels) if (i / 1000 == com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel.BRANCH) welcomed = true;
		}
	}

	public static void welcome(){
		if (welcomed) return;
		welcomed = true;
		give( WELCOME, WELCOME );
		GLog.p( Messages.get( ModernCoin.class, "welcome", WELCOME ) );
	}

	//가진 코인 가운데 전용 코인
	public static int bonusCount(){
		if (Dungeon.hero == null || Dungeon.hero.belongings == null) return 0;
		ModernCoin c = Dungeon.hero.belongings.getItem( ModernCoin.class );
		return c == null ? 0 : c.bonus;
	}

	//금화로 바꿀 수 있는 코인
	public static int exchangeable(){
		return count() - bonusCount();
	}

	//영웅이 가진 코인 수
	public static int count(){
		if (Dungeon.hero == null || Dungeon.hero.belongings == null) return 0;
		ModernCoin c = Dungeon.hero.belongings.getItem( ModernCoin.class );
		return c == null ? 0 : c.quantity();
	}

	//코인을 n개 냄. 모자라면 아무것도 하지 않고 false
	public static boolean spend( int n ){
		return spend( n, true );
	}

	//금화로 바꿈: 전용 코인은 남겨 둠
	public static boolean cashOut( int n ){
		return n <= exchangeable() && spend( n, false );
	}

	private static boolean spend( int n, boolean bonusFirst ){
		if (n <= 0) return true;
		if (Dungeon.hero == null) return false;
		ModernCoin c = Dungeon.hero.belongings.getItem( ModernCoin.class );
		if (c == null || c.quantity() < n) return false;
		if (c.quantity() == n) {
			c.detachAll( Dungeon.hero.belongings.backpack );
		} else {
			c.quantity( c.quantity() - n );
			if (bonusFirst) c.bonus = Math.max( 0, c.bonus - n );
		}
		updateQuickslot();
		return true;
	}

	//코인을 n개 받음. 가방이 가득 차면 발밑에 떨어뜨림
	public static void give( int n ){
		give( n, 0 );
	}

	public static void give( int n, int bonus ){
		if (n <= 0 || Dungeon.hero == null) return;
		ModernCoin c = new ModernCoin();
		c.quantity( n );
		c.bonus = Math.min( n, bonus );
		if (!c.collect()) {
			Dungeon.level.drop( c, Dungeon.hero.pos ).sprite.drop();
		}
		updateQuickslot();
	}

	@Override
	public Item merge( Item other ) {
		if (other instanceof ModernCoin && isSimilar( other )){
			bonus += ((ModernCoin) other).bonus;
			((ModernCoin) other).bonus = 0;
		}
		return super.merge( other );
	}

	//나눌 때는 보통 코인부터 떼어 냄
	@Override
	public Item split( int amount ) {
		int plain = quantity - bonus;
		Item s = super.split( amount );
		if (s != null){
			((ModernCoin) s).bonus = Math.max( 0, amount - plain );
			bonus -= ((ModernCoin) s).bonus;
		}
		return s;
	}

	@Override
	public String desc() {
		return super.desc() + (bonus > 0 ? "\n\n" + Messages.get( this, "bonus", bonus ) : "");
	}

	private static final String BONUS = "bonus";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( BONUS, bonus );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		bonus = bundle.getInt( BONUS );
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	//던전 상인에게 팔면 1코인당 1골드. 전용 코인이 섞여 있으면 팔 수 없음 (금은방에서는 보통 코인만 바꿀 수 있음)
	@Override
	public int value() {
		return bonus > 0 ? 0 : quantity;
	}
}
