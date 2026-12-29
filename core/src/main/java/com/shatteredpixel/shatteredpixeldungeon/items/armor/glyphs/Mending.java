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

package com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

//모드: 수복의 상형문자 (12-29) — 받은 피해의 일부를 천천히 되찾음
public class Mending extends Armor.Glyph {

	private static final ItemSprite.Glowing JADE = new ItemSprite.Glowing( 0x50F090 );

	@Override
	public int proc( Armor armor, Char attacker, Char defender, int damage ) {
		//점성처럼 방어력으로 줄어든 뒤의 피해를 봄 (Char.attack)
		Buff.affect( defender, Tracker.class ).level = armor.buffedLvl();
		return damage;
	}

	public static void afterArmor( Char defender, int damage ){
		Tracker t = defender.buff( Tracker.class );
		if (t == null) return;
		t.detach();
		if (damage <= 0) return;
		int level = Math.max( 0, t.level );

		// lvl 0 - 10%
		// lvl 1 - 14%
		// lvl 2 - 18%
		float part = Math.min( 0.75f, (level + 2f) / (level + 20f) * genericProcChanceMultiplier( defender ) );
		Buff.affect( defender, Knitting.class ).add( damage * part );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return JADE;
	}

	public static class Tracker extends Buff {
		{
			actPriority = VFX_PRIO;
		}

		private int level = 0;

		@Override
		public boolean act() {
			detach();
			return true;
		}
	}

	//매 턴 남은 양의 15%(적어도 1)씩 회복
	public static class Knitting extends Buff {

		private float pool = 0;
		private int idle = 0;

		{
			type = buffType.POSITIVE;
		}

		public void add( float amount ){
			if (pool < 1) postpone( TICK );
			pool += amount;
			idle = 0;
		}

		public float pool(){ return pool; }

		@Override
		public boolean act() {
			if (!target.isAlive()){
				detach();
				return true;
			}
			//고룡의 둥지 '요그의 타락' 위에서는 멈춤 (남은 양은 그대로)
			if (com.shatteredpixel.shatteredpixeldungeon.levels.DragonRuinsLevel.noHeal( target )){
				spend( TICK );
				return true;
			}
			if (pool >= 1){
				int heal = Math.max( 1, (int) (pool * 0.15f) );
				pool -= heal;
				if (target.HP < target.HT){
					target.HP = Math.min( target.HT, target.HP + heal );
					if (target.sprite != null && target.sprite.visible) target.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 1 );
				}
			} else if (++idle > 20){
				//한 방울이 안 되는 몫은 다음 공격까지 잠시 남겨 둠
				detach();
				return true;
			}
			spend( TICK );
			return true;
		}

		@Override
		public int icon() {
			return pool >= 1 ? BuffIndicator.HEALING : BuffIndicator.NONE;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 0.4f, 1f, 0.6f );
		}

		@Override
		public String iconTextDisplay() {
			return Integer.toString( (int) pool );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", (int) pool );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "pool", pool );
			bundle.put( "idle", idle );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			pool = bundle.getFloat( "pool" );
			idle = bundle.getInt( "idle" );
		}
	}
}
