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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import java.util.ArrayList;

//폭풍 군주의 대검 (5티어 대검, 5성 뽑기 전용 · 폭풍의 성)
//검날의 룬에 번개가 깃듦. 칠 때마다 20% 확률로 벼락: 그 적에게 피해의 50%를 더하고,
//2칸 안의 다른 적 둘에게도 같은 번개가 튐
public class StormlordBlade extends MeleeWeapon {

	public static final float BOLT_CHANCE = 0.20f;

	{
		image = ItemSpriteSheet.STORMLORD_BLADE;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.9f;

		tier = 5;
		bones = false;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		if (damage > 0 && Random.Float() < Gacha.luck( this, BOLT_CHANCE )){
			int extra = Math.max( 1, Math.round( damage * 0.5f ) );
			damage += extra;
			ArrayList<Lightning.Arc> arcs = new ArrayList<>();
			int chained = 0;
			for (Char ch : Actor.chars()){
				if (chained >= 2) break;
				if (ch == defender || !foeOf( attacker, ch )) continue;
				if (Dungeon.level.distance( defender.pos, ch.pos ) > 2) continue;
				if (!Dungeon.level.heroFOV[ ch.pos ] && !Dungeon.level.heroFOV[ defender.pos ]) continue;
				ch.damage( extra, this );
				if (ch.sprite != null) ch.sprite.flash();
				arcs.add( new Lightning.Arc( defender.sprite.center(), ch.sprite.center() ) );
				chained++;
			}
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0x9FC8FF, Messages.get( this, "bolt" ) );
				arcs.add( new Lightning.Arc( defender.sprite.center().offset( 0, -14 ), defender.sprite.center() ) );
				defender.sprite.parent.addToFront( new Lightning( arcs, null ) );
			}
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
		}
		return super.proc( attacker, defender, damage );
	}

	private static boolean foeOf( Char a, Char b ){
		return b != null && b != a && b.isAlive() && b.alignment != a.alignment
				&& b.alignment != Char.Alignment.NEUTRAL;
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
