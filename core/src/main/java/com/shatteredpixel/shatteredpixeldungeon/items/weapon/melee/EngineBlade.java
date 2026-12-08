/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (스팀펑크 5성)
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
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//엔진 대검 (5티어 대검, 5성 뽑기 전용 · 스팀펑크)
//손잡이의 엔진이 돌며 날의 톱니 사슬이 빨라짐. 같은 적을 연달아 칠수록 피해 +15%씩 (최대 +60%)
public class EngineBlade extends MeleeWeapon {

	public static final float STEP = 0.15f;
	public static final int MAX_STEPS = 4;

	{
		image = ItemSpriteSheet.ENGINE_BLADE;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.85f;

		tier = 5;
		bones = false;
	}

	private int lastTarget = -1;
	private int revs = 0;

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (defender.id() == lastTarget){
			revs = Math.min( MAX_STEPS, revs + 1 );
		} else {
			lastTarget = defender.id();
			revs = 0;
		}
		if (revs > 0){
			damage = Math.round( damage * (1f + STEP * revs) );
			if (attacker.sprite != null && attacker.sprite.visible){
				attacker.sprite.showStatus( 0xF0B870, Messages.get( this, "rev", Math.round( STEP * revs * 100 ) ) );
			}
		}
		updateQuickslot();
		return super.proc( attacker, defender, damage );
	}

	@Override
	public String status() {
		if (isEquipped( Dungeon.hero ) && revs > 0){
			return "+" + Math.round( STEP * revs * 100 ) + "%";
		}
		return super.status();
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}

	private static final String TARGET = "engine_target";
	private static final String REVS = "engine_revs";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( TARGET, lastTarget );
		bundle.put( REVS, revs );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		lastTarget = bundle.contains( TARGET ) ? bundle.getInt( TARGET ) : -1;
		revs = bundle.getInt( REVS );
	}
}
