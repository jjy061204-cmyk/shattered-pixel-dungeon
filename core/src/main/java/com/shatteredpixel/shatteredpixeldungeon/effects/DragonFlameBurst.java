/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡의 불길이 한 칸에서 확 타오름: 불길 혀 여러 가닥 + 큰 불티 + 튀는 불똥
 *  불꽃 혀·불씨탄·브레스·근접 공격의 화염 피해가 이걸로 칸을 태움
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.DragonFlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Random;

public class DragonFlameBurst extends Group {

	private final float cx, cy;
	private final int tongues, sparks;
	private final float scl;
	private float delay, t = 0;
	private boolean fired = false;
	private final Emitter glow;

	private DragonFlameBurst( int cell, int tongues, int sparks, float scl, float delay ){
		int w = Dungeon.level.width();
		cx = (cell % w + 0.5f) * DungeonTilemap.SIZE;
		cy = (cell / w + 0.85f) * DungeonTilemap.SIZE;
		this.tongues = tongues;
		this.sparks = sparks;
		this.scl = scl;
		this.delay = delay;
		glow = new Emitter();
		glow.pos( cx - 6, cy - 10, 12, 8 );
		glow.autoKill = false;
		add( glow );
	}

	//크게 (불꽃 혀·불씨탄·브레스가 닿은 칸)
	public static void show( int cell, float delay ){
		show( cell, 4, 4, 1f, delay );
	}

	//작게 (근접 공격에 묻어나는 불길)
	public static void small( int cell, float delay ){
		show( cell, 2, 3, 0.75f, delay );
	}

	public static void show( int cell, int tongues, int sparks, float scl, float delay ){
		if (Dungeon.level == null || cell < 0 || cell >= Dungeon.level.length() || !Dungeon.level.heroFOV[cell]) return;
		GameScene.effectGizmo( new DragonFlameBurst( cell, tongues, sparks, scl, delay ) );
	}

	@Override
	public void update() {
		super.update();
		t += Game.elapsed;
		if (!fired && t >= delay){
			fired = true;
			for (int i = 0; i < tongues; i++){
				DragonFlameTongue tg = (DragonFlameTongue) recycle( DragonFlameTongue.class );
				tg.reset( cx + Random.Float( -6, 6 ), cy + Random.Float( -2, 3 ), i * Random.Float( 0.03f, 0.07f ),
						scl * Random.Float( 0.85f, 1.25f ) );
			}
			glow.burst( DragonFlameParticle.FACTORY, 3 + tongues );
			if (sparks > 0){
				Emitter sp = new Emitter();
				sp.pos( cx - 4, cy - 8, 8, 6 );
				add( sp );
				sp.burst( DragonFlameParticle.SPARK, sparks );
			}
		}
		if (t > delay + 1.3f) killAndErase();
	}
}
