/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕실 근위 검술 '방패의 서약'의 방어막 (12-31, 사용자 요청): 세 겹까지만 쌓이고, 몸 둘레를 도는 금빛 방패로 보임
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.WardFX;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.utils.Bundle;

//겹의 수는 따로 세지 않고 남은 방어막에서 셈: 한 겹 = layer(레벨), 닳은 만큼 겹이 줄어듦
public class OathShield extends ShieldBuff {

	{
		type = buffType.POSITIVE;
		shieldUsePriority = 3;   //곧 사라질 방어막이므로 인장보다 먼저 닳음
	}

	public static final int LAYERS = 3;
	public static final float DURATION = 15f;

	private float left = DURATION;
	private WardFX ward = null;

	//한 겹의 방어막 (12레벨 8, 20레벨 10, 30레벨 14)
	public static int layer( Hero hero ){ return hero == null ? 4 : 4 + hero.lvl / 3; }

	private int layer(){ return layer( target instanceof Hero ? (Hero) target : null ); }

	//남은 겹 (0~3)
	public int layers(){ return Math.min( LAYERS, (int) Math.ceil( shielding() / (float) layer() ) ); }

	//방어막을 세 겹까지만 더하고 지속 시간을 되돌림
	public static void gain( Hero hero, int amount ){
		if (amount <= 0) return;
		OathShield o = Buff.affect( hero, OathShield.class );
		o.left = DURATION;
		int n = Math.min( amount, LAYERS * layer( hero ) - o.shielding() );
		if (n <= 0) return;
		o.incShield( n );
		if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.SHIELDING );
		o.show();
		BuffIndicator.refreshHero();
	}

	@Override
	public boolean act(){
		if (--left <= 0 || shielding() <= 0) detach();
		else {
			show();
			spend( TICK );
		}
		return true;
	}

	private void show(){
		//층을 옮기면 그림이 화면과 함께 지워지므로 다시 세움
		if (target == null || target.sprite == null) return;
		if (ward == null || ward.parent == null) ward = WardFX.raise( target, this );
	}

	@Override
	public void fx( boolean on ){
		if (on) show();
		else if (ward != null){
			ward.end();
			ward = null;
		}
	}

	@Override public int icon(){ return BuffIndicator.OATH_SHIELD; }
	@Override public String iconTextDisplay(){ return Integer.toString( shielding() ); }
	@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - left) / DURATION ); }
	@Override public String desc(){ return Messages.get( this, "desc", shielding(), LAYERS * layer(), layers(), LAYERS, dispTurns( left ) ); }

	@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
	@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getFloat( "left" ); }
}
