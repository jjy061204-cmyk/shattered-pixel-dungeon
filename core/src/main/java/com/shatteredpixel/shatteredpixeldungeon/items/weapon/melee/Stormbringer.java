/*
 * Shattered Pixel Dungeon 모드: 마스터의 6성 전설 장비 (폭풍의 성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

import java.util.ArrayList;

//스톰브링어 (6티어 검, 마스터의 6성 전설 장비 · 폭풍의 성)
//폭풍의 성 꼭대기에 꽂혀 벼락을 불러들이던 흑철 대검.
// - 칠 때마다 25% 확률로 '천뢰': 맞은 적과 2칸 안의 적 모두에게 피해의 60%만큼 번개, 1턴 마비(보스 제외)
// - 천뢰가 아니어도 네 번째 공격마다 반드시 천뢰가 떨어짐
public class Stormbringer extends MeleeWeapon {

	public static final float BOLT_CHANCE = 0.25f;
	public static final float BOLT_RATIO = 0.6f;
	public static final int SURE_EVERY = 4;

	private int sinceBolt = 0;

	{
		image = ItemSpriteSheet.STORMBRINGER;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.8f;

		tier = 6;
		bones = false;
		unique = true;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		sinceBolt++;
		if (damage > 0 && (sinceBolt >= SURE_EVERY || Random.Float() < Gacha.luck( this, BOLT_CHANCE ))){
			sinceBolt = 0;
			int bolt = Math.max( 1, Math.round( damage * BOLT_RATIO ) );
			damage += bolt;
			ArrayList<Lightning.Arc> arcs = new ArrayList<>();
			stun( defender );
			for (Char ch : Actor.chars()){
				if (ch == defender || ch == attacker || !ch.isAlive()) continue;
				if (ch.alignment == attacker.alignment || ch.alignment == Char.Alignment.NEUTRAL) continue;
				if (Dungeon.level.distance( defender.pos, ch.pos ) > 2) continue;
				ch.damage( bolt, this );
				stun( ch );
				if (ch.sprite != null){
					ch.sprite.flash();
					arcs.add( new Lightning.Arc( ch.sprite.center().offset( 0, -16 ), ch.sprite.center() ) );
				}
			}
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0x9FC8FF, Messages.get( this, "bolt" ) );
				arcs.add( new Lightning.Arc( defender.sprite.center().offset( 0, -20 ), defender.sprite.center() ) );
				defender.sprite.parent.addToFront( new Lightning( arcs, null ) );
			}
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 1.2f );
		}
		return super.proc( attacker, defender, damage );
	}

	private static void stun( Char ch ){
		if (ch.isAlive() && !ch.properties().contains( Char.Property.BOSS )
				&& !ch.properties().contains( Char.Property.MINIBOSS )){
			Buff.prolong( ch, Paralysis.class, 1f );
		}
	}

	private static final String SINCE = "since_bolt";

	@Override
	public void storeInBundle( com.watabou.utils.Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( SINCE, sinceBolt );
	}

	@Override
	public void restoreFromBundle( com.watabou.utils.Bundle bundle ) {
		super.restoreFromBundle( bundle );
		sinceBolt = bundle.getInt( SINCE );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.LEGEND_GLOW;
	}
}
