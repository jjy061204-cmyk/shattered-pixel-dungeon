/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 갇힌 대마법사 (12-25): 임시 그림 — 원작 마법사 도트를 바탕으로 (tools/art-src/another/temp_heroes.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Archmage;
import com.watabou.noosa.TextureFilm;

//가로줄 0: 쇠사슬에 묶인 모습 / 1: 풀려난 모습 (12x15... 칸은 16x17)
public class ArchmageSprite extends MobSprite {

	private static final int W = 16, H = 17, COLS = 20;
	private boolean free = false;

	public ArchmageSprite(){
		super();
		texture( Assets.Sprites.ARCHMAGE );
		build( 0 );
		play( idle );
	}

	private void build( int row ){
		TextureFilm f = new TextureFilm( texture, W, H );
		int o = row * COLS;
		idle = new Animation( 2, true );
		idle.frames( f, o, o, o, o + 1, o, o, o + 1, o + 1 );
		run = new Animation( 20, true );
		run.frames( f, o + 2, o + 3, o + 4, o + 5, o + 6, o + 7 );
		attack = new Animation( 12, false );
		attack.frames( f, o + 13, o + 14, o + 15, o );
		zap = attack.clone();
		die = new Animation( 10, false );
		die.frames( f, o + 8, o + 9, o + 10, o + 11, o + 12 );
	}

	@Override
	public void link( Char ch ){
		super.link( ch );
		look();
	}

	private void look(){
		boolean now = ch instanceof Archmage && ((Archmage) ch).freed();
		if (now == free) return;
		free = now;
		build( free ? 1 : 0 );
		if (ch.isAlive()) play( idle );
	}

	@Override
	public void update(){
		if (!free && ch != null) look();
		super.update();
	}

	//텐구처럼 단숨에 자리를 옮김
	@Override
	public void move( int from, int to ){
		place( to );
		isMoving = false;
		play( idle );
		turnTo( to, com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero.pos );
	}

	@Override
	public void onComplete( Animation anim ){
		if (anim == zap) idle();
		super.onComplete( anim );
	}

	@Override
	public int blood(){ return 0xFF6CC8FF; }
}
