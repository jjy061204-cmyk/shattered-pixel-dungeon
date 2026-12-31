/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 방패의 서약: 몸 둘레를 천천히 도는 작은 방패. 방패 하나가 방어막 한 겹이고, 한 겹이 닳으면 하나씩 깨짐 (12-31)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.OathShield;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.utils.PointF;

public class WardFX extends Group {

	private static final int N = OathShield.LAYERS, FACES = 5;   //그림 다섯 장: 옆을 보는 좁은 방패 → 앞을 보는 방패
	private static final float RX = 11f, RY = 4f;

	private final Char who;
	private final OathShield oath;
	//뒤쪽 반 바퀴는 몸 뒤로, 앞쪽 반 바퀴는 몸 앞으로 지나감
	private final SheetFX[] far = new SheetFX[N], near = new SheetFX[N];
	private final float[] up = new float[N];
	private final boolean[] had = new boolean[N];
	private final Front front = new Front();
	private float time = 0;
	private boolean over = false;

	private static class Front extends Group {
		@Override
		public boolean isVisible(){ return visible; }
	}

	private WardFX( Char who, OathShield oath ){
		this.who = who;
		this.oath = oath;
		for (int i = 0; i < N; i++){
			add( far[i] = new SheetFX( FxSheet.R_WARD ).pose( 0, false ) );
			front.add( near[i] = new SheetFX( FxSheet.R_WARD ).pose( 0, false ) );
		}
		place();
	}

	public static WardFX raise( Char who, OathShield oath ){
		WardFX w = new WardFX( who, oath );
		GameScene.floorGizmo( w );
		GameScene.effectGizmo( w.front );
		return w;
	}

	public void end(){ over = true; }

	private double angle( int i ){ return time * 1.5f + i * 2 * Math.PI / N; }

	private PointF spot( int i, PointF c ){
		double d = angle( i );
		//떠오를 때는 조금 바깥에서 안으로 모임
		float wide = 1f + 0.5f * (1f - up[i]);
		return new PointF( c.x + (float) Math.cos( d ) * RX * wide, c.y + 1 + (float) Math.sin( d ) * RY );
	}

	private void place(){
		PointF c = who.sprite.center();
		boolean show = who.sprite.visible && who.sprite.alpha() > 0.35f;
		for (int i = 0; i < N; i++){
			double d = angle( i );
			boolean back = Math.sin( d ) < 0;
			PointF p = spot( i, c );
			int face = Math.min( FACES - 1, (int) (Math.abs( Math.sin( d ) ) * FACES) );
			SheetFX on = back ? far[i] : near[i], off = back ? near[i] : far[i];
			on.pose( face, false ).at( p );
			on.alpha( (back ? 0.6f : 0.88f) * up[i] );
			on.visible = show && up[i] > 0;
			off.visible = false;
		}
	}

	@Override
	public void update(){
		super.update();
		front.exists = front.parent != null;
		if (who.sprite == null || who.sprite.parent == null || !front.exists){
			shut();
			return;
		}
		float dt = Math.min( 0.1f, Game.elapsed );
		time += dt;
		int layers = over ? 0 : oath.layers();
		boolean any = false;
		for (int i = 0; i < N; i++){
			boolean on = i < layers;
			if (had[i] && !on && up[i] > 0.3f && who.sprite.visible) new SheetFX( FxSheet.R_CHIP ).at( spot( i, who.sprite.center() ) ).show();
			had[i] = on;
			up[i] = on ? Math.min( 1f, up[i] + dt * 3.5f ) : Math.max( 0f, up[i] - dt * 8f );
			any |= up[i] > 0;
		}
		if (over && !any){
			shut();
			return;
		}
		place();
	}

	private void shut(){
		front.killAndErase();
		killAndErase();
	}
}
