/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (스팀펑크 4성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

//황동 리벳 갑옷 (4티어 갑옷, 4성 뽑기 전용 · 스팀펑크)
//맞을 때 25% 확률로 증기를 뿜어 붙어 있는 적을 모두 1칸 밀어냄
public class RivetArmor extends Armor {

	public static final float VENT_CHANCE = 0.25f;

	{
		image = ItemSpriteSheet.RIVET_ARMOR;
		bones = false;
	}

	public RivetArmor() {
		super( 4 );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (Random.Float() < VENT_CHANCE){
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xF0B870, Messages.get( this, "vent" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STEAM ), 10 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GAS, 0.7f, 1.3f );
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( defender.pos + n );
				if (ch == null || ch == defender || ch.alignment == defender.alignment || ch.alignment == Char.Alignment.NEUTRAL) continue;
				Ballistica knock = new Ballistica( ch.pos, ch.pos + n, Ballistica.MAGIC_BOLT );
				if (knock.dist > 0) WandOfBlastWave.throwChar( ch, knock, 1, false, true, this );
			}
		}
		return damage;
	}
}
