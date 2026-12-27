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

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PointF;

public class Beam extends Image {
	
	private static final double A = 180 / Math.PI;
	
	private  float duration;
	
	private float timeLeft;

	protected float girth = 1f;

	private Beam(PointF s, PointF e, Effects.Type asset, float duration) {
		super( Effects.get( asset ) );
		
		origin.set( 0, height / 2 );
		
		x = s.x - origin.x;
		y = s.y - origin.y;
		
		float dx = e.x - s.x;
		float dy = e.y - s.y;
		angle = (float)(Math.atan2( dy, dx ) * A);
		scale.x = (float)Math.sqrt( dx * dx + dy * dy ) / width;
		
		timeLeft = this.duration = duration;
	}

	public static class DeathRay extends Beam{
		public DeathRay(PointF s, PointF e){
			super(s, e, Effects.Type.DEATH_RAY, 0.5f);
		}
	}

	//모드: 파괴의 마법 막대의 굵은 광선
	public static class RuinRay extends Beam{
		public RuinRay(PointF s, PointF e){
			super(s, e, Effects.Type.DEATH_RAY, 0.6f);
			girth = 2.6f;
		}
	}

	//모드: 프리즘의 마법 막대의 굵은 빛줄기 — 세 빛깔로 갈라진 넓은 띠 위에 흰 심지 (wide: 굴절광의 몇 배로 굵은지)
	public static class PrismRay extends Beam{

		private static final int[] SPECTRUM = { 0xFF3A4A, 0x4CFF6A, 0x4A6CFF };

		public PrismRay(PointF s, PointF e, float wide){
			super(s, e, Effects.Type.LIGHT_RAY, 1f);
			girth = wide;
		}

		@Override
		public void draw() {
			float sy = scale.y, ox = x, oy = y;
			double a = angle / A;
			for (int i = 0; i < SPECTRUM.length; i++){
				float off = (i - 1) * 2.2f * sy;
				x = ox - (float) Math.sin( a ) * off;
				y = oy + (float) Math.cos( a ) * off;
				hardlight( SPECTRUM[i] );
				super.draw();
			}
			x = ox;
			y = oy;
			scale.y = sy * 0.7f;
			hardlight( 0xFFFFFF );
			super.draw();
			scale.y = sy;
		}
	}

	//모드: 막대 장인의 광선 — 마법의 빛깔로 물든 빛줄기
	public static class MagicRay extends Beam{
		public MagicRay(PointF s, PointF e, int color, float wide){
			super(s, e, Effects.Type.LIGHT_RAY, 0.7f);
			girth = wide;
			hardlight( color );
		}
	}

	//모드: 요그제바 분체의 포격 — 보랏빛 띠 위에 흰 심지 (wide: 굵기)
	public static class RiftRay extends Beam{
		public RiftRay(PointF s, PointF e, float wide){
			super(s, e, Effects.Type.LIGHT_RAY, 0.7f);
			girth = wide;
		}

		@Override
		public void draw() {
			float sy = scale.y;
			hardlight( 0x8A4DFF );
			super.draw();
			scale.y = sy * 0.62f;
			hardlight( 0xD6A0FF );
			super.draw();
			scale.y = sy * 0.3f;
			hardlight( 0xFFFFFF );
			super.draw();
			scale.y = sy;
		}
	}

	public static class LightRay extends Beam{
		public LightRay(PointF s, PointF e){
			super(s, e, Effects.Type.LIGHT_RAY, 1f);
		}
	}

	public static class SunRay extends Beam{
		public SunRay(PointF s, PointF e){
			super(s, e, Effects.Type.LIGHT_RAY, 1f);
			tint(1, 1, 0.25f, 1);
		}
	}

	public static class HealthRay extends Beam{
		public HealthRay(PointF s, PointF e){
			super(s, e, Effects.Type.HEALTH_RAY, 0.75f);
		}
	}
	
	@Override
	public void update() {
		super.update();
		
		float p = timeLeft / duration;
		alpha( p );
		scale.set( scale.x, p * girth );
		
		if ((timeLeft -= Game.elapsed) <= 0) {
			killAndErase();
		}
	}
	
	@Override
	public void draw() {
		Blending.setLightMode();
		super.draw();
		Blending.setNormalMode();
	}
}
