/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.items.potions;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

public class PotionOfExperience extends Potion {

	{
		icon = ItemSpriteSheet.Icons.POTION_EXP;

		bones = true;

		talentFactor = 2f;
	}
	
	@Override
	public void apply( Hero hero ) {
		identify();
		hero.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString(hero.maxExp()), FloatingText.EXPERIENCE);
		hero.earnExp( hero.maxExp(), getClass() );
		new Flare( 6, 32 ).color(0xFFFF00, true).show( curUser.sprite, 2f );
	}
	
	//테이머의 동료에게 던지면 동료의 레벨이 2 오름
	public static final int PARTNER_LEVELS = 2;

	@Override
	public void shatter( int cell ) {
		Char ch = Actor.findChar( cell );
		TamerPartner.Bond b = TamerPartner.bond( ch );
		if (b != null && ch.isAlive()){
			if (Dungeon.level.heroFOV[cell]) {
				Sample.INSTANCE.play( Assets.Sounds.SHATTER );
				splash( cell );
			}
			identify();
			if (b.level >= TamerPartner.MAX_LEVEL){
				GLog.w( Messages.get( this, "partner_max", ch.name() ) );
				return;
			}
			//동료 레벨 상한(테이머 레벨 +2)에 닿아 있으면 오르지 않음
			if (b.level >= TamerPartner.levelCap()){
				GLog.w( Messages.get( this, "partner_cap", ch.name(), TamerPartner.levelCap() ) );
				return;
			}
			GLog.p( Messages.get( this, "partner", ch.name() ) );
			if (ch.sprite != null && ch.sprite.parent != null) {
				new Flare( 6, 32 ).color( 0xFFFF00, true ).show( ch.sprite, 2f );
			}
			b.gainLevels( PARTNER_LEVELS );
			return;
		}
		super.shatter( cell );
	}

	@Override
	public String desc() {
		String d = super.desc();
		if (isKnown() && Dungeon.hero != null && Dungeon.hero.heroClass == HeroClass.TAMER) {
			d += "\n\n" + Messages.get( this, "desc_tamer" );
		}
		return d;
	}

	@Override
	public int value() {
		return isKnown() ? 50 * quantity : super.value();
	}

	@Override
	public int energyVal() {
		return isKnown() ? 10 * quantity : super.energyVal();
	}
}
