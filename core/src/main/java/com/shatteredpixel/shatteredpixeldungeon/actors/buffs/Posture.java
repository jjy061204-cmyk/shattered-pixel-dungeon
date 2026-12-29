/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장 변경 중검술: 무너져 가는 적의 자세 (12-29). 맞을 때마다 한 칸, 세 칸이면 무너짐 — 보통 적은 잠깐 굳고, 보스는 멍해짐. 모두 취약해짐
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.KnightTalents;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class Posture extends Buff {

	public static final int FULL = 3;
	public static final float KEEP = 8f, WEAK = 4f;

	{
		type = buffType.NEGATIVE;
	}

	private int broken = 0;
	private float left = KEEP;

	public int broken(){ return broken; }

	//n칸 무너뜨림. 다 무너지면 지금의 공격이 끝난 바로 다음에 효과가 걸림 (같은 공격의 피해로 마비가 풀리지 않게)
	public static void shake( Hero hero, Char enemy, int n ){ shake( hero, enemy, n, false ); }

	//파성격: 한 번에 다 무너뜨림. 성벽이 깨지는 그림이 따로 있어서 방패 모양 표시는 겹쳐 그리지 않음
	public static void shatter( Hero hero, Char enemy ){ shake( hero, enemy, FULL, true ); }

	private static void shake( final Hero hero, final Char enemy, int n, final boolean shown ){
		if (enemy == null || !enemy.isAlive() || n <= 0 || !Char.foeTarget( enemy ) || enemy.buff( Toppled.class ) != null) return;
		Posture p = Buff.affect( enemy, Posture.class );
		if (p == null || p.target == null) return;   //해로운 효과가 통하지 않는 적
		p.broken += n;
		p.left = KEEP;
		if (p.broken < FULL){
			BuffIndicator.refreshHero();
			return;
		}
		p.detach();
		Actor.add( new Actor() {
			{ actPriority = VFX_PRIO; }
			@Override
			protected boolean act(){
				Actor.remove( this );
				if (enemy.isAlive()) topple( hero, enemy, shown );
				return true;
			}
		} );
	}

	private static void topple( Hero hero, Char enemy, boolean shown ){
		boolean great = Char.hasProp( enemy, Char.Property.BOSS ) || Char.hasProp( enemy, Char.Property.MINIBOSS );
		Buff.affect( enemy, Toppled.class, WEAK );
		Buff.prolong( enemy, Vulnerable.class, WEAK );
		if (great) Buff.prolong( enemy, Daze.class, WEAK );
		else Buff.prolong( enemy, Paralysis.class, 2f );
		if (enemy.sprite != null && Dungeon.level.heroFOV[enemy.pos]){
			enemy.sprite.showStatus( CharSprite.WARNING, Messages.get( Posture.class, "toppled" ) );
			if (!shown) new SheetFX( FxSheet.H_BREAK ).on( enemy.sprite, 0, -2 ).show();
			Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 1f, 0.7f );
		}
		KnightTalents.onTopple( hero, enemy );
	}

	@Override
	public boolean act() {
		if (--left <= 0) detach();
		else spend( TICK );
		return true;
	}

	@Override public int icon(){ return BuffIndicator.VULNERABLE; }
	@Override public void tintIcon( Image icon ){ icon.hardlight( 0.95f, 0.75f, 0.5f ); }
	@Override public float iconFadePercent(){ return Math.max( 0, (KEEP - left) / KEEP ); }
	@Override public String iconTextDisplay(){ return Integer.toString( broken ); }
	@Override public String desc(){ return Messages.get( this, "desc", broken, FULL, dispTurns( left ) ); }

	@Override
	public void storeInBundle( Bundle b ){
		super.storeInBundle( b );
		b.put( "broken", broken );
		b.put( "left", left );
	}

	@Override
	public void restoreFromBundle( Bundle b ){
		super.restoreFromBundle( b );
		broken = b.getInt( "broken" );
		left = b.getFloat( "left" );
	}

	//자세가 무너져 있는 동안 (이때는 더 무너지지 않음). 보이는 것은 취약과 마비·멍함
	public static class Toppled extends FlavourBuff {
		{ type = buffType.NEGATIVE; announced = false; }
	}
}
