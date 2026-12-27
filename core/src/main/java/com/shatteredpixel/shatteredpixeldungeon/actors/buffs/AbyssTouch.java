/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 나락의 손길: 나락의 마법 막대의 폭발을 버텨 낸 적에게 쌓임
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

/*
 * 모드: 나락의 손길 (12-28, 사용자 요청으로 나락의 마법 막대를 강화)
 *  폭발을 버텨 낼 때마다 한 겹(최대 5겹, 20턴). 한 겹마다 나락의 마법 막대가 이 적에게 미치는 힘 +50%
 */
public class AbyssTouch extends Buff {

	public static final int MAX = 5, DURATION = 20;
	public static final float POWER = 0.5f;

	{
		type = buffType.NEGATIVE;
		announced = true;
	}

	private int layers = 0;
	private int left = DURATION;

	//나락의 마법 막대가 이 적에게 미치는 힘의 배율
	public static float power( Char ch ){
		AbyssTouch t = ch.buff( AbyssTouch.class );
		return t == null ? 1f : 1f + POWER * t.layers;
	}

	public static void stack( Char target ){
		AbyssTouch t = Buff.affect( target, AbyssTouch.class );
		if (target.buff( AbyssTouch.class ) != t) return;    //면역
		t.left = DURATION;
		t.layers = Math.min( MAX, t.layers + 1 );
	}

	@Override
	public boolean act() {
		if (--left <= 0) detach();
		spend( TICK );
		return true;
	}

	@Override
	public int icon() {
		return BuffIndicator.CORRUPT;
	}

	@Override
	public void tintIcon( Image icon ) {
		icon.hardlight( 1f, 0.3f, 0.55f );
	}

	@Override
	public float iconFadePercent() {
		return Math.max( 0, (DURATION - left) / (float) DURATION );
	}

	@Override
	public String iconTextDisplay() {
		return Integer.toString( layers );
	}

	@Override
	public String desc() {
		return Messages.get( this, "desc", layers, Math.round( 100 * POWER * layers ), left );
	}

	private static final String LAYERS = "layers", LEFT = "left";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( LAYERS, layers );
		bundle.put( LEFT, left );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		layers = bundle.getInt( LAYERS );
		left = bundle.getInt( LEFT );
	}
}
