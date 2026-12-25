/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 무색 마법 '마나 아머' (12-25): 방어력·마법 방어력 +1(10레벨마다 +1), 마법 피해를 한 번 없애고 사라짐
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Electricity;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.AntiMagic;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;

public class ManaArmor extends Buff {

	{
		type = buffType.POSITIVE;
		announced = true;
	}

	//1레벨 1, 10레벨 2, 20레벨 3, 30레벨 4
	public static int power( Hero hero ){
		return 1 + hero.lvl / 10;
	}

	public static int drBonus( Hero hero ){
		return hero.buff( ManaArmor.class ) == null ? 0 : power( hero );
	}

	//마법 피해는 한 번 없애고 풀림. 불·번개 같은 속성 피해는 마법 방어력만큼 덜 받음
	public static int onHeroDamaged( Hero hero, int dmg, Object src ){
		ManaArmor a = dmg <= 0 ? null : hero.buff( ManaArmor.class );
		if (a == null) return dmg;
		if (AntiMagic.RESISTS.contains( src.getClass() )){
			a.detach();
			if (hero.sprite != null){
				hero.sprite.showStatus( CharSprite.POSITIVE, Messages.get( ManaArmor.class, "blocked" ) );
				MageFX.burst( hero.sprite.center(), 0x6CC8FF, false );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 0.7f );
			return 0;
		}
		if (src instanceof Burning || src instanceof Electricity || src instanceof ElementalDamage) return Math.max( 0, dmg - power( hero ) );
		return dmg;
	}

	@Override
	public int icon(){ return BuffIndicator.MANA_ARMOR; }

	@Override
	public void tintIcon( Image icon ){ icon.hardlight( 0.35f, 0.75f, 1.4f ); }

	@Override
	public String iconTextDisplay(){ return Integer.toString( power( (Hero) target ) ); }

	@Override
	public String desc(){ return Messages.get( this, "desc", power( (Hero) target ) ); }

	@Override
	public void fx( boolean on ){
		if (on) target.sprite.add( CharSprite.State.SHIELDED );
		else target.sprite.remove( CharSprite.State.SHIELDED );
	}
}
