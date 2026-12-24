/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '운명의 동전' (12-24, 예전 '운명의 룰렛' 자리 — 사용자 기획)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler;

import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CoinFlip;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndCoinFlip;

import java.util.ArrayList;

//앞면인지 뒷면인지 고르고 동전을 던짐. 맞히면 고른 면의 버프, 틀리면 체력과 금화를 잃음 (CoinFlip)
//창에서 면을 고르기 전에 닫으면 아무것도 쓰지 않음. 충전·턴·보상·손해는 동전이 떨어지는 순간 한꺼번에
public class FateCoin extends ArmorAbility {

	{
		baseChargeUse = 25f;
	}

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		GameScene.show( new WndCoinFlip( this, armor, hero ) );
	}

	//동전이 떨어짐: 창에 보여 줄 줄 목록을 돌려줌
	public ArrayList<String> settle( ClassArmor armor, Hero hero, CoinFlip.Face guess, CoinFlip.Face landed ){
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		hero.sprite.operate( hero.pos );
		ArrayList<String> lines = guess == landed ? CoinFlip.win( hero, guess ) : CoinFlip.lose( hero );
		hero.spendAndNext( Actor.TICK );
		return lines;
	}

	@Override
	public int icon() {
		return HeroIcon.FATE_COIN;
	}

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.LOADED_COIN, Talent.DOUBLE_DOWN, Talent.LET_IT_RIDE, Talent.HEROIC_ENERGY };
	}
}
