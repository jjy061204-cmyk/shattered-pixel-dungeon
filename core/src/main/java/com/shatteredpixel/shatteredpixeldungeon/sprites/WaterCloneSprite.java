/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 물의 분신 (12-26, 마도사 수류학파): 시전자의 모습 그대로, 물빛으로 일렁임
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.watabou.noosa.Game;

public class WaterCloneSprite extends MirrorSprite {

	public WaterCloneSprite(){
		super();
		water();
	}

	private void water(){
		float w = (float) Math.sin( Game.timeTotal * 3f );
		tint( 0.10f, 0.56f + 0.06f * w, 0.78f + 0.06f * w, 0.62f );
		alpha( 0.86f );
	}

	@Override
	public void updateArmor(){
		updateArmor( Dungeon.hero == null ? 1 : Dungeon.hero.tier() );
	}

	@Override
	public void update(){
		super.update();
		if (flashTime <= 0 && ch != null && ch.isAlive()) water();
	}

	@Override
	public void die(){
		Splash.at( center(), 0x5BC1E3, 14 );
		super.die();
	}

	@Override
	public int blood(){ return 0xFF5BC1E3; }
}
