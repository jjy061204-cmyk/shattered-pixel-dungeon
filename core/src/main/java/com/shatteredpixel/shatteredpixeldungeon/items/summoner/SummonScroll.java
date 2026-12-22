/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환 주문서: 읽으면 1~5성 소환수 하나가 캡슐에 들어감 (어나더 테이머 '소환사'가 하나 들고 시작,
 * 계약 반지에 아무 주문서 5장을 바치면 한 장)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;

import java.util.ArrayList;

public class SummonScroll extends Item {

	public static final String AC_READ = "READ";
	public static final String AC_READ_N = "READ_N";   //원하는 장수만큼 한꺼번에 (WndSummonCount)

	{
		image = ItemSpriteSheet.SUMMON_SCROLL;
		stackable = true;
		defaultAction = AC_READ;
		bones = false;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_READ );
		if (quantity() >= 2) actions.add( AC_READ_N );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_READ )){
			if (hero.buff( Blindness.class ) != null){
				GLog.w( Messages.get( this, "blinded" ) );
				return;
			}
			if (Summoning.summon( hero )){
				detach( hero.belongings.backpack );
				hero.spendAndNext( 1f );
			}
		} else if (action.equals( AC_READ_N )){
			if (hero.buff( Blindness.class ) != null){
				GLog.w( Messages.get( this, "blinded" ) );
				return;
			}
			com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSummonCount( this, null ) );
		}
	}

	//n장을 한꺼번에 읽음 (1턴)
	public void readMany( Hero hero, int n ){
		if (!hero.ready || !hero.isAlive()) return;
		if (hero.buff( Blindness.class ) != null){
			GLog.w( Messages.get( this, "blinded" ) );
			return;
		}
		int done = Summoning.summonMany( hero, Math.max( 1, Math.min( n, quantity() ) ) );
		if (done <= 0) return;
		if (done >= quantity()) detachAll( hero.belongings.backpack ); else quantity( quantity() - done );
		updateQuickslot();
		hero.spendAndNext( 1f );
	}

	@Override
	public String desc(){
		SummonTome ring = SummonTome.equipped( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero );
		float[] o = Summoning.odds( ring == null ? 0 : ring.mastery() );
		return Messages.get( this, "desc", fmt( o[0] ), fmt( o[1] ), fmt( o[2] ), fmt( o[3] ), fmt( o[4] ) );
	}

	private static String fmt( float v ){
		return (Math.abs( v - Math.round( v ) ) < 0.05f) ? Integer.toString( Math.round( v ) ) : String.format( java.util.Locale.ROOT, "%.1f", v );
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
		return 40 * quantity;
	}
}
