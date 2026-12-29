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

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;

import java.util.HashSet;

public class RaisedTerrainTilemap extends DungeonTilemap {
	
	public RaisedTerrainTilemap() {
		super(Assets.Environment.RAISED_TERRAIN);
		skipCells.clear();
		map( Dungeon.level.map, Dungeon.level.width() );
	}

	public static HashSet<Integer> skipCells = new HashSet<>();

	//모드: 세밀한 도트 영웅·정령·정령왕처럼 한 칸보다 큰 그림은 머리가 바로 위 칸에 걸침. 그 칸의 키 큰 풀이
	// 그림을 덮거나 뒤로 기둥처럼 솟아 보이던 문제 → 큰 그림이 서 있는 칸 바로 위 칸의 풀잎(과 그 위로 뻗는 끝)을 그리지 않음
	public static final HashSet<Integer> tallCells = new HashSet<>();

	public static boolean isTall( Char ch ){
		if (ch == null || ch.sprite == null) return false;
		if (ch instanceof Hero) return ((Hero) ch).heroClass.hdSheet() != null;
		if (Dungeon.level == null || ch.pos < 0 || ch.pos >= Dungeon.level.length() || !Dungeon.level.heroFOV[ch.pos]) return false;
		return ch.sprite.bodyHeight() > DungeonTilemap.SIZE + 2;
	}

	//지금 큰 그림이 서 있는 칸 모음을 새로 셈. 바뀐 칸 목록을 돌려줌
	public static HashSet<Integer> collectTall(){
		HashSet<Integer> now = new HashSet<>();
		if (Dungeon.level == null) return now;
		for (Char ch : Actor.chars()){
			if (isTall( ch )) now.add( ch.pos );
		}
		return now;
	}

	public static boolean hidesGrassAbove( int pos ){
		if (Dungeon.level == null) return false;
		if (pos < 0 || pos >= Dungeon.level.length() || !tallCells.contains( pos + Dungeon.level.width() )) return false;
		int t = Dungeon.level.map[pos];
		return t == Terrain.HIGH_GRASS || t == Terrain.FURROWED_GRASS;
	}

	private final HashSet<Integer> shown = new HashSet<>();

	private CoveredTerrain cover;

	@Override
	public void update() {
		super.update();
		if (cover == null) cover = new CoveredTerrain( this, 0 );
		cover.update();
		HashSet<Integer> now = collectTall();
		if (!now.equals( shown )){
			HashSet<Integer> changed = new HashSet<>( shown );
			changed.addAll( now );
			for (Integer c : now) if (shown.contains( c )) changed.remove( c );
			tallCells.clear(); tallCells.addAll( now );
			shown.clear(); shown.addAll( now );
			for (int c : changed){
				if (c >= mapWidth && c < size) updateMapCell( c - mapWidth );
			}
		}
	}

	@Override
	protected int getTileVisual(int pos, int tile, boolean flat) {
		return cover != null && cover.hides( pos ) ? -1 : visual( pos, tile, flat );
	}

	@Override
	int uncoveredVisual( int pos ){
		return map == null || pos < 0 || pos >= size ? -1 : visual( pos, map[pos], false );
	}

	//모드: 키 큰 풀 자리를 자체 타일에 그려 둔 층 (장미 덤불·거미줄·수정 덤불·천막 따위) — 원작 지역의 풀잎을 덧그리지 않음.
	// TerrainFeaturesTilemap이 풀을 그리지 않는 층과 같아야 함 (확인은 봇 n03_doors)
	private static boolean ownGrass( int pos ){
		return com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle.isCastleLevel( Dungeon.level )
				|| com.shatteredpixel.shatteredpixeldungeon.levels.CrystalVeinLevel.isVein()
				|| Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel
				|| Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.SanctuaryLevel
				|| Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.SanctuaryBossLevel
				|| com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpire.isEmpireLevel( Dungeon.level ) && com.shatteredpixel.shatteredpixeldungeon.levels.GnollEmpire.isTent( pos );
	}

	private int visual(int pos, int tile, boolean flat) {
		
		if (flat) return -1;

		if (skipCells.contains(pos) || hidesGrassAbove(pos)){
			return -1;
		}

		if (ownGrass( pos )) return -1;

		int region = com.shatteredpixel.shatteredpixeldungeon.levels.ShatteredDimensionLevel.visualStage( Math.min( 4, (com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.eq()-1)/5 ) );
		if (Dungeon.level instanceof com.shatteredpixel.shatteredpixeldungeon.levels.FireBan) region = 6;   //모드: 거대한 도서관의 양피지 덩굴
		int regionOffset = region*8;

		if (tile == Terrain.HIGH_GRASS){
			if (DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.RAISED_HIGH_GRASS, pos) == DungeonTileSheet.RAISED_HIGH_GRASS_ALT){
				return regionOffset + 2;
			} else {
				return regionOffset;
			}
		} else if (tile == Terrain.FURROWED_GRASS){
			if (DungeonTileSheet.getVisualWithAlts(DungeonTileSheet.RAISED_FURROWED_GRASS, pos) == DungeonTileSheet.RAISED_FURROWED_ALT){
				return regionOffset + 1 + 2;
			} else {
				return regionOffset + 1;
			}
		}
		
		return -1;
	}
}
