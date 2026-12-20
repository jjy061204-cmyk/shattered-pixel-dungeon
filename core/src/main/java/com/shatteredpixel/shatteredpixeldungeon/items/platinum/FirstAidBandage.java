/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Healing;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;

//응급 붕대: 감는 데 2턴, 출혈·불구를 멈추고 최대 체력 35%를 천천히 회복
public class FirstAidBandage extends PlatinumSupply {

	{
		image = ItemSpriteSheet.FIRST_AID;
	}

	@Override
	protected boolean use( Hero hero ) {
		hero.sprite.operate( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK, 0.7f, 1.3f );
		Buff.detach( hero, Bleeding.class );
		Buff.detach( hero, Cripple.class );
		Buff.affect( hero, Healing.class ).setHeal( Math.round( hero.HT * 0.35f ), 0.04f, 1 );
		hero.spendAndNext( 2f );
		return true;
	}
}
