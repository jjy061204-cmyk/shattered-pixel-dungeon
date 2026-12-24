/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.utils.Random;
import java.util.ArrayList;

/*
 * 모드: 나락의 마법 막대 — 타락의 마법 막대 + 깊은 암흑의 뿌리 (items/Synthesis)
 *  타락시키는 힘이 더 세고, 버텨 낸 적은 뿌리에 묶이며, 맞은 적 둘레로 약한 디버프가 번짐. 타락한 적은 절반의 빠르기로 스러짐
 */
public class WandOfAbyss extends WandOfCorruption {

	public static final float ROOT = 3f;

	{
		image = ItemSpriteSheet.WAND_ABYSS;
	}

	@Override
	protected float power( int lvl ) {
		return 4 + lvl*0.4f;
	}

	@Override
	protected void onCorrupted( Mob enemy ) {
		Corruption c = enemy.buff( Corruption.class );
		if (c != null) c.deep = true;
	}

	@Override
	public void onZap( Ballistica bolt ) {
		int cell = bolt.collisionPos;
		Char ch = Actor.findChar( cell );
		boolean struck = EastArm.foe( curUser, ch );
		super.onZap( bolt );
		if (!struck) return;

		ArmsFX.cell( ArmsFX.ROOTS, cell );
		if (ch.isAlive() && ch.alignment == Char.Alignment.ENEMY) Buff.prolong( ch, Roots.class, ROOT );
		for (Char c : EastArm.around( curUser, cell )) spread( c );
	}

	//둘레로 번지는 약한 디버프 하나 (이미 걸린 것과 면역인 것은 뺌)
	private void spread( Char ch ){
		ArrayList<Class<? extends FlavourBuff>> list = new ArrayList<>();
		if (free( ch, Weakness.class )) list.add( Weakness.class );
		if (free( ch, Vulnerable.class )) list.add( Vulnerable.class );
		if (free( ch, Cripple.class )) list.add( Cripple.class );
		if (free( ch, Blindness.class )) list.add( Blindness.class );
		if (list.isEmpty()) return;
		Buff.prolong( ch, Random.element( list ), 4 + 1.5f*buffedLvl() );
		ch.sprite.emitter().burst( ShadowParticle.UP, 5 );
	}

	private static boolean free( Char ch, Class<? extends Buff> buff ){
		return ch.buff( buff ) == null && !ch.isImmune( buff );
	}

	@Override
	public void staffFx( MagesStaff.StaffParticle particle ) {
		super.staffFx( particle );
		if (Random.Int( 4 ) == 0) particle.color( 0xE02858 );
	}
}
