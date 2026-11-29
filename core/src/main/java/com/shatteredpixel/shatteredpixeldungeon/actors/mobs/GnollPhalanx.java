/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 놀 대족장의 창병 방진: 투기장을 한 줄로 가로질러 전진하는 놀 창병
 *  - 스스로 공격하지 않고, 대족장의 명령(전투 시계)에 맞춰 한 줄씩 나아감
 *  - 앞을 막은 이는 밀어내며 창으로 찌르고, 더 밀 곳이 없으면 짓누름
 *  - 쓰러뜨리면 그 자리가 틈이 됨
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.sprites.GnollGuardSprite;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class GnollPhalanx extends Mob {

	{
		spriteClass = GnollGuardSprite.class;

		HP = HT = Dungeon.isChallenged( Challenges.STRONGER_BOSSES ) ? 45 : 30;
		defenseSkill = 8;

		EXP = 0;
		maxLvl = -2;

		properties.add( Property.BOSS_MINION );
		properties.add( Property.IMMOVABLE );

		state = PASSIVE;
	}

	//몇 번째 방진인지 (대족장이 줄을 움직일 때 씀)
	public int wall = 0;

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 4 );
	}

	@Override
	protected boolean act() {
		//스스로는 움직이지도 공격하지도 않음: 대족장의 명령에 따라 한 줄씩 전진
		spend( TICK );
		return true;
	}

	@Override
	protected boolean getCloser( int target ) {
		return false;
	}

	@Override
	protected boolean getFurther( int target ) {
		return false;
	}

	public void disperse(){
		if (sprite != null && Dungeon.level.heroFOV[pos]){
			CellEmitter.get( pos ).burst( Speck.factory( Speck.DUST ), 6 );
		}
		destroy();
		if (sprite != null) sprite.killAndErase();
	}

	{
		immunities.add( Sleep.class );
		immunities.add( Paralysis.class );
		immunities.add( Terror.class );
		immunities.add( Charm.class );
		immunities.add( Amok.class );
	}

	private static final String WALL = "wall";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( WALL, wall );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		wall = bundle.getInt( WALL );
	}
}
