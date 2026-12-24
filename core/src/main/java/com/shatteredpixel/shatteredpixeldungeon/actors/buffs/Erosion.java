/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

/*
 * 모드: 침식 — '침식된 장비'(깊은 암흑의 뿌리로 합성한 5티어)가 적에게 쌓는 나쁜 효과
 *  한 겹마다 적의 공격 피해 4% 감소, 다섯 겹째에 어둠의 뿌리가 터져 그 공격 피해의 60%를 더 주고 2턴 묶은 뒤 사라짐
 */
public class Erosion extends Buff {

	public static final int MAX = 5;
	public static final int DURATION = 8;
	public static final float WEAKEN = 0.04f, BURST = 0.6f, ROOT = 2f;

	{
		type = buffType.NEGATIVE;
		announced = true;
	}

	private int layers = 0;
	private int left = DURATION;

	//침식된 이가 주는 피해의 배율
	public static float weaken( Char ch ){
		Erosion e = ch.buff( Erosion.class );
		return e == null ? 1f : 1f - WEAKEN * e.layers;
	}

	//한 겹 쌓음. 다섯 겹째면 터지며 더 줄 피해를 돌려줌 (아니면 0)
	public static int stack( Char target, int damage ){
		if (target == null || !target.isAlive()) return 0;
		Erosion e = Buff.affect( target, Erosion.class );
		if (e.target == null || target.buff( Erosion.class ) != e) return 0;    //면역
		e.left = DURATION;
		if (++e.layers < MAX){
			BuffIndicator.refreshHero();
			return 0;
		}
		e.detach();
		Buff.prolong( target, Roots.class, ROOT );
		if (target.sprite != null) ArmsFX.ring( ArmsFX.ROOTS, target.sprite );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.7f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.PLANT, 1f, 0.6f );
		return Math.max( 1, Math.round( damage * BURST ) );
	}

	@Override
	public boolean act() {
		if (--left <= 0) detach();
		spend( TICK );
		return true;
	}

	@Override
	public int icon() {
		return BuffIndicator.ROOTS;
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
		return Messages.get( this, "desc", layers, Math.round( 100 * WEAKEN * layers ), left );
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
