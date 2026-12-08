/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 (폭풍의 성 5성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//뇌신의 투창 (5티어 투척 무기, 5성 뽑기 전용 · 폭풍의 성)
//두 자루가 한 벌, 잘 닳지 않음. 맞히면 25% 확률로 벼락이 떨어져 적이 1턴 마비 (보스는 제외)
public class ThunderJavelin extends MissileWeapon {

	public static final float SHOCK_CHANCE = 0.25f;

	{
		image = ItemSpriteSheet.THUNDER_JAVELIN;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 0.9f;

		tier = 5;
		baseUses = 12;
		bones = false;
	}

	@Override
	public int defaultQuantity() {
		return 2;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (Random.Float() < Gacha.luck( this, SHOCK_CHANCE ) && !defender.properties().contains( Char.Property.BOSS )){
			Buff.prolong( defender, Paralysis.class, 1f );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.parent.addToFront( new Lightning( defender.sprite.center().offset( 0, -16 ), defender.sprite.center(), null ) );
				defender.sprite.showStatus( 0x9FC8FF, Messages.get( this, "shock" ) );
			}
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.8f );
		}
		return super.proc( attacker, defender, damage );
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
