/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 명멸검 (5티어) — 암살자의 칼 + 빛과 어둠의 파편. 칼빛이 꺼질 때 적의 눈에서 사라지고, 켜질 때 기습함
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;

public class FlickerBlade extends AssassinsBlade {

	public static final float TURNS = 3f;

	{
		image = ItemSpriteSheet.FLICKER_BLADE;
		hitSound = Assets.Sounds.HIT_STAB;
		hitSoundPitch = 1f;

		tier = 5;   //암살자의 칼의 셈 그대로: 24 + 강화당 6, 기습할 때는 최댓값 쪽 절반
	}

	@Override
	public String statsInfo() {
		return Messages.get( this, "stats_desc", (int) TURNS );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		if (attacker != Dungeon.hero || !(defender instanceof Mob)) return damage;
		Lost lost = defender.buff( Lost.class );
		if (lost != null){
			//켜짐: 이번 공격은 이미 기습으로 들어갔음
			lost.detach();
			ArmsFX.slash( ArmsFX.FLICKER, attacker.sprite, defender.sprite );
			Sample.INSTANCE.play( Assets.Sounds.ZAP, 0.5f, 1.6f );
		} else if (defender.isAlive()){
			//꺼짐
			Buff.prolong( defender, Lost.class, TURNS );
			if (defender.sprite != null && defender.sprite.visible) defender.sprite.emitter().burst( ShadowParticle.CURSE, 4 );
		}
		return damage;
	}

	//칼빛을 놓친 적인지 (Mob.surprisedBy — 명멸검으로 공격할 때만)
	public static boolean loses( Mob mob ){
		return mob.buff( Lost.class ) != null && Dungeon.hero.belongings.attackingWeapon() instanceof FlickerBlade;
	}

	public static class Lost extends FlavourBuff {

		{
			type = buffType.NEGATIVE;
		}

		@Override
		public int icon() { return BuffIndicator.INVISIBLE; }

		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 0.72f, 0.5f, 1f ); }

		@Override
		public float iconFadePercent() { return Math.max( 0, (TURNS - visualcooldown()) / TURNS ); }
	}
}
