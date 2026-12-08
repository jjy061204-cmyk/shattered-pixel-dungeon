/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (폭풍의 성 5성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//황혼의 할버드 (5티어 미늘창, 두 칸, 5성 뽑기 전용 · 폭풍의 성)
//두 칸 앞까지 닿고 느림. 이 창으로 적을 쓰러뜨리면 최대 체력의 10%만큼 보호막
public class DuskHalberd extends MeleeWeapon {

	public static final float SHIELD_RATIO = 0.10f;

	{
		image = ItemSpriteSheet.DUSK_HALBERD;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.8f;

		tier = 5;
		DLY = 1.5f;
		RCH = 2;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 6.67f * (tier + 1) ) + lvl * Math.round( 1.33f * (tier + 1) );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (damage >= defender.HP + defender.shielding() && attacker.isAlive()){
			int sh = Math.max( 1, Math.round( attacker.HT * SHIELD_RATIO ) );
			Buff.affect( attacker, Barrier.class ).setShield( sh );
			if (attacker.sprite != null && attacker.sprite.visible){
				attacker.sprite.showStatus( 0xB48CFF, Messages.get( this, "reap" ) );
				attacker.sprite.emitter().burst( ShadowParticle.UP, 6 );
			}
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
