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

package com.shatteredpixel.shatteredpixeldungeon.tiles.custom;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.watabou.noosa.Tilemap;
import com.watabou.utils.Bundle;
import com.watabou.utils.SparseArray;

//TODO currently carpets only have implemented visuals for the dwarven city,
// and also only support being rectangular in shape
public class Carpet extends CustomTilemap {

	{
		texture = Assets.Environment.CARPET;
	}

	protected SparseArray<Integer> tileOverrides = new SparseArray<>();

	public static final int SKIP = -1;
	//first 80 tiles are regular carpet and stiching, so we start customs at 80
	public static final int CITY_STATUE = 80;
	public static final int CITY_PEDESTAL = 81;
	public static final int CITY_ENTRANCE = 82;
	public static final int CITY_STATUE_TR = 83;
	public static final int CITY_STATUE_BR = 84;
	public static final int CITY_STATUE_TL = 85;
	public static final int CITY_STATUE_BL = 86;
	public static final int CITY_PEDESTAL_TR = 87;
	public static final int CITY_PEDESTAL_TL = 88;

	//specify a tile (in carpet coordinates) to override. 0,0 is top-left
	public void overrideTile(int x, int y, int override){
		tileOverrides.put(x + tileW*y, override);
	}

	//specify a tile (int level coords) to override
	public void overrideTile(Level level, int x, int y, int override){
		x -= tileX;
		y -= tileY;
		tileOverrides.put(x + tileW*y, override);
	}

	//specify a tile (in level map index) to override
	public void overrideTile(int tile, Level level, int override){
		int x = tile % level.width() - tileX;
		int y = tile / level.width() - tileY;
		tileOverrides.put(x + tileW*y, override);
	}

	//모드: 석상·받침대를 자체 타일에 그려 둔 층 (흡혈귀의 성·이차원의 성소). 도시의 융단과 석상 몸통이 덮여 그려지지 않도록
	// 그 층 시트의 융단 칸을 쓰고, 석상·받침대·계단 자리는 비워 둠 (12-31 제보: 갑옷 석상의 몸통이 드워프 석상으로 보임)
	private static String ownTiles(){
		com.shatteredpixel.shatteredpixeldungeon.levels.Level l = Dungeon.level;
		return com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle.isCastleLevel( l )
				|| l instanceof com.shatteredpixel.shatteredpixeldungeon.levels.SanctuaryLevel ? l.tilesTex() : null;
	}

	@Override
	protected int texSize() {
		String own = ownTiles();
		return own == null ? SIZE : com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap.tilePixels( own );
	}

	private boolean rug( int x, int y ){
		if (x >= 0 && y >= 0 && x < tileW && y < tileH) return !tileOverrides.containsKey( x + tileW*y );
		int c = tileX + x + (tileY + y) * Dungeon.level.width();
		return c >= 0 && c < Dungeon.level.length() && Dungeon.level.map[c] == com.shatteredpixel.shatteredpixeldungeon.levels.Terrain.EMPTY_SP;
	}

	private Tilemap createOwn( String own ){
		texture = own;
		Tilemap v = super.create();
		int[] data = new int[tileW*tileH];
		for (int y = 0; y < tileH; y++) for (int x = 0; x < tileW; x++){
			int bits = (rug( x, y-1 ) ? 0 : 1) + (rug( x+1, y ) ? 0 : 2) + (rug( x, y+1 ) ? 0 : 4) + (rug( x-1, y ) ? 0 : 8);
			data[x + tileW*y] = !rug( x, y ) ? SKIP
					: com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTerrainTilemap.carpetVisual( own, bits );
		}
		v.map( data, tileW );
		return v;
	}

	@Override
	public Tilemap create() {
		if (ownTiles() != null) return createOwn( ownTiles() );
		//모드: 거대한 도서관의 융단은 청록과 황동
		texture = com.shatteredpixel.shatteredpixeldungeon.Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.FireBan ? Assets.Environment.CARPET_LIBRARY : Assets.Environment.CARPET;
		Tilemap v = super.create();
		int[] data = new int[tileW*tileH];
		//모드: 26~29층은 가져온 지역의 융단 (층 번호로 고르면 석상·받침대 그림 줄로 넘어감)
		int regionOfs = 16 * Math.min( 4, (com.shatteredpixel.shatteredpixeldungeon.levels.ShatteredDimensionLevel.visualDepth()-1)/5 );
		int i = 0;
		for (int y = 0; y < tileH; y++){
			for (int x = 0; x < tileW; x++){
				if (tileOverrides.containsKey(i)){
					data[i] = tileOverrides.get(i);
				} else {
					data[i] = regionOfs;
					if (y == 0) data[i] += 1;
					if (x == tileW - 1) data[i] += 2;
					if (y == tileH - 1) data[i] += 4;
					if (x == 0) data[i] += 8;
				}
				i++;
			}
		}
		v.map( data, tileW );
		return v;
	}

	//for now we assume that overrides should give the text/desc of the base tile

	@Override
	public String name(int tileX, int tileY) {
		int cell = tileX + tileW*tileY;
		if (tileOverrides.containsKey(cell)){
			return null;
		}
		return Messages.get(this, "name");
	}

	@Override
	public String desc(int tileX, int tileY) {
		int cell = tileX + tileW*tileY;
		if (tileOverrides.containsKey(cell)){
			return null;
		}
		return Messages.get(this, "desc");
	}

	public static final String OVERRIDES_KEYS = "overrides_keys";
	public static final String OVERRIDES_VALUES = "overrides_values";

	@Override
	public void storeInBundle(Bundle bundle) {
		super.storeInBundle(bundle);
		int[] keys = tileOverrides.keyArray();
		int[] values = new int[keys.length];
		for (int i = 0; i < keys.length; i++){
			values[i] = tileOverrides.get(keys[i]);
		}
		bundle.put(OVERRIDES_KEYS, keys);
		bundle.put(OVERRIDES_VALUES, values);
	}

	@Override
	public void restoreFromBundle(Bundle bundle) {
		super.restoreFromBundle(bundle);
		tileOverrides.clear();
		int[] keys = bundle.getIntArray(OVERRIDES_KEYS);
		int[] values = bundle.getIntArray(OVERRIDES_VALUES);
		for (int i = 0; i < keys.length; i++){
			tileOverrides.put(keys[i], values[i]);
		}
	}
}
