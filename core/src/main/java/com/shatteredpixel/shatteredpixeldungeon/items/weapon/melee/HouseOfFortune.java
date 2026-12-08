/*
 * Shattered Pixel Dungeon 모드: 마스터의 6성 전설 장비 (로열 카지노)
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
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

//하우스 오브 포춘 (6티어 대검, 마스터의 6성 전설 장비 · 로열 카지노)
//카지노의 주인이 들던 왕관 대검. 날밑이 룰렛 바퀴, 칼날에 일곱 개의 칩 홈이 파여 있음.
// - 맞힐 때마다 칩 홈이 하나씩 빛남. 일곱 개가 다 차면 다음 공격이 '하우스의 승리':
//   피해 3배, 둘레 적 모두에게 그 피해의 절반, 금화가 쏟아짐
// - 이 검으로 쓰러뜨린 적은 칩 계산에 두 배로 셈 (딜러의 갈퀴처럼)
public class HouseOfFortune extends MeleeWeapon {

	public static final int CHIPS = 7;
	public static final float WIN_MULT = 3f;
	public static final float SPLASH = 0.5f;

	private int chips = 0;

	{
		image = ItemSpriteSheet.HOUSE_OF_FORTUNE;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 0.85f;

		tier = 6;
		bones = false;
		unique = true;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		boolean seen = defender.sprite != null && defender.sprite.visible;
		if (chips >= CHIPS){
			chips = 0;
			damage = Math.round( damage * WIN_MULT );
			int splash = Math.max( 1, Math.round( damage * SPLASH ) );
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( defender.pos + n );
				if (ch == null || ch == attacker || !ch.isAlive() || ch.alignment == attacker.alignment
						|| ch.alignment == Char.Alignment.NEUTRAL) continue;
				ch.damage( splash, this );
				if (ch.sprite != null) ch.sprite.flash();
			}
			int gold = Random.NormalIntRange( 15, 40 ) * (1 + Dungeon.depth / 5);
			Dungeon.level.drop( new Gold( gold ), defender.pos ).sprite.drop();
			if (seen){
				defender.sprite.showStatus( 0xFF6AD8, Messages.get( this, "house_wins" ) );
				CellEmitter.center( defender.pos ).burst( Speck.factory( Speck.COIN ), 20 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.8f );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
		} else {
			chips++;
			if (chips == CHIPS && attacker.sprite != null && attacker.sprite.visible){
				attacker.sprite.showStatus( 0xFFD45A, Messages.get( this, "all_in" ) );
				Sample.INSTANCE.play( Assets.Sounds.CHARMS, 0.7f, 1.2f );
			}
		}
		updateQuickslot();
		return super.proc( attacker, defender, damage );
	}

	@Override
	public String status() {
		return chips + "/" + CHIPS;
	}

	@Override
	public String desc() {
		return masterNote( Messages.get( this, "desc" ) ) + "\n\n" + Messages.get( this, "chips", chips, CHIPS );
	}

	private static final String CHIPS_KEY = "house_chips";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( CHIPS_KEY, chips );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		chips = bundle.getInt( CHIPS_KEY );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.LEGEND_GLOW;
	}
}
