/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 5성 전용 장비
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
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//스페이드 에이스 (5티어 낫, 5성 뽑기 전용)
//죽음을 뜻하는 카드. 치고 나서 체력이 25% 이하로 남는 적(보스·중간 보스 제외)은 30% 확률로 바로 쓰러뜨림.
//기본 최대 피해는 조금 낮음 (27 + 강화당 6)
public class AceOfSpades extends MeleeWeapon {

	public static final float EXECUTE_HP = 0.25f;
	public static final float EXECUTE_CHANCE = 0.30f;

	{
		image = ItemSpriteSheet.ACE_OF_SPADES;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.85f;

		tier = 5;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 4.5f * (tier + 1) ) + lvl * (tier + 1);
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		int left = defender.HP - damage;
		if (defender.isAlive() && left > 0 && left <= Math.round( defender.HT * EXECUTE_HP )
				&& !Char.hasProp( defender, Char.Property.BOSS ) && !Char.hasProp( defender, Char.Property.MINIBOSS )
				&& Random.Float() < Gacha.luck( this, EXECUTE_CHANCE )){
			damage = defender.HP + defender.shielding();
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xB08CFF, Messages.get( this, "execute" ) );
				defender.sprite.emitter().burst( ShadowParticle.UP, 10 );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 0.7f );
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
