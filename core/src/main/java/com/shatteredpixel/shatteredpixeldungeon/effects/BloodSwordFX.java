/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 뱀파이어 궁극기 '생명선'의 이펙트 (effects/blood_sword.png)
 *  - 소환: 핏빛 성배 기술 '피의 검'의 솟는 핏줄기가 온전한 칼날로 굳어, 영웅 앞에 검이 곧게 서서 붉게 빛났다가
 *    앞으로 한 번 그어 내리며 핏빛 빛으로 흩어져 몸에 스며듦 (검은 남지 않음)
 *  - 참격(12-21 손질): 생명선이 이어지는 동안 근접 공격마다 반지름 1.5칸이 넘는 반투명한 붉은빛 대참격이 170도를 휩쓸고
 *    (흰빛 날 끝·안쪽 겹날·바깥 빠르기 줄·불티), 조금 비껴 잔상이 한 번 더, 둘레를 한 바퀴 도는 핏빛 회오리,
 *    한 박자 늦게 반대 방향의 참격이 엇갈려 그어짐.
 *    맞은 적마다 십자 섬광·퍼지는 고리·핏방울의 충격(impact), 화면이 살짝 흔들림 (모두 빛 섞기라 반투명하게 빛남)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.PointF;

public class BloodSwordFX {

	public static final String TEX = "effects/blood_sword.png";

	//궁극기를 쓸 때: 피의 검이 구체화됨
	public static void summon( CharSprite s ){
		if (s == null || s.parent == null) return;
		//성배 기술 '피의 검'의 핏줄기 (더 크게)
		VampireFX.on( s, VampireFX.BLADE, 0.8f, 0.5f ).offset( s.flipHorizontal ? -6f : 6f, -6f );
		s.parent.add( new Summon( s ) );
	}

	//근접 공격 동작: 반투명한 붉은빛 대참격 + 잔상 + 엇갈리는 참격
	public static void slash( CharSprite from, int cell ){
		if (from == null || from.parent == null) return;
		PointF c = from.center();
		PointF t = DungeonTilemap.raisedTileCenterToWorld( cell );
		float dx = t.x - c.x, dy = t.y - c.y;
		float len = (float) Math.sqrt( dx * dx + dy * dy );
		if (len < 0.01f){ dx = from.flipHorizontal ? -1 : 1; dy = 0; len = 1; }
		dx /= len; dy /= len;
		float a = (float) Math.toDegrees( Math.atan2( dy, dx ) );
		boolean right = Math.abs( dx ) < 0.05f ? !from.flipHorizontal : dx > 0;
		float tilt = right ? 1 : -1;
		//대참격: 위에서 아래로 (왼쪽을 볼 땐 거울처럼)
		from.parent.add( new Great( c.x - dx * 2f, c.y - dy * 2f, a, 1.15f, !right, 0.08f, 1f ) );
		//잔상: 조금 비껴 한 번 더
		from.parent.add( new Great( c.x - dx * 2f, c.y - dy * 2f, a - 14f * tilt, 0.95f, !right, 0.13f, 0.5f ) );
		//핏빛 회오리: 둘레 한 바퀴 (둘레의 적을 모두 휩쓰는 것을 보여 줌)
		from.parent.add( new Whirl( c.x, c.y, a, !right, 0.1f ) );
		//엇갈리는 참격: 아래에서 위로
		from.parent.add( new Slash( c.x + dx * 1f, c.y + dy * 1f, a + 22f * tilt, 0.8f, right, 0.2f ) );
	}

	//참격에 맞은 자리: 십자 섬광 + 퍼지는 고리 + 핏방울
	public static void impact( Char ch, float delay ){
		if (ch == null || ch.sprite == null || ch.sprite.parent == null) return;
		PointF c = ch.sprite.center();
		ch.sprite.parent.add( new Impact( c.x, c.y, delay ) );
		Emitter e = GameScene.emitter();
		if (e != null){ e.pos( c.x - 3, c.y - 3, 6, 6 ); e.burst( BloodParticle.BURST, 8 ); }
	}

	public static class Great extends Image {
		private final float delay, s, peak;
		private float t = 0;
		Great( float cx, float cy, float angleDeg, float scale, boolean mirror, float delay, float peak ){
			super( TEX );
			frame( 0, 96, 64, 64 );
			origin.set( 18, 32 );
			x = cx - 18; y = cy - 32;
			angle = angleDeg;
			this.s = scale; this.delay = delay; this.peak = peak;
			this.scale.set( scale );
			flipVertical = mirror;
			alpha( peak );
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			visible = true;
			int f = (int)((t - delay) / 0.045f);
			if (f >= 7){ killAndErase(); return; }
			frame( f * 64, 96, 64, 64 );
			scale.set( s * (1f + 0.05f * f) );
		}
		@Override
		public void draw() {
			Blending.setLightMode();
			super.draw();
			Blending.setNormalMode();
		}
	}

	public static class Whirl extends Image {
		private final float delay;
		private float t = 0;
		Whirl( float cx, float cy, float angleDeg, boolean mirror, float delay ){
			super( TEX );
			frame( 0, 192, 64, 64 );
			origin.set( 32, 32 );
			x = cx - 32; y = cy - 32;
			angle = angleDeg;
			flipVertical = mirror;
			this.delay = delay;
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			visible = true;
			int f = (int)((t - delay) / 0.045f);
			if (f >= 6){ killAndErase(); return; }
			frame( f * 64, 192, 64, 64 );
			scale.set( 1f + 0.03f * f );
		}
		@Override
		public void draw() {
			Blending.setLightMode();
			super.draw();
			Blending.setNormalMode();
		}
	}

	public static class Impact extends Image {
		private final float delay;
		private float t = 0;
		Impact( float cx, float cy, float delay ){
			super( TEX );
			frame( 0, 160, 32, 32 );
			origin.set( 16, 16 );
			x = cx - 16; y = cy - 16;
			this.delay = delay;
			scale.set( 0.7f );
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			visible = true;
			int f = (int)((t - delay) / 0.05f);
			if (f >= 5){ killAndErase(); return; }
			frame( f * 32, 160, 32, 32 );
		}
		@Override
		public void draw() {
			Blending.setLightMode();
			super.draw();
			Blending.setNormalMode();
		}
	}

	public static class Slash extends Image {
		private final float delay, s;
		private final boolean mirror;
		private float t = 0;
		Slash( float cx, float cy, float angleDeg, float scale, boolean mirror, float delay ){
			super( TEX );
			frame( 0, 48, 48, 48 );
			origin.set( 14, 24 );
			x = cx - 14; y = cy - 24;
			angle = angleDeg;
			this.s = scale; this.mirror = mirror; this.delay = delay;
			this.scale.set( scale );
			flipVertical = mirror;
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			visible = true;
			int f = (int)((t - delay) / 0.05f);
			if (f >= 6){ killAndErase(); return; }
			frame( f * 48, 48, 48, 48 );
			float g = 1f + 0.06f * f;
			scale.set( s * g );
		}
		@Override
		public void draw() {
			Blending.setLightMode();
			super.draw();
			Blending.setNormalMode();
		}
	}

	//구체화되는 피의 검: 작게 맺혀 곧게 커지며 빛나고, 앞으로 그어 내린 뒤 흩어짐
	public static class Summon extends Image {
		private static final float GROW = 0.32f, HOLD = 0.28f, CUT = 0.26f;
		private final CharSprite owner;
		private float t = 0;
		private boolean burst = false;
		Summon( CharSprite owner ){
			super( TEX );
			frame( 0, 0, 16, 7 );
			origin.set( 3.5f, 3.5f );
			this.owner = owner;
			alpha( 0 );
			place( 0 );
		}
		private int dir(){ return owner.flipHorizontal ? -1 : 1; }
		private void place( float cut ){
			PointF c = owner.center();
			x = c.x + dir() * 6f - 3.5f;
			y = c.y + 3f - 3.5f;
			//곧게 위(-90도)에서 앞쪽 아래(오른쪽을 보면 20도, 왼쪽을 보면 160도)로 그어 내림
			angle = -90f + dir() * 110f * cut * cut;
		}
		@Override
		public void update() {
			super.update();
			if (owner.parent == null){ killAndErase(); return; }
			t += Game.elapsed;
			float cut = 0;
			if (t < GROW){
				float p = t / GROW;
				scale.set( 0.3f + 1.1f * p );
				alpha( p );
			} else if (t < GROW + HOLD){
				float p = (t - GROW) / HOLD;
				scale.set( 1.4f - 0.1f * p );
				alpha( 0.85f + 0.15f * (float) Math.sin( p * Math.PI * 4 ) );
			} else if (t < GROW + HOLD + CUT){
				cut = (t - GROW - HOLD) / CUT;
				scale.set( 1.3f );
				alpha( 1f - cut * 0.7f );
				if (!burst && cut > 0.6f){
					burst = true;
					Emitter e = owner.centerEmitter();
					if (e != null) e.burst( BloodParticle.BURST, 16 );
					Emitter e2 = GameScene.emitter();
					if (e2 != null){ e2.pos( owner.center().x + dir() * 10f - 4, owner.center().y - 4, 8, 8 ); e2.burst( BloodParticle.BURST, 10 ); }
				}
			} else {
				killAndErase();
				return;
			}
			place( cut );
			visible = owner.visible;
		}
		@Override
		public void draw() {
			super.draw();
			//붉은 빛무리: 같은 그림을 조금 크게 빛 섞기로 한 번 더
			float a = alpha(), sx = scale.x, sy = scale.y;
			Blending.setLightMode();
			scale.set( sx * 1.25f, sy * 1.6f );
			alpha( a * 0.55f );
			super.draw();
			Blending.setNormalMode();
			scale.set( sx, sy );
			alpha( a );
		}
	}
}
