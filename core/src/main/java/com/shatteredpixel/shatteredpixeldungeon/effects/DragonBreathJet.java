/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡의 불줄기: 입에서 겨눈 칸들로 큰 불티가 줄기째 뿜어져 날아감 (브레스 한 갈래·불꽃 혀)
 *  날아간 끝 칸에서는 DragonFlameBurst 로 불길이 피어남 (거리만큼 늦게)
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
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class DragonBreathJet extends Emitter {

	//불줄기 빠르기 (월드 좌표/초)
	private static final float SPEED = 240f;

	private final ArrayList<PointF> targets = new ArrayList<>();
	private final PointF from;

	private DragonBreathJet( PointF from, int[] cells ){
		this.from = from;
		int w = Dungeon.level.width();
		for (int c : cells){
			if (c < 0 || c >= Dungeon.level.length()) continue;
			targets.add( new PointF( (c % w + 0.5f) * DungeonTilemap.SIZE, (c / w + 0.5f) * DungeonTilemap.SIZE ) );
		}
		pos( from.x - 2, from.y - 2, 4, 4 );
	}

	//입(from, 월드 좌표)에서 cells 로 duration 동안 뿜음. density: 초당 불티 수
	public static void fire( PointF from, int[] cells, float duration, float density, boolean bursts ){
		if (Dungeon.level == null || cells.length == 0) return;
		boolean any = false;
		for (int c : cells) if (c >= 0 && c < Dungeon.level.length() && Dungeon.level.heroFOV[c]) { any = true; break; }
		if (!any) return;
		DragonBreathJet j = new DragonBreathJet( from, cells );
		if (j.targets.isEmpty()) return;
		GameScene.effectGizmo( j );
		j.start( JET, 1f / density, Math.max( 1, Math.round( duration * density ) ) );
		if (bursts){
			//갈래가 넓으면 칸마다 불길 가닥을 줄여 그림 수를 맞춤
			int tongues = cells.length > 40 ? 2 : 3;
			for (int c : cells){
				float d = (float) Math.hypot( (c % Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE - from.x,
						(c / Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE - from.y );
				DragonFlameBurst.show( c, tongues, cells.length > 40 ? 1 : 2, 1f, d / SPEED + Random.Float( 0.05f, 0.2f ) );
			}
		}
	}

	private static final Factory JET = new Factory() {
		@Override
		public void emit( Emitter emitter, int index, float x, float y ) {
			DragonBreathJet j = (DragonBreathJet) emitter;
			PointF t = j.targets.get( Random.Int( j.targets.size() ) );
			float dx = t.x + Random.Float( -6, 6 ) - x, dy = t.y + Random.Float( -6, 6 ) - y;
			float d = Math.max( 1f, (float) Math.hypot( dx, dy ) );
			float sp = SPEED * Random.Float( 0.85f, 1.15f );
			((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetJet( x, y, dx / d * sp, dy / d * sp, d / sp * 1.15f );
			//불줄기 둘레로 튀는 불똥과 피어오르는 검붉은 연기 (원작식 네모 입자)
			if (Random.Int( 3 ) == 0){
				float k = Random.Float( 0.2f, 0.9f );
				((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetSpark( x + dx * k, y + dy * k );
			}
			if (Random.Int( 7 ) == 0){
				float k = Random.Float( 0.4f, 1f );
				((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetSmoke( x + dx * k, y + dy * k - 4 );
			}
		}
		@Override
		public boolean lightMode() {
			return true;
		}
	};
}
