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
import com.shatteredpixel.shatteredpixeldungeon.levels.LastShopLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.Trap;
import com.shatteredpixel.shatteredpixeldungeon.plants.Plant;
import com.watabou.noosa.Image;
import com.watabou.noosa.tweeners.ScaleTweener;
import com.watabou.utils.PointF;
import com.watabou.utils.RectF;
import com.watabou.utils.SparseArray;

public class TerrainFeaturesTilemap extends DungeonTilemap {

	private static TerrainFeaturesTilemap instance;

	private SparseArray<Plant> plants;
	private SparseArray<Trap> traps;

	public TerrainFeaturesTilemap(SparseArray<Plant> plants, SparseArray<Trap> traps) {
		super(Assets.Environment.TERRAIN_FEATURES);

		this.plants = plants;
		this.traps = traps;

		if (Dungeon.level != null) {
			map(Dungeon.level.map, Dungeon.level.width());
		}

		instance = this;
	}

	protected int getTileVisual(int pos, int tile, boolean flat){
		if (traps.get(pos) != null){
			Trap trap = traps.get(pos);
			if (!trap.visible)
				return -1;
			else
				return (trap.active ? trap.color : Trap.BLACK) + (trap.shape * 16);
		}

		if (plants.get(pos) != null){
			return plants.get(pos).image + 7*16;
		}

		//모드: 현대 세계는 자체 타일에 가로등·자판기·쓰레기통·벤치·화단을 그려 두었으므로,
		// 던전 지역별 석상·항아리·풀 장식을 위에 겹쳐 그리지 않음 (불탄 자국만 표시)
		if (Dungeon.level instanceof ModernLevel && tile != Terrain.EMBERS){
			return -1;
		}
		//모드: 이차원의 성소도 자체 타일에 수호상·오벨리스크·화로·이끼를 그려 두었으므로 드워프 도시 장식을 겹치지 않음
		if ((Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.SanctuaryLevel
				|| Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.SanctuaryBossLevel)
				&& tile != Terrain.EMBERS){
			return -1;
		}

		//모드: 흡혈귀의 성·지하 묘지는 장미 덤불·거미줄·이끼·석상·성수반·돌관·솥·바리케이드·그을음까지
		// 32x32 자체 타일에 그려 두었으므로 동굴 장식을 겹치지 않음 (함정·식물은 위에서 이미 그림)
		if (com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle.isCastleLevel( Dungeon.level )){
			return -1;
		}

		//모드: 수정 광맥은 수정 가루·결정 덤불·수정이 오른 석상·수정 기둥·방책을 자체 타일에 그려 두었으므로 동굴 장식을 겹치지 않음
		if (com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.isVein()
				&& (tile == Terrain.GRASS || tile == Terrain.HIGH_GRASS || tile == Terrain.FURROWED_GRASS
					|| tile == Terrain.STATUE || tile == Terrain.STATUE_SP || tile == Terrain.BARRICADE
					|| tile == Terrain.REGION_DECO || tile == Terrain.REGION_DECO_ALT)){
			return -1;
		}

		//모드: 놀 제국은 방책·토템·모닥불·고철 더미·천막을 자체 타일에 그려 두었으므로 동굴 장식을 겹치지 않음 (풀은 그대로)
		if (com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpire.isEmpireLevel(Dungeon.level)){
			if (tile == Terrain.BARRICADE || tile == Terrain.STATUE || tile == Terrain.STATUE_SP
					|| tile == Terrain.REGION_DECO || tile == Terrain.REGION_DECO_ALT
					|| (tile == Terrain.HIGH_GRASS && com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpire.isTent(pos))){
				return -1;
			}
		}

		int stage = (com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.eq()-1)/5;
		if (Dungeon.depth == 21 && Dungeon.level instanceof LastShopLevel) stage--;
		stage = Math.min(stage, 4);
		//모드: 깨어진 이차원(26~29층)은 가져온 지역의 풀 그림
		stage = com.shatteredpixel.shatteredpixeldungeon.levels.ShatteredDimensionLevel.visualStage( stage );
		//모드: 거대한 도서관은 양피지 풀·잿빛 석상·잉크 얼룩 (14줄, tools/art-src/library/features.py)
		if (Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.FireBan){
			stage = 6;
			if (tile == Terrain.EMBERS) return 128 + 16*stage + (DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.EMBERS, pos) == DungeonTileSheet.EMBERS_ALT ? 12 : 11);
		}
		if (tile == Terrain.HIGH_GRASS){
			if (DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.RAISED_HIGH_GRASS, pos) == DungeonTileSheet.RAISED_HIGH_GRASS_ALT){
				return 128 + 16*stage + 1;
			} else {
				return 128 + 16*stage;
			}
		} else if (tile == Terrain.FURROWED_GRASS){
			if (DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.RAISED_FURROWED_GRASS, pos) == DungeonTileSheet.RAISED_FURROWED_ALT){
				return 130 + 16*stage + 1;
			} else {
				return 130 + 16*stage;
			}
		} else if (tile == Terrain.GRASS) {
			if (DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.GRASS, pos) == DungeonTileSheet.GRASS_ALT){
				return 132 + 16*stage + 1;
			} else {
				return 132 + 16*stage;
			}
		} else if (tile == Terrain.BARRICADE) {
			return 134 + 16*stage;

		} else if (tile == Terrain.ALCHEMY) {
			return 135 + 16*stage;

		} else if (tile == Terrain.STATUE || tile == Terrain.STATUE_SP) {
			return 136 + 16*stage;

		} else if (tile == Terrain.REGION_DECO) {
			return 137 + 16 * stage;

		} else if (tile == Terrain.REGION_DECO_ALT) {
			return 138 + 16 * stage;

		} else if (DungeonTileSheet.doorTile(tile) && wall(pos-1) && wall(pos+1)) {
			int region = DungeonTileSheet.doorRegion();
			if (region == -1){
				return -1;
			} else if (tile == Terrain.DOOR){
				return 139 + 16*region;
			} else if (tile == Terrain.LOCKED_DOOR || tile == Terrain.HERO_LKD_DR){
				return 140 + 16*region;
			} else if (tile == Terrain.CRYSTAL_DOOR){
				return 141 + 16*region;
			} else {
				return -1;
			}
		} else if (tile == Terrain.EMBERS) {
			if (DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.EMBERS, pos) == DungeonTileSheet.EMBERS_ALT){
				return 208 + 1;
			} else {
				return 208;
			}
		} else if (tile == Terrain.MINE_CRYSTAL){
			int vis = DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.RAISED_MINE_CRYSTAL_BLUE_1, pos);
			if (vis == DungeonTileSheet.RAISED_MINE_CRYSTAL_RED_2){
				return 210 + 5;
			} else if (vis == DungeonTileSheet.RAISED_MINE_CRYSTAL_RED_1){
				return 210 + 4;
			} else if (vis == DungeonTileSheet.RAISED_MINE_CRYSTAL_GREEN_2){
				return 210 + 3;
			} else if (vis == DungeonTileSheet.RAISED_MINE_CRYSTAL_GREEN_1){
				return 210 + 2;
			} else if (vis == DungeonTileSheet.RAISED_MINE_CRYSTAL_BLUE_2){
				return 210 + 1;
			} else {
				return 210 + 0;
			}
		} else if (tile == Terrain.MINE_BOULDER){
			int vis = DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.RAISED_MINE_BOULDER, pos);
			if (vis == DungeonTileSheet.RAISED_MINE_BOULDER_ALT_2){
				return 216 + 2;
			} else if (vis == DungeonTileSheet.RAISED_MINE_BOULDER_ALT){
				return 216 + 1;
			} else {
				return 216;
			}
		}

		return -1;
	}

	private boolean wall(int cell) {
		return DungeonTileSheet.wallStitcheable(map[cell]);
	}

	public static Image getTrapVisual( Trap trap ){
		if (instance == null) instance = new TerrainFeaturesTilemap(null, null);

		RectF uv = instance.tileset.get((trap.active ? trap.color : Trap.BLACK) + (trap.shape * 16));
		if (uv == null) return null;

		Image img = new Image( instance.texture );
		img.frame(uv);
		return img;
	}

	public static Image getPlantVisual( Plant plant ){
		if (instance == null) instance = new TerrainFeaturesTilemap(null, null);

		RectF uv = instance.tileset.get(plant.image + 7*16);
		if (uv == null) return null;

		Image img = new Image( instance.texture );
		img.frame(uv);
		return img;
	}

	public static Image tile(int pos, int tile ) {
		RectF uv = instance.tileset.get( instance.getTileVisual( pos, tile, true ) );
		if (uv == null) return null;
		
		Image img = new Image( instance.texture );
		img.frame(uv);
		return img;
	}

	public void growPlant( final int pos ){
		final Image plant = tile( pos, map[pos] );
		if (plant == null) return;
		
		plant.origin.set( 8, 12 );
		plant.scale.set( 0 );
		plant.point( DungeonTilemap.tileToWorld( pos ) );

		parent.add( plant );

		parent.add( new ScaleTweener( plant, new PointF(1, 1), 0.2f ) {
			protected void onComplete() {
				plant.killAndErase();
				killAndErase();
				updateMapCell(pos);
			}
		} );
	}

}
