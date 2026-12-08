/*
 * Shattered Pixel Dungeon 모드: 어나더 마스터 전용 4성 장비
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
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

//행운의 마법 막대 (마스터 전용 4성)
//끝에 작은 슬롯머신 릴 셋이 달린 막대. 쏠 때마다 릴이 돌아 피해가 바뀜:
// 셋이 같으면 잭팟(3배 + 금화), 둘이 같으면 1.5배, 모두 다르면 보통
public class WandOfFortune extends DamageWand {

	{
		image = ItemSpriteSheet.WAND_FORTUNE;
		bones = false;
	}

	public int min( int lvl ){
		return 2 + lvl;
	}

	public int max( int lvl ){
		return 9 + 3 * lvl;
	}

	@Override
	public void onZap( Ballistica bolt ) {
		Char ch = Actor.findChar( bolt.collisionPos );
		if (ch == null){
			Dungeon.level.pressCell( bolt.collisionPos );
			return;
		}
		wandProc( ch, chargesPerCast() );
		int dmg = damageRoll();
		int a = Random.Int( 6 ), b = Random.Int( 6 ), c = Random.Int( 6 );
		boolean seen = ch.sprite != null && ch.sprite.visible;
		if (a == b && b == c){
			dmg *= 3;
			int gold = Random.NormalIntRange( 5, 15 ) * (1 + Dungeon.depth / 5);
			Dungeon.level.drop( new Gold( gold ), ch.pos ).sprite.drop();
			CellEmitter.center( ch.pos ).burst( Speck.factory( Speck.COIN ), 10 );
			if (seen) ch.sprite.showStatus( 0xFFD45A, Messages.get( this, "jackpot" ) );
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.9f );
		} else if (a == b || b == c || a == c){
			dmg = Math.round( dmg * 1.5f );
			if (seen) ch.sprite.showStatus( 0xFFF2A8, Messages.get( this, "pair" ) );
		}
		ch.damage( dmg, this );
		Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1, Random.Float( 0.87f, 1.15f ) );
		if (ch.sprite != null) ch.sprite.burst( 0xFFFFD45A, buffedLvl() / 2 + 2 );
	}

	@Override
	public void fx( Ballistica bolt, Callback callback ) {
		MagicMissile.boltFromChar( curUser.sprite.parent, MagicMissile.LIGHT_MISSILE, curUser.sprite, bolt.collisionPos, callback );
		Sample.INSTANCE.play( Assets.Sounds.ZAP );
	}

	@Override
	public void onHit( MagesStaff staff, Char attacker, Char defender, int damage ) {
		//지팡이에 넣을 수 없는 막대 (마스터 전용)
	}

	@Override
	public int initialCharges() {
		return 3;
	}
}
