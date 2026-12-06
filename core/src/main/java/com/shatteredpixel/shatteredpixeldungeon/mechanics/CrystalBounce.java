/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 수정 광맥의 벽 기믹 '마법 탄 반사': 볼트형 마법(완드·정령 탄 등)이 수정맥 벽에 닿으면 한 번 튕긴다
 *  - 일반 바위벽에서는 튕기지 않음. 튕긴 탄이 다시 수정벽에 닿아도 또 튕기지는 않음 (한 번)
 *  - 닿은 벽의 면을 보고 가로·세로(모서리면 둘 다) 방향을 뒤집음 → 모서리 너머를 맞힐 수 있음
 *  - 튕긴 탄은 쏜 이를 맞히지 않고 지나감
 *  - 겨눈 칸에서 멈추는 탄(충격파·수혈·부식)은 처음 겨눈 거리만큼만 날아감
 *  - 벽을 뚫는 광선(분해)·부채꼴(화염·재생)·와드 설치는 해당 없음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.mechanics;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PointF;

public class CrystalBounce {

	//수정맥 벽: 수정 광맥 층과 수정 광맥 루트의 DM-300 방에서 수정맥 그림으로 그려지는 벽
	public static boolean isCrystalWall( int cell ){
		Level l = Dungeon.level;
		return l != null && cell >= 0 && cell < l.length()
				&& l.map[cell] == Terrain.WALL_DECO && CrystalVeinLevel.isVein();
	}

	//탄이 막힌 벽 칸 (막히지 않았으면 -1)
	public static int wallOf( Ballistica bolt ){
		if (bolt == null || bolt.dist + 1 >= bolt.path.size()) return -1;
		return bolt.path.get( bolt.dist + 1 );
	}

	/**
	 * bolt가 수정맥 벽에 막혀 멈췄으면 튕겨 나간 둘째 줄기를, 아니면 null을 돌려줌
	 * @param target 처음 겨눈 칸 (탄이 날아가는 방향을 정함)
	 * @param caster 쏜 이 (튕긴 탄이 되돌아와도 맞지 않음)
	 */
	public static Ballistica bounce( Ballistica bolt, int target, Char caster ){
		Level level = Dungeon.level;
		if (bolt == null || level == null || bolt.collisionProperties == null || bolt.sourcePos == null) return null;
		int props = bolt.collisionProperties;
		if ((props & Ballistica.STOP_SOLID) == 0) return null;          //벽을 뚫거나 무시하는 탄

		int p = bolt.collisionPos;
		int wall = wallOf( bolt );
		if (wall < 0 || !isCrystalWall( wall )) return null;
		if (!level.solid[wall] || level.passable[wall]) return null;
		Char at = Actor.findChar( p );
		if (at != null && p != bolt.sourcePos) return null;             //벽보다 먼저 누군가에게 맞음
		if ((props & Ballistica.STOP_TARGET) != 0 && p == target) return null;   //겨눈 칸에서 멈춤

		int w = level.width(), h = level.height();
		int px = p % w, py = p / w;
		int sx = wall % w - px, sy = wall / w - py;

		//닿은 면: 옆으로 닿으면 가로, 위아래로 닿으면 세로를 뒤집음. 대각선으로 닿으면 옆·위아래 칸을 보고 정함
		boolean flipX, flipY;
		if (sy == 0)      { flipX = true;  flipY = false; }
		else if (sx == 0) { flipX = false; flipY = true; }
		else {
			boolean side = level.solid[p + sx];
			boolean vert = level.solid[p + sy * w];
			if (side && !vert)      { flipX = true;  flipY = false; }
			else if (vert && !side) { flipX = false; flipY = true; }
			else                    { flipX = true;  flipY = true; }   //안쪽 모서리·튀어나온 모서리 끝: 왔던 쪽으로
		}

		int ox = bolt.sourcePos % w, oy = bolt.sourcePos / w;
		int tx = target % w, ty = target / w;
		int dx = tx - ox, dy = ty - oy;
		if (dx == 0 && dy == 0) return null;
		if (flipX) dx = -dx;
		if (flipY) dy = -dy;

		//둘째 줄기의 끝: 겨눈 칸에서 멈추는 탄은 남은 거리, 아니면 지도 끝 쪽으로 멀리 (방향만 정함)
		boolean stopTarget = (props & Ballistica.STOP_TARGET) != 0;
		float span = Math.max( Math.abs( dx ), Math.abs( dy ) );
		float len = stopTarget ? Math.max( 1, Math.max( Math.abs( tx - ox ), Math.abs( ty - oy ) ) - bolt.dist ) : Math.max( w, h );
		float s = len / span;
		//지도 테두리 안쪽에 들도록 줄임 (방향만 정하는 점이라 조금 짧아도 탄은 끝까지 날아감)
		if (dx > 0) s = Math.min( s, (w - 2 - px) / (float) dx );
		if (dx < 0) s = Math.min( s, (px - 1) / (float) -dx );
		if (dy > 0) s = Math.min( s, (h - 2 - py) / (float) dy );
		if (dy < 0) s = Math.min( s, (py - 1) / (float) -dy );
		int nx = px + Math.round( dx * s ), ny = py + Math.round( dy * s );
		int to = nx + ny * w;
		if (to == p || !level.insideMap( to )) return null;

		Ballistica leg;
		Ballistica.passThrough = caster;
		try {
			leg = new Ballistica( p, to, props );
		} finally {
			Ballistica.passThrough = null;
		}
		if (leg.collisionPos == null || leg.collisionPos == p) return null;   //곧바로 다른 벽에 막힘
		return leg;
	}

	//탄이 꺾이는 자리: 벽 앞 칸과 수정맥 벽 사이의 벽 면 (첫 줄기는 여기까지 날아가고, 둘째 줄기는 여기서 출발)
	public static PointF facePoint( Ballistica first ){
		int p = first.collisionPos, wall = wallOf( first );
		PointF a = DungeonTilemap.raisedTileCenterToWorld( p );
		if (wall < 0) return a;
		PointF b = DungeonTilemap.raisedTileCenterToWorld( wall );
		return new PointF( (a.x + b.x) / 2f, (a.y + b.y) / 2f );
	}

	//튕기는 순간: 벽 면에서 튕겨 나가는 쪽으로 수정 빛 파편이 튀고 맑게 울림
	public static void flash( Ballistica first, Ballistica second ){
		Level level = Dungeon.level;
		int p = first.collisionPos, wall = wallOf( first );
		if (level == null || wall < 0) return;
		boolean seen = level.heroFOV[p] || (second != null && level.heroFOV[second.collisionPos]);
		if (!seen) return;
		PointF a = DungeonTilemap.raisedTileCenterToWorld( p );
		PointF hit = facePoint( first );
		float dir = (float) Math.atan2( a.y - hit.y, a.x - hit.x );
		if (second != null){
			PointF c = DungeonTilemap.raisedTileCenterToWorld( second.collisionPos );
			dir = (float) Math.atan2( c.y - hit.y, c.x - hit.x );
		}
		Splash.at( hit, dir, 1.1f, 0x66B3FF, 7 );
		Splash.at( hit, dir, 0.7f, 0xE6FBFF, 4 );
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.3f, 1.9f );
		if (level instanceof CrystalVeinLevel && !((CrystalVeinLevel) level).bounceTold){
			((CrystalVeinLevel) level).bounceTold = true;
			GLog.i( Messages.get( CrystalBounce.class, "bounce" ) );
		}
	}
}
