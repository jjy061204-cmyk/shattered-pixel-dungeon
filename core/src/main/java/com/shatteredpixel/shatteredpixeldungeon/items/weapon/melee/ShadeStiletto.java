/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 (폭풍의 성 5성)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//그림자 송곳 (5티어 단검, 5성 뽑기 전용 · 폭풍의 성)
//날이 빛을 먹는 검은 송곳. 기본 피해는 조금 낮지만, 영웅을 알아채지 못한 적을 찌르면 피해 1.75배
public class ShadeStiletto extends MeleeWeapon {

	public static final float SNEAK_MULT = 1.75f;

	{
		image = ItemSpriteSheet.SHADE_STILETTO;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 1.2f;

		tier = 5;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return 4 * (tier + 1) + lvl * (tier + 1);
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (defender instanceof Mob && ((Mob) defender).surprisedBy( attacker, true )){
			damage = Math.round( damage * SNEAK_MULT );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xB48CFF, Messages.get( this, "sneak" ) );
				defender.sprite.emitter().burst( ShadowParticle.UP, 6 );
			}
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
