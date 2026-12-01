/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대 슬라임: 테이머의 슬라임 동료가 레벨 15에 진화한 모습 (던전에 저절로 나오지 않음)
 *  - 슬라임처럼 큰 피해를 덜 받고(슬라임의 피해 상한을 물려받음), 몸집만큼 튼튼하고 묵직함
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.sprites.GiantSlimeSprite;
import com.watabou.utils.Random;

public class GiantSlime extends Slime {

	{
		spriteClass = GiantSlimeSprite.class;

		HP = HT = 70;
		defenseSkill = 10;

		EXP = 0;
		maxLvl = -1;
		lootChance = 0;
	}

	@Override
	public int damageRoll() {
		return Random.NormalIntRange( 6, 14 );
	}

	@Override
	public int attackSkill( Char target ) {
		return 22;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 4 );
	}
}
