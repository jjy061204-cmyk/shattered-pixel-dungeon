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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//폭풍 방벽 (5티어 큰 방패, 5성 뽑기 전용 · 폭풍의 성)
//들고 있으면 방어 +6(강화당 +2). 방패로 치면 25% 확률로 감전시켜 1턴 마비 (보스는 제외)
public class StormAegis extends MeleeWeapon {

	public static final float SHOCK_CHANCE = 0.25f;

	{
		image = ItemSpriteSheet.STORM_AEGIS;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1f;

		tier = 5;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 3f * (tier + 1) ) + lvl * (tier - 1);
	}

	@Override
	public int defenseFactor( Char owner ) {
		return DRMax();
	}

	public int DRMax(){
		return DRMax( buffedLvl() );
	}

	public int DRMax( int lvl ){
		return 6 + 2 * lvl;
	}

	@Override
	public String statsInfo() {
		if (isIdentified()){
			return Messages.get( this, masterForged ? "master_stats" : "stats_desc", DRMax() );
		} else {
			return Messages.get( this, "typical_stats_desc", DRMax( 0 ) );
		}
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (Random.Float() < Gacha.luck( this, SHOCK_CHANCE ) && !defender.properties().contains( Char.Property.BOSS )){
			Buff.prolong( defender, Paralysis.class, 1f );
			if (defender.sprite != null && attacker.sprite != null && defender.sprite.visible){
				defender.sprite.parent.addToFront( new Lightning( attacker.sprite.center(), defender.sprite.center(), null ) );
				defender.sprite.showStatus( 0x9FC8FF, Messages.get( this, "shock" ) );
			}
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.7f, 1.2f );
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
