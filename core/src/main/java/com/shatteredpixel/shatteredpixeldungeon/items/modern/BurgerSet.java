/*
 * Shattered Pixel Dungeon 모드: 패스트푸드점의 세트 메뉴판 칸 (12-28)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.FoodSheet;
import com.watabou.utils.Bundle;

//가방에 들어오는 물건이 아니라 메뉴판에 걸린 견본.
//세트를 사면 햄버거와 고른 사이드·음료가 따로따로 들어옴 (ModernClerk.buySet)
public class BurgerSet extends Item {

	private static final Class<?>[] BURGER = { Hamburger.class, DoubleCheeseburger.class, ModernFoods.ShrimpBurger.class, ModernFoods.ChickenBurger.class };
	private static final int[] IMAGE = { FoodSheet.SET_HAMBURGER, FoodSheet.SET_DOUBLE, FoodSheet.SET_SHRIMP, FoodSheet.SET_CHICKEN };
	public static final int KINDS = BURGER.length;

	private int kind = 0;

	public BurgerSet(){
		image = IMAGE[0];
	}

	public BurgerSet( int kind ){
		set( kind );
	}

	private void set( int k ){
		kind = k < 0 || k >= KINDS ? 0 : k;
		image = IMAGE[kind];
	}

	public Class<?> burger(){
		return BURGER[kind];
	}

	//이 햄버거가 들어가는 세트의 번호 (없으면 -1)
	public static int kindOf( Item burger ){
		for (int i = 0; i < KINDS; i++) if (burger.getClass() == BURGER[i]) return i;
		return -1;
	}

	public static int imageOf( int kind ){
		return IMAGE[kind];
	}

	@Override
	public String name(){
		return Messages.get( this, "name_" + kind );
	}

	@Override
	public boolean isUpgradable(){ return false; }

	@Override
	public boolean isIdentified(){ return true; }

	private static final String KIND = "kind";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( KIND, kind );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		set( bundle.getInt( KIND ) );
	}
}
