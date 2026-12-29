/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 뇌운의 마법 막대 (12-30, 사용자 요청): 번개의 마법 막대 + 축전의 주문책 (items/Synthesis)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Daze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.PointF;

import java.util.ArrayList;

/*
 *  번개가 쏜 이와 아군을 비켜 가고, 여럿에게 번져도 덜 약해짐.
 *  맞은 적에게는 축전(Static)이 남고, 축전이 남은 적이 다시 번개를 맞으면 그것까지 한꺼번에 터짐: 피해 1.5배와 1턴 마비 (보스는 멍해짐)
 */
public class WandOfThundercloud extends WandOfLightning {

	public static final float DISCHARGE = 1.5f, STATIC = 8f;

	{
		image = ItemSpriteSheet.WAND_THUNDERCLOUD;
	}

	@Override
	public int max( int lvl ){
		return 12+6*lvl;
	}

	@Override
	protected boolean spares( Char ch ){
		return ch == curUser || ch.alignment == curUser.alignment;
	}

	@Override
	protected float falloff( int targets ){
		return 0.6f + 0.4f/targets;
	}

	private final ArrayList<Char> discharged = new ArrayList<>();

	@Override
	public void onZap( Ballistica bolt ){
		discharged.clear();
		super.onZap( bolt );
		discharged.clear();
	}

	@Override
	protected float surge( Char ch ){
		Static s = ch.buff( Static.class );
		if (s == null) return 1f;
		s.detach();
		discharged.add( ch );
		if (ch.sprite != null && Dungeon.level.heroFOV[ch.pos]){
			PointF c = ch.sprite.center();
			new SheetFX( FxSheet.S_STRIKE ).at( c.x, c.y + 6 ).show();
		}
		return DISCHARGE;
	}

	@Override
	protected void shocked( Char ch ){
		if (!ch.isAlive()) return;
		if (!discharged.contains( ch )) Buff.prolong( ch, Static.class, STATIC );
		else if (Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS )) Buff.prolong( ch, Daze.class, 3f );
		else Buff.prolong( ch, Paralysis.class, 1f );
	}

	//몸에 남은 전하
	public static class Static extends FlavourBuff {

		{
			type = buffType.NEGATIVE;
		}

		@Override public int icon(){ return BuffIndicator.RECHARGING; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.9f, 0.3f ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (STATIC - visualcooldown()) / STATIC ); }
		@Override public String desc(){ return Messages.get( this, "desc", Math.round( DISCHARGE * 100 ), dispTurns() ); }
	}
}
