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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.PurpleParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import java.util.ArrayList;

/*
 * 모드: 파괴의 마법 막대 — 붕괴의 마법 막대 + 빛과 어둠의 파편 (items/Synthesis)
 *  광선이 세 칸 너비로 굵어져 옆 칸의 적도 절반의 피해를 받고, 휘말린 적은 모두 취약해짐
 */
public class WandOfDestruction extends WandOfDisintegration {

	public static final float VULNERABLE = 4f;

	{
		image = ItemSpriteSheet.WAND_DESTRUCTION;
	}

	@Override
	public int min( int lvl ){
		return 3+lvl;
	}

	@Override
	public int max( int lvl ){
		return 10+4*lvl;
	}

	@Override
	public void onZap( Ballistica beam ) {
		int dist = Math.min( distance(), beam.dist );
		ArrayList<Char> direct = along( curUser, beam, dist ), sides = beside( curUser, beam, dist, direct );
		super.onZap( beam );
		for (Char ch : sides) graze( ch );
		direct.addAll( sides );
		for (Char ch : direct) if (ch.isAlive()) Buff.prolong( ch, Vulnerable.class, VULNERABLE );
	}

	private void graze( Char ch ){
		ch.sprite.centerEmitter().burst( PurpleParticle.BURST, Random.IntRange( 1, 2 ) );
		ch.damage( Math.round( damageRoll()*0.5f ), this );
	}

	//광선에 꿰뚫리는 적
	static ArrayList<Char> along( Char user, Ballistica beam, int dist ){
		ArrayList<Char> list = new ArrayList<>();
		for (int c : beam.subPath( 1, dist )){
			Char ch = Actor.findChar( c );
			if (EastArm.foe( user, ch ) && !list.contains( ch )) list.add( ch );
		}
		return list;
	}

	//광선 바로 옆 칸의 적 (보이지 않는 곳의 적은 건드리지 않음)
	static ArrayList<Char> beside( Char user, Ballistica beam, int dist, ArrayList<Char> direct ){
		ArrayList<Char> list = new ArrayList<>();
		for (int c : beam.subPath( 1, dist )){
			for (int n : PathFinder.NEIGHBOURS4){
				if (c + n < 0 || c + n >= Dungeon.level.length()) continue;
				Char ch = Actor.findChar( c + n );
				if (EastArm.foe( user, ch ) && Dungeon.level.heroFOV[ch.pos] && !direct.contains( ch ) && !list.contains( ch )) list.add( ch );
			}
		}
		return list;
	}

	@Override
	public void fx( Ballistica beam, Callback callback ) {
		int cell = beam.path.get( Math.min( beam.dist, distance() ) );
		curUser.sprite.parent.add( new Beam.RuinRay( curUser.sprite.center(), DungeonTilemap.raisedTileCenterToWorld( cell ) ) );
		Sample.INSTANCE.play( Assets.Sounds.RAY, 1f, 0.7f );
		callback.call();
	}
}
