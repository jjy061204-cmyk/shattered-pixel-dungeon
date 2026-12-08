/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 5성 전용 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;

//포커 페이스 (5티어 갑옷, 5성 뽑기 전용)
//속을 읽을 수 없는 가면을 단 도박사의 외투. 회피 +20%.
//적의 공격을 피하면 '블러프'가 쌓여 다음 공격의 피해가 50% 늘어남 (한 번, 겹치지 않음)
public class PokerFace extends Armor {

	public static final float EVASION_MULT = 1.2f;
	public static final float BLUFF_MULT = 1.5f;

	{
		image = ItemSpriteSheet.POKER_FACE;
		bones = false;
	}

	public PokerFace() {
		super( 5 );
	}

	@Override
	public float evasionFactor( Char owner, float evasion ) {
		return super.evasionFactor( owner, evasion ) * EVASION_MULT;
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		if (masterForged) damage = ParallelGear.onDefend( this, attacker, defender, damage );
		return damage;
	}

	private static boolean worn( Hero hero ){
		return hero != null && hero.belongings.armor() instanceof PokerFace;
	}

	//영웅이 공격을 피했을 때 (Char.attack)
	public static void onHeroDodged( Hero hero ){
		if (!worn( hero ) || hero.buff( Bluff.class ) != null) return;
		//평행세계의 철가면은 맞을 때 블러프가 생김
		if (hero.belongings.armor().masterForged) return;
		Buff.affect( hero, Bluff.class );
		if (hero.sprite != null) hero.sprite.showStatus( 0xFFD45A, Messages.get( PokerFace.class, "bluff" ) );
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 0.6f, 1.4f );
	}

	//영웅이 공격할 때 (Hero.attackProc): 블러프를 쓰고 피해 1.5배
	public static int onHeroAttack( Hero hero, Char enemy, int damage ){
		Bluff b = hero.buff( Bluff.class );
		if (b == null) return damage;
		b.detach();
		if (enemy.sprite != null && enemy.sprite.visible){
			enemy.sprite.showStatus( 0xFFD45A, Messages.get( PokerFace.class, "call" ) );
		}
		return Math.round( damage * BLUFF_MULT );
	}

	public static class Bluff extends Buff {

		{
			type = buffType.POSITIVE;
		}

		@Override
		public int icon() {
			return BuffIndicator.DISGUISE;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 0xFFD45A );
		}
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
