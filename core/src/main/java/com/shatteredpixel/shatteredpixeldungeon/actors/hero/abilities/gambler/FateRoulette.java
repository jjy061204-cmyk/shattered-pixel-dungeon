/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '운명의 룰렛'
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndRoulette;
import com.watabou.noosa.audio.Sample;

//룰렛판을 돌려 금화·연금술 에너지·칩·행운 버프를 얻거나 혼돈·속임수·기적 효과를 터뜨림 (좁은 잭팟 칸은 한꺼번에, RouletteSpins)
//멈출 칸은 쓰는 순간 정해지고, 창에서는 판이 돌다가 그 칸에 멈추는 모습을 보여 줌
public class FateRoulette extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		RouletteSpins.Sector s = RouletteSpins.roll( hero );

		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		hero.sprite.operate( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 1.3f );

		GameScene.show( new WndRoulette( hero, s ) );
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon() {
		return HeroIcon.ROULETTE;
	}

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.LOADED_WHEEL, Talent.DOUBLE_DOWN, Talent.LET_IT_RIDE, Talent.HEROIC_ENERGY };
	}
}
