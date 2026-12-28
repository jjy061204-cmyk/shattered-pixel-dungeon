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

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArtifactRecharge;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.EnergyParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.utils.Random;

//모드: 충전의 마법부여 (12-29) — 때린 힘이 마법 막대와 유물로 흘러듦. 버프를 걸지 않고 그 자리에서 바로 조금 채움 (사용자 요청)
public class Energizing extends Weapon.Enchantment {

	private static final ItemSprite.Glowing AMBER = new ItemSprite.Glowing( 0xFFBB44 );

	//한 번 발동할 때: 마법 막대마다 충전량 1/4, 유물마다 유물 충전 한 턴 몫, 마나는 최대치의 3%
	private static final float WAND = 0.25f, ARTIFACT = 1f, MANA = 0.03f;

	@Override
	public int proc( Weapon weapon, Char attacker, Char defender, int damage ) {
		int level = Math.max( 0, weapon.buffedLvl() );

		// lvl 0 - 20%
		// lvl 1 - 27%
		// lvl 2 - 33%
		float procChance = (level + 2f) / (level + 10f) * procChanceMultiplier( attacker );
		if (Random.Float() < procChance) {
			charge( attacker, Math.max( 1f, procChance ) );
		}
		return damage;
	}

	//times: 몇 번 발동한 몫인지. 장미의 유령이 휘두르면 영웅의 것이 충전됨
	public static void charge( Char attacker, float times ){
		Hero hero = attacker instanceof Hero ? (Hero) attacker
				: attacker instanceof DriedRose.GhostHero ? Dungeon.hero : null;
		if (hero == null || !hero.isAlive() || times <= 0 || hero.buff( MagicImmune.class ) != null) return;
		hero.belongings.charge( WAND * times );
		ArtifactRecharge.chargeArtifacts( hero, ARTIFACT * times );
		Mana mana = Mana.of( hero );
		if (mana != null) mana.gain( mana.max() * MANA * times );
		if (hero.sprite != null && hero.sprite.visible) hero.sprite.centerEmitter().burst( EnergyParticle.FACTORY, 5 );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return AMBER;
	}
}
