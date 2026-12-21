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
	public static final String AC_READ10 = "READ10";   //한 번에 최대 10장 연속
	public static final int MULTI = 10;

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
		if (quantity() >= 2) actions.add( AC_READ10 );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ){
		if (action.equals( AC_READ10 )) return Messages.get( this, "ac_read10", Math.min( MULTI, quantity() ) );
		return super.actionName( action, hero );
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
		} else if (action.equals( AC_READ10 )){
			if (hero.buff( Blindness.class ) != null){
				GLog.w( Messages.get( this, "blinded" ) );
				return;
			}
			int n = Math.min( MULTI, quantity() ), done = 0;
			for (int i = 0; i < n; i++){
				if (!Summoning.summon( hero )) break;
				detach( hero.belongings.backpack );
				done++;
			}
			if (done > 0){
				GLog.p( Messages.get( this, "read_many", done ) );
				hero.spendAndNext( 1f );
			}
		}
	}

	@Override
	public String desc(){
		ContractRing ring = ContractRing.equipped( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero );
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
