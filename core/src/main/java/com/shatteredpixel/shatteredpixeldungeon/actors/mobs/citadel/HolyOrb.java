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

public class HolyOrb extends Mob implements Champion.Follower {

	{
		spriteClass = CitadelSprites.Orb.class;
		HP = HT = 50;
		defenseSkill = 0;
		EXP = 0;
		maxLvl = -2;
		flying = true;
		state = PASSIVE;

		properties.add( Property.BOSS_MINION );
		properties.add( Property.IMMOVABLE );
		properties.add( Property.INORGANIC );
	}

	@Override
	protected boolean act() {
		for (Mob m : Dungeon.level.mobs){
			if (!(m instanceof Saint) || !m.isAlive()) continue;
			int limit = ((Saint) m).second() ? m.HT / 2 : m.HT;
			int heal = Math.min( 8, limit - m.HP );
			if (heal <= 0) break;
			m.HP += heal;
			if (m.sprite != null && (Dungeon.level.heroFOV[pos] || Dungeon.level.heroFOV[m.pos])){
				m.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				if (sprite != null) GameScene.effect( new Beam.HealthRay( sprite.center(), m.sprite.center() ) );
			}
			break;
		}
		spend( 2 * TICK );
		return true;
	}

	@Override
	public void beckon( int cell ) {}

	@Override
	public void scatter() { die( null ); }
}
