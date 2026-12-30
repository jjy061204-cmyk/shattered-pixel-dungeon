/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 서부 쌍검술의 오의 '쌍룡 회천' (12-31 새 판, 사용자 요청: 반투명하고 깔끔하게): 비치는 청룡과 황룡이 서로의 꼬리를 쫓으며 영웅의 둘레를 휘돎.
 * 턴마다 바깥으로 크게 휘돌고, 끝나면 떠오르며 옅어짐. 용 한 마리가 그림 한 장 (tools/art-src/another/magic/dragons.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.utils.PointF;

public class TwinDragons extends Group {

	//그림의 장 차례 (dragons.py와 맞출 것): 나타나는 장, 반 바퀴의 장, 도는 반지름
	private static final int RISE = 12, HALF = 20;
	private static final float[] RADII = { 29f, 33.5f, 38f };
	//머리가 나아가는 빠르기(1초에 몇 도트), 반지름이 바뀌는 빠르기, 사라지는 시간과 떠오르는 높이
	private static final float SPEED = 175f, SWELL = 60f, FADE = 0.38f, LIFT = 12f;

	private final Hero hero;
	private final SheetFX jade, gold;
	//머리가 지나온 장 수 (한 바퀴 = HALF x 2)
	private float turn = 0, r = RADII[0], lash = 0, over = -1;

	private TwinDragons( Hero hero ){
		this.hero = hero;
		add( jade = new SheetFX( FxSheet.WJ_RING ) );
		add( gold = new SheetFX( FxSheet.WG_RING ) );
		place();
	}

	public static TwinDragons rise( Hero hero ){
		TwinDragons t = new TwinDragons( hero );
		GameScene.effectGizmo( t );
		return t;
	}

	//바깥으로 한 번 크게 휘돎
	public void lash(){ lash = 0.26f; }

	//떠오르며 옅어짐
	public void stop(){ if (over < 0) over = 0; }

	private void place(){
		int k = (int) turn, f;
		boolean half = false;
		if (k < RISE) f = k;
		else {
			int row = 0;
			for (int i = 1; i < RADII.length; i++) if (Math.abs( r - RADII[i] ) < Math.abs( r - RADII[row] )) row = i;
			k %= HALF * 2;
			half = k >= HALF;
			f = RISE + row * HALF + k % HALF;
		}
		PointF c = hero.sprite.center();
		float gone = over < 0 ? 0 : Math.min( 1f, over / FADE );
		c.y -= LIFT * gone;
		//황룡은 언제나 맞은편
		jade.pose( f, half ).at( c );
		gold.pose( f, !half ).at( c );
		jade.alpha( 1f - gone );
		gold.alpha( 1f - gone );
		jade.visible = gold.visible = hero.sprite.visible;
	}

	@Override
	public void update(){
		super.update();
		if (hero.sprite == null || hero.sprite.parent == null || over >= FADE){
			killAndErase();
			return;
		}
		float dt = Math.min( 0.1f, Game.elapsed );
		turn += dt * SPEED / r * HALF / PointF.PI;
		lash -= dt;
		if (over >= 0) over += dt;
		float goal = lash > 0 && turn >= RISE ? RADII[RADII.length - 1] : RADII[0];
		r += Math.max( -SWELL * dt, Math.min( SWELL * dt, goal - r ) );
		place();
	}
}
