/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (낡은 도서관)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.*;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ThemeFx;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//책갈피 레이피어 (5티어, 5성): 적을 쓰러뜨리면 책갈피를 꽂아 5턴 안의 다음 공격 2배
public class BookmarkRapier extends MeleeWeapon {

	{
		image = ItemSpriteSheet.BOOKMARK_RAPIER;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 1.1f;
		tier = 5;
		bones = false;
	}


	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 뒤튼 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		Bookmark bm = attacker.buff( Bookmark.class );
		if (bm != null){
			bm.detach();
			damage *= 2;
			ThemeFx.say( defender, 0xE0C890, Messages.get( this, "continue" ) );
		}
		if (damage >= defender.HP + defender.shielding()) Buff.prolong( attacker, Bookmark.class, 5f );
		return super.proc( attacker, defender, damage );
	}

	public static class Bookmark extends FlavourBuff {
		{
			type = buffType.POSITIVE;
		}

		@Override
		public int icon() {
			return BuffIndicator.UPGRADE;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 0xE0C890 );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", dispTurns() );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (5f - visualcooldown()) / 5f );
		}
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
