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
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.CrystalBounce;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;

/*
 * 모드: 프리즘의 마법 막대 — 굴절광의 마법 막대 + 빛과 어둠의 파편 (items/Synthesis)
 *  적에게 맞은 빛이 갈라져 가까운 다른 적들에게 절반의 피해와 같은 효과를 줌
 */
public class WandOfPrism extends WandOfPrismaticLight {

	private static final int RANGE = 5;
	private static final float WIDE = 1.9f, SPLIT_WIDE = 1.3f;      //굴절광보다 굵은 빛줄기 (12-28, 사용자 요청)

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
		for (Char ch : refract( curUser, cell, skip, splits( buffedLvl() ), SPLIT_WIDE )) affectTarget( ch, 0.5f );
	}

	@Override
	public void fx( Ballistica beam, Callback callback ) {
		ray( curUser.sprite.center(), DungeonTilemap.raisedTileCenterToWorld( beam.collisionPos ) );
		Sample.INSTANCE.play( Assets.Sounds.RAY );
		callback.call();
	}

	@Override
	public void fxToWall( Ballistica beam, Callback callback ) {
		affectMap( beam, beam.dist );
		ray( curUser.sprite.center(), CrystalBounce.facePoint( beam ) );
		Sample.INSTANCE.play( Assets.Sounds.RAY );
		callback.call();
	}

	@Override
	public void fxBounce( PointF from, Ballistica beam, Callback callback ) {
		ray( from, DungeonTilemap.raisedTileCenterToWorld( beam.collisionPos ) );
		callback.call();
	}

	private static void ray( PointF from, PointF to ){
		curUser.sprite.parent.add( new Beam.PrismRay( from, to, WIDE ) );
	}

	//빛이 맞은 칸에서 갈라져 닿는 적들 (가까운 차례, 보이는 적만). 빛줄기도 그림
	// wide: 갈라진 빛줄기의 굵기 (0이면 굴절광과 같은 가는 빛)
	static ArrayList<Char> refract( Char user, final int cell, ArrayList<Char> skip, int max, float wide ){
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
			PointF a = DungeonTilemap.raisedTileCenterToWorld( cell ), b = DungeonTilemap.raisedTileCenterToWorld( ch.pos );
			user.sprite.parent.add( wide > 0 ? new Beam.PrismRay( a, b, wide ) : new Beam.LightRay( a, b ) );
		}
		return list;
	}
}
