/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점의 영약
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;

//배수진: 10턴 동안 체력이 1 밑으로 떨어지지 않음. 마신 뒤 200턴 동안은 '배수진의 반동'으로 다시 마실 수 없음
//(상점에서도 층마다 하나만 팜)
public class LastStandTonic extends PlatinumTonic {

	public static final float DURATION = 10f;
	public static final float BACKLASH = 200f;

	{
		image = ItemSpriteSheet.TONIC_LASTSTAND;
	}

	@Override
	public void execute( Hero hero, String action ) {
		if (action.equals( AC_DRINK ) && hero.buff( Backlash.class ) != null){
			GLog.w( Messages.get( LastStandTonic.class, "backlash_block", (int) Math.ceil( hero.buff( Backlash.class ).visualcooldown() ) ) );
			return;
		}
		super.execute( hero, action );
	}

	@Override
	protected void drink( Hero hero ) {
		give( hero, Stand.class, DURATION );
		Buff.prolong( hero, Backlash.class, BACKLASH );
	}

	//배수진의 반동: 이 동안 다시 마실 수 없음
	public static class Backlash extends FlavourBuff {
		{ type = buffType.NEGATIVE; announced = false; }
		@Override public int icon() { return BuffIndicator.WEAKNESS; }
		@Override public void tintIcon( Image icon ) { icon.hardlight( 0.8f, 0.3f, 0.3f ); }
		@Override public float iconFadePercent() { return Math.max( 0, (BACKLASH - visualcooldown()) / BACKLASH ); }
		@Override public String name() { return Messages.get( LastStandTonic.class, "backlash_name" ); }
		@Override public String desc() { return Messages.get( LastStandTonic.class, "backlash_desc", dispTurns() ); }
	}

	public static class Stand extends TonicBuff {
		@Override protected Class<? extends PlatinumTonic> tonic() { return LastStandTonic.class; }
		@Override protected int iconIndex() { return BuffIndicator.BERSERK; }
		@Override protected int tint() { return 0xFF4A4A; }
	}
}
