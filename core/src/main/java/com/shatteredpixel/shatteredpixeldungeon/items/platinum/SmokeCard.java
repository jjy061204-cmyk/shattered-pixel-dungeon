/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;

//연막 카드: 던지면 떨어진 곳에서 터져 둘레 1칸 적을 6턴 실명시키고 영웅을 잊게 함
public class SmokeCard extends Item {

	{
		image = ItemSpriteSheet.SMOKE_CARD;
		stackable = true;
		defaultAction = AC_THROW;
		bones = false;
	}

	@Override
	protected void onThrow( int cell ) {
		Sample.INSTANCE.play( Assets.Sounds.PUFF );
		CellEmitter.get( cell ).burst( Speck.factory( Speck.SMOKE ), 12 );
		for (int o : PathFinder.NEIGHBOURS9){
			int c = cell + o;
			if (c < 0 || c >= Dungeon.level.length()) continue;
			if (o != 0) CellEmitter.get( c ).burst( Speck.factory( Speck.SMOKE ), 4 );
			Char ch = Actor.findChar( c );
			if (ch != null && ch.alignment == Char.Alignment.ENEMY){
				Buff.prolong( ch, Blindness.class, 6f );
				if (ch instanceof Mob && ((Mob) ch).state == ((Mob) ch).HUNTING){
					((Mob) ch).state = ((Mob) ch).WANDERING;
				}
			}
		}
		//카드는 연기와 함께 사라짐
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 20 * quantity; }
}
