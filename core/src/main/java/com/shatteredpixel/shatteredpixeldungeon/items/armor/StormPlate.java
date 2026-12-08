/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (폭풍의 성 5성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//폭풍 군주의 판금 (5티어 갑옷, 5성 뽑기 전용 · 폭풍의 성)
//맞을 때 20% 확률로 갑옷의 벼락이 공격한 적을 침 (5~14, 강화당 +2/+3)
public class StormPlate extends Armor {

	public static final float BOLT_CHANCE = 0.20f;

	{
		image = ItemSpriteSheet.STORM_PLATE;
		bones = false;
	}

	public StormPlate() {
		super( 5 );
	}

	public int boltMin(){
		return 5 + 2 * buffedLvl();
	}

	public int boltMax(){
		return 14 + 3 * buffedLvl();
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (attacker != null && attacker != defender && attacker.isAlive() && Random.Float() < Gacha.luck( this, BOLT_CHANCE )){
			attacker.damage( Random.NormalIntRange( boltMin(), boltMax() ), this );
			if (attacker.sprite != null && defender.sprite != null && (attacker.sprite.visible || defender.sprite.visible)){
				defender.sprite.parent.addToFront( new Lightning( defender.sprite.center(), attacker.sprite.center(), null ) );
				attacker.sprite.flash();
				defender.sprite.showStatus( 0x9FC8FF, Messages.get( this, "bolt" ) );
			}
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.8f );
		}
		return damage;
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
