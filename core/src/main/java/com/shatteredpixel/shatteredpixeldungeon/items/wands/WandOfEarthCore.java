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

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CoreGuardianSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.Camera;
import com.watabou.utils.Random;
import java.util.ArrayList;

/*
 * 모드: 대지의 핵을 품은 대지의 마법 막대 — 대지의 마법 막대 + 대지의 핵 (items/Synthesis)
 *  이름은 원래 막대와 같고, 겉모습과 이름 빛깔로 구별함
 *  적을 맞힌 자리에서 지진이 일어나 둘레 적에게 절반의 피해, 휘말린 적은 모두 불구. 수호자는 체력 1.5배에 더 세게 때림
 */
public class WandOfEarthCore extends WandOfLivingEarth {

	public static final float CRIPPLE = 3f;

	{
		image = ItemSpriteSheet.WAND_EARTH_CORE;
	}

	@Override
	public int nameColor() {
		return 0xFF9A3C;
	}

	@Override
	public int min( int lvl ) {
		return 5;
	}

	@Override
	public int max( int lvl ) {
		return 8 + 3*lvl;
	}

	@Override
	public void onZap( Ballistica bolt ) {
		int cell = bolt.collisionPos;
		Char ch = Actor.findChar( cell );
		boolean struck = EastArm.foe( curUser, ch );
		super.onZap( bolt );
		if (!struck) return;

		ArmsFX.cell( ArmsFX.QUAKE, cell );
		Camera.main.shake( 1, 0.25f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 1.1f );
		ArrayList<Char> near = EastArm.around( curUser, cell );
		for (Char c : near){
			c.sprite.centerEmitter().burst( MagicMissile.EarthParticle.BURST, 5 );
			c.damage( Math.round( damageRoll()*0.5f ), this );
		}
		near.add( ch );
		for (Char c : near) if (c.isAlive()) Buff.prolong( c, Cripple.class, CRIPPLE );
	}

	@Override
	protected EarthGuardian newGuardian() {
		return new CoreGuardian();
	}

	@Override
	public String upgradeStat2( int level ) {
		return Integer.toString( 24 + 12*level );
	}

	@Override
	public void staffFx( MagesStaff.StaffParticle particle ) {
		super.staffFx( particle );
		if (Random.Int( 3 ) == 0) particle.color( 0xFF9830 );
	}

	public static class CoreGuardian extends EarthGuardian {

		{
			spriteClass = CoreGuardianSprite.class;
		}

		@Override
		protected int maxHP( int lvl ) {
			return 24 + 12*lvl;
		}

		@Override
		public int damageRoll() {
			return Random.NormalIntRange( 4, 6 + Dungeon.scalingDepth()*3/4 );
		}
	}
}
