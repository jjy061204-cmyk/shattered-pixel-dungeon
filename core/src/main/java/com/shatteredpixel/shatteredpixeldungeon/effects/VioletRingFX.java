/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사 갑옷 능력의 이펙트 (12-26): 선 마법진·수정처럼 터지는 빛·이차원의 문
 *  effects/violet_ring.png — 보관해 둔 마법궁 옛 이펙트 1판 (tools/art-src/saved_fx/arcane_big_ring)
 *  effects/dimension_gate.png — 그 마법진의 테로 만든 문 (tools/art-src/summoner/gate.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.PointF;

public class VioletRingFX extends Image {

	private static final int CELL = 48;

	private final int row, count;
	private final float dur;
	private float time = 0;

	private VioletRingFX( int row, int count, float dur ){
		super( Assets.Effects.VIOLET_RING );
		this.row = row;
		this.count = count;
		this.dur = dur;
		frame( 0, row, CELL, CELL );
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		int f = (int) (time / dur);
		if (f >= count) killAndErase();
		else frame( f * CELL, row, CELL, CELL );
	}

	private VioletRingFX at( PointF p ){
		x = p.x - CELL / 2f;
		y = p.y - CELL / 2f;
		return this;
	}

	//발밑에 눕는 마법진 (캐릭터 아래)
	public static void circle( int cell ){
		VioletRingFX fx = new VioletRingFX( 0, 8, 0.07f );
		fx.origin.set( CELL / 2f );
		fx.angle = 90;
		PointF p = DungeonTilemap.tileCenterToWorld( cell );
		p.y += 3;
		GameScene.floorEffect( fx.at( p ) );
	}

	//빛이 터짐 (gold: 금빛)
	public static void burst( PointF at, boolean gold ){
		GameScene.effect( new VioletRingFX( gold ? CELL * 2 : CELL, 10, gold ? 0.06f : 0.045f ).at( at ) );
	}

	//이차원의 문: 0~3 열림, 4~9 열려 있음(되풀이), 10~12 닫힘
	public static class Gate extends Image {

		private static final int W = 32, H = 40;
		private float time = 0;
		private boolean closing = false;

		public Gate( int cell ){
			super( Assets.Effects.DIMENSION_GATE );
			frame( 0, 0, W, H );
			PointF p = DungeonTilemap.tileCenterToWorld( cell );
			x = p.x - W / 2f;
			y = p.y + 6 - H;
			GameScene.effect( this );
		}

		//문 가운데 (허상이 나오는 자리)
		public PointF mouth(){
			return new PointF( x + W / 2f, y + H - 3 );
		}

		public void close(){
			if (closing) return;
			closing = true;
			time = 0;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			int f;
			if (closing){
				f = 10 + (int) (time / 0.08f);
				if (f > 12){
					killAndErase();
					return;
				}
			} else {
				f = (int) (time / 0.08f);
				if (f > 3) f = 4 + (int) ((time - 0.32f) / 0.13f) % 6;
			}
			frame( f * W, 0, W, H );
		}
	}
}
