/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 구의 조각: '뒤집힌 던전'의 마지막 보스 구가 갈라질 때 솟아나는 작은 점액 (뭉친 슬라임 그림을 검게 물들임)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.SlimeSprite;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

public class GooSpawn extends Mob {

	{
		HP = HT = 45;
		defenseSkill = 15;
		EXP = 0;
		maxLvl = -2;

		state = HUNTING;

		properties.add( Property.BOSS_MINION );
		properties.add( Property.DEMONIC );
		properties.add( Property.ACIDIC );
	}

	public static class SpawnSprite extends SlimeSprite {
		public SpawnSprite(){
			super();
			resetColor();
		}
		@Override
		public void resetColor(){
			super.resetColor();
			tint( 0x181818, 0.75f );
		}
		@Override
		public int blood(){
			return 0xFF000000;
		}
	}

	{
		spriteClass = SpawnSprite.class;
	}

	public static void spawnAt( int cell ){
		if (Actor.findChar( cell ) != null){
			for (int n : PathFinder.NEIGHBOURS8){
				if (Dungeon.level.passable[cell + n] && Actor.findChar( cell + n ) == null){
					cell += n;
					break;
				}
			}
		}
		if (Actor.findChar( cell ) != null) return;
		GooSpawn s = new GooSpawn();
		s.pos = cell;
		GameScene.add( s, 1f );
		Dungeon.level.occupyCell( s );
		if (Dungeon.level.heroFOV[cell]) Splash.at( cell, 0x101010, 10 );
	}

	public static int alive(){
		int n = 0;
		for (Mob m : Dungeon.level.mobs) if (m instanceof GooSpawn && m.isAlive()) n++;
		return n;
	}

	@Override
	public int damageRoll(){
		return Random.NormalIntRange( 10, 18 );
	}

	@Override
	public int attackSkill( Char target ){
		return 30;
	}

	@Override
	public int drRoll(){
		return super.drRoll() + Random.NormalIntRange( 0, 4 );
	}

	@Override
	public int attackProc( Char enemy, int damage ){
		damage = super.attackProc( enemy, damage );
		if (Random.Int( 3 ) == 0) Buff.affect( enemy, Ooze.class ).set( Ooze.DURATION );
		return damage;
	}
}
