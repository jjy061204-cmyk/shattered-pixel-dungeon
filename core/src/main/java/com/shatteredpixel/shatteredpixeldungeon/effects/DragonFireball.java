/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡의 불씨탄: 입에서 포물선을 그리며 날아가는 불덩이 (불길 혀가 감싼 흰빛 속 + 꼬리처럼 끌리는 불티)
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
import com.watabou.utils.PointF;

public class DragonFireball extends Group {

	private final PointF from, to;
	private final float dur, arc;
	private final int target;
	private float t = 0;
	private boolean landed = false;
	private final Emitter trail, core;
	private final Emitter smoke;

	private DragonFireball( PointF from, int target, float delay ){
		int w = Dungeon.level.width();
		this.from = from;
		this.target = target;
		to = new PointF( (target % w + 0.5f) * DungeonTilemap.SIZE, (target / w + 0.6f) * DungeonTilemap.SIZE );
		float d = (float) Math.hypot( to.x - from.x, to.y - from.y );
		dur = flightTime( from, target );
		arc = Math.min( 40f, d * 0.25f );
		t = -delay;
		trail = new Emitter();
		trail.autoKill = false;
		add( trail );
		core = new Emitter();
		core.autoKill = false;
		add( core );
		smoke = new Emitter();
		smoke.autoKill = false;
		addToBack( smoke );
		visible = delay <= 0;
	}

	//입에서 target 칸까지 날아가는 시간
	public static float flightTime( PointF from, int target ){
		int w = Dungeon.level.width();
		float tx = (target % w + 0.5f) * DungeonTilemap.SIZE, ty = (target / w + 0.6f) * DungeonTilemap.SIZE;
		return Math.max( 0.25f, (float) Math.hypot( tx - from.x, ty - from.y ) / 260f );
	}

	public static void launch( PointF from, int target, float delay ){
		if (Dungeon.level == null || target < 0 || target >= Dungeon.level.length()) return;
		GameScene.effectGizmo( new DragonFireball( from, target, delay ) );
	}

	@Override
	public void update() {
		super.update();
		t += Game.elapsed;
		if (t < 0) return;
		visible = true;
		float p = Math.min( 1f, t / dur );
		float x = from.x + (to.x - from.x) * p;
		float y = from.y + (to.y - from.y) * p - arc * 4 * p * (1 - p);
		if (!landed){
			trail.pos( x - 3, y - 3, 6, 6 );
			core.pos( x - 2, y - 2, 4, 4 );
			smoke.pos( x - 2, y - 2, 4, 4 );
			//불덩이: 흰빛 심지를 금·주황 불꽃이 감싸고, 뒤로 불똥과 검붉은 연기 꼬리
			if (!trail.on) trail.pour( DragonFlameParticle.FACTORY, 0.01f );
			if (!core.on) core.pour( DragonFlameParticle.SPARK, 0.03f );
			if (!smoke.on) smoke.pour( DragonFlameParticle.SMOKE, 0.05f );
		}
		if (p >= 1f && !landed){
			landed = true;
			trail.on = false;
			core.on = false;
			smoke.on = false;
			DragonFlameBurst.show( target, 5, 6, 1.15f, 0 );
		}
		if (landed && t > dur + 0.9f) killAndErase();
	}
}
