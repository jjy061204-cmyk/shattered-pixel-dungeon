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

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;

/*
 * 모드: 프리즘의 마법 막대 — 굴절광의 마법 막대 + 빛과 어둠의 파편 (items/Synthesis)
 *  적에게 맞은 빛이 갈라져 가까운 다른 적들에게 절반의 피해와 같은 효과를 줌
 */
public class WandOfPrism extends WandOfPrismaticLight {

	private static final int RANGE = 5;

	{
		image = ItemSpriteSheet.WAND_PRISM;
	}

	@Override
	public int min( int lvl ){
		return 2+lvl;
	}

	@Override
	public int max( int lvl ){
		return 7+4*lvl;
	}

	public static int splits( int lvl ){
		return 2 + Math.max( 0, lvl )/5;
	}

	@Override
	public void onZap( Ballistica beam ) {
		int cell = beam.collisionPos;
		Char first = Actor.findChar( cell );
		super.onZap( beam );
		if (first == null) return;
		ArrayList<Char> skip = new ArrayList<>();
		skip.add( first );
		for (Char ch : refract( curUser, cell, skip, splits( buffedLvl() ) )) affectTarget( ch, 0.5f );
	}

	//빛이 맞은 칸에서 갈라져 닿는 적들 (가까운 차례, 보이는 적만). 빛줄기도 그림
	static ArrayList<Char> refract( Char user, final int cell, ArrayList<Char> skip, int max ){
		ArrayList<Char> list = new ArrayList<>();
		for (Char ch : Actor.chars()){
			if (skip.contains( ch ) || !EastArm.foe( user, ch ) || !Dungeon.level.heroFOV[ch.pos]
					|| Dungeon.level.distance( cell, ch.pos ) > RANGE) continue;
			int hit = new Ballistica( cell, ch.pos, Ballistica.MAGIC_BOLT ).collisionPos;
			if (hit == ch.pos) list.add( ch );
		}
		Collections.sort( list, new Comparator<Char>() {
			@Override
			public int compare( Char a, Char b ) {
				return Float.compare( Dungeon.level.trueDistance( cell, a.pos ), Dungeon.level.trueDistance( cell, b.pos ) );
			}
		} );
		while (list.size() > max) list.remove( list.size()-1 );
		for (Char ch : list){
			user.sprite.parent.add( new Beam.LightRay( DungeonTilemap.raisedTileCenterToWorld( cell ), DungeonTilemap.raisedTileCenterToWorld( ch.pos ) ) );
		}
		return list;
	}
}
