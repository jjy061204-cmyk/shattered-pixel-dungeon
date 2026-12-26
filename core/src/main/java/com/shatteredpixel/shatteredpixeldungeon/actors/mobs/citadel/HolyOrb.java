/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 빛의 구슬: 움직이지도 공격하지도 않지만, 떠 있는 동안 성녀를 치유함
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;
import com.watabou.utils.Bundle;

public class HolyOrb extends Mob implements Champion.Follower {

	{
		spriteClass = CitadelSprites.Orb.class;
		HP = HT = 40;
		defenseSkill = 0;
		EXP = 0;
		maxLvl = -2;
		flying = true;
		state = PASSIVE;

		properties.add( Property.BOSS_MINION );
		properties.add( Property.IMMOVABLE );
		properties.add( Property.INORGANIC );
	}

	private int light = 40;   //남은 빛 (이만큼 치유하면 스스로 꺼짐)

	@Override
	protected boolean act() {
		for (Mob m : Dungeon.level.mobs){
			if (!(m instanceof Saint) || !m.isAlive()) continue;
			int limit = ((Saint) m).second() ? m.HT / 2 : m.HT;
			int heal = Math.min( Math.min( 5, light ), limit - m.HP );
			if (heal <= 0) break;
			m.HP += heal;
			light -= heal;
			if (m.sprite != null && (Dungeon.level.heroFOV[pos] || Dungeon.level.heroFOV[m.pos])){
				m.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				if (sprite != null) GameScene.effect( new Beam.HealthRay( sprite.center(), m.sprite.center() ) );
			}
			break;
		}
		spend( 2 * TICK );
		if (light <= 0) die( null );
		return true;
	}

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "light", light );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		light = b.getInt( "light" );
	}

	@Override
	public void beckon( int cell ) {}

	@Override
	public void scatter() { die( null ); }
}
