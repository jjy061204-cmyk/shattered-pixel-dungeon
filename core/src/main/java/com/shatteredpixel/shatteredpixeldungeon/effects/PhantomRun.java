/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 몬스터 그림의 허상 하나가 달리거나 덮치고 사라짐 (12-26): 테이머 '짐승 떼의 질주', 소환사 '이차원의 문'
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.Game;
import com.watabou.noosa.MovieClip;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

//게임 안의 캐릭터와 이어지지 않는 그림만의 복사본 (원래 몬스터는 캡슐·소환서 속에 그대로 있음)
public class PhantomRun extends MovieClip {

	private final Animation run, attack;
	private final PointF from = new PointF(), to = new PointF();   //발이 닿는 자리
	private float time = 0, wait = 0, travel = 0.4f, hop = 0, linger = 0.15f, full = 1f;
	private boolean struck = false;
	private Callback arrive;

	public PhantomRun( CharSprite look ){
		super();
		copy( look );
		scale.set( look.scale.x, look.scale.y );
		run = look.gait();
		attack = look.strike();
		play( run );
		visible = false;
	}

	public PhantomRun ghostly( int color, float alpha ){
		hardlight( color );
		full = alpha;
		alpha( alpha );
		return this;
	}

	//발 자리 from → to 를 seconds 동안. hop: 뛰어오르는 높이(픽셀)
	public PhantomRun path( PointF from, PointF to, float seconds, float hop ){
		this.from.set( from );
		this.to.set( to );
		travel = Math.max( 0.05f, seconds );
		this.hop = hop;
		flipHorizontal = to.x < from.x;
		return this;
	}

	public PhantomRun delay( float seconds ){ wait = seconds; return this; }

	public PhantomRun arrive( Callback call ){ arrive = call; return this; }

	public PhantomRun show(){
		GameScene.effect( this );
		put( 0 );
		return this;
	}

	private void put( float p ){
		x = from.x + (to.x - from.x) * p - width() / 2f;
		y = from.y + (to.y - from.y) * p - height() - hop * 4f * p * (1f - p);
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		float t = time - wait;
		visible = t >= 0;
		if (t < 0) return;
		if (t < travel){
			put( t / travel );
			alpha( full * Math.min( 1f, t / 0.08f ) );
			return;
		}
		put( 1f );
		if (!struck){
			struck = true;
			if (hop > 0) play( attack );
			if (arrive != null) arrive.call();
		}
		float f = (t - travel) / linger / (hop > 0 ? 2f : 1f);
		if (f >= 1f) killAndErase();
		else alpha( full * (1f - f) );
	}
}
