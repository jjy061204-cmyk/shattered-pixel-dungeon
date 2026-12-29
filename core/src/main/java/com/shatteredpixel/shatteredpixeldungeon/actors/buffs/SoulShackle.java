/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가의 에테르 사슬 '영혼의 족쇄' (12-26): 사슬로 이어진 두 적은 한쪽이 입은 피해의 절반을 다른 쪽도 입음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.Chains;
import com.shatteredpixel.shatteredpixeldungeon.effects.Effects;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

public class SoulShackle extends FlavourBuff {

	public static final float DURATION = 10f;
	public static final int REACH = 5;          //이을 수 있는 거리
	public static final float ALONE = 3f;       //이을 적이 없을 때 묶이는 턴
	public static final float SHARE = 0.5f;

	{
		type = buffType.NEGATIVE;
		announced = true;
	}

	private int other = 0;

	public static void join( Char a, Char b ){
		float g = com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus.grace( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero, com.shatteredpixel.shatteredpixeldungeon.items.artifacts.EtherealChains.class );
		Buff.prolong( a, SoulShackle.class, DURATION * g ).other = b.id();
		Buff.prolong( b, SoulShackle.class, DURATION * g ).other = a.id();
	}

	private static boolean passing = false;

	//Char.damage 끝에서: ch가 실제로 잃은 체력을 짝에게도 나눔
	public static void onDamaged( Char ch, int lost ){
		if (passing || lost <= 0) return;
		SoulShackle s = ch.buff( SoulShackle.class );
		if (s == null) return;
		Actor a = Actor.findById( s.other );
		if (!(a instanceof Char) || !((Char) a).isAlive() || ((Char) a).alignment == Char.Alignment.ALLY){
			s.detach();
			return;
		}
		Char mate = (Char) a;
		if (ch.sprite != null && mate.sprite != null && ch.sprite.parent != null && ch.sprite.visible && mate.sprite.visible){
			ch.sprite.parent.add( new Chains( ch.sprite.center(), mate.sprite.center(), Effects.Type.ETHEREAL_CHAIN, null ) );
		}
		passing = true;
		try {
			mate.damage( Math.max( 1, Math.round( lost * SHARE ) ), s );
			if (mate.sprite != null) mate.sprite.flash();
		} finally {
			passing = false;
		}
	}

	@Override
	public int icon(){ return BuffIndicator.ROOTS; }

	@Override
	public void tintIcon( Image icon ){ icon.hardlight( 0.6f, 1.1f, 1.6f ); }

	@Override
	public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }

	@Override
	public String desc(){
		return Messages.get( this, "desc", (int) (100 * SHARE), dispTurns() );
	}

	private static final String OTHER = "other";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( OTHER, other );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		other = bundle.getInt( OTHER );
	}
}
