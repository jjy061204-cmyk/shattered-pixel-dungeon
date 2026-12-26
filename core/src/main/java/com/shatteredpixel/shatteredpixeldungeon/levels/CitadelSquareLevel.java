/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕도 둘째 구역 '왕의 광장': 직업에 맞춘 왕국의 최강자가 기다림. 광장에 들어서면 뒷길이 막히고, 쓰러뜨리면 성문이 열려 결말로 이어짐
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

public class CitadelSquareLevel extends CitadelLevel {

	public static final int BRANCH = 11;

	{
		if (viewDistance >= 8) viewDistance = 14;   //광장 전체가 보이게
	}

	//테스터 도구가 고른 보스 (없으면 직업에 맞춤)
	public static Class<? extends Champion> devBoss = null;

	public static final int L = 4, R = 26, T = 5, B = 21;   //광장 안쪽
	private int gate = -1;
	private boolean started = false, won = false, greeted = false;

	@Override
	protected String[] plan() { return CitadelMaps.SQUARE; }

	@Override
	protected void place( char ch, int cell ) {
		if (ch != 'L') return;
		gate = cell;
		transitions.add( new LevelTransition( this, cell, LevelTransition.Type.REGULAR_EXIT, DEPTH, 0, LevelTransition.Type.REGULAR_EXIT ) );
	}

	@Override
	protected boolean build() {
		super.build();
		LevelTransition back = new LevelTransition( this, 15 + 26 * width(), LevelTransition.Type.REGULAR_ENTRANCE,
				DEPTH, CitadelStreetLevel.BRANCH, LevelTransition.Type.REGULAR_EXIT );
		back.set( 14, 26, 16, 26 );
		transitions.add( back );
		overlay( new Low(), new High() );
		return true;
	}

	@Override
	public void buildFlagMaps() {
		super.buildFlagMaps();
		for (int c : road()) flamable[c] = false;   //뒷길을 막은 궤짝은 불타지 않음
	}

	private int[] road(){ return new int[]{ 14 + 22 * width(), 15 + 22 * width(), 16 + 22 * width() }; }

	public int center(){ return 15 + 13 * width(); }

	public boolean inArena( int c ){
		int x = c % width(), y = c / width();
		return x >= L && x <= R && y >= T && y <= B;
	}

	@Override
	public void playLevelMusic() {
		if (won) Music.INSTANCE.play( Assets.Music.THEME_FINALE, true );
		else if (locked) Music.INSTANCE.play( BossHealthBar.isBleeding() ? Assets.Music.CITY_BOSS_FINALE : Assets.Music.CITY_BOSS, true );
		else Music.INSTANCE.end();
	}

	public void musicLater(){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() { playLevelMusic(); }
		} );
	}

	@Override
	public String entryText() {
		if (greeted) return null;
		greeted = true;
		return Messages.get( this, "entry" );
	}

	@Override
	protected void createMobs() {
		Class<? extends Champion> cls = devBoss != null ? devBoss : Champion.forHero( Dungeon.hero );
		devBoss = null;
		Champion boss = Reflection.newInstance( cls );
		boss.pos = center() - 3 * width();
		mobs.add( boss );
	}

	@Override
	protected void createItems() {}

	@Override
	public int randomRespawnCell( Char ch ) {
		ArrayList<Integer> out = new ArrayList<>();
		if (started && !won && ch != null && ch != Dungeon.hero || locked){
			//싸움 중에는 광장 안에서만
			for (int c = 0; c < length(); c++){
				if (inArena( c ) && passable[c] && !solid[c] && Actor.findChar( c ) == null) out.add( c );
			}
		} else {
			for (int y = 23; y <= 25; y++) for (int x = 14; x <= 16; x++){
				int c = x + y * width();
				if (passable[c] && Actor.findChar( c ) == null) out.add( c );
			}
		}
		return out.isEmpty() ? -1 : Random.element( out );
	}

	// ───── 싸움 ─────

	@Override
	public void occupyCell( Char ch ) {
		super.occupyCell( ch );
		if (ch == Dungeon.hero && !won && inArena( ch.pos )){
			if (!started) for (Mob m : mobs.toArray( new Mob[0] )) if (m instanceof Champion) ((Champion) m).awaken();
			if (started && !locked) seal();
		}
	}

	public void onFightStart(){
		if (started) return;
		started = true;
		if (inArena( Dungeon.hero.pos )) seal();
		musicLater();
	}

	@Override
	public void seal() {
		if (locked) return;
		super.seal();
		Statistics.qualifiedForBossChallengeBadge = false;
		int front = 15 + 21 * width();
		Mob.holdAllies( this, front );
		Mob.restoreAllies( this, Dungeon.hero.pos, front );
		for (int c : road()){
			if (Actor.findChar( c ) != null) continue;
			Heap heap = heaps.get( c );
			if (heap != null) drop( heap.pickUp(), c - width() ).seen = heap.seen;
			set( c, Terrain.BARRICADE );
			flamable[c] = false;
			GameScene.updateMap( c );
			CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 5 );
		}
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 1.2f );
		GLog.w( Messages.get( this, "sealed" ) );
		Dungeon.observe();
		musicLater();
	}

	@Override
	public void unseal() {
		super.unseal();
		for (int c : road()){
			if (map[c] != Terrain.BARRICADE) continue;
			set( c, Terrain.EMPTY );
			GameScene.updateMap( c );
		}
		Dungeon.observe();
	}

	public void onVictory(){
		if (won) return;
		won = true;
		unseal();
		set( gate, Terrain.UNLOCKED_EXIT );
		GameScene.updateMap( gate );
		openGate();
		CellEmitter.get( gate ).burst( Speck.factory( Speck.DUST ), 8 );
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK );
		GLog.p( Messages.get( this, "gate_open" ) );
		musicLater();
	}

	private void openGate(){
		CustomTilemap low = new OpenLow(), high = new OpenHigh();
		low.pos( 14, 4 );
		high.pos( 14, 3 );
		customTiles.add( low );
		customWalls.add( high );
		GameScene.add( low, false );
		GameScene.add( high, true );
	}

	private static final int[][] HOUSES = { { 0, 4, 4, 6 }, { 0, 10, 4, 6 }, { 0, 16, 4, 6 }, { 27, 4, 4, 6 }, { 27, 10, 4, 6 }, { 27, 16, 4, 6 },
			{ 0, 22, 7, 8 }, { 7, 22, 7, 8 }, { 17, 22, 7, 8 }, { 24, 22, 7, 8 } };

	@Override
	public Group addVisuals() {
		super.addVisuals();
		chimneys( visuals, HOUSES, 5, 2, width() );
		return visuals;
	}

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "gate", gate );
		bundle.put( "started", started );
		bundle.put( "won", won );
		bundle.put( "greeted", greeted );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		gate = bundle.getInt( "gate" );
		started = bundle.getBoolean( "started" );
		won = bundle.getBoolean( "won" );
		greeted = bundle.getBoolean( "greeted" );
	}

	public static class Low extends Overlay {
		{ texture = Assets.Environment.CITADEL_SQUARE_LOW; sheet = tileW = 31; tileH = 30; }
	}

	public static class High extends Overlay {
		{ texture = Assets.Environment.CITADEL_SQUARE_HIGH; sheet = tileW = 31; tileH = 30; }
	}

	//열린 성문은 거리의 성문 그림을 빌려 씀
	public static class OpenLow extends Overlay {
		{ texture = Assets.Environment.CITADEL_STREET_LOW; sheet = 43; tx = 20; ty = 2; tileW = 3; tileH = 1; }
	}

	public static class OpenHigh extends Overlay {
		{ texture = Assets.Environment.CITADEL_STREET_HIGH; sheet = 43; tx = 20; ty = 1; tileW = 3; tileH = 1; }
	}
}
