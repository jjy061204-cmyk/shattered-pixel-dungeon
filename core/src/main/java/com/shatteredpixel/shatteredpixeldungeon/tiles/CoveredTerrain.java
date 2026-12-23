/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 큰 그림 뒤의 지형 (12-24, 사용자 제보: 묘비가 큰 소환수의 얼굴을 뚫고 보임)
 *  원작은 동상·묘비·기둥·솟은 풀·벽의 윗부분을 캐릭터들보다 위의 층에 한꺼번에 그림. 한 칸보다 큰 캐릭터가 그 '앞'에 서면
 *  뒤에 있어야 할 윗부분이 얼굴 위에 찍힘 → 큰 그림에 가려지는 칸만 그 층에서 떼어, 캐릭터들 사이에 앞뒤 차례대로 그림
 *  (그 칸보다 뒤에 선 캐릭터는 여전히 가려짐)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.tiles;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.watabou.noosa.Image;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;

public class CoveredTerrain {

	//캐릭터들 사이에 끼워 그리는 지형 한 칸. 아래 끝 = 그 칸의 아래 끝이라 GameScene.sortMobSprites가 저절로 앞뒤를 맞춤
	public static class Piece extends Image {
		public final int layer;
		private int visual;
		private Piece( Object tx, int layer ){
			super( tx );
			this.layer = layer;
		}
	}

	private final DungeonTilemap map;
	private final int layer;
	private volatile HashMap<Integer, Piece> pieces = new HashMap<>();

	//layer: 같은 칸에서 겹칠 때의 차례 (0 솟은 풀, 1 벽 층)
	public CoveredTerrain( DungeonTilemap map, int layer ){
		this.map = map;
		this.layer = layer;
	}

	//이 칸은 원래 층에서 그리지 않음
	public boolean hides( int pos ){
		return pieces.containsKey( pos );
	}

	//한 칸(16)보다 큰 그림만
	public static boolean isBig( Char ch ){
		if (ch == null || ch.sprite == null || !ch.sprite.visible || ch.sprite.parent == null) return false;
		return ch.sprite.bodyHeight() > DungeonTilemap.SIZE + 2 || ch.sprite.bodyWidth() > DungeonTilemap.SIZE + 2;
	}

	private static boolean wall( int c ){
		return c >= 0 && c < Dungeon.level.length() && DungeonTileSheet.wallStitcheable( Dungeon.level.map[c] );
	}

	//큰 그림이 앞에 서서 덮고 있는 칸들
	private static HashSet<Integer> covered(){
		HashSet<Integer> cells = new HashSet<>();
		if (Dungeon.level == null || Dungeon.hero == null) return cells;
		final int w = Dungeon.level.width(), h = Dungeon.level.height(), s = DungeonTilemap.SIZE;
		for (Char ch : Actor.chars()){
			if (!isBig( ch )) continue;
			float left = ch.sprite.bodyLeft() - 3, right = ch.sprite.bodyLeft() + ch.sprite.bodyWidth() + 3;
			//그림의 아래 끝은 칸 아래 끝보다 조금 위 (perspectiveRaise)
			int row = (int) Math.floor( (ch.sprite.y + ch.sprite.height() + 5) / s );
			int top = Math.max( 0, (int) Math.floor( (ch.sprite.bodyTop() - 2) / s ) );
			int x0 = Math.max( 0, (int) Math.floor( left / s ) ), x1 = Math.min( w - 1, (int) Math.floor( right / s ) );
			for (int x = x0; x <= x1; x++){
				//옆으로 길게 이어진 벽(세로 벽)은 그대로 앞에 둠: 벽 속으로 반쯤 가려지는 원작의 모습
				int foot = Math.min( h - 1, row ) * w + x;
				boolean sideWall = wall( foot ) && (row + 1 >= h || wall( foot + w ));
				for (int y = top; y < row && y < h; y++){
					int c = y * w + x;
					if (sideWall && (wall( c ) || wall( c + w ))) continue;
					//나란히 선 풀은 몸 옆을 가리는 게 자연스러움
					if (y == row - 1 && c + w < Dungeon.level.length()
							&& (Dungeon.level.map[c + w] == Terrain.HIGH_GRASS || Dungeon.level.map[c + w] == Terrain.FURROWED_GRASS)) continue;
					cells.add( c );
				}
			}
		}
		return cells;
	}

	//매 화면: 가려지는 칸이 바뀌면 떼어 내거나 돌려놓음
	public void update(){
		HashSet<Integer> now = covered();
		HashMap<Integer, Piece> old = pieces;
		if (now.isEmpty() && old.isEmpty()) return;

		HashMap<Integer, Piece> next = new HashMap<>();
		HashSet<Integer> changed = new HashSet<>();
		boolean added = false;
		for (int c : now){
			int v = map.uncoveredVisual( c );
			if (v < 0) continue;
			Piece p = old.get( c );
			if (p == null || p.parent == null){
				p = new Piece( map.texture(), layer );
				p.visual = -1;
				changed.add( c );
				added = true;
			}
			if (p.visual != v){
				p.visual = v;
				p.frame( map.frameOf( v ) );
				p.scale.set( map.scale.x, map.scale.y );
				p.point( DungeonTilemap.tileToWorld( c ) );
			}
			next.put( c, p );
		}
		for (Map.Entry<Integer, Piece> e : old.entrySet()){
			if (next.get( e.getKey() ) != e.getValue()){
				e.getValue().killAndErase();
				e.getValue().destroy();
				changed.add( e.getKey() );
			}
		}
		if (changed.isEmpty()) return;
		pieces = next;
		for (int c : changed){
			Piece p = next.get( c );
			if (p != null && p.parent == null) GameScene.addTerrainPiece( p );
			map.updateMapCell( c );
		}
		if (added) GameScene.sortMobSprites();
	}
}
