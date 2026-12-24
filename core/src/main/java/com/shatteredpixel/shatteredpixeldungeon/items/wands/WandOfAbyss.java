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
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.Camera;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import java.util.ArrayList;

/*
 * 모드: 나락의 마법 막대 — 타락의 마법 막대 + 깊은 암흑의 뿌리 (items/Synthesis)
 *  떨어진 자리에서 폭발해 그 칸과 둘레 여덟 칸의 적 모두에게 타락의 판정을 똑같이 함 (피해는 없음, 빈 칸에 쏴도 폭발).
 *  타락시키는 힘이 더 세고, 버텨 낸 적은 뿌리에 묶이며, 타락한 적은 절반의 빠르기로 스러짐
 */
public class WandOfAbyss extends WandOfCorruption {

	public static final float ROOT = 3f;

	{
		image = ItemSpriteSheet.WAND_ABYSS;

		//겨눈 칸에서 멈춰 폭발함 (빈 칸을 겨눠 여럿을 한꺼번에 휘말리게 할 수 있음)
		collisionProperties = Ballistica.PROJECTILE;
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

		ArmsFX.cell( ArmsFX.ABYSS, cell );
		for (int i : PathFinder.NEIGHBOURS9){
			int c = cell + i;
			if (c >= 0 && c < Dungeon.level.length() && !Dungeon.level.solid[c] && Dungeon.level.heroFOV[c]){
				CellEmitter.get( c ).burst( ShadowParticle.UP, 4 );
			}
		}
		Camera.main.shake( 1, 0.2f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 0.7f );

		//맞은 칸에 있는 것은 타락의 마법 막대처럼 가리지 않고, 둘레는 적에게만
		ArrayList<Char> hit = EastArm.around( curUser, cell );
		Char main = Actor.findChar( cell );
		if (main instanceof Mob) hit.add( 0, main );
		else if (main == null) Dungeon.level.pressCell( cell );

		for (Char ch : hit){
			if (!(ch instanceof Mob) || !ch.isAlive()) continue;
			corrupt( (Mob) ch );
			if (ch.isAlive() && ch.alignment == Char.Alignment.ENEMY) Buff.prolong( ch, Roots.class, ROOT );
			wandProc( ch, chargesPerCast() );
		}
	}

	@Override
	public void staffFx( MagesStaff.StaffParticle particle ) {
		super.staffFx( particle );
		if (Random.Int( 4 ) == 0) particle.color( 0xE02858 );
	}
}
