/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 서부 쌍검술의 오의 '쌍룡 회천' (12-29, 사용자 요청): 두 무기에서 풀려나온 청룡과 황룡이 저마다 무기를 입에 물고 영웅의 둘레를 휘감아 돎.
 * 턴마다 바깥으로 크게 휘돌아 적을 물고, 끝나면 서로 감아 오르며 하늘로 사라짐.
 * 머리가 지나온 길(각도·반지름·높이)을 적어 두고 마디가 그 길을 따라감. 그림은 tools/art-src/another/magic/dragons.py
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.utils.PointF;

public class TwinDragons extends Group {

	//마디 수(꼬리까지), 한 칸 나아가는 길이, 머리와 목·마디 사이
	private static final int JOINTS = 13;
	private static final float SPEED = 185f, STEP = 2f, NECK = 7f, GAP = 5f;
	//평소에 도는 반지름과 덤벼들 때의 반지름, 비스듬히 내려다본 눌림
	private static final float NEAR = 29f, FAR = 38f, TILT = 0.9f;
	private static final float RISE = 0.62f;
	private static final int TRACK = (int) ((NECK + GAP * JOINTS) / STEP) + 3;

	private final Hero hero;
	private final Dragon[] two;
	private float time = 0, carry = 0, lash = 0, over = -1;

	private TwinDragons( Hero hero ){
		this.hero = hero;
		KindOfWeapon left = hero.belongings.secondWep() != null ? hero.belongings.secondWep() : hero.belongings.weapon();
		two = new Dragon[]{
				new Dragon( hero.belongings.weapon(), 0, FxSheet.WJ_HEAD, FxSheet.WJ_BODY, FxSheet.WJ_CLAW, FxSheet.WJ_MID, FxSheet.WJ_THIN, FxSheet.WJ_TAIL ),
				new Dragon( left, PointF.PI, FxSheet.WG_HEAD, FxSheet.WG_BODY, FxSheet.WG_CLAW, FxSheet.WG_MID, FxSheet.WG_THIN, FxSheet.WG_TAIL ) };
		//꼬리부터 머리까지 번갈아: 뒤따르는 용의 머리가 앞선 용의 꼬리 위에 옴
		for (int i = JOINTS; i > 0; i--) for (Dragon d : two) add( d.joints[i] );
		for (Dragon d : two) if (d.blade != null) add( d.blade );
		for (Dragon d : two) add( d.joints[0] );
		place();
	}

	public static TwinDragons rise( Hero hero ){
		TwinDragons t = new TwinDragons( hero );
		GameScene.effectGizmo( t );
		return t;
	}

	//바깥으로 한 번 크게 휘돎
	public void lash(){ lash = 0.26f; }

	//서로 감아 오르며 사라짐
	public void stop(){ if (over < 0) over = 0; }

	private static class Dragon {
		final SheetFX[] joints = new SheetFX[JOINTS + 1];
		final ItemSprite blade;
		//머리가 지나온 길 (0이 지금): 각도, 반지름, 떠오른 높이
		final float[][] track = new float[TRACK][];
		final PointF[] spot = new PointF[JOINTS + 1];
		int known = 1;

		Dragon( KindOfWeapon w, float angle, FxSheet head, FxSheet body, FxSheet claw, FxSheet mid, FxSheet thin, FxSheet tail ){
			for (int i = 0; i <= JOINTS; i++)
				joints[i] = new SheetFX( i == 0 ? head : i == JOINTS ? tail : i == 3 || i == 9 ? claw : i < 7 ? body : i < 10 ? mid : thin ).loop();
			track[0] = new float[]{ angle, 4f, 0 };
			//휘두를 만한 무기만 입에 뭄 (주먹·방패·책 등은 빈 입)
			blade = SwordStyleFX.look( w ) == null ? null : new ItemSprite( w.image(), null );
			if (blade != null) blade.origin.set( blade.width * 0.2f, blade.height * 0.8f );
		}

		//머리가 STEP만큼 나아감
		void step( float goal, boolean rising ){
			float[] now = track[0];
			float r = now[1] + Math.max( -0.9f, Math.min( 0.9f, goal - now[1] ) );
			for (int i = Math.min( known, TRACK - 1 ); i > 0; i--) track[i] = track[i - 1];
			if (known < TRACK) known++;
			track[0] = new float[]{ now[0] + STEP / Math.max( 7f, r ), r, now[2] + (rising ? STEP * 0.8f : 0) };
		}
	}

	private void place(){
		PointF c = hero.sprite.center();
		float fade = over < 0 ? 1f : Math.max( 0, Math.min( 1f, (RISE - over) / 0.30f ) );
		for (Dragon d : two){
			for (int i = 0; i <= JOINTS; i++){
				int k = Math.round( (i == 0 ? 0 : NECK + GAP * (i - 1)) / STEP );
				if (k >= d.known){
					d.spot[i] = null;
					continue;
				}
				float[] t = d.track[k];
				float r = t[1] + 1.8f * (float) Math.sin( i * 0.7f - time * 6f ) * Math.min( 1f, i / 4f );
				d.spot[i] = new PointF( c.x + (float) Math.cos( t[0] ) * r, c.y + (float) Math.sin( t[0] ) * r * TILT - t[2] );
			}
			for (int i = 0; i <= JOINTS; i++){
				PointF p = d.spot[i];
				SheetFX s = d.joints[i];
				s.visible = p != null && hero.sprite.visible;
				if (p == null) continue;
				PointF a = i > 0 ? d.spot[i - 1] : p, b = i < JOINTS && d.spot[i + 1] != null ? d.spot[i + 1] : p;
				float turn = a == b ? (float) Math.toDegrees( d.track[0][0] ) + 90 : SheetFX.angle( b, a );
				s.at( p ).turn( turn );
				s.alpha( fade );
				if (i == 0 && d.blade != null){
					double h = Math.toRadians( turn );
					d.blade.visible = s.visible;
					d.blade.angle = turn + 45;
					d.blade.x = p.x + (float) Math.cos( h ) * 11 - d.blade.origin.x;
					d.blade.y = p.y + (float) Math.sin( h ) * 11 - d.blade.origin.y;
					d.blade.alpha( fade );
				}
			}
		}
	}

	@Override
	public void update(){
		super.update();
		if (hero.sprite == null || hero.sprite.parent == null){
			killAndErase();
			return;
		}
		float dt = Math.min( 0.1f, Game.elapsed );
		time += dt;
		lash -= dt;
		if (over >= 0) over += dt;
		if (over >= RISE){
			killAndErase();
			return;
		}
		for (carry += SPEED * dt; carry >= STEP; carry -= STEP)
			for (Dragon d : two) d.step( over >= 0 ? 9f : lash > 0 ? FAR : NEAR, over >= 0 );
		place();
	}
}
