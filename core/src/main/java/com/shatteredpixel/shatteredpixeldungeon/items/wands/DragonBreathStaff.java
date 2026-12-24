/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용 숨결의 지팡이 (화염 폭발의 마법 막대 + 용의 뿔): 더 멀리, 더 넓게, 더 뜨겁게 뿜는 용의 숨결
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonBreathJet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

public class DragonBreathStaff extends WandOfFireblast {

	{
		image = ItemSpriteSheet.DRAGON_BREATH_STAFF;
	}

	//화염 폭발보다 최소 +1/충전, 최대 1.5배
	@Override
	public int min( int lvl ){
		return (2+lvl) * chargesPerCast();
	}

	@Override
	public int max( int lvl ){
		return max( lvl, chargesPerCast() );
	}

	private static int max( int lvl, int charges ){
		switch (charges){
			case 1: default:
				return 3 + 3*lvl;
			case 2:
				return 2*(6 + 3*lvl);
			case 3:
				return 3*(9 + 3*lvl);
		}
	}

	@Override
	public void fx( Ballistica bolt, Callback callback ) {
		//7/9/11칸 (화염 폭발은 5/7/9), 70/90/110도 (50/70/90)
		cone = new ConeAOE( bolt,
				5 + 2*chargesPerCast(),
				50 + 20*chargesPerCast(),
				Ballistica.STOP_TARGET | Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );

		Ballistica longest = null;
		int[] cells = new int[cone.cells.size()];
		int n = 0;
		for (int c : cone.cells) cells[n++] = c;
		for (Ballistica ray : cone.outerRays) if (longest == null || ray.dist > longest.dist) longest = ray;

		//고룡의 숨결과 같은 불줄기. 앞서가는 작은 불길로 때를 맞춤
		DragonBreathJet.fire( curUser.sprite.center(), cells, 0.35f, 170f, true );
		MagicMissile.boltFromChar( curUser.sprite.parent,
				MagicMissile.FIRE_CONE,
				curUser.sprite,
				longest.path.get( longest.dist/2 ),
				callback );
		Sample.INSTANCE.play( Assets.Sounds.ZAP, 1f, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
	}

	@Override
	public String upgradeStat1( int level ) {
		return (2+level) + "-" + max( level, 1 );
	}

	@Override
	public String upgradeStat2( int level ) {
		return 2*(2+level) + "-" + max( level, 2 );
	}

	@Override
	public String upgradeStat3( int level ) {
		return 3*(2+level) + "-" + max( level, 3 );
	}

	@Override
	public void staffFx( MagesStaff.StaffParticle particle ) {
		super.staffFx( particle );
		particle.color( Random.Int( 3 ) == 0 ? 0xFFD060 : 0xE0341C );
	}
}
