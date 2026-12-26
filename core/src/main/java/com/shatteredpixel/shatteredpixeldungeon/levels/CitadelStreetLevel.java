/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕도 첫 구역 '성 아래 거리': 던전 어귀의 돌담에서 성문까지. 어둠의 기운을 좇아 나온 기사단이 길을 지킴 (성문은 늘 열려 있어 따돌리고 지나갈 수도 있음)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalCrossbow;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalHalberdier;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.RoyalKnight;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.exotic.PotionOfShielding;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.noosa.Group;
import com.watabou.noosa.audio.Music;
import com.watabou.utils.Bundle;

public class CitadelStreetLevel extends CitadelLevel {

	public static final int BRANCH = 10;

	private boolean greeted = false;

	@Override
	protected String[] plan() { return CitadelMaps.STREET; }

	@Override
	protected void place( char ch, int cell ) {
		if (ch == '<') transitions.add( new LevelTransition( this, cell, LevelTransition.Type.REGULAR_ENTRANCE,
				DEPTH, 0, LevelTransition.Type.REGULAR_EXIT ) );
		if (ch == 'E') transitions.add( new LevelTransition( this, cell, LevelTransition.Type.REGULAR_EXIT,
				DEPTH, CitadelSquareLevel.BRANCH, LevelTransition.Type.REGULAR_ENTRANCE ) );
	}

	@Override
	protected boolean build() {
		super.build();
		overlay( new Low(), new High() );
		return true;
	}

	@Override
	public void playLevelMusic() {
		Music.INSTANCE.play( Assets.Music.CITY_TENSE, true );
	}

	@Override
	public String entryText() {
		if (greeted) return null;
		greeted = true;
		return Messages.get( this, "entry" );
	}

	@Override
	protected void createMobs() {
		for (int[] m : marks){
			RoyalKnight k = m[0] == '1' ? new RoyalKnight() : m[0] == '2' ? new RoyalHalberdier() : m[0] == '3' ? new RoyalCrossbow() : null;
			if (k == null) continue;
			k.pos = m[1];
			k.post = m[1];
			k.state = k.WANDERING;
			mobs.add( k );
		}
	}

	@Override
	protected void createItems() {
		int chest = 0;
		for (int[] m : marks){
			if (m[0] == 'c'){
				Item it;
				switch (chest++){
					case 0:  it = Dungeon.isChallenged( Challenges.NO_HEALING ) ? new PotionOfShielding() : new PotionOfHealing(); break;
					case 1:  it = Generator.randomUsingDefaults( Generator.Category.POTION ); break;
					default: it = Generator.randomUsingDefaults( Generator.Category.SCROLL ); break;
				}
				drop( it, m[1] ).type = Heap.Type.CHEST;
				drop( new Gold().random(), m[1] );
			} else if (m[0] == 'i'){
				drop( Generator.randomUsingDefaults( chest % 2 == 0 ? Generator.Category.FOOD : Generator.Category.STONE ), m[1] );
			}
		}
	}

	//거리에 다시 나타날 때는 계단 어귀나 기사들의 눈이 닿지 않는 곳
	@Override
	public int randomRespawnCell( Char ch ) {
		for (int i = 0; i < 40; i++){
			int c = super.randomRespawnCell( ch );
			if (c == -1) break;
			boolean seen = false;
			for (Mob m : mobs) if (m instanceof RoyalKnight && distance( m.pos, c ) <= 4) seen = true;
			if (!seen) return c;
		}
		return super.randomRespawnCell( ch );
	}

	private static final int[][] HOUSES = { { 1, 6, 8, 6 }, { 24, 6, 8, 6 }, { 34, 6, 8, 6 }, { 34, 15, 8, 6 }, { 24, 28, 8, 6 }, { 1, 37, 11, 8 }, { 31, 37, 11, 8 } };

	@Override
	public Group addVisuals() {
		super.addVisuals();
		chimneys( visuals, HOUSES, 3, 1, width() );
		return visuals;
	}

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "greeted", greeted );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		greeted = bundle.getBoolean( "greeted" );
	}

	public static class Low extends Overlay {
		{ texture = Assets.Environment.CITADEL_STREET_LOW; sheet = tileW = 43; tileH = 48; }
	}

	public static class High extends Overlay {
		{ texture = Assets.Environment.CITADEL_STREET_HIGH; sheet = tileW = 43; tileH = 48; }
	}
}
