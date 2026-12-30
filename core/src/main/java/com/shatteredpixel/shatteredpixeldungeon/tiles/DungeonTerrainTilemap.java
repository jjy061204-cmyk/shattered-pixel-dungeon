/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.tiles;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.levels.MiningLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.watabou.noosa.Image;
import com.watabou.utils.PathFinder;

public class DungeonTerrainTilemap extends DungeonTilemap {

	static DungeonTerrainTilemap instance;

	//모드: 흡혈귀의 성 시트는 카펫 가장자리에 테두리를 그림
	private final boolean carpetEdges;

	public DungeonTerrainTilemap(){
		super(Dungeon.level.tilesTex());
		carpetEdges = Assets.Environment.TILES_VAMPIRE_CASTLE.equals( Dungeon.level.tilesTex() );

		map( Dungeon.level.map, Dungeon.level.width() );

		instance = this;
	}

	@Override
	protected int getTileVisual(int pos, int tile, boolean flat) {
		//모드: 수정 광맥에서 수정맥 벽·이음 벽·수정 기둥에 닿은 바닥은 그쪽 가장자리부터 수정이 번진 바닥
		//  (숨은 함정·함정 칸도 같은 그림이어야 숨은 함정이 드러나지 않음)
		if ((tile == Terrain.EMPTY || tile == Terrain.SECRET_TRAP || tile == Terrain.TRAP || tile == Terrain.INACTIVE_TRAP)
				&& com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.isVein()) {
			int f = com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.floorFringe( pos, map, mapWidth );
			if (f != -1) return f;
		}
		int visual = DungeonTileSheet.directVisuals.get(tile, -1);
		if (visual != -1 && carpetEdges && !flat && tile == Terrain.EMPTY_SP) {
			int edge = carpetEdge( pos );
			if (edge != -1) return edge;
		}
		if (visual != -1) {
			if (visual == DungeonTileSheet.FLOOR_DECO && Dungeon.level instanceof MiningLevel) {
				for (int i : PathFinder.NEIGHBOURS4) {
					if (map[pos + i] == Terrain.MINE_BOULDER) {
						visual = DungeonTileSheet.MINE_FLOOR_DECO_HEAVY;
						break;
					}
				}
			}
			return DungeonTileSheet.getVisualWithAlts(visual, pos);
		}

		if (tile == Terrain.WATER) {
			return DungeonTileSheet.stitchWaterTile(
					map[pos + PathFinder.CIRCLE4[0]],
					map[pos + PathFinder.CIRCLE4[1]],
					map[pos + PathFinder.CIRCLE4[2]],
					map[pos + PathFinder.CIRCLE4[3]]
			);

		} else if (tile == Terrain.CHASM) {
			return DungeonTileSheet.stitchChasmTile( pos > mapWidth ? map[pos - mapWidth] : -1);
		}

		//모드: 놀 제국 천막 (긴 풀 칸이지만 따로 그림)
		if (tile == Terrain.HIGH_GRASS && com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpire.isTent(pos)){
			return DungeonTileSheet.getVisualWithAlts(flat ? DungeonTileSheet.FLAT_MINE_BOULDER : DungeonTileSheet.RAISED_MINE_BOULDER, pos);
		}

		if (!flat) {
			if ((DungeonTileSheet.doorTile(tile))) {
				return DungeonTileSheet.getRaisedDoorTile(tile, map[pos - mapWidth]);
			} else if (DungeonTileSheet.wallStitcheable(tile)){
				return DungeonTileSheet.getRaisedWallTile(
						tile,
						pos,
						(pos+1) % mapWidth != 0 ?   map[pos + 1] : -1,
						pos + mapWidth < size ?     map[pos + mapWidth] : -1,
						pos % mapWidth != 0 ?       map[pos - 1] : -1
						);
			} else if (tile == Terrain.STATUE) {
				return DungeonTileSheet.RAISED_STATUE;
			} else if (tile == Terrain.STATUE_SP) {
				return DungeonTileSheet.RAISED_STATUE_SP;
			} else if ((tile == Terrain.REGION_DECO || tile == Terrain.REGION_DECO_ALT)
					&& com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.isVein()) {
				//모드: 수정 광맥의 수정 기둥은 칸마다 푸른·초록·붉은 수정
				return com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.pillarRaised( pos );
			} else if (tile == Terrain.REGION_DECO) {
				return DungeonTileSheet.RAISED_REGION_DECO;
			} else if (tile == Terrain.REGION_DECO_ALT) {
				return DungeonTileSheet.RAISED_REGION_DECO_ALT;
			} else if (tile == Terrain.MINE_CRYSTAL) {
				return DungeonTileSheet.getVisualWithAlts(
						DungeonTileSheet.RAISED_MINE_CRYSTAL_BLUE_1,
						pos);
			} else if (tile == Terrain.MINE_BOULDER) {
				return DungeonTileSheet.getVisualWithAlts(
						DungeonTileSheet.RAISED_MINE_BOULDER,
						pos);
			} else if (tile == Terrain.ALCHEMY) {
				return DungeonTileSheet.RAISED_ALCHEMY_POT;
			} else if (tile == Terrain.BARRICADE) {
				return DungeonTileSheet.RAISED_BARRICADE;
			} else if (tile == Terrain.HIGH_GRASS) {
				return DungeonTileSheet.getVisualWithAlts(
						DungeonTileSheet.RAISED_HIGH_GRASS,
						pos);
			} else if (tile == Terrain.FURROWED_GRASS) {
				return DungeonTileSheet.getVisualWithAlts(
						DungeonTileSheet.RAISED_FURROWED_GRASS,
						pos);
			} else {
				return DungeonTileSheet.NULL_TILE;
			}
		} else {
			if ((tile == Terrain.REGION_DECO || tile == Terrain.REGION_DECO_ALT)
					&& com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.isVein()) {
				return com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.pillarFlat( pos );
			}
			return DungeonTileSheet.getVisualWithAlts(
					DungeonTileSheet.directFlatVisuals.get(tile),
					pos);
		}

	}

	//위·오른쪽·아래·왼쪽 중 카펫이 아닌 쪽 (1·2·4·8). 시트 132~143, 244~246 칸
	private int carpetEdge( int pos ){
		int bits = 0;
		if (pos < mapWidth || map[pos - mapWidth] != Terrain.EMPTY_SP)                  bits |= 1;
		if ((pos + 1) % mapWidth == 0 || map[pos + 1] != Terrain.EMPTY_SP)             bits |= 2;
		if (pos + mapWidth >= size || map[pos + mapWidth] != Terrain.EMPTY_SP)          bits |= 4;
		if (pos % mapWidth == 0 || map[pos - 1] != Terrain.EMPTY_SP)                    bits |= 8;
		if (bits == 0) return -1;
		return carpetVisual( Assets.Environment.TILES_VAMPIRE_CASTLE, bits );
	}

	//테두리 있는 융단은 흡혈귀의 성 시트에만 있음 (Carpet도 씀)
	public static int carpetVisual( String tex, int bits ){
		if (bits == 0 || !Assets.Environment.TILES_VAMPIRE_CASTLE.equals( tex )) return DungeonTileSheet.FLOOR_SP;
		return bits <= 12 ? 131 + bits : 231 + bits;
	}

	public static Image tile(int pos, int tile ) {
		Image img = new Image( instance.texture );
		img.frame( instance.tileset.get( instance.getTileVisual( pos, tile, true ) ) );
		//세밀한 타일 시트도 정보 창에서 16 크기로 보이게
		img.scale.set( instance.scale.x, instance.scale.y );
		return img;
	}

	@Override
	protected boolean needsRender(int pos) {
		return super.needsRender(pos) && data[pos] != DungeonTileSheet.WATER;
	}
}
